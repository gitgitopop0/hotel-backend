from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from app.models.models import (
    Booking,
    Room,
    Customer,
    BookingStatus,
    RoomCategory,
)
from app.schemas.schemas import BookingCreate
import uuid
import random
from math import ceil
from sqlalchemy import or_


def generate_booking_ref() -> str:
    return "BK" + uuid.uuid4().hex[:8].upper()


def expire_pending_bookings(db: Session):
    try:
        thai_tz = ZoneInfo("Asia/Bangkok")
        now = datetime.now(thai_tz)

        updated = (
            db.query(Booking)
            .filter(
                Booking.status == BookingStatus.PENDING,
                Booking.lock_expires_at.isnot(None),
                Booking.lock_expires_at < now,
            )
            .update(
                {Booking.status: BookingStatus.CANCELLED}, synchronize_session=False
            )
        )

        db.commit()
        return updated

    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")


def look_room(db: Session, data: BookingCreate):
    expire_pending_bookings(db)

    thai_tz = ZoneInfo("Asia/Bangkok")

    today = datetime.now(thai_tz).date()

    if data.check_in.date() < today:
        raise HTTPException(400, "Check-in date cannot be in the past")

    if data.check_out.date() <= data.check_in.date():
        raise HTTPException(400, "Minimum 1 night required")

    booked_ids = {
        r[0]
        for r in db.query(Booking.room_id)
        .filter(
            Booking.status.in_(
                [
                    BookingStatus.PENDING,
                    BookingStatus.RESERVED,
                    BookingStatus.PAID,
                ]
            ),
            Booking.check_in < data.check_out,
            Booking.check_out > data.check_in,
        )
        .all()
    }
    category = (
        db.query(RoomCategory).filter(RoomCategory.id == data.category_id).first()
    )
    if not category:
        raise HTTPException(404, "Room category not found")

    query = (
        db.query(Room)
        .options(joinedload(Room.category))
        .filter(
            Room.category_id == data.category_id,
            Room.is_active == True,
        )
    )

    if booked_ids:
        query = query.filter(Room.id.notin_(booked_ids))

    available_rooms = query.all()

    if not available_rooms:
        raise HTTPException(400, "No rooms available for this period")

    room = random.choice(available_rooms)

    customer = db.query(Customer).filter(Customer.email == data.customer.email).first()

    if not customer:
        customer = Customer(**data.customer.model_dump())
        db.add(customer)
        db.flush()
    else:
        if data.customer.full_name:
            customer.full_name = data.customer.full_name
        if data.customer.phone:
            customer.phone = data.customer.phone
        if data.customer.id_card:
            customer.id_card = data.customer.id_card
        db.flush()

    nights = (data.check_out.date() - data.check_in.date()).days

    total_price = nights * room.category.price_per_night

    booking = Booking(
        booking_ref=generate_booking_ref(),
        room_id=room.id,
        customer_id=customer.id,
        check_in=data.check_in,
        check_out=data.check_out,
        num_guests=data.num_guests,
        total_price=total_price,
        status=BookingStatus.PENDING,
        lock_expires_at=datetime.now(thai_tz) + timedelta(minutes=15),
        special_request=data.special_request,
    )

    try:
        db.add(booking)
        db.commit()
        db.refresh(booking)

        return booking
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


def get_all_booking(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str = None,
    status: BookingStatus = None,
):
    query = (
        db.query(Booking)
        .join(Customer)
        .options(joinedload(Booking.room), joinedload(Booking.customer))
    )

    if status:
        query = query.filter(Booking.status == status)

    if search:
        query = query.filter(
            or_(
                Booking.booking_ref.ilike(f"%{search}%"),
                Customer.full_name.ilike(f"%{search}%"),
                Customer.email.ilike(f"%{search}%"),
            )
        )

    total = query.count()

    data = (
        query.order_by(Booking.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {"data": data, "page": page, "total_pages": ceil(total / limit)}


def get_booking_by_ref(db: Session, booking_ref: str):
    booking = (
        db.query(Booking)
        .options(joinedload(Booking.room), joinedload(Booking.customer))
        .filter(Booking.booking_ref == booking_ref)
        .first()
    )

    if not booking:
        raise HTTPException(404, "Booking not found")
    return booking


def cancel_booking(db: Session, booking_ref: str):
    booking = get_booking_by_ref(db, booking_ref)

    if booking.status == BookingStatus.CANCELLED:
        raise HTTPException(400, "Already cancelled")

    if booking.status == BookingStatus.PAID:
        raise HTTPException(400, "Paid booking must go through refund process")

    try:
        booking.status = BookingStatus.CANCELLED
        db.commit()

        return {"detail": "Booking cancelled successfully"}
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")
