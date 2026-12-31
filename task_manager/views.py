from django.views.generic import TemplateView


class DashboardView(TemplateView):
    template_name = "task_manager/dashboard.html"
