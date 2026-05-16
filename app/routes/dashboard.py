from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from app.services.dashboard_services import get_daily_booking_stats, get_dashboard_stats
from app.models.models import Users
from app.utils.security import require_admin
from app.database.database import get_db

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/")
def get_dasboard(db: Session = Depends(get_db), admin: Users = Depends(require_admin)):
    return get_dashboard_stats(db)


@router.get("/bookings-daily")
def bookings_daily(
    db: Session = Depends(get_db), admin: Users = Depends(require_admin)
):
    return get_daily_booking_stats(db, days=7)
