import secrets

from django.http import HttpResponseBadRequest
from django.urls import reverse

from apps.core.views import health_view


def _has_nul(params):
    return any(
        "\x00" in key or any("\x00" in value for value in values)
        for key, values in params.lists()
    )


class RejectNulMiddleware:
    """Postgres can't store or compare NUL, so it would crash any query it reaches."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if _has_nul(request.GET) or _has_nul(request.POST):
            return HttpResponseBadRequest("Invalid characters in the request.")
        return self.get_response(request)


class HealthCheckMiddleware:
    """Answers /healthz/ before host validation and the HTTPS redirect.

    Probes from Docker, load balancers or the platform call the container
    directly (http://127.0.0.1:8000/healthz/), which ALLOWED_HOSTS and
    SECURE_SSL_REDIRECT would otherwise turn into a 400 or a 301.
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.path = reverse("healthz")

    def __call__(self, request):
        if request.path == self.path:
            return health_view(request)
        return self.get_response(request)


GOOGLE_SIGN_IN = "https://accounts.google.com/gsi/"
CDNS = "https://unpkg.com/leaflet@1.9.4/ https://cdn.jsdelivr.net/npm/swiper@11.2.10/"
GOOGLE_MAPS = "https://*.googleapis.com https://*.gstatic.com"


def _content_security_policy(nonce, google_maps):
    script = f"'self' 'nonce-{nonce}' {GOOGLE_SIGN_IN} {CDNS}"
    style = f"'self' 'unsafe-inline' {GOOGLE_SIGN_IN} {CDNS}"
    connect = f"'self' {GOOGLE_SIGN_IN}"
    font = "'self' data:"  # Swiper embeds its icon font
    if google_maps:
        # The Maps SDK needs these (see Google's Content Security Policy guide)
        script += f" {GOOGLE_MAPS} 'unsafe-eval' blob:"
        style += " https://fonts.googleapis.com"
        connect += f" {GOOGLE_MAPS} data: blob:"
        font += " https://fonts.gstatic.com"
    return "; ".join(
        (
            "default-src 'self'",
            f"script-src {script}",
            f"style-src {style}",
            "img-src 'self' https: data: blob:",
            f"font-src {font}",
            f"connect-src {connect}",
            f"frame-src {GOOGLE_SIGN_IN}",
            "worker-src 'self' blob:",
            "object-src 'none'",
            "base-uri 'self'",
            "form-action 'self'",
            "frame-ancestors 'none'",
        )
    )


class ContentSecurityPolicyMiddleware:
    """Only scripts from this site, the CDNs above and `request.csp_nonce` tags run.

    Pages that load Google Maps set `request.csp_google_maps = True` in the view.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.csp_nonce = secrets.token_urlsafe(16)
        response = self.get_response(request)
        response.setdefault(
            "Content-Security-Policy",
            _content_security_policy(
                request.csp_nonce, getattr(request, "csp_google_maps", False)
            ),
        )
        return response
