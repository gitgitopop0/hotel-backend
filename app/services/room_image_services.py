from sqlalchemy.orm import Session
from app.models.models import RoomImage, RoomCategory
from fastapi import HTTPException
from app.utils.cloudinary import delete_image


def add_image(db: Session, category_id: int, image_url: str, public_id: str):
    category = db.query(RoomCategory).filter(RoomCategory.id == category_id).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    try:
        image = RoomImage(
            category_id=category_id, image_url=image_url, public_id=public_id
        )

        db.add(image)

        if not category.cover_image_url:
            category.cover_image_url = image_url

        db.commit()
        db.refresh(image)
        db.refresh(category)

        return image
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")


def remove_image(db: Session, category_id: int, image_id: int):
    image = db.query(RoomImage).filter_by(id=image_id, category_id=category_id).first()

    if not image:
        raise HTTPException(404, "Image not found")

    try:
        delete_image(image.public_id)
        db.delete(image)
        db.commit()

        return {"message": "Deleted image"}
    except HTTPException:
        raise
    except Exception:
        db.rollback()
        raise HTTPException(500, "Internal server error")
