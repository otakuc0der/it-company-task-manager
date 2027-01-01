from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _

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
    email = models.EmailField(
        verbose_name=_("Email address"),
    )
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
        constraints = [
            models.UniqueConstraint(
                Lower("email"),
                name="unique_worker_email_ci",
            ),
            models.CheckConstraint(
                condition=models.Q(email__regex=r"\S"),
                name="worker_email_not_blank",
            ),
        ]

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


class Task(models.Model):
    class Priority(models.TextChoices):
        CRITICAL = "C", _("Critical")
        URGENT = "U", _("Urgent")
        HIGH = "H", _("High")
        MEDIUM = "M", _("Medium")
        LOW = "L", _("Low")

    class Status(models.TextChoices):
        BACKLOG = "backlog", _("Backlog")
        TODO = "todo", _("To Do")
        IN_PROGRESS = "in_progress", _("In Progress")
        DONE = "done", _("Done")

    name = models.CharField(max_length=255)
    description = models.TextField()
    deadline = models.DateField()
    is_completed = models.BooleanField(default=False)
    priority = models.CharField(
        max_length=1,
        choices=Priority.choices,
        default=Priority.LOW,
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.BACKLOG,
    )
    task_type = models.ForeignKey(
        TaskType,
        related_name="tasks",
        on_delete=models.PROTECT,
    )
    assignees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="tasks",
    )
    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name="tasks",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_archived = models.BooleanField(default=False)

    class Meta:
        ordering = ["is_completed", "deadline", "pk"]

    def __str__(self) -> str:
        return f"{self.name} ({self.get_priority_display()})"


class Comment(models.Model):
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self) -> str:
        return f"{self.user.username}: {self.content[:50]}"
