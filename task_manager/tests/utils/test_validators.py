from unittest.mock import Mock

from django.core.exceptions import ValidationError
from django.core.files import File
from django.test import SimpleTestCase

from task_manager.utils.validators import MAX_AVATAR_SIZE, validate_avatar_size


class ValidateAvatarSizeTest(SimpleTestCase):
    def test_avatar_size_below_limit_is_valid(self) -> None:
        """Test that an avatar smaller than the size limit is accepted."""
        avatar = Mock(spec=File)
        avatar.size = MAX_AVATAR_SIZE - 1

        validate_avatar_size(avatar)

    def test_avatar_size_at_limit_is_valid(self) -> None:
        """Test that an avatar exactly at the size limit is accepted."""
        avatar = Mock(spec=File)
        avatar.size = MAX_AVATAR_SIZE

        validate_avatar_size(avatar)

    def test_avatar_size_exceeding_limit_is_invalid(self) -> None:
        """Test that an avatar exceeding the size limit is rejected."""
        avatar = Mock(spec=File)
        avatar.size = MAX_AVATAR_SIZE + 1

        with self.assertRaises(ValidationError) as context:
            validate_avatar_size(avatar)

        self.assertEqual(context.exception.code, "avatar_too_large")
