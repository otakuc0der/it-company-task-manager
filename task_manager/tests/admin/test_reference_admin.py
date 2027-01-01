from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from task_manager.models import Position, Tag, TaskType


class ReferenceAdminTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.admin_user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
        )
        cls.worker = get_user_model().objects.create_user(
            username="worker",
            email="worker@example.com",
        )

        cls.position = Position.objects.create(
            name="Backend Developer",
            description="Develops server-side application logic.",
        )
        cls.task_type = TaskType.objects.create(
            name="Bug",
            description="An unexpected behavior in the application.",
        )
        cls.tag = Tag.objects.create(name="Python")

    def setUp(self) -> None:
        self.client.force_login(self.admin_user)

    def test_admin_can_access_reference_lists(self) -> None:
        """Test that an administrator can access all reference lists."""
        for model in (Position, TaskType, Tag):
            with self.subTest(model=model.__name__):
                url = reverse(f"admin:task_manager_{model._meta.model_name}_changelist")

                response = self.client.get(url)

                self.assertEqual(response.status_code, 200)

    def test_worker_cannot_access_reference_lists(self) -> None:
        """Test that a regular worker is redirected to the admin login page."""
        self.client.force_login(self.worker)

        for model in (Position, TaskType, Tag):
            with self.subTest(model=model.__name__):
                url = reverse(f"admin:task_manager_{model._meta.model_name}_changelist")

                response = self.client.get(url)

                self.assertRedirects(
                    response,
                    f"{reverse('admin:login')}?next={url}",
                    fetch_redirect_response=False,
                )

    def test_position_search_by_name(self) -> None:
        """Test that positions can be searched by name."""
        Position.objects.create(name="Frontend Developer")

        url = reverse("admin:task_manager_position_changelist")
        response = self.client.get(url, {"q": "Backend"})

        self.assertContains(response, self.position.name)
        self.assertNotContains(response, "Frontend Developer")

    def test_position_search_by_description(self) -> None:
        """Test that positions can be searched by description."""
        Position.objects.create(name="Frontend Developer")

        url = reverse("admin:task_manager_position_changelist")
        response = self.client.get(url, {"q": "server-side"})

        self.assertContains(response, self.position.name)
        self.assertNotContains(response, "Frontend Developer")

    def test_task_type_search_by_name(self) -> None:
        """Test that task types can be searched by name."""
        TaskType.objects.create(name="Feature")

        url = reverse("admin:task_manager_tasktype_changelist")
        response = self.client.get(url, {"q": "Bug"})

        self.assertContains(response, self.task_type.name)
        self.assertNotContains(response, "Feature")

    def test_task_type_search_by_description(self) -> None:
        """Test that task types can be searched by description."""
        TaskType.objects.create(name="Feature")

        url = reverse("admin:task_manager_tasktype_changelist")
        response = self.client.get(url, {"q": "unexpected"})

        self.assertContains(response, self.task_type.name)
        self.assertNotContains(response, "Feature")

    def test_tag_search_by_name(self) -> None:
        """Test that tags can be searched by name."""
        Tag.objects.create(name="Django")

        url = reverse("admin:task_manager_tag_changelist")
        response = self.client.get(url, {"q": "Python"})

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.tag],
        )
