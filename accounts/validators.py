import os
from django.core.exceptions import ValidationError
from PIL import Image

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
ALLOWED_IMAGE_FORMATS = {'JPEG', 'PNG', 'WEBP'}
MAX_IMAGE_SIZE_BYTES = 2 * 1024 * 1024  # 2 Megabytes

def validate_profile_image(file):
    """
    Strict image validator:
    1. Checks file size does not exceed 2 MB.
    2. Checks file extension is one of: jpg, jpeg, png, webp.
    3. Verifies file is a genuine image using Pillow, inspecting header and format.
    """
    if not file:
        return

    # Check file size
    if file.size > MAX_IMAGE_SIZE_BYTES:
        max_mb = MAX_IMAGE_SIZE_BYTES / (1024 * 1024)
        raise ValidationError(f"Image file size cannot exceed {max_mb:.0f} MB. Selected file is {file.size / (1024 * 1024):.2f} MB.")

    # Check file extension
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        allowed = ", ".join(ALLOWED_IMAGE_EXTENSIONS)
        raise ValidationError(f"Unsupported file extension '{ext}'. Allowed formats are: {allowed}.")

    # Verify actual image content using Pillow
    try:
        image = Image.open(file)
        image.verify()  # Verifies image integrity and header
        if image.format.upper() not in ALLOWED_IMAGE_FORMATS:
            raise ValidationError(f"Corrupted or invalid image format detected ({image.format}).")
    except Exception as exc:
        raise ValidationError("Uploaded file is not a valid or readable image.") from exc
    finally:
        # Seek back to beginning so storage backend can read and save the image
        if hasattr(file, 'seek'):
            file.seek(0)
