from pydantic import BaseModel, EmailStr, Field, field_validator, ValidationInfo
from typing import Optional, List
from datetime import datetime
from app.models.models import (
    RoomStatus,
    BookingStatus,
    PaymentMethod,
    RefundStatus,
)
from zoneinfo import ZoneInfo


# ─────────── USER ───────────
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str = Field(min_length=6)


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    user: UserResponse


# ─────────── ROOM IMAGE ───────────
class RoomImageOut(BaseModel):
    id: int
    image_url: str
    sort_order: int

    class Config:
        from_attributes = True


# ─────────── ROOM CATEGORY ───────────
class RoomCategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price_per_night: float
    capacity: int = 2
    beds: int = 1
    area_sqm: float = 24
    amenities: Optional[str] = None
    cover_image_url: Optional[str] = None


class RoomCategoryOut(RoomCategoryCreate):
    id: int
    is_active: bool
    total_rooms: int
    available_rooms: int
    images: List[RoomImageOut] = Field(default_factory=list)

    class Config:
        from_attributes = True


class RoomCategoryCard(BaseModel):
    id: int
    name: str
    price_per_night: float
    capacity: int
    beds: int
    area_sqm: float
    cover_image_url: Optional[str]
    total_rooms: int
    available_rooms: int

    class Config:
        from_attributes = True


# ─────────── ROOM ───────────
class RoomCreate(BaseModel):
    room_number: str = Field(min_length=1)
    category_id: int
    floor: int = 1
    note: Optional[str] = None


class RoomOut(BaseModel):
    id: int
    room_number: str
    floor: int
    status: RoomStatus
    note: Optional[str]
    category: RoomCategoryOut

    class Config:
        from_attributes = True


class RoomSimple(BaseModel):
    id: int
    room_number: str
    floor: int
    status: RoomStatus

    class Config:
        from_attributes = True


class ActiveBookingOut(BaseModel):
    booking_ref: str
    customer_full_name: str
    check_in: datetime
    check_out: datetime

    class Config:
        from_attributes = True


class RoomAdminOut(BaseModel):
    id: int
    room_number: str
    floor: int
    status: RoomStatus
    is_active: bool
    note: Optional[str]
    category: RoomCategoryOut
    active_booking: Optional[ActiveBookingOut] = None

    class Config:
        from_attributes = True


# ─────────── ROOM SUMMARY (ADMIN) ───────────
class RoomSummary(BaseModel):
    total_rooms: int
    available_rooms: int
    booked_rooms: int
    out_of_order_rooms: int


# ─────────── CUSTOMER ───────────
class CustomerCreate(BaseModel):
    full_name: str = Field(min_length=2)
    email: EmailStr
    phone: Optional[str] = None
    id_card: Optional[str] = None


class CustomerOut(CustomerCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────── BOOKING ───────────
class BookingCreate(BaseModel):
    category_id: int
    customer: CustomerCreate
    check_in: datetime
    check_out: datetime
    num_guests: int = 1
    special_request: Optional[str] = None

    @field_validator("check_in")
    def validate_check_in(cls, v):
        thai_tz = ZoneInfo("Asia/Bangkok")

        today = datetime.now(thai_tz).date()

        if v.date() < today:
            raise ValueError("check_in cannot be in the past")

        return v

    @field_validator("check_out")
    def validate_check_out(cls, v, info: ValidationInfo):
        thai_tz = ZoneInfo("Asia/Bangkok")

        check_in = info.data.get("check_in")
        if check_in and v <= check_in:
            raise ValueError("check_out must be after check_in")
        return v


class BookingOut(BaseModel):
    id: int
    booking_ref: str
    room: RoomSimple
    customer: CustomerOut
    check_in: datetime
    check_out: datetime
    num_guests: int
    total_price: float
    status: BookingStatus
    lock_expires_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class BookingLockResponse(BaseModel):
    booking_ref: str
    room_id: int
    lock_expires_at: datetime
    total_price: float
    message: str


# ─────────── PAYMENT ───────────
class PaymentCreate(BaseModel):
    booking_ref: str
    method: PaymentMethod
    transaction_id: Optional[str] = None

    @field_validator("transaction_id")
    def validate_transaction(cls, v, info: ValidationInfo):
        method = info.data.get("method")

        if method == PaymentMethod.CREDIT_CARD and not v:
            raise ValueError("transaction_id required for credit card")

        return v


class PaymentOut(BaseModel):
    id: int
    booking_id: int
    amount: float
    method: PaymentMethod
    transaction_id: Optional[str]
    receipt_url: Optional[str]
    paid_at: Optional[datetime]

    class Config:
        from_attributes = True


# ─────────── REFUND ───────────
class RefundRequest(BaseModel):
    reason: Optional[str] = None


class RefundOut(BaseModel):
    id: int
    booking_id: int
    amount: float
    refund_pct: float
    days_before: int
    status: RefundStatus
    created_at: datetime

    class Config:
        from_attributes = True


# ─────────── DASHBOARD ───────────
class DashboardStats(BaseModel):
    occupancy_rate: float
    revenue_today: float
    revenue_month: float
    total_bookings_today: int

    total_rooms: int
    available_rooms: int
    occupied_rooms: int
    dirty_rooms: int
    ooo_rooms: int

    avg_daily_rate: float
    revpar: float


# ─────────── HOUSEKEEPING ───────────
class HousekeepingUpdate(BaseModel):
    room_id: int
    status: RoomStatus
