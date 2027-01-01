from django.urls import path

from task_manager.views import (
    DashboardView,
    LogoutConfirmView,
    WorkerCreateView,
)

app_name = "task_manager"

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("logout/", LogoutConfirmView.as_view(), name="logout"),
    path(
        "workers/create/",
        WorkerCreateView.as_view(),
        name="worker-create",
    ),
]
