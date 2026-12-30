import uuid
from pathlib import Path, PurePosixPath

from django.utils.text import slugify

MAX_IMAGE_SLUG_LENGTH = 150


def generate_image_file_path(
    name: str,
    filename: str,
    uploads_dir: str,
) -> str:
    extension = Path(filename).suffix.lower()
    slug = slugify(name)[:MAX_IMAGE_SLUG_LENGTH] or "image"
    unique_filename = f"{slug}-{uuid.uuid4()}{extension}"

    return str(PurePosixPath(uploads_dir, unique_filename))
