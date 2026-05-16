from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.database import get_db
from typing import Optional
from app.models.models import BookingStatus, Users
from app.schemas.schemas import BookingCreate, BookingOut
from app.services.booking_services import (
    expire_pending_bookings,
    look_room,
    get_all_booking,
    get_booking_by_ref,
    cancel_booking,
)
from app.utils.security import require_admin, get_current_user

router = APIRouter(prefix="/booking", tags=["Booking"])


@router.post("/", response_model=BookingOut, status_code=201)
def create_booking(
    data: BookingCreate,
    db: Session = Depends(get_db),
    user: Users = Depends(get_current_user),
):
    return look_room(db, data)


@router.get("/")
def list_booking(
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
    page: int = 1,
    limit: int = 10,
    search: Optional[str] = None,
    status: Optional[BookingStatus] = None,
):
    return get_all_booking(db, page, limit, search, status)


@router.get("/{booking_ref}", response_model=BookingOut)
def get_booking(
    booking_ref: str,
    db: Session = Depends(get_db),
    user: Users = Depends(get_current_user),
    admin: Users = Depends(require_admin),
):
    return get_booking_by_ref(db, booking_ref)


@router.put("/{booking_ref}/cancel")
def cancel(
    booking_ref: str,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return cancel_booking(db, booking_ref)


@router.post("/admin/expire-pending")
def run_expire(db: Session = Depends(get_db), admin: Users = Depends(require_admin)):
    count = expire_pending_bookings(db)
    return {"detail": f"Expired {count} pending bookings"}
