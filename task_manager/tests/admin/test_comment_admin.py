from datetime import date, timedelta

from django.contrib.admin import site
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from task_manager.admin import CommentAdmin
from task_manager.models import Comment, Task, TaskType


class CommentAdminTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.admin_user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
        )
        cls.worker = get_user_model().objects.create_user(
            username="developer",
            email="developer@example.com",
            first_name="John",
            last_name="Smith",
        )

        cls.task_type = TaskType.objects.create(name="Feature")

        cls.task = Task.objects.create(
            name="Implement authentication",
            description="Implement user authentication using Django.",
            deadline=date.today() + timedelta(days=7),
            task_type=cls.task_type,
        )
        cls.another_task = Task.objects.create(
            name="Improve dashboard layout",
            description="Improve the dashboard user interface.",
            deadline=date.today() + timedelta(days=3),
            task_type=cls.task_type,
        )

        cls.comment = Comment.objects.create(
            task=cls.task,
            user=cls.worker,
            content="The implementation is ready for testing.",
        )
        cls.another_comment = Comment.objects.create(
            task=cls.another_task,
            user=cls.admin_user,
            content="The design requires additional changes.",
        )

    def setUp(self) -> None:
        self.client.force_login(self.admin_user)
        self.list_url = reverse("admin:task_manager_comment_changelist")
        self.change_url = reverse(
            "admin:task_manager_comment_change",
            args=[self.comment.pk],
        )
        self.comment_admin = CommentAdmin(Comment, site)

    def test_admin_can_access_comment_list(self) -> None:
        """Test that an administrator can access the comment list."""
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "admin/change_list.html")

    def test_worker_cannot_access_comment_list(self) -> None:
        """Test that a regular worker is redirected to the admin login page."""
        self.client.force_login(self.worker)

        response = self.client.get(self.list_url)

        self.assertRedirects(
            response,
            f"{reverse('admin:login')}?next={self.list_url}",
            fetch_redirect_response=False,
        )

    def test_comment_search_by_content(self) -> None:
        """Test that comments can be searched by content."""
        response = self.client.get(
            self.list_url,
            {"q": "testing"},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.comment],
        )

    def test_comment_search_by_task_name(self) -> None:
        """Test that comments can be searched by task name."""
        response = self.client.get(
            self.list_url,
            {"q": "authentication"},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.comment],
        )

    def test_comment_search_by_author_username(self) -> None:
        """Test that comments can be searched by the author's username."""
        response = self.client.get(
            self.list_url,
            {"q": self.worker.username},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.comment],
        )

    def test_comment_search_by_author_first_name(self) -> None:
        """Test that comments can be searched by the author's first name."""
        response = self.client.get(
            self.list_url,
            {"q": self.worker.first_name},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.comment],
        )

    def test_comment_search_by_author_last_name(self) -> None:
        """Test that comments can be searched by the author's last name."""
        response = self.client.get(
            self.list_url,
            {"q": self.worker.last_name},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.comment],
        )

    def test_comment_filter_by_author(self) -> None:
        """Test that comments can be filtered by author."""
        response = self.client.get(
            self.list_url,
            {"user__id__exact": self.worker.pk},
        )

        self.assertQuerySetEqual(
            response.context["cl"].queryset,
            [self.comment],
        )

    def test_short_content_truncates_long_comments(self) -> None:
        """Test that long comment previews are limited to 80 characters."""
        self.comment.content = "a" * 100

        result = self.comment_admin.short_content(self.comment)

        self.assertEqual(len(result), 80)
        self.assertTrue(result.endswith("…"))

    def test_short_content_preserves_short_comments(self) -> None:
        """Test that short comments are displayed without truncation."""
        result = self.comment_admin.short_content(self.comment)

        self.assertEqual(result, self.comment.content)

    def test_comment_timestamps_are_read_only(self) -> None:
        """Test that creation and modification timestamps cannot be edited."""
        response = self.client.get(self.change_url)

        self.assertEqual(response.status_code, 200)

        form = response.context["adminform"].form

        self.assertNotIn("created_at", form.fields)
        self.assertNotIn("updated_at", form.fields)

    def test_comment_list_pagination_is_fifteen(self) -> None:
        """Test that the comment list displays 15 records per page."""
        for index in range(15):
            Comment.objects.create(
                task=self.task,
                user=self.worker,
                content=f"Test comment {index}",
            )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["cl"].result_list), 15)
        self.assertTrue(response.context["cl"].multi_page)
