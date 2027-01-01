from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from task_manager.views import CustomLoginView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("i18n/", include("django.conf.urls.i18n")),
    path("accounts/login/", CustomLoginView.as_view(), name="login"),
    path("", include("task_manager.urls", namespace="task_manager")),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )

if settings.DEBUG and not settings.TESTING:
    urlpatterns.append(path("__debug__/", include("debug_toolbar.urls")))
