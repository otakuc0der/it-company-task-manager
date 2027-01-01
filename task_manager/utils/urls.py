from django.http import HttpRequest
from django.utils.http import url_has_allowed_host_and_scheme


def get_safe_url(
    request: HttpRequest,
    param_name: str,
    default_url: str,
) -> str:
    url = request.POST.get(param_name) or request.GET.get(param_name)

    if url and url_has_allowed_host_and_scheme(
        url=url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return url

    return default_url
