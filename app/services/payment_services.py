from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime
from app.models.models import Payment, PaymentMethod, Booking, BookingStatus
from app.utils.send_email import send_booking_email


def create_payment(db: Session, booking_ref: str, method: PaymentMethod):
    booking = db.query(Booking).filter(Booking.booking_ref == booking_ref).first()

    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.status != BookingStatus.PENDING:
        raise HTTPException(400, "Booking not available for payment")

    existing = db.query(Payment).filter(Payment.booking_id == booking.id).first()

    if existing:
        raise HTTPException(400, "Payment already exists")

    try:
        payment = Payment(
            booking_id=booking.id,
            amount=booking.total_price,
            method=method,
            transaction_id="TEST-" + booking.booking_ref,
            paid_at=datetime.now(),
        )

        db.add(payment)
        db.commit()
        db.refresh(payment)

        return payment
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


async def simulate_payment_success(db: Session, booking_ref: str):
    booking = db.query(Booking).filter(Booking.booking_ref == booking_ref).first()

    if not booking:
        raise HTTPException(404, "Booking not found")

    if booking.status != BookingStatus.PENDING:
        raise HTTPException(400, "Invalid booking status")

    payment = booking.payment

    if not payment:
        raise HTTPException(400, "Payment not found")

    try:
        payment.paid_at = datetime.now()
        payment.transaction_id = "SIM-" + booking_ref

        booking.status = BookingStatus.PAID

        db.commit()

        await send_booking_email(
            email=booking.customer.email,
            booking_ref=booking.booking_ref,
            customer_name=booking.customer.full_name,
            room_name=booking.room.category.name,
            check_in=str(booking.check_in.date()),
            check_out=str(booking.check_out.date()),
            total_price=booking.total_price,
        )

        return {
            "message": "Payment success (simulated)",
            "booking_status": booking.status,
            "booking_ref": booking.booking_ref,
        }
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")
