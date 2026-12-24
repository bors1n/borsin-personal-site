from __future__ import annotations

from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from django.db import transaction
from PIL import Image, ImageOps, UnidentifiedImageError

from publications.models import Publication
from publication_media.models import PublicationImage

MAX_IMAGE_BYTES = 12 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000
IMAGE_WIDTHS = {"small": 480, "large": 1280}


def image_variants(upload: UploadedFile[bytes]) -> dict[str, tuple[bytes, int]]:
    if upload.size is None or upload.size > MAX_IMAGE_BYTES:
        raise ValidationError("Загрузите изображение размером до 12 МБ.")
    try:
        with Image.open(upload) as source:
            if source.format not in {"JPEG", "PNG", "WEBP", "GIF"}:
                raise ValidationError("Поддерживаются JPEG, PNG, WebP и GIF.")
            if source.width * source.height > MAX_IMAGE_PIXELS:
                raise ValidationError("Изображение слишком большое.")
            oriented = ImageOps.exif_transpose(source)
            mode = "RGBA" if oriented.has_transparency_data else "RGB"
            image = oriented.convert(mode)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise ValidationError("Файл не удалось прочитать как изображение.") from error

    variants = {}
    for label, width in IMAGE_WIDTHS.items():
        variant = image.copy()
        variant.thumbnail((width, width))
        with BytesIO() as output:
            variant.save(output, "WEBP", quality=83)
            variants[label] = (output.getvalue(), variant.width)
    upload.seek(0)
    return variants


def add_image(
    publication: Publication, upload: UploadedFile[bytes], alt: str, *, is_cover: bool
) -> PublicationImage:
    if len(alt) > 200:
        raise ValidationError("Альтернативный текст должен быть не длиннее 200 символов.")
    variants = image_variants(upload)
    image = PublicationImage(
        publication=publication, alt=alt, is_cover=is_cover,
        small_width=variants["small"][1], large_width=variants["large"][1],
    )
    base = f"publications/{image.pk}"
    saved_files = []
    try:
        image.original.save(f"{base}/original", upload, save=False)
        saved_files.append(image.original)
        for label, field in (("small", image.small), ("large", image.large)):
            field.save(f"{base}/{label}.webp", ContentFile(variants[label][0]), save=False)
            saved_files.append(field)
        with transaction.atomic():
            if is_cover:
                PublicationImage.objects.filter(publication=publication, is_cover=True).update(
                    is_cover=False
                )
            image.save()
    except Exception:
        for field in saved_files:
            field.delete(save=False)
        raise
    return image
