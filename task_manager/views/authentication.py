from typing import Any

from django.conf import settings
from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import TemplateView

from task_manager.forms import WorkerAuthenticationForm
from task_manager.utils.urls import get_safe_url


class CustomLoginView(LoginView):
    authentication_form = WorkerAuthenticationForm
    redirect_authenticated_user = True

    def form_valid(self, form: WorkerAuthenticationForm) -> HttpResponse:
        response = super().form_valid(form)

        if form.cleaned_data["remember_me"]:
            self.request.session.set_expiry(None)
        else:
            self.request.session.set_expiry(0)

        return response

    def form_invalid(self, form: WorkerAuthenticationForm) -> HttpResponse:
        for field_name in form.errors:
            if field_name in form.fields:
                widget = form.fields[field_name].widget
                widget.attrs["class"] += " is-invalid"

        return super().form_invalid(form)


class LogoutConfirmView(LoginRequiredMixin, TemplateView):
    template_name = "registration/logout_confirm.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        context["cancel_url"] = get_safe_url(
            request=self.request,
            param_name="next",
            default_url=reverse("task_manager:dashboard"),
        )

        return context

    def post(
        self,
        request: HttpRequest,
        *args: Any,
        **kwargs: Any,
    ) -> HttpResponse:
        logout(request)

        return redirect(settings.LOGOUT_REDIRECT_URL)
