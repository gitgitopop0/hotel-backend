from app.services.cover_image_services import upload_cover_image, remove_cover_image
from app.utils.cloudinary import upload_image
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.utils.security import require_admin
from app.models.models import Users

router = APIRouter(prefix="/cover", tags=["Cover"])


@router.post("/{category_id}")
def upload_cover(
    category_id: int,
    file: UploadFile,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be image")

    image_url, public_id = upload_image(file, category_id)

    category = upload_cover_image(db, category_id, image_url, public_id)

    return {"message": "cover uploaded", "cover_image_url": category.cover_image_url}


@router.delete("/{category_id}")
def delete_cover(
    category_id: int,
    db: Session = Depends(get_db),
    admin: Users = Depends(require_admin),
):
    return remove_cover_image(db, category_id)
