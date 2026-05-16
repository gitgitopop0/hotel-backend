from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime
from app.models.models import Booking, BookingStatus, Refund, RefundStatus


def request_refund(db: Session, booking_ref: str):

    booking = db.query(Booking).filter(Booking.booking_ref == booking_ref).first()

    if not booking:
        raise HTTPException(404, "Booking not found")

    if booking.status != BookingStatus.PAID:
        raise HTTPException(400, "Only PAID booking can refund")

    refund = Refund(
        booking_id=booking.id,
        amount=booking.total_price,
        reason="ADMIN REFUND",
        refund_pct=1.0,
        days_before=0,
        status=RefundStatus.APPROVED,
    )

    booking.status = BookingStatus.CANCELLED

    db.add(refund)
    db.commit()
    db.refresh(refund)

    return refund
