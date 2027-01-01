from task_manager.views.authentication import (
    CustomLoginView,
    LogoutConfirmView,
    WorkerCreateView,
)
from task_manager.views.dashboard import DashboardView

__all__ = [
    "CustomLoginView",
    "DashboardView",
    "LogoutConfirmView",
    "WorkerCreateView",
]
