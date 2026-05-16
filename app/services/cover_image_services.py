from sqlalchemy.orm import Session
from app.models.models import RoomCategory
from fastapi import HTTPException
from app.utils.cloudinary import delete_image


def upload_cover_image(db: Session, category_id: int, url: str, public_id: str):
    category = db.query(RoomCategory).filter(RoomCategory.id == category_id).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    try:
        if category.cover_public_id:
            delete_image(category.cover_public_id)

        category.cover_image_url = url
        category.cover_public_id = public_id
        db.commit()
        db.refresh(category)

        return category

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


def remove_cover_image(db: Session, category_id: int):
    category = db.query(RoomCategory).filter(RoomCategory.id == category_id).first()

    if not category:
        raise HTTPException(404, "Category not found")

    if not category.cover_public_id:
        raise HTTPException(404, "Not cover image")

    try:
        delete_image(category.cover_public_id)
        category.cover_image_url = None
        category.cover_public_id = None
        db.commit()

        return {"message": "Delete cover image "}

    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")
