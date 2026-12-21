from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.features import Review
from app.models.order import Order, OrderItem
from app.models.user import User
from app.repositories.catalog_repo import CatalogRepository
from app.repositories.shopping_repo import ShoppingRepository
from app.schemas.shopping import ReviewCreateRequest

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.get("/product/{product_id}")
def list_product_reviews(product_id: str, db: Session = Depends(get_db)):
    """List reviews for a specific product."""
    product = CatalogRepository(db).get_product_by_identifier(product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
        )
    reviews = ShoppingRepository(db).list_product_reviews(product.id)
    return [
        {
            "id": str(r.id),
            "userName": r.user.name if r.user else "Vault Client",
            "rating": r.rating,
            "title": r.title or "",
            "comment": r.comment or "",
            "isVerifiedPurchase": r.is_verified_purchase,
            "createdAt": r.created_at.isoformat() if r.created_at else None,
        }
        for r in reviews
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_review(
    payload: ReviewCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a product review from an authenticated user and update product rating."""
    product = CatalogRepository(db).get_product_by_identifier(payload.product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
        )
    existing = db.scalar(
        select(Review).where(
            Review.user_id == current_user.id, Review.product_id == product.id
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="You have already reviewed this product.",
        )

    verified = (
        db.scalar(
            select(OrderItem.id)
            .join(Order, OrderItem.order_id == Order.id)
            .where(
                Order.user_id == current_user.id,
                OrderItem.product_id == product.id,
                Order.status != "Cancelled",
            )
        )
        is not None
    )

    review = Review(
        user_id=current_user.id,
        product_id=product.id,
        rating=payload.rating,
        title=payload.title,
        comment=payload.comment,
        is_verified_purchase=verified,
    )
    db.add(review)
    db.flush()

    all_reviews = ShoppingRepository(db).list_product_reviews(product.id)
    if all_reviews:
        avg_rating = sum(r.rating for r in all_reviews) / len(all_reviews)
        product.rating = Decimal(str(round(avg_rating, 2)))
        product.review_count = len(all_reviews)

    db.commit()
    db.refresh(review)
    return {
        "id": str(review.id),
        "rating": review.rating,
        "title": review.title or "",
        "comment": review.comment or "",
        "isVerifiedPurchase": review.is_verified_purchase,
    }
