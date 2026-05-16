from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Enum,
    Text,
    TIMESTAMP,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database.database import Base


# ─── Enums ───────────────────────────────────────────────────────────────────
class RoomStatus(str, enum.Enum):
    VAC = "VAC"
    VAD = "VAD"
    OCC = "OCC"
    OOO = "OOO"


class BookingStatus(str, enum.Enum):
    PENDING = "PENDING"
    RESERVED = "RESERVED"
    PAID = "PAID"
    CANCELLED = "CANCELLED"
    NO_SHOW = "NO_SHOW"
    CHECKED_OUT = "CHECKED_OUT"


class PaymentMethod(str, enum.Enum):
    CREDIT_CARD = "CREDIT_CARD"
    PROMPTPAY = "PROMPTPAY"
    QR_PAYMENT = "QR_PAYMENT"


class RefundStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


# ─── Models ──────────────────────────────────────────────────────────────────


class Users(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(50), default="user")
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())


class RoomCategory(Base):

    __tablename__ = "room_categories"
    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(50), unique=True, nullable=False)
    description = Column(Text)
    price_per_night = Column(Float, nullable=False)
    capacity = Column(Integer, default=2)
    beds = Column(Integer, default=1)
    area_sqm = Column(Float, default=24)
    amenities = Column(String(500))
    cover_image_url = Column(String(300))
    cover_public_id = Column(String(300))
    is_active = Column(Boolean, default=True)
    rooms = relationship("Room", back_populates="category")
    images = relationship(
        "RoomImage", back_populates="category", order_by="RoomImage.sort_order"
    )
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    @property
    def total_rooms(self):
        return len(self.rooms)

    @property
    def available_rooms(self):
        return sum(1 for r in self.rooms if r.status == RoomStatus.VAC)


class RoomImage(Base):

    __tablename__ = "room_images"
    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("room_categories.id"), nullable=False)
    image_url = Column(String(300), nullable=False)
    public_id = Column(String(300))
    sort_order = Column(Integer, default=1)
    category = relationship("RoomCategory", back_populates="images")


class Room(Base):

    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(10), unique=True, nullable=False)
    category_id = Column(Integer, ForeignKey("room_categories.id"), nullable=False)
    floor = Column(Integer, default=1)
    status = Column(Enum(RoomStatus), default=RoomStatus.VAC)
    note = Column(String(300))
    is_active = Column(Boolean, default=True)
    category = relationship("RoomCategory", back_populates="rooms")
    bookings = relationship("Booking", back_populates="room")
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())


class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(200), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    phone = Column(String(20))
    id_card = Column(String(20))
    bookings = relationship("Booking", back_populates="customer")
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())


class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    booking_ref = Column(String(20), unique=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"))
    customer_id = Column(Integer, ForeignKey("customers.id"))
    check_in = Column(DateTime, nullable=False)
    check_out = Column(DateTime, nullable=False)
    num_guests = Column(Integer, default=1)
    total_price = Column(Float, nullable=False)
    status = Column(Enum(BookingStatus), default=BookingStatus.PENDING)
    lock_expires_at = Column(DateTime)
    special_request = Column(Text)
    room = relationship("Room", back_populates="bookings")
    customer = relationship("Customer", back_populates="bookings")
    payment = relationship("Payment", back_populates="booking", uselist=False)
    refund = relationship("Refund", back_populates="booking", uselist=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())


class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), unique=True)
    amount = Column(Float, nullable=False)
    method = Column(Enum(PaymentMethod))
    transaction_id = Column(String(100))
    receipt_url = Column(String(300))
    paid_at = Column(DateTime)
    booking = relationship("Booking", back_populates="payment")
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())


class Refund(Base):
    __tablename__ = "refunds"
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), unique=True)
    amount = Column(Float, nullable=False)
    reason = Column(Text)
    status = Column(Enum(RefundStatus), default=RefundStatus.PENDING)
    days_before = Column(Integer)
    refund_pct = Column(Float)
    processed_at = Column(DateTime)
    booking = relationship("Booking", back_populates="refund")
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
