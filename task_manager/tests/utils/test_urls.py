from django.test import RequestFactory, SimpleTestCase

from task_manager.utils.urls import get_safe_url


class GetSafeUrlTest(SimpleTestCase):
    def setUp(self) -> None:
        self.factory = RequestFactory()
        self.default_url = "/"
        self.param_name = "next"

    def test_safe_url_from_get_is_returned(self) -> None:
        """Test that a safe URL supplied through GET is returned."""
        request = self.factory.get(
            "/logout/",
            data={"next": "/tasks/"},
        )

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, "/tasks/")

    def test_safe_url_from_post_is_returned(self) -> None:
        """Test that a safe URL supplied through POST is returned."""
        request = self.factory.post(
            "/logout/",
            data={"next": "/workers/"},
        )

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, "/workers/")

    def test_post_parameter_takes_priority_over_get(self) -> None:
        """Test that a POST parameter takes priority over a GET parameter."""
        request = self.factory.post(
            "/logout/?next=/tasks/",
            data={"next": "/workers/"},
        )

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, "/workers/")

    def test_missing_parameter_returns_default_url(self) -> None:
        """Test that a missing parameter returns the default URL."""
        request = self.factory.get("/logout/")

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, self.default_url)

    def test_empty_parameter_returns_default_url(self) -> None:
        """Test that an empty parameter returns the default URL."""
        request = self.factory.get(
            "/logout/",
            data={"next": ""},
        )

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, self.default_url)

    def test_external_url_returns_default_url(self) -> None:
        """Test that an external URL is rejected."""
        request = self.factory.get(
            "/logout/",
            data={"next": "https://example.com/tasks/"},
        )

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, self.default_url)

    def test_protocol_relative_external_url_returns_default_url(self) -> None:
        """Test that a protocol-relative external URL is rejected."""
        request = self.factory.get(
            "/logout/",
            data={"next": "//example.com/tasks/"},
        )

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, self.default_url)

    def test_absolute_url_with_current_host_is_returned(self) -> None:
        """Test that an absolute URL with the current host is accepted."""
        url = "http://testserver/tasks/"

        request = self.factory.get(
            "/logout/",
            data={"next": url},
        )

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, url)

    def test_http_url_is_rejected_for_secure_request(self) -> None:
        """Test that an HTTPS request cannot redirect to an HTTP URL."""
        request = self.factory.get(
            "/logout/",
            data={"next": "http://testserver/tasks/"},
            secure=True,
        )

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, self.default_url)

    def test_https_url_is_accepted_for_secure_request(self) -> None:
        """Test that an HTTPS URL is accepted for a secure request."""
        url = "https://testserver/tasks/"

        request = self.factory.get(
            "/logout/",
            data={"next": url},
            secure=True,
        )

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, url)

    def test_query_parameters_are_preserved(self) -> None:
        """Test that filtering and pagination parameters are preserved."""
        url = "/tasks/?page=3&priority=H&status=todo"

        request = self.factory.get(
            "/logout/",
            data={"next": url},
        )

        result = get_safe_url(
            request=request,
            param_name=self.param_name,
            default_url=self.default_url,
        )

        self.assertEqual(result, url)

    def test_custom_parameter_name_is_supported(self) -> None:
        """Test that a custom redirect parameter name is supported."""
        request = self.factory.get(
            "/logout/",
            data={"return_url": "/profile/"},
        )

        result = get_safe_url(
            request=request,
            param_name="return_url",
            default_url=self.default_url,
        )

        self.assertEqual(result, "/profile/")
