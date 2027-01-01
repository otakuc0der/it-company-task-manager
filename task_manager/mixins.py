from django.forms import BaseForm
from django.http import HttpResponse


class BootstrapFormErrorsMixin:
    def form_invalid(self, form: BaseForm) -> HttpResponse:
        for field_name in form.errors:
            if field_name in form.fields:
                widget = form.fields[field_name].widget
                css_classes = widget.attrs.get("class", "").split()

                if "is-invalid" not in css_classes:
                    css_classes.append("is-invalid")

                widget.attrs["class"] = " ".join(css_classes)

        return super().form_invalid(form)
