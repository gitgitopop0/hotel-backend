from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from app.models.models import RoomCategory, Booking, Room, BookingStatus, RoomStatus
from datetime import datetime
from zoneinfo import ZoneInfo


def create_category(db: Session, data):
    try:
        name = data.name.strip().lower()

        existing = db.query(RoomCategory).filter(RoomCategory.name == name).first()

        if existing:
            raise HTTPException(status_code=409, detail="Category already exists")

        category = RoomCategory(**data.dict())
        category.name = name

        db.add(category)
        db.commit()
        db.refresh(category)

        return category

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


def list_all_category(db: Session):
    return (
        db.query(RoomCategory)
        .filter(RoomCategory.is_active == True)
        .options(joinedload(RoomCategory.images))
        .all()
    )


def get_category_by_id(db: Session, category_id: int):
    category = (
        db.query(RoomCategory)
        .filter(RoomCategory.id == category_id)
        .options(joinedload(RoomCategory.images))
        .first()
    )

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    return category


def update_category(db: Session, category_id: int, data):
    category = db.query(RoomCategory).filter(RoomCategory.id == category_id).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    if not category.is_active:
        raise HTTPException(status_code=400, detail="Not Update Category turn off")

    try:
        for key, value in data.dict(exclude_unset=True).items():
            setattr(category, key, value)

        if data.name:
            category.name = data.name.strip().lower()

        db.commit()
        db.refresh(category)

        return category
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


def deactivate_category(db: Session, category_id: int):

    thai_tz = ZoneInfo("Asia/Bangkok")
    category = db.query(RoomCategory).filter(RoomCategory.id == category_id).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    if not category.is_active:
        raise HTTPException(status_code=400, detail="Category turn off")

    has_active = (
        db.query(Booking)
        .join(Room)
        .filter(
            Room.category_id == category_id,
            Booking.status.in_(
                [BookingStatus.PENDING, BookingStatus.RESERVED, BookingStatus.PAID]
            ),
            Booking.check_out > datetime.now(thai_tz),
        )
        .first()
    )

    if has_active:
        raise HTTPException(
            status_code=400,
            detail="มี booking ที่ยังไม่หมดอยู่ ไม่สามารถปิด category ได้",
        )
    try:
        category.is_active = False
        db.commit()
        return {"message": "turn off category sucessd"}
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


def active_category(db: Session, category_id: int):
    category = db.query(RoomCategory).filter(RoomCategory.id == category_id).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    category.is_active = not category.is_active

    db.commit()
    db.refresh(category)

    return {"message": "updated", "is_active": category.is_active}


def list_category_availability(db: Session, check_in: datetime, check_out: datetime):
    category = (
        db.query(RoomCategory)
        .options(joinedload(RoomCategory.rooms))
        .filter(RoomCategory.is_active == True)
        .all()
    )

    try:
        booked_rooms_ids = {
            r[0]
            for r in db.query(Booking.room_id)
            .filter(
                Booking.status.in_(
                    [BookingStatus.PENDING, BookingStatus.RESERVED, BookingStatus.PAID]
                ),
                Booking.check_in < check_out,
                Booking.check_out > check_in,
            )
            .all()
        }

        result = []
        for cat in category:
            active_rooms = [r for r in cat.rooms if r.is_active]
            available = [
                r
                for r in active_rooms
                if r.id not in booked_rooms_ids and r.status == RoomStatus.VAC
            ]
            result.append(
                {
                    "id": cat.id,
                    "name": cat.name,
                    "price_per_night": cat.price_per_night,
                    "capacity": cat.capacity,
                    "beds": cat.beds,
                    "area_sqm": cat.area_sqm,
                    "cover_image_url": cat.cover_image_url,
                    "is_active": cat.is_active,
                    "total_rooms": len(active_rooms),
                    "available_rooms": len(available),
                }
            )

        return result
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


def list_all_category_admin(db: Session):
    return db.query(RoomCategory).options(joinedload(RoomCategory.images)).all()
