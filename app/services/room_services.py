from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException
from app.models.models import Room, RoomStatus, Booking, BookingStatus
from app.routes import booking
from app.schemas.schemas import RoomCreate, HousekeepingUpdate
from datetime import datetime
from zoneinfo import ZoneInfo


def create_room(db: Session, data: RoomCreate):
    existing = db.query(Room).filter(Room.room_number == data.room_number).first()

    if existing:
        raise HTTPException(status_code=400, detail="Room number already exists")

    try:
        room = Room(**data.model_dump())
        db.add(room)
        db.commit()
        db.refresh(room)

        return room

    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")


def get_room_all(
    db: Session, status: RoomStatus = None, floor: int = None, category_id: int = None
):
    query = (
        db.query(Room).options(joinedload(Room.category)).filter(Room.is_active == True)
    )

    if status:
        query = query.filter(Room.status == status)
    if floor:
        query = query.filter(Room.floor == floor)
    if category_id:
        query = query.filter(Room.category_id == category_id)

    try:
        return query.all()
    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")


def get_room_all_admin(db: Session):
    now = datetime.now()

    due_checkin = (
        db.query(Booking)
        .options(joinedload(Booking.room))
        .filter(
            Booking.status == BookingStatus.PAID,
            Booking.check_in <= now,
            Booking.check_out > now,
        )
        .all()
    )

    for booking in due_checkin:
        if booking.room.status != RoomStatus.OCC:
            booking.room.status = RoomStatus.OCC
    if due_checkin:
        db.commit()

    rooms = (
        db.query(Room)
        .options(
            joinedload(Room.category),
            joinedload(Room.bookings).joinedload(Booking.customer),
        )
        .all()
    )

    now = datetime.now()

    result = []
    for room in rooms:
        active = next(
            (
                b
                for b in room.bookings
                if b.status in (BookingStatus.PAID, BookingStatus.RESERVED)
                and b.check_in <= now <= b.check_out
            ),
            None,
        )

        active_booking = None
        if active:
            active_booking = {
                "booking_ref": active.booking_ref,
                "customer_full_name": active.customer.full_name,
                "check_in": active.check_in,
                "check_out": active.check_out,
            }

        result.append(
            {
                "id": room.id,
                "room_number": room.room_number,
                "floor": room.floor,
                "status": room.status,
                "is_active": room.is_active,
                "note": room.note,
                "category": room.category,
                "active_booking": active_booking,
            }
        )

    return result


def get_room_by_id(db: Session, room_id: int):
    room = (
        db.query(Room)
        .options(joinedload(Room.category))
        .filter(Room.id == room_id, Room.is_active == True)
        .first()
    )

    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    try:
        return room
    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")


def get_room_summary(db: Session) -> dict:
    room = db.query(Room).filter(Room.is_active == True).all()
    try:
        return {
            "total_rooms": len(room),
            "available_rooms": sum(1 for r in room if r.status == RoomStatus.VAC),
            "booked_rooms": sum(
                1 for r in room if r.status in (RoomStatus.VAD, RoomStatus.OCC)
            ),
            "out_of_order_rooms": sum(1 for r in room if r.status == RoomStatus.OOO),
        }
    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")


def update_room(db: Session, room_id: int, data: dict):
    room = get_room_by_id(db, room_id)

    if "room_number" in data and data["room_number"] != room.room_number:
        existing = (
            db.query(Room).filter(Room.room_number == data["room_number"]).first()
        )
        if existing:
            raise HTTPException(status_code=400, detail="Room number already exists")

    try:
        for field, value in data.items():
            setattr(room, field, value)

        db.commit()
        db.refresh(room)

        return get_room_by_id(db, room.id)
    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")


def update_room_status(db: Session, room_id: int, data: HousekeepingUpdate):
    room = get_room_by_id(db, room_id)

    current = room.status
    new = data.status

    if current == RoomStatus.OCC and new == RoomStatus.VAC:
        raise HTTPException(400, "Room is occupied, cannot set to VAC")

    if current == RoomStatus.OOO and new != RoomStatus.VAC:
        raise HTTPException(400, "Room under maintenance")

    allowed = {
        RoomStatus.VAC: [
            RoomStatus.OCC,
            RoomStatus.VAD,
            RoomStatus.OOO,
        ],
        RoomStatus.VAD: [
            RoomStatus.VAC,
            RoomStatus.OOO,
        ],
        RoomStatus.OOO: [
            RoomStatus.VAC,
        ],
    }

    if new not in allowed.get(current, []):
        raise HTTPException(400, f"Cannot change from {current} to {new}")

    try:
        room.status = new
        db.commit()
        db.refresh(room)
        return room
    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")


def toggle_room_active(db: Session, room_id: int):
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        raise HTTPException(404, "Room not found")
    try:
        room.is_active = not room.is_active
        db.commit()
        return {"is_active": room.is_active}
    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")


def auto_checkout(db: Session):
    thai_tz = ZoneInfo("Asia/Bangkok")
    existing = (
        db.query(Booking)
        .options(joinedload(Booking.room))
        .filter(
            Booking.status == BookingStatus.PAID,
            Booking.check_out < datetime.now(),
        )
        .all()
    )

    try:
        for booking in existing:
            booking.status = BookingStatus.CHECKED_OUT
            booking.room.status = RoomStatus.VAD
        if existing:
            db.commit()
        return len(existing)
    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")


def force_checkout(db: Session, booking_ref: str):
    booking = (
        db.query(Booking)
        .options(joinedload(Booking.room))
        .filter(Booking.booking_ref == booking_ref)
        .first()
    )

    if not booking:
        raise HTTPException(404, "Booking not found")

    if booking.status != BookingStatus.PAID:
        raise HTTPException(400, "Booking is not checked in")

    print("booking:", booking)
    print("status:", booking.status if booking else None)

    try:
        booking.status = BookingStatus.CHECKED_OUT
        booking.room.status = RoomStatus.VAD
        db.commit()
        return {"detail": "Checkout successful"}
    except Exception as e:
        db.rollback()
        print(e)
        raise HTTPException(500, "Internal server error")


def check_in_booking(db: Session, booking_id: int):
    booking = (
        db.query(Booking)
        .options(joinedload(Booking.room))
        .filter(Booking.id == booking_id)
        .first()
    )

    if not booking:
        raise HTTPException(404, "Not found")

    if booking.status != BookingStatus.PAID:
        raise HTTPException(400, "Must be paid first")

    booking.status = BookingStatus.RESERVED
    booking.room.status = RoomStatus.OCC

    db.commit()


def make_room_available(db: Session, room_id: int):
    room = get_room_by_id(db, room_id)

    if room.status != RoomStatus.VAD:
        raise HTTPException(400, "Room must be cleaned first")

    room.status = RoomStatus.VAC
    db.commit()
