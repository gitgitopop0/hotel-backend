from sqlalchemy.orm import Session
from app.models.models import Users
from app.schemas.schemas import UserCreate
from app.utils.security import Hasher
from fastapi import HTTPException


def create_user(db: Session, data: UserCreate):
    if db.query(Users).filter(Users.email == data.email.lower()).first():
        raise HTTPException(status_code=409, detail="Email already exists")

    if db.query(Users).filter(Users.username == data.username.lower()).first():
        raise HTTPException(status_code=409, detail="Username already exists")

    hashed_password = Hasher.hash_password(data.password)

    try:
        db_user = Users(
            username=data.username,
            email=data.email,
            password=hashed_password,
            role="user",
        )

        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        return db_user

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")
