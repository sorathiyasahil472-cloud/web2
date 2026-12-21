from decimal import Decimal
import re
from typing import List, Optional
import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.brand import Brand, BrandCategory
from app.models.product import (
    Category,
    Inventory,
    Product,
    ProductImage,
    ProductVariant,
)
from app.repositories.catalog_repo import CatalogRepository
from app.schemas.catalog import (
    BrandCreateRequest,
    BrandUpdateRequest,
    CategoryCreateRequest,
    CategoryUpdateRequest,
    ProductCreateRequest,
    ProductUpdateRequest,
)
from app.utils.pagination import build_pagination
from app.utils.serializers import (
    serialize_brand,
    serialize_category,
    serialize_product,
)


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower().strip()).strip("-")
    return slug or uuid.uuid4().hex[:8]


class CatalogService:
    """Service layer for Brands, Categories, Products, Variants, and Search."""

    def __init__(self, db: Session):
        self.db = db
        self.repo = CatalogRepository(db)

    def list_brands(self, include_inactive: bool = False) -> List[dict]:
        return [
            serialize_brand(b)
            for b in self.repo.list_brands(include_inactive=include_inactive)
        ]

    def get_brand_by_slug(self, slug: str) -> dict:
        brand = self.repo.get_brand_by_slug(slug)
        if not brand or not brand.is_active:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found."
            )
        return serialize_brand(brand)

    def create_brand(self, payload: BrandCreateRequest) -> dict:
        slug = _slugify(payload.slug or payload.name)
        if self.repo.get_brand_by_slug(slug):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Brand with this slug already exists.",
            )
        brand = Brand(
            name=payload.name.strip(),
            slug=slug,
            monogram=payload.monogram or payload.name[:3].upper(),
            origin=payload.origin,
            founded=payload.founded,
            tagline=payload.tagline,
            description=payload.description,
            logo_url=payload.logo_url,
            card_image_url=payload.card_image_url,
            banner_image_url=payload.banner_image_url,
            collections=payload.collections,
            featured=payload.featured,
            is_active=payload.is_active,
        )
        self.db.add(brand)
        self.db.commit()
        self.db.refresh(brand)
        return serialize_brand(brand)

    def update_brand(self, brand_id: uuid.UUID, payload: BrandUpdateRequest) -> dict:
        brand = self.repo.get_brand_by_id(brand_id)
        if not brand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found."
            )
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(brand, field, value)
        self.db.commit()
        self.db.refresh(brand)
        return serialize_brand(brand)

    def deactivate_brand(self, brand_id: uuid.UUID) -> dict:
        brand = self.repo.get_brand_by_id(brand_id)
        if not brand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found."
            )
        brand.is_active = False
        self.db.commit()
        return {"ok": True, "id": str(brand.id), "isActive": False}

    def list_categories(self, include_inactive: bool = False) -> List[dict]:
        return [
            serialize_category(c)
            for c in self.repo.list_categories(include_inactive=include_inactive)
        ]

    def create_category(self, payload: CategoryCreateRequest) -> dict:
        slug = _slugify(payload.slug or payload.name)
        if self.repo.get_category_by_slug(slug):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category with this slug already exists.",
            )
        category = Category(
            name=payload.name.strip(),
            slug=slug,
            subtitle=payload.subtitle,
            image_url=payload.image_url,
            is_active=payload.is_active,
        )
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return serialize_category(category)

    def update_category(
        self, category_id: uuid.UUID, payload: CategoryUpdateRequest
    ) -> dict:
        category = self.repo.get_category_by_id(category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Category not found."
            )
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(category, field, value)
        self.db.commit()
        self.db.refresh(category)
        return serialize_category(category)

    def delete_category(self, category_id: uuid.UUID) -> dict:
        category = self.repo.get_category_by_id(category_id)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Category not found."
            )
        category.is_active = False
        self.db.commit()
        return {"ok": True, "id": str(category.id), "isActive": False}

    def list_products(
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
    ) -> dict:
        items, total = self.repo.search_and_filter_products(
            q=q,
            brands=brands,
            category=category,
            min_price=min_price,
            max_price=max_price,
            sizes=sizes,
            colors=colors,
            in_stock=in_stock,
            featured=featured,
            new_arrival=new_arrival,
            best_seller=best_seller,
            trending=trending,
            collection=collection,
            include_inactive=include_inactive,
            sort=sort,
            page=page,
            page_size=page_size,
        )
        serialized = [serialize_product(p) for p in items]
        return build_pagination(serialized, total, page, page_size)

    def get_product(self, identifier: str) -> dict:
        product = self.repo.get_product_by_identifier(identifier)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
            )
        return serialize_product(product)

    def get_related_products(self, identifier: str, limit: int = 4) -> List[dict]:
        product = self.repo.get_product_by_identifier(identifier)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
            )
        related = self.repo.get_related_products(product, limit=limit)
        return [serialize_product(p) for p in related]

    def create_product(self, payload: ProductCreateRequest) -> dict:
        brand = self.repo.get_brand_by_id(uuid.UUID(payload.brand_id))
        if not brand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found."
            )
        category = self.repo.get_category_by_id(uuid.UUID(payload.category_id))
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Category not found."
            )

        code = (payload.code or payload.sku).strip()
        sku = payload.sku.strip()
        if self.repo.get_product_by_identifier(code) or self.repo.get_product_by_identifier(sku):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A product with SKU/Code '{sku}' already exists. Please use a unique SKU / Code.",
            )

        slug = _slugify(payload.slug or f"{payload.name}-{code}")
        if self.repo.get_product_by_identifier(slug):
            slug = f"{slug}-{uuid.uuid4().hex[:6]}"
        discount_price = payload.discount_price
        if discount_price is None:
            discount_price = (
                payload.regular_price
                * (Decimal("100") - Decimal(payload.discount_percent))
                / Decimal("100")
            ).quantize(Decimal("0.01"))

        product = Product(
            code=code,
            slug=slug,
            sku=sku,
            name=payload.name.strip(),
            brand_id=brand.id,
            category_id=category.id,
            description=payload.description,
            regular_price=payload.regular_price,
            discount_price=discount_price,
            discount_percent=payload.discount_percent,
            status=payload.status,
            is_featured=payload.is_featured,
            is_trending=payload.is_trending,
            is_new_arrival=payload.is_new_arrival,
            is_best_seller=payload.is_best_seller,
            popularity=payload.popularity,
            collection_name=payload.collection_name or None,
            specifications=[s.model_dump() for s in payload.specifications],
        )
        self.db.add(product)
        self.db.flush()

        for idx, img_url in enumerate(payload.images):
            self.db.add(
                ProductImage(
                    product_id=product.id,
                    image_url=img_url,
                    alt_text=product.name,
                    sort_order=idx,
                    is_primary=(idx == 0),
                )
            )

        seen_combos = set()
        for variant_in in payload.variants:
            combo = (variant_in.size.strip().lower(), variant_in.color_name.strip().lower())
            if combo in seen_combos:
                continue
            seen_combos.add(combo)
            v_sku = variant_in.sku.strip()
            if self.db.query(ProductVariant).filter(ProductVariant.sku == v_sku).first():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Variant SKU '{v_sku}' already exists. Please use a unique SKU / Code.",
                )
            variant = ProductVariant(
                product_id=product.id,
                sku=v_sku,
                size=variant_in.size.strip(),
                color_name=variant_in.color_name.strip(),
                color_hex=variant_in.color_hex.strip(),
                price_override=variant_in.price_override,
                is_active=True,
            )
            self.db.add(variant)
            self.db.flush()
            self.db.add(
                Inventory(
                    variant_id=variant.id,
                    quantity=variant_in.stock_quantity,
                    reserved_quantity=0,
                )
            )

        existing_bc = (
            self.db.query(BrandCategory)
            .filter_by(brand_id=brand.id, category_id=category.id)
            .first()
        )
        if not existing_bc:
            self.db.add(BrandCategory(brand_id=brand.id, category_id=category.id))

        self.db.commit()
        created = self.repo.get_product_by_identifier(str(product.id))
        return serialize_product(created)

    def update_product(self, identifier: str, payload: ProductUpdateRequest) -> dict:
        product = self.repo.get_product_by_identifier(identifier)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
            )

        data = payload.model_dump(exclude_unset=True)
        if "brand_id" in data:
            product.brand_id = uuid.UUID(data.pop("brand_id"))
        if "category_id" in data:
            product.category_id = uuid.UUID(data.pop("category_id"))
        if "specifications" in data and data["specifications"] is not None:
            product.specifications = data.pop("specifications")
        if "images" in data and data["images"] is not None:
            images = data.pop("images")
            product.images.clear()
            for idx, img_url in enumerate(images):
                product.images.append(
                    ProductImage(
                        product_id=product.id,
                        image_url=img_url,
                        alt_text=product.name,
                        sort_order=idx,
                        is_primary=(idx == 0),
                    )
                )

        for field, value in data.items():
            setattr(product, field, value)

        if ("regular_price" in data or "discount_percent" in data) and "discount_price" not in data:
            product.discount_price = (
                product.regular_price
                * (Decimal("100") - Decimal(product.discount_percent or 0))
                / Decimal("100")
            ).quantize(Decimal("0.01"))

        self.db.commit()
        updated = self.repo.get_product_by_identifier(str(product.id))
        return serialize_product(updated)

    def delete_product(self, identifier: str) -> dict:
        product = self.repo.get_product_by_identifier(identifier)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
            )
        product.status = "archived"
        self.db.commit()
        return {"ok": True, "id": product.code, "status": "archived"}
