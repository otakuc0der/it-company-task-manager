from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _

from task_manager.models import Position, Tag, TaskType, Worker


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
