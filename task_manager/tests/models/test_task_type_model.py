from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from task_manager.models import TaskType


class TaskTypeModelTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.task_type = TaskType.objects.create(
            name="Bug",
            description="An unexpected behavior in the application.",
        )

    def test_task_type_string_representation(self) -> None:
        """Test that the string representation returns the task type name."""
        self.assertEqual(str(self.task_type), self.task_type.name)

    def test_task_type_name_must_be_unique(self) -> None:
        """Test that duplicate task type names are rejected."""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                TaskType.objects.create(name=self.task_type.name)

    def test_task_type_description_is_optional(self) -> None:
        """Test that a task type can be created without a description."""
        task_type = TaskType(name="Feature")

        task_type.full_clean()
        task_type.save()

        self.assertEqual(task_type.description, "")

    def test_task_types_are_ordered_by_name(self) -> None:
        """Test that task types are ordered alphabetically by default."""
        TaskType.objects.create(name="Refactoring")
        TaskType.objects.create(name="Feature")

        task_types = TaskType.objects.values_list("name", flat=True)

        self.assertEqual(
            list(task_types),
            ["Bug", "Feature", "Refactoring"],
        )

    def test_task_type_name_exceeding_max_length_is_invalid(self) -> None:
        """Test that task type names exceeding 255 characters are rejected."""
        task_type = TaskType(name="a" * 256)

        with self.assertRaises(ValidationError) as context:
            task_type.full_clean()

        self.assertIn("name", context.exception.message_dict)
        self.assertEqual(
            context.exception.error_dict["name"][0].code,
            "max_length",
        )

    def test_task_type_name_is_required(self) -> None:
        """Test that a task type cannot have an empty name."""
        task_type = TaskType(name="")

        with self.assertRaises(ValidationError) as context:
            task_type.full_clean()

        self.assertIn("name", context.exception.message_dict)
        self.assertEqual(
            context.exception.error_dict["name"][0].code,
            "blank",
        )
