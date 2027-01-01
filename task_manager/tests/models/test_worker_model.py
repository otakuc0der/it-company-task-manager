from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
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
            email="john@example.com",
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
            email="kate@example.com",
        )

        self.assertEqual(str(worker), "kate")

    def test_worker_position_is_optional(self) -> None:
        """Test that a worker can be created without a position."""
        worker = get_user_model().objects.create_user(
            username="kate",
            email="kate@example.com",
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
            email="kate@example.com",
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
            email="kate@example.com",
            first_name="Kate",
            last_name="Brown",
        )
        get_user_model().objects.create_user(
            username="alex",
            email="alex@example.com",
            first_name="Alex",
            last_name="Smith",
        )
        get_user_model().objects.create_user(
            username="adam",
            email="adam@example.com",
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

                worker.clean_fields(exclude=["username", "password", "email"])

    def test_uppercase_avatar_extensions_are_valid(self) -> None:
        """Test that uppercase avatar extensions are accepted."""
        for extension in ("JPG", "JPEG", "PNG", "GIF"):
            with self.subTest(extension=extension):
                avatar = SimpleUploadedFile(
                    name=f"avatar.{extension}",
                    content=b"test",
                )
                worker = get_user_model()(avatar=avatar)

                worker.clean_fields(exclude=["username", "password", "email"])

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
                    worker.clean_fields(exclude=["username", "password", "email"])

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
            worker.clean_fields(exclude=["username", "password", "email"])

        self.assertEqual(
            context.exception.error_dict["avatar"][0].code,
            "invalid_extension",
        )


class WorkerEmailConstraintTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.worker = get_user_model().objects.create_user(
            username="first_worker",
            email="worker@example.com",
        )

    def test_duplicate_email_is_not_allowed(self) -> None:
        """Test that workers cannot have identical email addresses."""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                get_user_model().objects.create_user(
                    username="second_worker",
                    email="worker@example.com",
                )

    def test_email_uniqueness_is_case_insensitive(self) -> None:
        """Test that email uniqueness is case-insensitive."""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                get_user_model().objects.create_user(
                    username="second_worker",
                    email="WORKER@example.com",
                )

    def test_different_emails_are_allowed(self) -> None:
        """Test that workers can have different email addresses."""
        worker = get_user_model().objects.create_user(
            username="second_worker",
            email="another@example.com",
        )

        self.assertEqual(worker.email, "another@example.com")
        self.assertEqual(get_user_model().objects.count(), 2)

    def test_empty_email_is_not_allowed(self) -> None:
        """Test that the database rejects an empty email address."""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                get_user_model().objects.create_user(
                    username="second_worker",
                    email="",
                )

    def test_whitespace_email_is_not_allowed(self) -> None:
        """Test that the database rejects a whitespace-only email address."""
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                get_user_model().objects.create_user(
                    username="second_worker",
                    email="   ",
                )

    def test_email_is_required_during_model_validation(self) -> None:
        """Test that model validation requires an email address."""
        worker = get_user_model()(
            username="second_worker",
            email="",
        )

        with self.assertRaises(ValidationError) as context:
            worker.clean_fields(exclude=["password"])

        self.assertEqual(
            context.exception.error_dict["email"][0].code,
            "blank",
        )

    def test_invalid_email_format_is_rejected(self) -> None:
        """Test that model validation rejects an invalid email format."""
        worker = get_user_model()(
            username="second_worker",
            email="invalid-email",
        )

        with self.assertRaises(ValidationError) as context:
            worker.clean_fields(exclude=["password"])

        self.assertEqual(
            context.exception.error_dict["email"][0].code,
            "invalid",
        )
