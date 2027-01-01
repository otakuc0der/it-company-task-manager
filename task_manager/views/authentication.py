from django.contrib.auth.views import LoginView
from django.http import HttpResponse

from task_manager.forms import WorkerAuthenticationForm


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
