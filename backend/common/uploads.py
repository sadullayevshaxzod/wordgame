import warnings
from pathlib import Path
from PIL import Image
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from io import BytesIO
import uuid

MAX_IMAGE_BYTES = 5 * 1024 * 1024


def validate_image(file):
    if file.size > MAX_IMAGE_BYTES:
        raise ValidationError("Rasm hajmi 5 MB dan oshmasin.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            file.seek(0)
            with Image.open(file) as image:
                if image.format not in ("JPEG", "PNG", "WEBP"):
                    raise ValidationError("Faqat JPEG, PNG yoki WEBP rasm yuklang.")
                if image.width > 4096 or image.height > 4096:
                    raise ValidationError(
                        "Rasmning eni va bo‘yi 4096 pikseldan oshmasin."
                    )
                image.verify()
    except ValidationError:
        raise
    except Exception as exc:
        raise ValidationError("Rasm fayli buzilgan yoki yaroqsiz.") from exc
    finally:
        file.seek(0)


def safe_image(file):
    """Yangi rasmlarni qayta kodlab, metadata va begona baytlarni tashlaydi."""
    validate_image(file)
    with Image.open(file) as image:
        image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
        output = BytesIO()
        image.save(output, format="PNG", optimize=True)
    return ContentFile(output.getvalue(), name=f"{uuid.uuid4().hex}.png")


def validate_audio(file):
    if file.size > 10 * 1024 * 1024:
        raise ValidationError("Audio hajmi 10 MB dan oshmasin.")
    if Path(file.name).suffix.lower() not in (".mp3", ".wav", ".ogg"):
        raise ValidationError("Faqat MP3, WAV yoki OGG audio yuklang.")
    file.seek(0)
    head = file.read(12)
    file.seek(0)
    valid = (
        head.startswith(b"ID3")
        or (len(head) > 1 and head[0] == 255 and head[1] & 224 == 224)
        or (head.startswith(b"RIFF") and head[8:12] == b"WAVE")
        or head.startswith(b"OggS")
    )
    if not valid:
        raise ValidationError("Audio fayl tarkibi yaroqsiz.")
