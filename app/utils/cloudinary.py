import cloudinary
import cloudinary.uploader
from fastapi import UploadFile
from dotenv import load_dotenv
import os

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUD_NAME"),
    api_key=os.getenv("API_KEY"),
    api_secret=os.getenv("API_SECRET"),
    secure=True,
)


def upload_image(file: UploadFile, category_id: int):
    result = cloudinary.uploader.upload(
        file.file, folder=f"hotel/category_{category_id}"
    )
    return result["secure_url"], result["public_id"]


def delete_image(public_id: str):
    try:
        cloudinary.uploader.destroy(public_id)
    except Exception as e:
        print(f"[Cloudinary] delete failed for {public_id}: {e}")
