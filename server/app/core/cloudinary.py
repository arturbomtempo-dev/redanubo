import cloudinary
import cloudinary.uploader
from fastapi import HTTPException

from app.core.config import settings

cloudinary.config(
    cloud_name=settings.cloudinary_cloud_name,
    api_key=settings.cloudinary_api_key,
    api_secret=settings.cloudinary_api_secret,
)

if settings.cloudinary_disable_ssl_verify:
    import urllib3

    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    import ssl

    ssl._create_default_https_context = ssl._create_unverified_context


def upload_image(file) -> str:
    """
    Upload an image file to Cloudinary.

    Args:
        file: FastAPI UploadFile object to upload.

    Returns:
        str: Secure HTTPS URL of the uploaded image.

    Raises:
        HTTPException 502: If credentials are missing or the upload fails.
    """
    if not all(
        [
            settings.cloudinary_cloud_name,
            settings.cloudinary_api_key,
            settings.cloudinary_api_secret,
        ]
    ):
        raise HTTPException(
            status_code=502,
            detail='Cloudinary is not configured: CLOUDINARY_CLOUD_NAME, '
            'CLOUDINARY_API_KEY and CLOUDINARY_API_SECRET are required.',
        )

    try:
        file.file.seek(0)
        result = cloudinary.uploader.upload(file.file)
        url = result.get('secure_url')
        if not url:
            raise HTTPException(
                status_code=502,
                detail='Upload failed: Cloudinary did not return a valid URL.',
            )
        return url
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f'Image upload failed: {exc}',
        ) from exc
