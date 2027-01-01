from http import HTTPStatus
from unittest.mock import patch

from django.contrib import messages
from django.contrib.auth import SESSION_KEY, get_user_model
from django.contrib.messages import get_messages
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse
from django.utils.translation import gettext as _

from task_manager.forms import WorkerCreationForm
from task_manager.models import Position


class WorkerCreateViewTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.position = Position.objects.create(
            name="Backend Developer",
        )

        cls.worker = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
            position=cls.position,
        )

        cls.register_url = reverse("task_manager:worker-create")
        cls.login_url = reverse("login")
        cls.dashboard_url = reverse("task_manager:dashboard")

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

    def test_registration_page_is_accessible_to_anonymous_users(self) -> None:
        """Test that anonymous users can access the registration page."""
        response = self.client.get(self.register_url)

        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_registration_page_uses_correct_template(self) -> None:
        """Test that the registration page uses the expected template."""
        response = self.client.get(self.register_url)

        self.assertTemplateUsed(response, "task_manager/worker_form.html")

    def test_registration_page_uses_correct_form(self) -> None:
        """Test that the registration page uses the worker creation form."""
        response = self.client.get(self.register_url)

        self.assertIsInstance(
            response.context["form"],
            WorkerCreationForm,
        )

    def test_authenticated_worker_is_redirected_to_dashboard(self) -> None:
        """Test that an authenticated worker cannot access registration."""
        self.client.force_login(self.worker)

        response = self.client.get(self.register_url)

        self.assertRedirects(response, self.dashboard_url)

    def test_authenticated_worker_cannot_create_another_account(self) -> None:
        """Test that an authenticated worker cannot submit registration."""
        self.client.force_login(self.worker)

        response = self.client.post(
            self.register_url,
            data=self.form_data,
        )

        self.assertRedirects(response, self.dashboard_url)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_successful_registration_creates_worker(self) -> None:
        """Test that valid registration data creates a new worker."""
        self.client.post(
            self.register_url,
            data=self.form_data,
        )

        self.assertEqual(get_user_model().objects.count(), 2)

        worker = get_user_model().objects.get(
            username=self.form_data["username"],
        )

        self.assertEqual(worker.email, self.form_data["email"])
        self.assertEqual(worker.first_name, self.form_data["first_name"])
        self.assertEqual(worker.last_name, self.form_data["last_name"])
        self.assertEqual(worker.position, self.position)
        self.assertTrue(worker.check_password(self.form_data["password1"]))

    def test_successful_registration_redirects_to_login(self) -> None:
        """Test that successful registration redirects to the login page."""
        response = self.client.post(
            self.register_url,
            data=self.form_data,
        )

        self.assertRedirects(response, self.login_url)

    def test_successful_registration_displays_success_message(self) -> None:
        """Test that successful registration produces a success message."""
        response = self.client.post(
            self.register_url,
            data=self.form_data,
            follow=True,
        )

        message_list = list(get_messages(response.wsgi_request))

        self.assertEqual(len(message_list), 1)
        self.assertEqual(message_list[0].level, messages.SUCCESS)
        self.assertEqual(
            str(message_list[0]),
            _("Your account has been created successfully. Please sign in."),
        )

    def test_registration_does_not_automatically_log_in_worker(self) -> None:
        """Test that a newly registered worker remains unauthenticated."""
        response = self.client.post(
            self.register_url,
            data=self.form_data,
        )

        self.assertRedirects(response, self.login_url)
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_invalid_registration_does_not_create_worker(self) -> None:
        """Test that invalid registration data does not create a worker."""
        response = self.client.post(
            self.register_url,
            data={},
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_registration_with_duplicate_email_is_rejected(self) -> None:
        """Test that registration with an existing email is rejected."""
        self.form_data["email"] = self.worker.email

        response = self.client.post(
            self.register_url,
            data=self.form_data,
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTrue(response.context["form"].has_error("email", "duplicate_email"))
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_invalid_fields_receive_invalid_css_class(self) -> None:
        """Test that invalid registration fields receive Bootstrap error classes."""
        response = self.client.post(
            self.register_url,
            data={},
        )

        form = response.context["form"]

        required_fields = (
            "username",
            "email",
            "position",
            "password1",
            "password2",
        )

        for field_name in required_fields:
            with self.subTest(field_name=field_name):
                css_classes = form.fields[field_name].widget.attrs["class"].split()

                self.assertIn("is-invalid", css_classes)

        for field_name in ("first_name", "last_name"):
            with self.subTest(field_name=field_name):
                css_classes = form.fields[field_name].widget.attrs["class"].split()

                self.assertNotIn("is-invalid", css_classes)

    def test_email_constraint_violation_displays_form_error(self) -> None:
        """Test that an email conflict during saving produces a form error."""
        original_save = WorkerCreationForm.save
        existing_email = self.worker.email

        def save_with_duplicate_email(form, commit=True):
            form.instance.email = existing_email
            return original_save(form, commit=commit)

        with patch.object(
            WorkerCreationForm,
            "save",
            new=save_with_duplicate_email,
        ):
            response = self.client.post(
                self.register_url,
                data=self.form_data,
            )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertFormError(
            response.context["form"],
            "email",
            _("A user with this email already exists."),
        )
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_unrelated_integrity_error_is_raised(self) -> None:
        """Test that unrelated database integrity errors are not suppressed."""
        with patch.object(
            WorkerCreationForm,
            "save",
            side_effect=IntegrityError("Unexpected database error"),
        ):
            with self.assertRaises(IntegrityError):
                self.client.post(
                    self.register_url,
                    data=self.form_data,
                )

        self.assertEqual(get_user_model().objects.count(), 1)
