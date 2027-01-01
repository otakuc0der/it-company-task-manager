from http import HTTPStatus

from django.conf import settings
from django.contrib.auth import SESSION_KEY, get_user_model
from django.test import TestCase
from django.urls import reverse

from task_manager.forms import WorkerAuthenticationForm


class LoginViewTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.password = "StrongPassword123!"

        cls.worker = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
            password=cls.password,
        )

        cls.login_url = reverse("login")
        cls.dashboard_url = reverse("task_manager:dashboard")

    def setUp(self) -> None:
        self.login_data = {
            "username": self.worker.username,
            "password": self.password,
        }

    def test_login_page_is_accessible_to_anonymous_users(self) -> None:
        """Test that anonymous users can access the login page."""
        response = self.client.get(self.login_url)

        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_login_page_uses_correct_template(self) -> None:
        """Test that the login page uses the expected template."""
        response = self.client.get(self.login_url)

        self.assertTemplateUsed(response, "registration/login.html")

    def test_login_page_uses_correct_form(self) -> None:
        """Test that the login page uses the worker authentication form."""
        response = self.client.get(self.login_url)

        self.assertIsInstance(
            response.context["form"],
            WorkerAuthenticationForm,
        )

    def test_authenticated_worker_is_redirected_to_dashboard(self) -> None:
        """Test that an authenticated worker is redirected to the dashboard."""
        self.client.force_login(self.worker)

        response = self.client.get(self.login_url)

        self.assertRedirects(response, self.dashboard_url)

    def test_successful_login_redirects_to_dashboard(self) -> None:
        """Test that successful authentication redirects to the dashboard."""
        response = self.client.post(
            self.login_url,
            data=self.login_data,
        )

        self.assertRedirects(response, self.dashboard_url)

    def test_successful_login_creates_authenticated_session(self) -> None:
        """Test that successful authentication creates a worker session."""
        self.client.post(
            self.login_url,
            data=self.login_data,
        )

        self.assertEqual(
            self.client.session[SESSION_KEY],
            str(self.worker.pk),
        )

    def test_incorrect_password_does_not_authenticate_worker(self) -> None:
        """Test that an incorrect password prevents authentication."""
        self.login_data["password"] = "WrongPassword123!"

        response = self.client.post(
            self.login_url,
            data=self.login_data,
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTrue(response.context["form"].has_error("__all__", "invalid_login"))
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_empty_credentials_display_required_field_errors(self) -> None:
        """Test that empty credentials produce required field errors."""
        response = self.client.post(
            self.login_url,
            data={},
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)

        form = response.context["form"]

        self.assertTrue(form.has_error("username", "required"))
        self.assertTrue(form.has_error("password", "required"))
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_inactive_worker_cannot_log_in(self) -> None:
        """Test that an inactive worker cannot log in."""
        self.worker.is_active = False
        self.worker.save(update_fields=["is_active"])

        response = self.client.post(
            self.login_url,
            data=self.login_data,
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTrue(response.context["form"].non_field_errors())
        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_remember_me_creates_persistent_session(self) -> None:
        """Test that remember me creates a persistent session."""
        self.login_data["remember_me"] = "on"

        response = self.client.post(
            self.login_url,
            data=self.login_data,
        )

        self.assertRedirects(response, self.dashboard_url)

        session = self.client.session

        self.assertFalse(session.get_expire_at_browser_close())
        self.assertEqual(session.get_expiry_age(), settings.SESSION_COOKIE_AGE)

    def test_session_expires_at_browser_close_without_remember_me(self) -> None:
        """Test that an unchecked remember me creates a browser session."""
        response = self.client.post(
            self.login_url,
            data=self.login_data,
        )

        self.assertRedirects(response, self.dashboard_url)
        self.assertTrue(self.client.session.get_expire_at_browser_close())

    def test_successful_login_redirects_to_safe_next_url(self) -> None:
        """Test that a safe next URL is preserved after authentication."""
        next_url = f"{self.dashboard_url}?page=2&priority=H"
        self.login_data["next"] = next_url

        response = self.client.post(
            self.login_url,
            data=self.login_data,
        )

        self.assertRedirects(response, next_url)

    def test_external_next_url_is_ignored(self) -> None:
        """Test that an external next URL is ignored after authentication."""
        self.login_data["next"] = "https://example.com/"

        response = self.client.post(
            self.login_url,
            data=self.login_data,
        )

        self.assertRedirects(response, self.dashboard_url)

    def test_invalid_fields_receive_invalid_css_class(self) -> None:
        """Test that invalid form fields receive the Bootstrap error class."""
        response = self.client.post(
            self.login_url,
            data={},
        )

        form = response.context["form"]

        for field_name in ("username", "password"):
            with self.subTest(field_name=field_name):
                css_classes = form.fields[field_name].widget.attrs["class"].split()

                self.assertIn("is-invalid", css_classes)
                self.assertIn("form-control", css_classes)
