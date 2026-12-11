import time
from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse, HttpResponse


def _client_ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "127.0.0.1")


class CodeQuestSecurityMiddleware:
    """
    Production Security & Anti-Brute-Force Middleware:
    1. Sliding-window rate limiting for auth (/login/, /signup/) & code execution APIs.
    2. Request body size guard (64KB max on /api/) to mitigate payload DoS.
    3. Strict OWASP 2026 security headers (CSP, Referrer-Policy, Permissions-Policy, nosniff).
    """

    AUTH_PATHS = ("/login/", "/signup/")
    EXEC_PATHS = ("/api/terminal/execute/",)

    def __init__(self, get_response):
        self.get_response = get_response

    def _check_rate_limit(self, key, limit, window_sec):
        now = int(time.time())
        bucket = cache.get(key)
        if not bucket or now >= bucket["reset"]:
            cache.set(key, {"count": 1, "reset": now + window_sec}, timeout=window_sec)
            return True, 0
        if bucket["count"] >= limit:
            retry_after = max(1, bucket["reset"] - now)
            return False, retry_after
        bucket["count"] += 1
        cache.set(key, bucket, timeout=max(1, bucket["reset"] - now))
        return True, 0

    def __call__(self, request):
        path = request.path
        method = request.method.upper()
        ip = _client_ip(request)

        # 1. Payload size guard on API POST endpoints
        if method == "POST" and path.startswith("/api/"):
            try:
                content_len = int(request.META.get("CONTENT_LENGTH") or 0)
            except (ValueError, TypeError):
                content_len = 0
            if content_len > 65536:
                return JsonResponse(
                    {"ok": False, "error": "Payload too large (max 64KB)."},
                    status=413,
                )

        # 2. Sliding-window rate limiting (can be bypassed only if explicitly disabled in settings)
        if getattr(settings, "RATE_LIMIT_ENABLED", True) and method == "POST":
            if path in self.AUTH_PATHS:
                allowed, retry = self._check_rate_limit(f"rl:auth:{ip}", limit=12, window_sec=60)
                if not allowed:
                    resp = HttpResponse(
                        "Too many authentication attempts. Please wait a minute and try again.",
                        status=429,
                        content_type="text/plain",
                    )
                    resp["Retry-After"] = str(retry)
                    return resp
            elif path in self.EXEC_PATHS:
                allowed, retry = self._check_rate_limit(f"rl:exec:{ip}", limit=40, window_sec=60)
                if not allowed:
                    resp = JsonResponse(
                        {"ok": False, "error": f"Execution rate limit reached. Retry in {retry}s."},
                        status=429,
                    )
                    resp["Retry-After"] = str(retry)
                    return resp
            elif path.startswith("/api/"):
                allowed, retry = self._check_rate_limit(f"rl:api:{ip}", limit=90, window_sec=60)
                if not allowed:
                    resp = JsonResponse(
                        {"ok": False, "error": f"API rate limit reached. Retry in {retry}s."},
                        status=429,
                    )
                    resp["Retry-After"] = str(retry)
                    return resp

        response = self.get_response(request)

        # 3. OWASP 2026 Security Headers
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        response.setdefault(
            "Content-Security-Policy",
            (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval' 'wasm-unsafe-eval' https://cdn.tailwindcss.com https://cdn.jsdelivr.net https://unpkg.com https://cdnjs.cloudflare.com; "
                "worker-src 'self' blob: https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
                "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
                "font-src 'self' data: https://fonts.gstatic.com; "
                "img-src 'self' data: blob: https:; "
                "media-src 'self' blob: data:; "
                "connect-src 'self' https://cdn.jsdelivr.net https://unpkg.com https://cdnjs.cloudflare.com; "
                "frame-src 'self' blob: data:; "
                "frame-ancestors 'self'; "
                "object-src 'none'; "
                "base-uri 'self';"
            ),
        )
        return response
