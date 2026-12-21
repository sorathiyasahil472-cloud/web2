import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.schemas.auth import AddressCreateRequest, AddressUpdateRequest
from app.services.auth_service import AuthService

router = APIRouter(prefix="/addresses", tags=["Addresses"])


@router.get("")
def list_addresses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List saved shipping addresses for the current user."""
    return AuthService(db).list_addresses(current_user)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_address(
    payload: AddressCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new shipping address for the current user."""
    return AuthService(db).create_address(current_user, payload)


@router.patch("/{address_id}")
def update_address(
    address_id: uuid.UUID,
    payload: AddressUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a saved shipping address or mark it as default."""
    return AuthService(db).update_address(current_user, address_id, payload)


@router.delete("/{address_id}")
def delete_address(
    address_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Delete a saved shipping address."""
    return AuthService(db).delete_address(current_user, address_id)
