from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.schemas import RoomCategoryCreate, RoomCategoryOut
from app.services.room_category_sevices import (
    create_category,
    list_all_category,
    get_category_by_id,
    update_category,
    deactivate_category,
    active_category,
    list_category_availability,
    list_all_category_admin,
)
from app.utils.security import require_admin, get_current_user
from app.models.models import Users
from datetime import datetime
from zoneinfo import ZoneInfo

thai_tz = ZoneInfo("Asia/Bangkok")

router = APIRouter(prefix="/category", tags=["Category"])


@router.post("/", response_model=RoomCategoryOut)
def create(
    data: RoomCategoryCreate,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return create_category(db, data)


@router.get("/", response_model=list[RoomCategoryOut])
def list_all(db: Session = Depends(get_db)):
    return list_all_category(db)


@router.get("/availability", response_model=list[RoomCategoryOut])
def get_availability(
    check_in: datetime = Query(...),
    check_out: datetime = Query(...),
    db: Session = Depends(get_db),
):
    today = datetime.now(thai_tz).date()

    if check_in.date() < today:
        raise HTTPException(
            status_code=400,
            detail="check_in cannot be in the past",
        )

    if check_out.date() <= check_in.date():
        raise HTTPException(
            status_code=400,
            detail="Minimum 1 night required",
        )

    return list_category_availability(db, check_in, check_out)


@router.get("/all", response_model=list[RoomCategoryOut])
def list_all_admin(
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return list_all_category_admin(db)


@router.get("/{category_id}", response_model=RoomCategoryOut)
def getCategoryByid(category_id: int, db: Session = Depends(get_db)):
    return get_category_by_id(db, category_id)


@router.put("/{category_id}", response_model=RoomCategoryOut)
def updateCategory(
    category_id: int,
    data: RoomCategoryCreate,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return update_category(db, category_id, data)


@router.delete("/{category_id}")
def deactivate(
    category_id: int,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return deactivate_category(db, category_id)


@router.put("/active/{category_id}")
def activate(
    category_id: int,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return active_category(db, category_id)
