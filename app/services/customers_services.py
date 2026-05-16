from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.models import Customer
from app.schemas.schemas import CustomerCreate
from math import ceil


def customer_create(db: Session, data: CustomerCreate, user_id: int):
    existion = db.query(Customer).filter(Customer.email == data.email).first()

    if existion:
        raise HTTPException(status_code=400, detail="Email already exists")

    try:
        customer = Customer(**data.model_dump(), user_id=user_id)

        db.add(customer)
        db.commit()
        db.refresh(customer)

        return customer

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Server Error")


def get_all_customers(
    db: Session,
    page: int = 1,
    limit: int = 10,
    search: str = None,
):
    query = db.query(Customer)

    if search:
        query = query.filter(
            Customer.full_name.ilike(f"%{search}%")
            | Customer.email.ilike(f"%{search}%")
            | Customer.phone.ilike(f"%{search}%")
        )

    total = query.count()

    offset = (page - 1) * limit

    try:
        customers = (
            query.order_by(Customer.created_at.desc()).offset(offset).limit(limit).all()
        )

        return {
            "data": customers,
            "page": page,
            "total_pages": ceil(total / limit),
            "total": total,
        }

    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Server Error")


def get_customer_by_id(db: Session, customer_id: int):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()

    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    try:
        return customer
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Server Error")


def update_customer(db: Session, customer_id: int, data: CustomerCreate):
    customer = get_customer_by_id(db, customer_id)

    if data.email != customer.email:
        existion = db.query(Customer).filter(Customer.email == data.email).first()
        if existion:
            raise HTTPException(status_code=400, detail="Email already exists")

    try:
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(customer, field, value)
        db.commit()
        db.refresh(customer)

        return customer
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Server Error")


def delete_customer(db: Session, customer_id: int):
    customer = get_customer_by_id(db, customer_id)

    existion = db.query(Customer).filter(Customer.id == customer_id).first()
    if not existion:
        raise HTTPException(status_code=404, detail="Customer not found")
    try:
        db.delete(customer)
        db.commit()

        return {"detail": "Customer deleted successfully"}
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Server Error")
