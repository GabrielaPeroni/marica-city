"""Regras para fotos enviadas: só formatos de imagem comuns, com tamanho limitado."""

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile
from django.utils.translation import gettext as _

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "GIF"}
ACCEPT = "image/jpeg,image/png,image/webp,image/gif"
MAX_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 50_000_000


def clean_photo(photo):
    """Valida um envio novo de um ImageField; o arquivo já salvo passa direto."""
    if not isinstance(photo, UploadedFile):
        return photo
    # O ImageField já abriu o arquivo: `photo.image` traz o formato real, não o do nome
    if photo.image.format not in ALLOWED_FORMATS:
        raise ValidationError(_("Envie a foto em JPG, PNG, WebP ou GIF."))
    if photo.size > MAX_BYTES:
        raise ValidationError(_("A foto pode ter no máximo 10 MB."))
    if photo.image.width * photo.image.height > MAX_PIXELS:
        raise ValidationError(_("A foto pode ter no máximo 50 megapixels."))
    return photo
