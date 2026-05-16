from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.services.room_image_services import add_image, remove_image
from app.utils.cloudinary import upload_image
from app.models.models import Users
from app.utils.security import require_admin

router = APIRouter(prefix="/images", tags=["Room Images"])


@router.post("/{category_id}")
def upload_room_image(
    category_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be image")

    image_url, public_id = upload_image(file, category_id)

    image = add_image(db, category_id, image_url, public_id)

    return {"message": "upload success", "image": image}


@router.delete("/{category_id}/{image_id}")
def delete_room_image(
    category_id: int,
    image_id: int,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return remove_image(db, category_id, image_id)
