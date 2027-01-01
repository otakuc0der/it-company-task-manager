from typing import Any

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.utils.translation import gettext_lazy as _

from task_manager.models import Position


class WorkerAuthenticationForm(AuthenticationForm):
    remember_me = forms.BooleanField(
        required=False,
        label=_("Remember me"),
        widget=forms.CheckboxInput(
            attrs={
                "class": "form-check-input",
            }
        ),
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)

        self.fields["username"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": _("Enter username"),
            }
        )

        self.fields["password"].widget.attrs.update(
            {
                "class": "form-control",
                "placeholder": _("Enter password"),
            }
        )


class WorkerCreationForm(UserCreationForm):
    position = forms.ModelChoiceField(
        queryset=Position.objects.all(),
        required=True,
        empty_label=_("Select a position"),
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    class Meta(UserCreationForm.Meta):
        model = get_user_model()
        fields = UserCreationForm.Meta.fields + (
            "email",
            "first_name",
            "last_name",
            "position",
        )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)

        placeholders = {
            "username": _("Enter username"),
            "email": _("Enter email"),
            "first_name": _("Enter first name"),
            "last_name": _("Enter last name"),
            "password1": _("Create password"),
            "password2": _("Repeat password"),
        }

        for field_name, placeholder in placeholders.items():
            self.fields[field_name].widget.attrs.update(
                {
                    "class": "form-control",
                    "placeholder": placeholder,
                }
            )

    def clean_email(self) -> str:
        email = self.cleaned_data["email"]

        if get_user_model().objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                _("A user with this email already exists."),
                code="duplicate_email",
            )

        return email
