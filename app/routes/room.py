from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database.database import get_db
from app.utils.security import require_admin
from app.models.models import RoomStatus, Users
from app.schemas.schemas import (
    RoomAdminOut,
    RoomCreate,
    RoomOut,
    RoomSimple,
    HousekeepingUpdate,
    RoomSummary,
)
from app.services.room_services import (
    create_room,
    get_room_all,
    get_room_by_id,
    update_room,
    update_room_status,
    toggle_room_active,
    get_room_summary,
    auto_checkout,
    force_checkout,
    get_room_all_admin,
)

router = APIRouter(prefix="/room", tags=["Room"])


@router.post("/", response_model=RoomOut, status_code=201)
def room_create(
    data: RoomCreate,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return create_room(db, data)


@router.get("/", response_model=List[RoomOut])
def list_all_rooms(
    status: Optional[RoomStatus] = Query(None),
    floor: Optional[int] = Query(None),
    category_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    return get_room_all(db, status=status, floor=floor, category_id=category_id)


@router.get("/summary", response_model=RoomSummary)
def room_summary(db: Session = Depends(get_db)):
    return get_room_summary(db)


@router.get("/all", response_model=List[RoomAdminOut])
def get_all_rooms_admin(
    db: Session = Depends(get_db), admin: Users = Depends(require_admin)
):
    return get_room_all_admin(db)


@router.get("/{room_id}", response_model=RoomOut)
def get_room(room_id: int, db: Session = Depends(get_db)):
    return get_room_by_id(db, room_id)


@router.put("/{room_id}", response_model=RoomOut)
def room_update(
    room_id: int,
    data: RoomCreate,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return update_room(db, room_id, data.model_dump(exclude_none=True))


@router.put("/{room_id}/status", response_model=RoomSimple)
def update_status(
    room_id: int,
    data: HousekeepingUpdate,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return update_room_status(db, room_id, data)


@router.delete("/{room_id}")
def toggle_active(
    room_id: int,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return toggle_room_active(db, room_id)


@router.post("/checkout/auto")
def checkout_auto(db: Session = Depends(get_db), admin: Users = Depends(require_admin)):
    return auto_checkout(db)


@router.post("/{booking_ref}/checkout")
def checkout_force(
    booking_ref: str,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return force_checkout(db, booking_ref)
