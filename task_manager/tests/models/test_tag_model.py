from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from task_manager.models import Tag


class TagModelTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.tag = Tag.objects.create(name="Python")

    def test_tag_string_representation(self) -> None:
        """Test that the string representation returns the tag name."""
        self.assertEqual(str(self.tag), self.tag.name)

    def test_tag_name_must_be_unique(self) -> None:
        """Test that duplicate tag names are rejected."""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Tag.objects.create(name=self.tag.name)

    def test_tags_are_ordered_by_name(self) -> None:
        """Test that tags are ordered alphabetically by default."""
        Tag.objects.create(name="PostgreSQL")
        Tag.objects.create(name="Django")

        tags = Tag.objects.values_list("name", flat=True)

        self.assertEqual(
            list(tags),
            ["Django", "PostgreSQL", "Python"],
        )

    def test_tag_name_exceeding_max_length_is_invalid(self) -> None:
        """Test that tag names exceeding 255 characters are rejected."""
        tag = Tag(name="a" * 256)

        with self.assertRaises(ValidationError) as context:
            tag.full_clean()

        self.assertIn("name", context.exception.message_dict)
        self.assertEqual(
            context.exception.error_dict["name"][0].code,
            "max_length",
        )

    def test_tag_name_is_required(self) -> None:
        """Test that a tag cannot have an empty name."""
        tag = Tag(name="")

        with self.assertRaises(ValidationError) as context:
            tag.full_clean()

        self.assertIn("name", context.exception.message_dict)
        self.assertEqual(
            context.exception.error_dict["name"][0].code,
            "blank",
        )
