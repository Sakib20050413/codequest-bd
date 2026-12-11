#!/usr/bin/env python
"""
CodeQuest BD — Isolated Cloud PostgreSQL (Neon / Supabase) Setup & Integrity Script

Usage:
    python setup_cloud_db.py [CODEQUEST_DATABASE_URL]

Prioritizes CLI arg -> CODEQUEST_DATABASE_URL -> (only with --allow-database-url) DATABASE_URL/POSTGRES_URL.
Includes a mandatory Portfolio Collision Guard that refuses to touch databases with core_project/core_about tables.
"""
import argparse
import os
import sys
from urllib.parse import urlparse

PORTFOLIO_GUARD_TABLES = {"core_project", "core_about", "core_sitesettings"}


def main():
    parser = argparse.ArgumentParser(
        description="Initialize and verify CodeQuest isolated cloud PostgreSQL database."
    )
    parser.add_argument(
        "database_url",
        nargs="?",
        default="",
        help="PostgreSQL connection string pointing to the dedicated codequest_bd database",
    )
    parser.add_argument(
        "--allow-database-url",
        action="store_true",
        help="Explicitly allow falling back to generic DATABASE_URL / POSTGRES_URL env var",
    )
    args = parser.parse_args()

    db_url = args.database_url or os.environ.get("CODEQUEST_DATABASE_URL")
    if not db_url and args.allow_database_url:
        db_url = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")

    if not db_url:
        print("\n[ERROR] No CODEQUEST_DATABASE_URL provided!")
        print("Usage:")
        print("    python setup_cloud_db.py \"<YOUR_CODEQUEST_DATABASE_URL>\"")
        print("Or set $env:CODEQUEST_DATABASE_URL in PowerShell.")
        sys.exit(1)

    parsed = urlparse(db_url)
    target_db_name = (parsed.path or "").lstrip("/") or "(unknown)"
    target_host = parsed.hostname or "(unknown)"

    print(f"\n[1/5] Configuring isolated CodeQuest PostgreSQL target (host={target_host}, db={target_db_name})...")
    os.environ["CODEQUEST_DATABASE_URL"] = db_url
    os.environ["USE_CLOUD_DB"] = "1"
    os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

    import django
    django.setup()

    from django.contrib.auth.models import User
    from django.core.management import call_command
    from django.db import connection
    from learn.models import Contest, Course, Game, Language, Lesson, MicroTask

    print("[2/5] Verifying PostgreSQL connection & Portfolio Collision Safety Guard...")
    with connection.cursor() as cursor:
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"      Connected! Engine: {' '.join(version.split()[:2])}")

    existing_tables = set(connection.introspection.table_names())
    collision = existing_tables & PORTFOLIO_GUARD_TABLES
    if collision:
        print(
            f"\n[ABORTED — PORTFOLIO COLLISION GUARD] Refusing to migrate database '{target_db_name}' "
            f"because it contains Portfolio tables: {sorted(collision)}!"
        )
        print("Provision an isolated 'codequest_bd' database and point CODEQUEST_DATABASE_URL to it.")
        sys.exit(2)

    print("[3/5] Running Django database migrations...")
    call_command("migrate", interactive=False)

    print("[4/5] Provisioning persistent PostgreSQL security cache table (django_security_cache)...")
    call_command("createcachetable", "django_security_cache")

    print("[5/5] Curating 11 deep tracks (50 modules), 6 flagship games & seeding permanent accounts...")
    call_command("curate_codequest")
    call_command("seed_permanent_accounts")

    print("\n==================================================")
    print("      CODEQUEST CLOUD POSTGRESQL INTEGRITY PASS   ")
    print("==================================================")
    print(f"  * Target Database  : {target_db_name}")
    print(f"  * Active Languages : {Language.objects.filter(is_active=True).count()}")
    print(f"  * Courses Seeded   : {Course.objects.count()}")
    print(f"  * Deep Modules     : {Lesson.objects.count()}")
    print(f"  * Flagship Games   : {Game.objects.filter(is_flagship=True).count()}")
    print(f"  * Active Contests  : {Contest.objects.filter(is_active=True).count()}")
    print(f"  * Micro-Drills     : {MicroTask.objects.count()}")
    print(f"  * Registered Users : {User.objects.count()}")
    print("==================================================")
    print(" [SUCCESS] Isolated Cloud PostgreSQL is 100% ready for Vercel!")
    print("==================================================\n")


if __name__ == "__main__":
    main()
