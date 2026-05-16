from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.models import PaymentMethod, Users
from app.services.payment_services import create_payment, simulate_payment_success
from app.utils.security import get_current_user

router = APIRouter(prefix="/payment", tags=["Payment"])


@router.post("/{booking_ref}")
def pay(
    booking_ref: str,
    db: Session = Depends(get_db),
    user: Users = Depends(get_current_user),
):
    return create_payment(db, booking_ref, PaymentMethod.QR_PAYMENT)


@router.post("/{booking_ref}/success")
async def pay_seccess(
    booking_ref: str,
    db: Session = Depends(get_db),
    user: Users = Depends(get_current_user),
):
    return await simulate_payment_success(db, booking_ref)
