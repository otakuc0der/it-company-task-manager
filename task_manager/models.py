from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.db import models

from task_manager.utils.files import generate_image_file_path
from task_manager.utils.validators import validate_avatar_size


class Position(models.Model):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


def worker_avatar_file_path(
    instance: "Worker",
    filename: str,
) -> str:
    worker_identifier = instance.get_full_name() or instance.username

    return generate_image_file_path(
        name=worker_identifier,
        filename=filename,
        uploads_dir="avatars",
    )


class Worker(AbstractUser):
    position = models.ForeignKey(
        Position,
        on_delete=models.PROTECT,
        related_name="workers",
        null=True,
        blank=True,
    )
    avatar = models.ImageField(
        upload_to=worker_avatar_file_path,
        max_length=255,
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=["jpg", "jpeg", "png", "gif"],
            ),
            validate_avatar_size,
        ],
    )

    class Meta:
        ordering = ["last_name", "first_name", "username"]

    def __str__(self) -> str:
        full_name = self.get_full_name()
        return f"{self.username} ({full_name})" if full_name else self.username


class TaskType(models.Model):
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=255, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name
