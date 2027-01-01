from django.contrib.admin import site
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from task_manager.admin import WorkerAdmin
from task_manager.models import Position


class WorkerAdminTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.admin_user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
        )
        cls.position = Position.objects.create(
            name="Backend Developer",
        )
        cls.worker = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
            first_name="John",
            last_name="Smith",
            position=cls.position,
        )

    def setUp(self) -> None:
        self.client.force_login(self.admin_user)
        self.list_url = reverse("admin:task_manager_worker_changelist")
        self.add_url = reverse("admin:task_manager_worker_add")
        self.change_url = reverse(
            "admin:task_manager_worker_change",
            args=[self.worker.pk],
        )
        self.worker_admin = WorkerAdmin(get_user_model(), site)

    def test_admin_can_access_worker_list(self) -> None:
        """Test that an administrator can access the worker list."""
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "admin/change_list.html")

    def test_worker_cannot_access_worker_list(self) -> None:
        """Test that a regular worker is redirected to the admin login page."""
        self.client.force_login(self.worker)

        response = self.client.get(self.list_url)

        self.assertRedirects(
            response,
            f"{reverse('admin:login')}?next={self.list_url}",
            fetch_redirect_response=False,
        )

    def test_worker_list_displays_position(self) -> None:
        """Test that the position column is displayed in the worker list."""
        response = self.client.get(self.list_url)

        self.assertIn("position", response.context["cl"].list_display)
        self.assertContains(response, self.position.name)

    def test_worker_search_by_position(self) -> None:
        """Test that workers can be searched by position name."""
        response = self.client.get(
            self.list_url,
            {"q": "Backend"},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.worker],
        )

    def test_worker_filter_by_position(self) -> None:
        """Test that workers can be filtered by position."""
        response = self.client.get(
            self.list_url,
            {"position__id__exact": self.position.pk},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.worker],
        )

    def test_worker_add_form_contains_additional_fields(self) -> None:
        """Test that the worker creation form contains additional fields."""
        response = self.client.get(self.add_url)

        self.assertEqual(response.status_code, 200)

        form = response.context["adminform"].form

        for field in ("first_name", "last_name", "email", "position", "avatar"):
            with self.subTest(field=field):
                self.assertIn(field, form.fields)

        self.assertTrue(form.fields["email"].required)

    def test_worker_change_form_contains_additional_fields(self) -> None:
        """Test that the worker editing form contains position and avatar fields."""
        response = self.client.get(self.change_url)

        self.assertEqual(response.status_code, 200)

        form = response.context["adminform"].form

        self.assertIn("position", form.fields)
        self.assertIn("avatar", form.fields)

    def test_worker_timestamps_are_read_only(self) -> None:
        """Test that registration and last login dates cannot be edited."""
        response = self.client.get(self.change_url)

        form = response.context["adminform"].form

        self.assertNotIn("date_joined", form.fields)
        self.assertNotIn("last_login", form.fields)

    def test_get_is_admin_returns_true_for_superuser(self) -> None:
        """Test that a superuser is identified as an administrator."""
        self.assertTrue(self.worker_admin.get_is_admin(self.admin_user))

    def test_get_is_admin_returns_false_for_regular_worker(self) -> None:
        """Test that a regular worker is not identified as an administrator."""
        self.assertFalse(self.worker_admin.get_is_admin(self.worker))

    def test_worker_list_pagination_is_fifteen(self) -> None:
        """Test that the worker list displays 15 records per page."""
        for index in range(15):
            get_user_model().objects.create_user(
                username=f"worker_{index}",
                email=f"worker_{index}@example.com",
            )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["cl"].result_list), 15)
        self.assertTrue(response.context["cl"].multi_page)
