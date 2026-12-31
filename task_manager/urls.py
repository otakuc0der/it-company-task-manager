from django.urls import path

from task_manager.views import DashboardView

app_name = "task_manager"

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
]
