import logging
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

application = get_wsgi_application()
app = application  # Required for @vercel/python serverless runtime

_logger = logging.getLogger("codequest.security")
_ADVISORY_LOCK_KEY = 7742026
_PORTFOLIO_GUARD_TABLES = {"core_project", "core_about"}


def init_cloud_db_if_needed():
    """
    Self-healing Cloud PostgreSQL Initializer with Advisory Lock & Portfolio Collision Guard:
    - Prioritizes CODEQUEST_DATABASE_URL (falls back to DATABASE_URL/POSTGRES_URL on cloud).
    - Refuses to migrate if Portfolio tables (core_project/core_about) exist.
    - Uses pg_try_advisory_lock(7742026) so concurrent Vercel cold boots never race.
    - Runs migrate + createcachetable django_security_cache + curate_codequest (+ seed_permanent_accounts if env set).
    """
    is_cloud = ("VERCEL" in os.environ) or ("RENDER" in os.environ) or (os.environ.get("USE_CLOUD_DB") == "1")
    db_url = os.environ.get("CODEQUEST_DATABASE_URL") or (
        (os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")) if is_cloud else None
    )
    if not db_url:
        if "VERCEL" in os.environ:
            try:
                from django.core.management import call_command
                from django.db import connection
                if "learn_lesson" not in set(connection.introspection.table_names()):
                    call_command("migrate", interactive=False)
                    call_command("curate_codequest")
            except Exception as exc:
                _logger.warning("[CodeQuest SQLite Fallback Init] %s", type(exc).__name__)
        return

    try:
        from django.core.management import call_command
        from django.db import connection

        engine = connection.settings_dict.get("ENGINE", "")
        if "postgresql" not in engine:
            return

        tables = set(connection.introspection.table_names())
        if tables & _PORTFOLIO_GUARD_TABLES:
            _logger.critical(
                "[CodeQuest DB Guard] Refusing to auto-initialize database containing Portfolio tables (%s).",
                sorted(tables & _PORTFOLIO_GUARD_TABLES),
            )
            return

        needs_schema = "learn_lesson" not in tables
        needs_cache = "django_security_cache" not in tables
        if not needs_schema and not needs_cache:
            return

        locked = False
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_try_advisory_lock(%s);", [_ADVISORY_LOCK_KEY])
                locked = bool(cursor.fetchone()[0])

            if not locked:
                return

            # Re-check after acquiring lock
            tables = set(connection.introspection.table_names())
            if "learn_lesson" not in tables:
                _logger.info("[CodeQuest Cloud Init] Empty PostgreSQL DB detected; running migrate + curate_codequest...")
                call_command("migrate", interactive=False)
                call_command("createcachetable", "django_security_cache")
                call_command("curate_codequest")
                if os.environ.get("CODEQUEST_ADMIN_PASSWORD") or os.environ.get("CODEQUEST_LEARNER_PASSWORD"):
                    call_command("seed_permanent_accounts")
                _logger.info("[CodeQuest Cloud Init] PostgreSQL initialization complete.")
            elif "django_security_cache" not in tables:
                call_command("createcachetable", "django_security_cache")
        finally:
            if locked:
                try:
                    with connection.cursor() as cursor:
                        cursor.execute("SELECT pg_advisory_unlock(%s);", [_ADVISORY_LOCK_KEY])
                except Exception:
                    pass
    except Exception as exc:
        _logger.warning("[CodeQuest Cloud Init] Notice: %s", type(exc).__name__)


# Run lightweight initial check once on worker launch
init_cloud_db_if_needed()
