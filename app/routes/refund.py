from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.services.refund_services import request_refund
from app.schemas.schemas import RefundRequest
from app.utils.security import require_admin
from app.models.models import Users

router = APIRouter(prefix="/refund", tags=["Refund"])


@router.post("/{booking_ref}")
def refund(
    booking_ref: str,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return request_refund(db, booking_ref)