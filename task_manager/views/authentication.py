from typing import Any

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.db import IntegrityError, transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, TemplateView

from task_manager.forms import WorkerAuthenticationForm, WorkerCreationForm
from task_manager.mixins import BootstrapFormErrorsMixin
from task_manager.utils.urls import get_safe_url


class CustomLoginView(BootstrapFormErrorsMixin, LoginView):
    authentication_form = WorkerAuthenticationForm
    redirect_authenticated_user = True

    def form_valid(self, form: WorkerAuthenticationForm) -> HttpResponse:
        response = super().form_valid(form)

        if form.cleaned_data["remember_me"]:
            self.request.session.set_expiry(None)
        else:
            self.request.session.set_expiry(0)

        return response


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


class WorkerCreateView(BootstrapFormErrorsMixin, CreateView):
    form_class = WorkerCreationForm
    template_name = "task_manager/worker_form.html"
    success_url = reverse_lazy("login")

    def dispatch(
        self,
        request: HttpRequest,
        *args: Any,
        **kwargs: Any,
    ) -> HttpResponse:
        if request.user.is_authenticated:
            return redirect("task_manager:dashboard")

        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form: WorkerCreationForm) -> HttpResponse:
        try:
            with transaction.atomic():
                response = super().form_valid(form)
        except IntegrityError as error:
            diagnostics = getattr(error.__cause__, "diag", None)

            if getattr(diagnostics, "constraint_name", None) == "unique_worker_email_ci":
                form.add_error(
                    "email",
                    _("A user with this email already exists."),
                )
                return self.form_invalid(form)

            raise

        messages.success(
            self.request,
            _("Your account has been created successfully. Please sign in."),
        )

        return response
