from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from task_manager.models import Task, TaskType


class TaskAdminTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.admin_user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
        )
        cls.worker = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
        )

        cls.task_type = TaskType.objects.create(name="Feature")
        cls.another_task_type = TaskType.objects.create(name="Bug")

        cls.task = Task.objects.create(
            name="Implement authentication",
            description="Add support for JWT tokens.",
            deadline=date.today() + timedelta(days=7),
            priority=Task.Priority.HIGH,
            status=Task.Status.IN_PROGRESS,
            task_type=cls.task_type,
        )
        cls.task.assignees.add(cls.worker)

        cls.another_task = Task.objects.create(
            name="Fix dashboard layout",
            description="Fix incorrect card alignment.",
            deadline=date.today() + timedelta(days=3),
            priority=Task.Priority.LOW,
            status=Task.Status.DONE,
            is_completed=True,
            is_archived=True,
            task_type=cls.another_task_type,
        )

    def setUp(self) -> None:
        self.client.force_login(self.admin_user)
        self.list_url = reverse("admin:task_manager_task_changelist")
        self.add_url = reverse("admin:task_manager_task_add")
        self.change_url = reverse(
            "admin:task_manager_task_change",
            args=[self.task.pk],
        )

    def test_admin_can_access_task_list(self) -> None:
        """Test that an administrator can access the task list."""
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "admin/change_list.html")

    def test_worker_cannot_access_task_list(self) -> None:
        """Test that a regular worker is redirected to the admin login page."""
        self.client.force_login(self.worker)

        response = self.client.get(self.list_url)

        self.assertRedirects(
            response,
            f"{reverse('admin:login')}?next={self.list_url}",
            fetch_redirect_response=False,
        )

    def test_task_search_by_name(self) -> None:
        """Test that tasks can be searched by name."""
        response = self.client.get(
            self.list_url,
            {"q": "authentication"},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.task],
        )

    def test_task_search_by_description(self) -> None:
        """Test that tasks can be searched by description."""
        response = self.client.get(
            self.list_url,
            {"q": "JWT"},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.task],
        )

    def test_task_search_by_task_type(self) -> None:
        """Test that tasks can be searched by task type name."""
        response = self.client.get(
            self.list_url,
            {"q": "Feature"},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.task],
        )

    def test_task_search_by_assignee_username(self) -> None:
        """Test that tasks can be searched by an assignee's username."""
        response = self.client.get(
            self.list_url,
            {"q": self.worker.username},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.task],
        )

    def test_task_filter_by_priority(self) -> None:
        """Test that tasks can be filtered by priority."""
        response = self.client.get(
            self.list_url,
            {"priority__exact": Task.Priority.HIGH},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.task],
        )

    def test_task_filter_by_status(self) -> None:
        """Test that tasks can be filtered by workflow status."""
        response = self.client.get(
            self.list_url,
            {"status__exact": Task.Status.IN_PROGRESS},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.task],
        )

    def test_task_filter_by_archive_status(self) -> None:
        """Test that archived tasks can be filtered separately."""
        response = self.client.get(
            self.list_url,
            {"is_archived__exact": "1"},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.another_task],
        )

    def test_task_workflow_fields_are_read_only(self) -> None:
        """Test that workflow fields cannot be edited through admin forms."""
        for url in (self.add_url, self.change_url):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

                form = response.context["adminform"].form

                self.assertNotIn("status", form.fields)
                self.assertNotIn("is_completed", form.fields)
                self.assertNotIn("is_archived", form.fields)

    def test_task_timestamps_are_read_only(self) -> None:
        """Test that creation and modification timestamps cannot be edited."""
        response = self.client.get(self.change_url)

        form = response.context["adminform"].form

        self.assertNotIn("created_at", form.fields)
        self.assertNotIn("updated_at", form.fields)

    def test_task_form_contains_assignees_and_tags(self) -> None:
        """Test that administrators can manage task assignees and tags."""
        response = self.client.get(self.change_url)

        form = response.context["adminform"].form

        self.assertIn("assignees", form.fields)
        self.assertIn("tags", form.fields)

    def test_task_list_pagination_is_fifteen(self) -> None:
        """Test that the task list displays 15 records per page."""
        for index in range(15):
            Task.objects.create(
                name=f"Task {index}",
                description="Test task description.",
                deadline=date.today() + timedelta(days=7),
                task_type=self.task_type,
            )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["cl"].result_list), 15)
        self.assertTrue(response.context["cl"].multi_page)
