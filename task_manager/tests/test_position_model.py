from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from task_manager.models import Position


class PositionModelTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.position = Position.objects.create(
            name="Backend Developer",
            description="Develops server-side application logic.",
        )

    def test_position_string_representation(self) -> None:
        """Test that the string representation returns the position name."""
        self.assertEqual(str(self.position), self.position.name)

    def test_position_name_must_be_unique(self) -> None:
        """Test that duplicate position names are rejected."""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Position.objects.create(name=self.position.name)

    def test_position_description_is_optional(self) -> None:
        """Test that a position can be created without a description."""
        position = Position(name="QA Engineer")

        position.full_clean()
        position.save()

        self.assertEqual(position.description, "")

    def test_positions_are_ordered_by_name(self) -> None:
        """Test that positions are ordered alphabetically by default."""
        Position.objects.create(name="Project Manager")
        Position.objects.create(name="Frontend Developer")

        positions = Position.objects.values_list("name", flat=True)

        self.assertEqual(
            list(positions),
            [
                "Backend Developer",
                "Frontend Developer",
                "Project Manager",
            ],
        )

    def test_position_name_exceeding_max_length_is_invalid(self) -> None:
        """Test that position names exceeding 255 characters are rejected."""
        position = Position(name="a" * 256)
        with self.assertRaises(ValidationError) as context:
            position.full_clean()

        self.assertIn("name", context.exception.message_dict)
        self.assertEqual(
            context.exception.error_dict["name"][0].code,
            "max_length",
        )
