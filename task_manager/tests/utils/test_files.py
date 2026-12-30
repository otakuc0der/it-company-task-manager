from unittest.mock import MagicMock, patch
from uuid import UUID

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase

from task_manager.models import worker_avatar_file_path
from task_manager.utils.files import (
    MAX_IMAGE_SLUG_LENGTH,
    generate_image_file_path,
)


class GenerateImageFilePathTest(SimpleTestCase):
    @patch("task_manager.utils.files.uuid.uuid4")
    def test_generate_image_file_path(self, mock_uuid: MagicMock) -> None:
        """Test that the generated path contains a slug, UUID and extension."""
        mock_uuid.return_value = UUID("12345678-1234-4567-8123-123456789abc")

        path = generate_image_file_path(
            name="John Smith",
            filename="photo.jpg",
            uploads_dir="avatars",
        )

        self.assertEqual(
            path,
            "avatars/john-smith-12345678-1234-4567-8123-123456789abc.jpg",
        )

    def test_file_extension_is_lowercase(self) -> None:
        """Test that uppercase file extensions are converted to lowercase."""
        path = generate_image_file_path(
            name="John Smith",
            filename="photo.PNG",
            uploads_dir="avatars",
        )

        self.assertTrue(path.endswith(".png"))

    def test_generated_file_paths_are_unique(self) -> None:
        """Test that identical inputs produce different file paths."""
        first_path = generate_image_file_path(
            name="John Smith",
            filename="photo.jpg",
            uploads_dir="avatars",
        )
        second_path = generate_image_file_path(
            name="John Smith",
            filename="photo.jpg",
            uploads_dir="avatars",
        )

        self.assertNotEqual(first_path, second_path)

    def test_empty_slug_uses_default_name(self) -> None:
        """Test that an empty slug falls back to the default image name."""
        path = generate_image_file_path(
            name="!!!",
            filename="photo.jpg",
            uploads_dir="avatars",
        )

        self.assertTrue(path.startswith("avatars/image-"))

    def test_image_slug_length_is_limited(self) -> None:
        """Test that long image names are truncated to the maximum slug length."""
        path = generate_image_file_path(
            name="a" * (MAX_IMAGE_SLUG_LENGTH + 50),
            filename="photo.jpg",
            uploads_dir="avatars",
        )

        expected_slug = "a" * MAX_IMAGE_SLUG_LENGTH

        self.assertTrue(path.startswith(f"avatars/{expected_slug}-"))


class WorkerAvatarFilePathTest(SimpleTestCase):
    def test_avatar_path_uses_worker_full_name(self) -> None:
        """Test that the worker's full name is used for the avatar path."""
        worker = get_user_model()(
            username="john123",
            first_name="John",
            last_name="Smith",
        )

        path = worker_avatar_file_path(
            instance=worker,
            filename="avatar.jpg",
        )

        self.assertTrue(path.startswith("avatars/john-smith-"))
        self.assertTrue(path.endswith(".jpg"))

    def test_avatar_path_falls_back_to_username(self) -> None:
        """Test that the username is used when the full name is missing."""
        worker = get_user_model()(username="john123")

        path = worker_avatar_file_path(
            instance=worker,
            filename="avatar.jpg",
        )

        self.assertTrue(path.startswith("avatars/john123-"))
        self.assertTrue(path.endswith(".jpg"))
