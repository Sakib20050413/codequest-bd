import logging
import os
import re
import time

from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponse, JsonResponse

security_logger = logging.getLogger("codequest.security")

LOCKOUT_THRESHOLD = 5
LOCKOUT_WINDOW_SEC = 900  # 15 minutes
MAX_API_BODY_BYTES = 65536  # 64 KB hard limit on /api/ bodies

PRIVATE_NO_STORE_PREFIXES = (
    "/login/",
    "/signup/",
    "/profile/",
    "/admin-panel/",
    "/cohort/",
    "/api/",
)


def get_client_ip(request):
    """
    Spoof-resistant client IP extractor:
    - On Vercel Edge, reads X-Vercel-Forwarded-For / X-Real-IP (set by edge, overwriting client spoofs).
    - Never trusts arbitrary client-forged leftmost X-Forwarded-For headers!
    - Falls back to REMOTE_ADDR when no trusted edge proxy header is present.
    """
    vercel_xff = request.META.get("HTTP_X_VERCEL_FORWARDED_FOR")
    if vercel_xff:
        parts = [p.strip() for p in vercel_xff.split(",") if p.strip()]
        if parts:
            return parts[-1]

    real_ip = (request.META.get("HTTP_X_REAL_IP") or "").strip()
    if real_ip and ("VERCEL" in os.environ or os.environ.get("TRUST_X_REAL_IP") == "1"):
        return real_ip

    try:
        trusted_proxies = int(os.environ.get("TRUSTED_PROXY_COUNT", "0"))
    except ValueError:
        trusted_proxies = 0
    if trusted_proxies > 0:
        xff = request.META.get("HTTP_X_FORWARDED_FOR", "")
        parts = [p.strip() for p in xff.split(",") if p.strip()]
        if len(parts) >= trusted_proxies:
            return parts[-trusted_proxies]

    return (request.META.get("REMOTE_ADDR") or "127.0.0.1").strip()


# Backwards-compatible internal alias
_client_ip = get_client_ip


def _sanitize_uname(username):
    clean = re.sub(r"[^a-zA-Z0-9_.-]+", "", (username or "").strip().lower())
    return clean[:64] or "_anon"


def _lock_keys(ip, username):
    u = _sanitize_uname(username)
    keys = [f"cq:fail:ip:{ip}"]
    if username and username.strip():
        keys.append(f"cq:fail:acct:{u}")
        keys.append(f"cq:fail:pair:{ip}:{u}")
    return keys


def is_login_locked(ip, username=""):
    """
    Check dual IP + per-username lockout state BEFORE running password verification
    (protects both user accounts and Argon2id CPU).
    """
    if not getattr(settings, "RATE_LIMIT_ENABLED", True):
        return False, 0

    now = int(time.time())
    u = _sanitize_uname(username)
    check_keys = [f"cq:lock:ip:{ip}"]
    if username and username.strip():
        check_keys.append(f"cq:lock:acct:{u}")
        check_keys.append(f"cq:lock:pair:{ip}:{u}")

    for k in check_keys:
        until = cache.get(k)
        if until and int(until) > now:
            return True, max(1, int(until) - now)
    return False, 0


def record_login_failure(ip, username=""):
    """
    Increment sliding-window failed-login counters for IP, username, and (IP, username).
    Locks for 15 minutes (900s) once 5 consecutive failures occur.
    """
    if not getattr(settings, "RATE_LIMIT_ENABLED", True):
        return False, 0

    now = int(time.time())
    u = _sanitize_uname(username)
    locked_now = False

    buckets = [(f"cq:fail:ip:{ip}", f"cq:lock:ip:{ip}")]
    if username and username.strip():
        buckets.append((f"cq:fail:acct:{u}", f"cq:lock:acct:{u}"))
        buckets.append((f"cq:fail:pair:{ip}:{u}", f"cq:lock:pair:{ip}:{u}"))

    for fail_key, lock_key in buckets:
        entry = cache.get(fail_key)
        if not entry or now >= entry.get("reset", 0):
            count = 1
            reset_at = now + LOCKOUT_WINDOW_SEC
        else:
            count = int(entry.get("count", 0)) + 1
            reset_at = int(entry["reset"])
        ttl = max(1, reset_at - now)
        cache.set(fail_key, {"count": count, "reset": reset_at}, timeout=ttl)

        if count >= LOCKOUT_THRESHOLD:
            cache.set(lock_key, now + LOCKOUT_WINDOW_SEC, timeout=LOCKOUT_WINDOW_SEC)
            locked_now = True

    if locked_now:
        security_logger.warning("[SEC] auth_lockout ip=%s user=%s window=%ss", ip, u, LOCKOUT_WINDOW_SEC)
        return True, LOCKOUT_WINDOW_SEC

    security_logger.info("[SEC] auth_failure ip=%s user=%s", ip, u)
    return False, 0


def clear_login_failures(ip, username=""):
    """Reset failure & lockout counters for the authenticated account/pair upon successful sign-in."""
    u = _sanitize_uname(username)
    keys = [
        f"cq:fail:ip:{ip}",
        f"cq:lock:ip:{ip}",
        f"cq:fail:acct:{u}",
        f"cq:lock:acct:{u}",
        f"cq:fail:pair:{ip}:{u}",
        f"cq:lock:pair:{ip}:{u}",
    ]
    for k in keys:
        cache.delete(k)


def _normalize_path(path):
    stripped = (path or "/").strip("/")
    return f"/{stripped}/" if stripped else "/"


class CodeQuestSecurityMiddleware:
    """
    OWASP 2026 Production Security & Anti-Brute-Force Middleware:
    1. Spoof-resistant IP + dual IP/Account lockout (5 fails -> 15 min HTTP 429 + Retry-After)
       covering /login/, /signup/, and /{ADMIN_URL}/login/.
    2. Strict per-endpoint sliding-window rate limits (/api/terminal/execute/, /api/socratic-hint/,
       /api/feedback/, general /api/*).
    3. Chunked-encoding safe 64KB body size guard on /api/ mutations.
    4. Tightened OWASP 2026 security headers, Cache-Control: no-store on private routes,
       and external CDN media-src / Three.js / CodeMirror / WASM CSP allowlist.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def _auth_paths(self):
        admin_slug = getattr(settings, "ADMIN_URL", "hidden-core-cms").strip("/")
        return {
            "/login/",
            "/signup/",
            f"/{admin_slug}/login/",
            f"/{admin_slug}/",
        }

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

    def _too_many_requests(self, message, retry_after, is_json=False):
        if is_json:
            resp = JsonResponse({"ok": False, "error": message, "retry_after": retry_after}, status=429)
        else:
            resp = HttpResponse(message, status=429, content_type="text/plain; charset=utf-8")
        resp["Retry-After"] = str(retry_after)
        return resp

    def __call__(self, request):
        norm_path = _normalize_path(request.path)
        method = request.method.upper()
        ip = get_client_ip(request)
        admin_slug = getattr(settings, "ADMIN_URL", "hidden-core-cms").strip("/")

        # 1. Chunked-safe 64KB body guard on /api/ mutations
        if method in ("POST", "PUT", "PATCH") and norm_path.startswith("/api/"):
            try:
                content_len = int(request.META.get("CONTENT_LENGTH") or 0)
            except (ValueError, TypeError):
                content_len = 0
            if content_len > MAX_API_BODY_BYTES:
                return JsonResponse({"ok": False, "error": "Payload too large (max 64KB)."}, status=413)
            try:
                body_len = len(request.body)
            except Exception:
                return JsonResponse({"ok": False, "error": "Payload too large (max 64KB)."}, status=413)
            if body_len > MAX_API_BODY_BYTES:
                return JsonResponse({"ok": False, "error": "Payload too large (max 64KB)."}, status=413)

        # 2. Dual lockout + per-endpoint sliding-window rate limits
        if getattr(settings, "RATE_LIMIT_ENABLED", True) and method in ("POST", "PUT", "PATCH", "DELETE"):
            auth_paths = self._auth_paths()
            if norm_path in auth_paths and method == "POST":
                posted_user = ""
                try:
                    posted_user = (request.POST.get("username") or "").strip()
                except Exception:
                    posted_user = ""

                # Check 5-fail/15-min lockout BEFORE reaching view or Argon2id password check
                locked, retry = is_login_locked(ip, posted_user)
                if locked:
                    security_logger.warning("[SEC] rate_limit_429_locked path=%s ip=%s", norm_path, ip)
                    return self._too_many_requests(
                        f"Too many failed authentication attempts. Account/IP locked for {retry}s.",
                        retry,
                        is_json=False,
                    )

                allowed, retry = self._check_rate_limit(f"rl:auth:{ip}", limit=10, window_sec=300)
                if not allowed:
                    security_logger.warning("[SEC] rate_limit_429_auth path=%s ip=%s", norm_path, ip)
                    return self._too_many_requests(
                        f"Too many authentication attempts. Please wait {retry}s and try again.",
                        retry,
                        is_json=False,
                    )
            elif norm_path == "/api/terminal/execute/":
                allowed, retry = self._check_rate_limit(f"rl:exec:{ip}", limit=20, window_sec=60)
                if not allowed:
                    security_logger.warning("[SEC] rate_limit_429_exec ip=%s", ip)
                    return self._too_many_requests(
                        f"Execution rate limit reached. Retry in {retry}s.", retry, is_json=True
                    )
            elif norm_path == "/api/socratic-hint/":
                allowed, retry = self._check_rate_limit(f"rl:hint:{ip}", limit=20, window_sec=60)
                if not allowed:
                    return self._too_many_requests(
                        f"Hint rate limit reached. Retry in {retry}s.", retry, is_json=True
                    )
            elif norm_path == "/api/feedback/":
                allowed, retry = self._check_rate_limit(f"rl:fb:{ip}", limit=5, window_sec=60)
                if not allowed:
                    return self._too_many_requests(
                        f"Feedback rate limit reached. Retry in {retry}s.", retry, is_json=True
                    )
            elif norm_path.startswith("/api/"):
                allowed, retry = self._check_rate_limit(f"rl:api:{ip}", limit=90, window_sec=60)
                if not allowed:
                    return self._too_many_requests(
                        f"API rate limit reached. Retry in {retry}s.", retry, is_json=True
                    )

        response = self.get_response(request)

        # 3. Tightened OWASP 2026 Security Headers
        response.setdefault("X-Content-Type-Options", "nosniff")
        response["X-Frame-Options"] = "DENY"
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()")
        response.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        response.setdefault("X-Permitted-Cross-Domain-Policies", "none")

        if not settings.DEBUG and request.is_secure():
            response.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains; preload")

        # 4. Private no-store cache headers on auth, profile, cohort, admin & API responses
        private_prefixes = PRIVATE_NO_STORE_PREFIXES + (f"/{admin_slug}/",)
        if any(norm_path.startswith(p) for p in private_prefixes):
            response["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
            response["Pragma"] = "no-cache"

        # 5. Content Security Policy (External GitHub Releases/R2 Video CDNs + 3D/WASM/CodeMirror CDNs)
        csp_parts = [
            "default-src 'self'",
            "script-src 'self' 'unsafe-inline' 'unsafe-eval' 'wasm-unsafe-eval' https://cdn.tailwindcss.com https://cdn.jsdelivr.net https://unpkg.com https://cdnjs.cloudflare.com",
            "worker-src 'self' blob: https://cdn.jsdelivr.net https://unpkg.com https://cdnjs.cloudflare.com",
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net https://unpkg.com https://cdnjs.cloudflare.com",
            "font-src 'self' data: https://fonts.gstatic.com https://cdn.jsdelivr.net",
            "img-src 'self' data: blob: https:",
            "media-src 'self' blob: data: https://github.com https://objects.githubusercontent.com https://release-assets.githubusercontent.com https://raw.githubusercontent.com https://*.r2.dev",
            "connect-src 'self' https://cdn.jsdelivr.net https://unpkg.com https://cdnjs.cloudflare.com https://github.com https://objects.githubusercontent.com https://release-assets.githubusercontent.com https://raw.githubusercontent.com https://*.r2.dev",
            "frame-src 'self' blob: data:",
            "frame-ancestors 'none'",
            "form-action 'self'",
            "object-src 'none'",
            "base-uri 'self'",
        ]
        if not settings.DEBUG:
            csp_parts.append("upgrade-insecure-requests")
        response.setdefault("Content-Security-Policy", "; ".join(csp_parts) + ";")
        return response
