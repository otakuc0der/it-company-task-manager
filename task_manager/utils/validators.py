from django.core.exceptions import ValidationError
from django.core.files import File
from django.utils.translation import gettext_lazy as _

MAX_AVATAR_SIZE = 5 * 1024 * 1024


def validate_avatar_size(value: File) -> None:
    if value.size > MAX_AVATAR_SIZE:
        raise ValidationError(
            _("The avatar file size must not exceed 5 MB."),
            code="avatar_too_large",
        )
