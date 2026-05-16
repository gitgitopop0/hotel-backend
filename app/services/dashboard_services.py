from sqlalchemy import func, cast, Date
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.models.models import RoomStatus, Room, Booking, BookingStatus
import calendar


def get_dashboard_stats(db: Session):
    today = datetime.now().date()
    start_month = today.replace(day=1)

    total_rooms = db.query(Room).filter(Room.is_active == True).count()

    occupied_rooms = (
        db.query(Room)
        .join(Booking)
        .filter(
            Booking.status.in_([BookingStatus.PAID, BookingStatus.RESERVED]),
            Booking.check_in <= today,
            Booking.check_out >= today,
        )
        .distinct()
        .count()
    )
    available_rooms = (
        db.query(Room)
        .filter(Room.is_active == True)
        .filter(
            ~Room.id.in_(
                db.query(Booking.room_id).filter(
                    Booking.status.in_([BookingStatus.PAID, BookingStatus.RESERVED]),
                    Booking.check_in <= today,
                    Booking.check_out >= today,
                )
            )
        )
        .count()
    )
    ooo_rooms = db.query(Room).filter(Room.status == RoomStatus.OOO).count()
    dirty_rooms = db.query(Room).filter(Room.status == RoomStatus.VAD).count()

    occupancy_rate = (occupied_rooms / total_rooms * 100) if total_rooms else 0

    revenue_today = (
        db.query(func.sum(Booking.total_price))
        .filter(
            Booking.status == BookingStatus.PAID,
            Booking.created_at >= datetime.combine(today, datetime.min.time()),
        )
        .scalar()
        or 0
    )

    revenue_month = (
        db.query(func.sum(Booking.total_price))
        .filter(
            Booking.status == BookingStatus.PAID,
            Booking.created_at >= datetime.combine(start_month, datetime.min.time()),
        )
        .scalar()
        or 0
    )

    total_bookings_today = (
        db.query(Booking)
        .filter(Booking.created_at >= datetime.combine(today, datetime.min.time()))
        .count()
    )

    paid_booking_month = (
        db.query(Booking)
        .filter(
            Booking.status == BookingStatus.PAID,
            Booking.created_at >= datetime.combine(start_month, datetime.min.time()),
        )
        .count()
    )

    avg_daily_rate = (revenue_month / paid_booking_month) if paid_booking_month else 0

    days_in_month = calendar.monthrange(today.year, today.month)[1]

    revpar = (revenue_month / (total_rooms * days_in_month)) if total_rooms else 0

    return {
        "occupancy_rate": occupancy_rate,
        "revenue_today": revenue_today,
        "revenue_month": revenue_month,
        "total_bookings_today": total_bookings_today,
        "total_rooms": total_rooms,
        "available_rooms": available_rooms,
        "occupied_rooms": occupied_rooms,
        "vad_rooms": dirty_rooms,
        "ooo_rooms": ooo_rooms,
        "avg_daily_rate": avg_daily_rate,
        "revpar": round(revpar, 3),
    }


def get_daily_booking_stats(db: Session, days: int = 7):
    today = datetime.now().date()
    start_date = today - timedelta(days=days - 1)

    results = (
        db.query(
            cast(Booking.created_at, Date).label("date"),
            func.count(Booking.id).label("total"),
        )
        .filter(
            Booking.created_at >= start_date, Booking.status != BookingStatus.CANCELLED
        )
        .group_by(cast(Booking.created_at, Date))
        .order_by(cast(Booking.created_at, Date))
        .all()
    )

    data_map = {r.date: r.total for r in results}

    final = []
    for i in range(days):
        d = start_date + timedelta(days=i)
        final.append({"date": d.strftime("%Y-%m-%d"), "bookings": data_map.get(d, 0)})

    return final
