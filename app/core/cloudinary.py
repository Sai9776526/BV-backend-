import cloudinary
import cloudinary.api
import cloudinary.uploader
from app.core.config import (
    CLOUDINARY_CLOUD_NAME,
    CLOUDINARY_API_KEY,
    CLOUDINARY_API_SECRET,
)
from fastapi import HTTPException
from typing import Optional

cloudinary.config(
    cloud_name=CLOUDINARY_CLOUD_NAME,
    api_key=CLOUDINARY_API_KEY,
    api_secret=CLOUDINARY_API_SECRET,
)



def upload_to_cloudinary(
    file,
    folder: str = "organic_store",
    transformation: Optional[list] = None
):
    """Upload file to Cloudinary"""
    try:
        upload_params = {
            "folder": folder
        }
        
        if transformation:
            upload_params["transformation"] = transformation
        
        result = cloudinary.uploader.upload(
            file,
            **upload_params
        )
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Cloudinary upload failed: {str(e)}"
        )

def delete_from_cloudinary(public_id: str):
    """Delete file from Cloudinary"""
    try:
        result = cloudinary.uploader.destroy(public_id)
        return result
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Cloudinary delete failed: {str(e)}"
        )
