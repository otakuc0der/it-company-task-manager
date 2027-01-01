from django.contrib.auth import get_user_model
from django.test import TestCase

from task_manager.forms import WorkerAuthenticationForm, WorkerCreationForm
from task_manager.models import Position


class WorkerAuthenticationFormTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.password = "StrongPassword123!"

        cls.worker = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
            password=cls.password,
        )

    def test_form_is_valid_with_correct_credentials(self) -> None:
        """Test that a worker can authenticate with correct credentials."""
        form = WorkerAuthenticationForm(
            data={
                "username": self.worker.username,
                "password": self.password,
            }
        )

        self.assertTrue(form.is_valid())
        self.assertEqual(form.get_user(), self.worker)

    def test_form_is_invalid_with_incorrect_password(self) -> None:
        """Test that an incorrect password is rejected."""
        form = WorkerAuthenticationForm(
            data={
                "username": self.worker.username,
                "password": "WrongPassword123!",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertTrue(form.has_error("__all__", "invalid_login"))

    def test_form_is_invalid_with_nonexistent_username(self) -> None:
        """Test that a nonexistent username is rejected."""
        form = WorkerAuthenticationForm(
            data={
                "username": "nonexistent_worker",
                "password": self.password,
            }
        )

        self.assertFalse(form.is_valid())
        self.assertTrue(form.has_error("__all__", "invalid_login"))

    def test_inactive_worker_cannot_authenticate(self) -> None:
        """Test that an inactive worker cannot authenticate."""
        self.worker.is_active = False
        self.worker.save(update_fields=["is_active"])

        form = WorkerAuthenticationForm(
            data={
                "username": self.worker.username,
                "password": self.password,
            }
        )

        self.assertFalse(form.is_valid())
        self.assertTrue(form.non_field_errors())

    def test_required_fields(self) -> None:
        """Test that username and password are required."""
        form = WorkerAuthenticationForm(data={})

        self.assertFalse(form.is_valid())

        for field_name in ("username", "password"):
            with self.subTest(field_name=field_name):
                self.assertTrue(form.has_error(field_name, "required"))

        self.assertNotIn("remember_me", form.errors)

    def test_remember_me_is_true_when_selected(self) -> None:
        """Test that selecting remember me returns True."""
        form = WorkerAuthenticationForm(
            data={
                "username": self.worker.username,
                "password": self.password,
                "remember_me": "on",
            }
        )

        self.assertTrue(form.is_valid())
        self.assertTrue(form.cleaned_data["remember_me"])

    def test_remember_me_is_false_when_not_selected(self) -> None:
        """Test that an unchecked remember me field returns False."""
        form = WorkerAuthenticationForm(
            data={
                "username": self.worker.username,
                "password": self.password,
            }
        )

        self.assertTrue(form.is_valid())
        self.assertFalse(form.cleaned_data["remember_me"])


class WorkerCreationFormTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.position = Position.objects.create(
            name="Backend Developer",
        )

        cls.worker = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
        )

    def setUp(self) -> None:
        self.form_data = {
            "username": "kate",
            "email": "kate@example.com",
            "first_name": "Kate",
            "last_name": "Smith",
            "position": self.position.pk,
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        }

    def test_form_is_valid_with_correct_data(self) -> None:
        """Test that valid registration data is accepted."""
        form = WorkerCreationForm(data=self.form_data)

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["position"], self.position)

    def test_required_fields(self) -> None:
        """Test that all mandatory registration fields are required."""
        form = WorkerCreationForm(data={})

        self.assertFalse(form.is_valid())

        required_fields = (
            "username",
            "email",
            "position",
            "password1",
            "password2",
        )

        for field_name in required_fields:
            with self.subTest(field_name=field_name):
                self.assertTrue(form.has_error(field_name, "required"))

    def test_first_name_and_last_name_are_optional(self) -> None:
        """Test that a worker can register without a first and last name."""
        self.form_data["first_name"] = ""
        self.form_data["last_name"] = ""

        form = WorkerCreationForm(data=self.form_data)

        self.assertTrue(form.is_valid())

    def test_duplicate_username_is_rejected(self) -> None:
        """Test that an existing username is rejected."""
        self.form_data["username"] = self.worker.username

        form = WorkerCreationForm(data=self.form_data)

        self.assertFalse(form.is_valid())
        self.assertIn("username", form.errors)

    def test_duplicate_email_is_rejected(self) -> None:
        """Test that an existing email address is rejected."""
        self.form_data["email"] = self.worker.email

        form = WorkerCreationForm(data=self.form_data)

        self.assertFalse(form.is_valid())
        self.assertTrue(form.has_error("email", "duplicate_email"))

    def test_email_uniqueness_is_case_insensitive(self) -> None:
        """Test that email uniqueness ignores letter case."""
        self.form_data["email"] = self.worker.email.upper()

        form = WorkerCreationForm(data=self.form_data)

        self.assertFalse(form.is_valid())
        self.assertTrue(form.has_error("email", "duplicate_email"))

    def test_invalid_email_format_is_rejected(self) -> None:
        """Test that an invalid email address is rejected."""
        self.form_data["email"] = "invalid-email"

        form = WorkerCreationForm(data=self.form_data)

        self.assertFalse(form.is_valid())
        self.assertTrue(form.has_error("email", "invalid"))

    def test_nonexistent_position_is_rejected(self) -> None:
        """Test that a nonexistent position is rejected."""
        self.form_data["position"] = self.position.pk + 1000

        form = WorkerCreationForm(data=self.form_data)

        self.assertFalse(form.is_valid())
        self.assertTrue(form.has_error("position", "invalid_choice"))

    def test_mismatched_passwords_are_rejected(self) -> None:
        """Test that different passwords are rejected."""
        self.form_data["password2"] = "AnotherPassword123!"

        form = WorkerCreationForm(data=self.form_data)

        self.assertFalse(form.is_valid())
        self.assertTrue(form.has_error("password2", "password_mismatch"))

    def test_short_password_is_rejected(self) -> None:
        """Test that a password below the minimum length is rejected."""
        self.form_data["password1"] = "Ab1!"
        self.form_data["password2"] = "Ab1!"

        form = WorkerCreationForm(data=self.form_data)

        self.assertFalse(form.is_valid())
        self.assertTrue(form.has_error("password2", "password_too_short"))

    def test_form_creates_worker(self) -> None:
        """Test that saving the form creates a worker with the supplied data."""
        form = WorkerCreationForm(data=self.form_data)

        self.assertTrue(form.is_valid())

        worker = form.save()
        worker.refresh_from_db()

        self.assertEqual(get_user_model().objects.count(), 2)
        self.assertEqual(worker.username, self.form_data["username"])
        self.assertEqual(worker.email, self.form_data["email"])
        self.assertEqual(worker.first_name, self.form_data["first_name"])
        self.assertEqual(worker.last_name, self.form_data["last_name"])
        self.assertEqual(worker.position, self.position)

    def test_worker_password_is_hashed(self) -> None:
        """Test that a worker's password is stored as a hash."""
        form = WorkerCreationForm(data=self.form_data)

        self.assertTrue(form.is_valid())

        worker = form.save()
        worker.refresh_from_db()

        self.assertNotEqual(worker.password, self.form_data["password1"])
        self.assertTrue(worker.check_password(self.form_data["password1"]))

    def test_created_worker_has_no_administrative_privileges(self) -> None:
        """Test that registration cannot grant administrative privileges."""
        self.form_data["is_staff"] = True
        self.form_data["is_superuser"] = True

        form = WorkerCreationForm(data=self.form_data)

        self.assertTrue(form.is_valid())

        worker = form.save()
        worker.refresh_from_db()

        self.assertTrue(worker.is_active)
        self.assertFalse(worker.is_staff)
        self.assertFalse(worker.is_superuser)
