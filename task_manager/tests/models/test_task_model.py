from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from django.test import TestCase

from task_manager.models import Tag, Task, TaskType


class TaskModelTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.task_type = TaskType.objects.create(name="Feature")

        cls.worker_1 = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
        )
        cls.worker_2 = get_user_model().objects.create_user(
            username="kate",
            email="kate@example.com",
        )

        cls.tag_1 = Tag.objects.create(name="Python")
        cls.tag_2 = Tag.objects.create(name="Django")

        cls.task = Task.objects.create(
            name="Implement authentication",
            description="Implement user authentication using Django.",
            deadline=date.today() + timedelta(days=7),
            task_type=cls.task_type,
        )

    def test_task_string_representation(self) -> None:
        """Test that the task representation includes its name and priority."""
        self.assertEqual(
            str(self.task),
            f"{self.task.name} ({self.task.get_priority_display()})",
        )

    def test_task_default_priority(self) -> None:
        """Test that a new task has low priority by default."""
        self.assertEqual(self.task.priority, Task.Priority.LOW)

    def test_task_default_status(self) -> None:
        """Test that a new task belongs to the backlog by default."""
        self.assertEqual(self.task.status, Task.Status.BACKLOG)

    def test_task_is_not_completed_by_default(self) -> None:
        """Test that a new task is not completed by default."""
        self.assertFalse(self.task.is_completed)

    def test_task_is_not_archived_by_default(self) -> None:
        """Test that a new task is not archived by default."""
        self.assertFalse(self.task.is_archived)

    def test_task_timestamps_are_set_on_creation(self) -> None:
        """Test that creation and modification timestamps are populated."""
        self.assertIsNotNone(self.task.created_at)
        self.assertIsNotNone(self.task.updated_at)

    def test_task_name_exceeding_max_length_is_invalid(self) -> None:
        """Test that task names exceeding 255 characters are rejected."""
        self.task.name = "a" * 256

        with self.assertRaises(ValidationError) as context:
            self.task.full_clean()

        self.assertEqual(
            context.exception.error_dict["name"][0].code,
            "max_length",
        )

    def test_task_required_fields(self) -> None:
        """Test that all required task fields are validated."""
        task = Task()

        with self.assertRaises(ValidationError) as context:
            task.full_clean()

        for field in ("name", "description", "deadline", "task_type"):
            with self.subTest(field=field):
                self.assertIn(field, context.exception.error_dict)

    def test_invalid_task_priority_is_rejected(self) -> None:
        """Test that an unsupported task priority is rejected."""
        self.task.priority = "X"

        with self.assertRaises(ValidationError) as context:
            self.task.full_clean()

        self.assertEqual(
            context.exception.error_dict["priority"][0].code,
            "invalid_choice",
        )

    def test_invalid_task_status_is_rejected(self) -> None:
        """Test that an unsupported task status is rejected."""
        self.task.status = "invalid"

        with self.assertRaises(ValidationError) as context:
            self.task.full_clean()

        self.assertEqual(
            context.exception.error_dict["status"][0].code,
            "invalid_choice",
        )

    def test_task_can_have_multiple_assignees(self) -> None:
        """Test that multiple workers can be assigned to a task."""
        self.task.assignees.add(self.worker_1, self.worker_2)

        self.assertCountEqual(
            self.task.assignees.all(),
            [self.worker_1, self.worker_2],
        )

    def test_task_can_have_multiple_tags(self) -> None:
        """Test that multiple tags can be associated with a task."""
        self.task.tags.add(self.tag_1, self.tag_2)

        self.assertCountEqual(
            self.task.tags.all(),
            [self.tag_1, self.tag_2],
        )

    def test_task_assignees_are_optional(self) -> None:
        """Test that a task can exist without assignees."""
        self.assertFalse(self.task.assignees.exists())

    def test_task_tags_are_optional(self) -> None:
        """Test that a task can exist without tags."""
        self.assertFalse(self.task.tags.exists())

    def test_worker_tasks_reverse_relationship(self) -> None:
        """Test that a worker provides access to assigned tasks."""
        self.task.assignees.add(self.worker_1)

        self.assertIn(self.task, self.worker_1.tasks.all())

    def test_tag_tasks_reverse_relationship(self) -> None:
        """Test that a tag provides access to associated tasks."""
        self.task.tags.add(self.tag_1)

        self.assertIn(self.task, self.tag_1.tasks.all())

    def test_task_type_tasks_reverse_relationship(self) -> None:
        """Test that a task type provides access to associated tasks."""
        self.assertIn(self.task, self.task_type.tasks.all())

    def test_task_type_with_existing_tasks_cannot_be_deleted(self) -> None:
        """Test that a task type referenced by a task is protected from deletion."""
        with self.assertRaises(ProtectedError):
            self.task_type.delete()

        self.assertTrue(TaskType.objects.filter(pk=self.task_type.pk).exists())

    def test_tasks_are_ordered_by_completion_deadline_and_pk(self) -> None:
        """Test that tasks are ordered by completion, deadline and primary key."""
        completed_task = Task.objects.create(
            name="Completed task",
            description="An already completed task.",
            deadline=self.task.deadline - timedelta(days=3),
            task_type=self.task_type,
            status=Task.Status.DONE,
            is_completed=True,
        )
        earlier_task = Task.objects.create(
            name="Earlier task",
            description="A task with an earlier deadline.",
            deadline=self.task.deadline - timedelta(days=1),
            task_type=self.task_type,
        )
        same_deadline_task = Task.objects.create(
            name="Same deadline task",
            description="A task with the same deadline.",
            deadline=self.task.deadline,
            task_type=self.task_type,
        )

        self.assertEqual(
            list(Task.objects.all()),
            [
                earlier_task,
                self.task,
                same_deadline_task,
                completed_task,
            ],
        )
