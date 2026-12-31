from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.text import Truncator
from django.utils.translation import gettext_lazy as _

from task_manager.models import Comment, Position, Tag, Task, TaskType, Worker


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name", "description")


@admin.register(TaskType)
class TaskTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name", "description")


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Worker)
class WorkerAdmin(UserAdmin):
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "position",
        "is_active",
        "get_is_admin",
    )
    list_filter = (
        "is_superuser",
        "is_active",
        "position",
        "groups",
        "date_joined",
    )
    search_fields = UserAdmin.search_fields + ("position__name",)
    list_select_related = ("position",)
    readonly_fields = ("date_joined", "last_login")
    list_per_page = 15

    fieldsets = UserAdmin.fieldsets + (
        (
            _("Additional information"),
            {
                "fields": (
                    "position",
                    "avatar",
                ),
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            _("Additional information"),
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "position",
                    "avatar",
                ),
            },
        ),
    )

    @admin.display(
        boolean=True,
        ordering="is_superuser",
        description=_("Is admin"),
    )
    def get_is_admin(self, obj: Worker) -> bool:
        return obj.is_superuser


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "deadline",
        "priority",
        "status",
        "task_type",
        "is_completed",
        "is_archived",
        "created_at",
    )
    list_filter = (
        "status",
        "priority",
        "is_completed",
        "is_archived",
        "task_type",
        "deadline",
    )
    search_fields = (
        "name",
        "description",
        "task_type__name",
        "assignees__username",
    )
    filter_horizontal = ("assignees", "tags")
    readonly_fields = (
        "status",
        "is_completed",
        "is_archived",
        "created_at",
        "updated_at",
    )
    list_select_related = ("task_type",)
    list_per_page = 15


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        "task",
        "user",
        "short_content",
        "created_at",
        "updated_at",
    )
    list_filter = (
        "created_at",
        "updated_at",
        "user",
    )
    search_fields = (
        "content",
        "task__name",
        "user__username",
        "user__first_name",
        "user__last_name",
    )
    readonly_fields = ("created_at", "updated_at")
    list_select_related = ("task", "user")
    list_per_page = 15

    @admin.display(description=_("Content"))
    def short_content(self, obj: Comment) -> str:
        return Truncator(obj.content).chars(80)
