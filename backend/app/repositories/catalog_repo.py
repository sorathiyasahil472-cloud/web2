from decimal import Decimal
from typing import List, Optional, Tuple
import uuid

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.brand import Brand
from app.models.product import Category, Inventory, Product, ProductVariant


class CatalogRepository:
    """Repository for brands, categories, products, variants, and inventory."""

    def __init__(self, db: Session):
        self.db = db

    def list_brands(self, include_inactive: bool = False) -> List[Brand]:
        stmt = select(Brand).order_by(Brand.featured.desc(), Brand.name.asc())
        if not include_inactive:
            stmt = stmt.where(Brand.is_active.is_(True))
        return list(self.db.scalars(stmt).all())

    def get_brand_by_slug(self, slug: str) -> Optional[Brand]:
        return self.db.scalar(select(Brand).where(Brand.slug == slug))

    def get_brand_by_id(self, brand_id: uuid.UUID) -> Optional[Brand]:
        return self.db.scalar(select(Brand).where(Brand.id == brand_id))

    def list_categories(self, include_inactive: bool = False) -> List[Category]:
        stmt = select(Category).order_by(Category.name.asc())
        if not include_inactive:
            stmt = stmt.where(Category.is_active.is_(True))
        return list(self.db.scalars(stmt).all())

    def get_category_by_id(self, category_id: uuid.UUID) -> Optional[Category]:
        return self.db.scalar(select(Category).where(Category.id == category_id))

    def get_category_by_slug(self, slug: str) -> Optional[Category]:
        return self.db.scalar(select(Category).where(Category.slug == slug))

    def _base_product_query(self):
        return select(Product).options(
            selectinload(Product.brand),
            selectinload(Product.category),
            selectinload(Product.images),
            selectinload(Product.variants).selectinload(ProductVariant.inventory),
        )

    def get_product_by_identifier(self, identifier: str) -> Optional[Product]:
        stmt = self._base_product_query()
        parsed_uuid: Optional[uuid.UUID] = None
        try:
            parsed_uuid = uuid.UUID(identifier)
        except ValueError:
            parsed_uuid = None

        if parsed_uuid:
            stmt = stmt.where(Product.id == parsed_uuid)
        else:
            stmt = stmt.where(
                or_(
                    Product.code == identifier,
                    Product.slug == identifier,
                    Product.sku == identifier,
                )
            )
        return self.db.scalar(stmt)

    def search_and_filter_products(
        self,
        *,
        q: Optional[str] = None,
        brands: Optional[List[str]] = None,
        category: Optional[str] = None,
        min_price: Optional[Decimal] = None,
        max_price: Optional[Decimal] = None,
        sizes: Optional[List[str]] = None,
        colors: Optional[List[str]] = None,
        in_stock: Optional[bool] = None,
        featured: Optional[bool] = None,
        new_arrival: Optional[bool] = None,
        best_seller: Optional[bool] = None,
        trending: Optional[bool] = None,
        collection: Optional[str] = None,
        include_inactive: bool = False,
        sort: str = "popularity",
        page: int = 1,
        page_size: int = 24,
    ) -> Tuple[List[Product], int]:
        stmt = self._base_product_query().join(Product.brand).join(Product.category)

        if not include_inactive:
            stmt = stmt.where(Product.status == "active", Brand.is_active.is_(True))

        if q:
            like = f"%{q.strip()}%"
            stmt = stmt.where(
                or_(
                    Product.name.ilike(like),
                    Product.description.ilike(like),
                    Product.code.ilike(like),
                    Product.sku.ilike(like),
                    Brand.name.ilike(like),
                    Category.name.ilike(like),
                )
            )

        if brands:
            stmt = stmt.where(Brand.slug.in_(brands))

        if category:
            stmt = stmt.where(Category.slug == category)

        effective_price_expr = func.coalesce(
            Product.discount_price,
            Product.regular_price * (100 - Product.discount_percent) / 100,
        )
        if min_price is not None:
            stmt = stmt.where(effective_price_expr >= min_price)
        if max_price is not None:
            stmt = stmt.where(effective_price_expr <= max_price)

        if sizes:
            stmt = stmt.where(
                Product.variants.any(
                    (ProductVariant.is_active.is_(True))
                    & (ProductVariant.size.in_(sizes))
                )
            )

        if colors:
            stmt = stmt.where(
                Product.variants.any(
                    (ProductVariant.is_active.is_(True))
                    & (ProductVariant.color_name.in_(colors))
                )
            )

        if in_stock is True:
            stmt = stmt.where(
                Product.variants.any(
                    (ProductVariant.is_active.is_(True))
                    & (
                        ProductVariant.inventory.has(
                            Inventory.quantity > Inventory.reserved_quantity
                        )
                    )
                )
            )

        if featured is not None:
            stmt = stmt.where(Product.is_featured.is_(featured))
        if new_arrival is not None:
            stmt = stmt.where(Product.is_new_arrival.is_(new_arrival))
        if best_seller is not None:
            stmt = stmt.where(Product.is_best_seller.is_(best_seller))
        if trending is not None:
            stmt = stmt.where(Product.is_trending.is_(trending))
        if collection:
            stmt = stmt.where(Product.collection_name == collection)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = int(self.db.scalar(count_stmt) or 0)

        sort_map = {
            "price-asc": asc(effective_price_expr),
            "price_asc": asc(effective_price_expr),
            "price-desc": desc(effective_price_expr),
            "price_desc": desc(effective_price_expr),
            "newest": desc(Product.created_at),
            "discount": desc(Product.discount_percent),
            "popularity": desc(Product.popularity),
        }
        order_expr = sort_map.get(sort, desc(Product.popularity))
        stmt = (
            stmt.order_by(order_expr, desc(Product.created_at))
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        items = list(self.db.scalars(stmt).unique().all())
        return items, total

    def get_related_products(self, product: Product, limit: int = 4) -> List[Product]:
        stmt = (
            self._base_product_query()
            .where(
                Product.id != product.id,
                Product.status == "active",
                or_(
                    Product.brand_id == product.brand_id,
                    Product.category_id == product.category_id,
                ),
            )
            .order_by(desc(Product.popularity))
            .limit(limit)
        )
        return list(self.db.scalars(stmt).unique().all())
