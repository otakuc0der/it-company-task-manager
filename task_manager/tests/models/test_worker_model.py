from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db.models.deletion import ProtectedError
from django.test import SimpleTestCase, TestCase

from task_manager.models import Position


class WorkerModelTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.position = Position.objects.create(
            name="Backend Developer",
        )
        cls.worker = get_user_model().objects.create_user(
            username="john",
            first_name="John",
            last_name="Smith",
            position=cls.position,
        )

    def test_worker_string_representation_with_full_name(self) -> None:
        """Test that a worker is represented by username and full name."""
        self.assertEqual(str(self.worker), "john (John Smith)")

    def test_worker_string_representation_without_full_name(self) -> None:
        """Test that a worker without a full name is represented by username."""
        worker = get_user_model().objects.create_user(
            username="kate",
        )

        self.assertEqual(str(worker), "kate")

    def test_worker_position_is_optional(self) -> None:
        """Test that a worker can be created without a position."""
        worker = get_user_model().objects.create_user(
            username="kate",
        )

        worker.full_clean()

        self.assertIsNone(worker.position)

    def test_worker_avatar_is_optional(self) -> None:
        """Test that a worker can be created without an avatar."""
        self.worker.full_clean()
        self.assertFalse(self.worker.avatar)

    def test_position_workers_reverse_relationship(self) -> None:
        """Test that a position provides access to its assigned workers."""
        another_worker = get_user_model().objects.create_user(
            username="kate",
            position=self.position,
        )

        self.assertCountEqual(
            self.position.workers.all(),
            [self.worker, another_worker],
        )

    def test_position_with_assigned_workers_cannot_be_deleted(self) -> None:
        """Test that a position assigned to a worker is protected from deletion."""
        with self.assertRaises(ProtectedError):
            self.position.delete()

        self.assertTrue(Position.objects.filter(pk=self.position.pk).exists())

    def test_workers_are_ordered_by_last_name_first_name_and_username(self) -> None:
        """Test that workers are ordered by last name, first name and username."""
        get_user_model().objects.create_user(
            username="kate",
            first_name="Kate",
            last_name="Brown",
        )
        get_user_model().objects.create_user(
            username="alex",
            first_name="Alex",
            last_name="Smith",
        )
        get_user_model().objects.create_user(
            username="adam",
            first_name="John",
            last_name="Smith",
        )

        workers = get_user_model().objects.values_list("username", flat=True)

        self.assertEqual(
            list(workers),
            ["kate", "alex", "adam", "john"],
        )


class WorkerAvatarValidationTest(SimpleTestCase):
    def test_allowed_avatar_extensions_are_valid(self) -> None:
        """Test that supported avatar extensions are accepted."""
        for extension in ("jpg", "jpeg", "png", "gif"):
            with self.subTest(extension=extension):
                avatar = SimpleUploadedFile(
                    name=f"avatar.{extension}",
                    content=b"test",
                )
                worker = get_user_model()(avatar=avatar)

                worker.clean_fields(exclude=["username", "password"])

    def test_uppercase_avatar_extensions_are_valid(self) -> None:
        """Test that uppercase avatar extensions are accepted."""
        for extension in ("JPG", "JPEG", "PNG", "GIF"):
            with self.subTest(extension=extension):
                avatar = SimpleUploadedFile(
                    name=f"avatar.{extension}",
                    content=b"test",
                )
                worker = get_user_model()(avatar=avatar)

                worker.clean_fields(exclude=["username", "password"])

    def test_unsupported_avatar_extensions_are_invalid(self) -> None:
        """Test that unsupported avatar extensions are rejected."""
        for extension in ("pdf", "txt", "svg", "webp", "exe"):
            with self.subTest(extension=extension):
                avatar = SimpleUploadedFile(
                    name=f"avatar.{extension}",
                    content=b"test",
                )
                worker = get_user_model()(avatar=avatar)

                with self.assertRaises(ValidationError) as context:
                    worker.clean_fields(exclude=["username", "password"])

                self.assertEqual(
                    context.exception.error_dict["avatar"][0].code,
                    "invalid_extension",
                )

    def test_avatar_without_extension_is_invalid(self) -> None:
        """Test that an avatar without a file extension is rejected."""
        avatar = SimpleUploadedFile(
            name="avatar",
            content=b"test",
        )
        worker = get_user_model()(avatar=avatar)

        with self.assertRaises(ValidationError) as context:
            worker.clean_fields(exclude=["username", "password"])

        self.assertEqual(
            context.exception.error_dict["avatar"][0].code,
            "invalid_extension",
        )
