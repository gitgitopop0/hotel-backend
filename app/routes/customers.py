from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Query
from app.database.database import get_db
from app.models.models import Users
from typing import Optional, List
from app.schemas.schemas import CustomerCreate, CustomerOut
from app.services.customers_services import (
    customer_create,
    get_all_customers,
    get_customer_by_id,
    update_customer,
    delete_customer,
)
from app.utils.security import require_admin, get_current_user

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post("/", response_model=CustomerOut, status_code=201)
def create_customers(
    data: CustomerCreate,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return customer_create(db, data)


@router.get("/")
def get_customers(
    page: int = 1,
    limit: int = 10,
    search: str = "",
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return get_all_customers(
        db=db,
        page=page,
        limit=limit,
        search=search,
    )


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    user: Users = Depends(get_current_user),
):
    return get_customer_by_id(db, customer_id)


@router.put("/{customer_id}", response_model=CustomerOut)
def customer_update(
    customer_id: int,
    data: CustomerCreate,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return update_customer(db, customer_id, data)


@router.delete("/{customer_id}")
def remove_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return delete_customer(db, customer_id)
