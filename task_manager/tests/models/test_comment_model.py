from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from task_manager.models import Comment, Task, TaskType


class CommentModelTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.worker = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
        )
        cls.task_type = TaskType.objects.create(name="Feature")

        cls.task = Task.objects.create(
            name="Implement authentication",
            description="Implement user authentication using Django.",
            deadline=date.today() + timedelta(days=7),
            task_type=cls.task_type,
        )

        cls.comment = Comment.objects.create(
            task=cls.task,
            user=cls.worker,
            content="Authentication implementation is in progress.",
        )

    def test_comment_string_representation(self) -> None:
        """Test that the comment representation includes its author and content."""
        self.assertEqual(
            str(self.comment),
            f"{self.worker.username}: {self.comment.content}",
        )

    def test_comment_string_representation_truncates_long_content(self) -> None:
        """Test that only the first 50 characters of long comments are displayed."""
        self.comment.content = "a" * 100

        self.assertEqual(
            str(self.comment),
            f"{self.worker.username}: {'a' * 50}",
        )

    def test_comment_required_fields(self) -> None:
        """Test that all required comment fields are validated."""
        comment = Comment()

        with self.assertRaises(ValidationError) as context:
            comment.full_clean()

        for field in ("task", "user", "content"):
            with self.subTest(field=field):
                self.assertIn(field, context.exception.error_dict)

    def test_comment_timestamps_are_set_on_creation(self) -> None:
        """Test that creation and modification timestamps are populated."""
        self.assertIsNotNone(self.comment.created_at)
        self.assertIsNotNone(self.comment.updated_at)

    def test_comment_updated_at_changes_after_editing(self) -> None:
        """Test that editing a comment updates only its modification timestamp."""
        created_at = self.comment.created_at
        new_time = self.comment.updated_at + timedelta(minutes=5)

        with patch("django.utils.timezone.now", return_value=new_time):
            self.comment.content = "Authentication has been implemented."
            self.comment.save()

        self.comment.refresh_from_db()

        self.assertEqual(self.comment.created_at, created_at)
        self.assertEqual(self.comment.updated_at, new_time)

    def test_task_comments_reverse_relationship(self) -> None:
        """Test that a task provides access to its comments."""
        self.assertIn(self.comment, self.task.comments.all())

    def test_worker_comments_reverse_relationship(self) -> None:
        """Test that a worker provides access to their comments."""
        self.assertIn(self.comment, self.worker.comments.all())

    def test_comments_are_deleted_when_task_is_deleted(self) -> None:
        """Test that deleting a task also deletes its comments."""
        comment_pk = self.comment.pk

        self.task.delete()

        self.assertFalse(Comment.objects.filter(pk=comment_pk).exists())

    def test_comments_are_deleted_when_worker_is_deleted(self) -> None:
        """Test that deleting a worker also deletes their comments."""
        comment_pk = self.comment.pk

        self.worker.delete()

        self.assertFalse(Comment.objects.filter(pk=comment_pk).exists())

    def test_comments_are_preserved_when_worker_is_deactivated(self) -> None:
        """Test that deactivating a worker preserves their comments."""
        self.worker.is_active = False
        self.worker.save(update_fields=["is_active"])

        self.assertTrue(Comment.objects.filter(pk=self.comment.pk).exists())

    def test_comments_are_ordered_by_creation_date_and_pk(self) -> None:
        """Test that newer comments are displayed first with descending PK ordering."""
        new_time = self.comment.created_at + timedelta(minutes=5)

        with patch("django.utils.timezone.now", return_value=new_time):
            second_comment = Comment.objects.create(
                task=self.task,
                user=self.worker,
                content="Second comment.",
            )
            third_comment = Comment.objects.create(
                task=self.task,
                user=self.worker,
                content="Third comment.",
            )

        self.assertEqual(
            list(Comment.objects.all()),
            [third_comment, second_comment, self.comment],
        )
