from http import HTTPStatus

from django.contrib.auth import SESSION_KEY, get_user_model
from django.test import Client, TestCase
from django.urls import reverse


class LogoutConfirmViewTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.worker = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
        )

        cls.login_url = reverse("login")
        cls.logout_url = reverse("task_manager:logout")
        cls.dashboard_url = reverse("task_manager:dashboard")

    def setUp(self) -> None:
        self.client.force_login(self.worker)

    def test_anonymous_user_cannot_access_logout_page(self) -> None:
        """Test that anonymous users are redirected to login on GET."""
        self.client.logout()

        response = self.client.get(self.logout_url)

        self.assertRedirects(
            response,
            f"{self.login_url}?next={self.logout_url}",
        )

    def test_anonymous_user_cannot_submit_logout_form(self) -> None:
        """Test that anonymous users are redirected to login on POST."""
        self.client.logout()

        response = self.client.post(self.logout_url)

        self.assertRedirects(
            response,
            f"{self.login_url}?next={self.logout_url}",
        )

    def test_logout_page_is_accessible_to_authenticated_workers(self) -> None:
        """Test that authenticated workers can access the logout page."""
        response = self.client.get(self.logout_url)

        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_logout_page_uses_correct_template(self) -> None:
        """Test that the logout page uses the expected template."""
        response = self.client.get(self.logout_url)

        self.assertTemplateUsed(response, "registration/logout_confirm.html")

    def test_get_request_does_not_log_out_worker(self) -> None:
        """Test that opening the logout page preserves authentication."""
        self.client.get(self.logout_url)

        self.assertEqual(
            self.client.session[SESSION_KEY],
            str(self.worker.pk),
        )

    def test_cancel_url_defaults_to_dashboard(self) -> None:
        """Test that the dashboard is used when no next URL is supplied."""
        response = self.client.get(self.logout_url)

        self.assertEqual(
            response.context["cancel_url"],
            self.dashboard_url,
        )

    def test_cancel_url_preserves_safe_next_url(self) -> None:
        """Test that a safe internal URL is preserved for cancellation."""
        next_url = "/tasks/"

        response = self.client.get(
            self.logout_url,
            data={"next": next_url},
        )

        self.assertEqual(response.context["cancel_url"], next_url)
        self.assertContains(response, f'href="{next_url}"')

    def test_cancel_url_preserves_query_parameters(self) -> None:
        """Test that cancellation preserves filtering and pagination."""
        next_url = f"{self.dashboard_url}?page=3&priority=H&status=todo"

        response = self.client.get(
            self.logout_url,
            data={"next": next_url},
        )

        self.assertEqual(response.context["cancel_url"], next_url)

    def test_external_cancel_url_is_rejected(self) -> None:
        """Test that an external cancellation URL falls back to the dashboard."""
        response = self.client.get(
            self.logout_url,
            data={"next": "https://example.com/"},
        )

        self.assertEqual(
            response.context["cancel_url"],
            self.dashboard_url,
        )

    def test_successful_logout_redirects_to_login(self) -> None:
        """Test that confirming logout redirects to the login page."""
        response = self.client.post(self.logout_url)

        self.assertRedirects(response, self.login_url)

    def test_successful_logout_removes_authenticated_session(self) -> None:
        """Test that confirming logout removes authentication from the session."""
        self.client.post(self.logout_url)

        self.assertNotIn(SESSION_KEY, self.client.session)

    def test_logged_out_worker_cannot_access_dashboard(self) -> None:
        """Test that the dashboard requires authentication after logout."""
        self.client.post(self.logout_url)

        response = self.client.get(self.dashboard_url)

        self.assertRedirects(
            response,
            f"{self.login_url}?next={self.dashboard_url}",
        )

    def test_logout_without_csrf_token_is_forbidden(self) -> None:
        """Test that logout without a CSRF token is rejected."""
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.worker)

        response = client.post(self.logout_url)

        self.assertEqual(response.status_code, HTTPStatus.FORBIDDEN)
        self.assertEqual(
            client.session[SESSION_KEY],
            str(self.worker.pk),
        )

    def test_logout_ignores_external_next_url(self) -> None:
        """Test that logout always redirects to login despite an external URL."""
        response = self.client.post(
            self.logout_url,
            data={"next": "https://example.com/"},
        )

        self.assertRedirects(response, self.login_url)
        self.assertNotIn(SESSION_KEY, self.client.session)
