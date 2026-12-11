import csv
from datetime import timedelta
import hashlib
import hmac
import json
import logging
import math
import os
import re

from django.conf import settings
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.sessions.models import Session
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.core.validators import validate_email
from django.db import connection
from django.db.models import Avg, Count, F
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .middleware import get_client_ip, is_login_locked
from .models import (
    Badge,
    Certificate,
    CodeRunHistory,
    Cohort,
    Contest,
    ContestSubmission,
    Course,
    DailyActivityLog,
    Feedback,
    Game,
    GameProgress,
    Language,
    Lesson,
    MicroTask,
    SavedSnippet,
    UserProfile,
    UserProgress,
    UserSessionAudit,
)
from .polyglot_engine import diagnose_socratic_hint, run_polyglot_code

security_logger = logging.getLogger("codequest.security")

CORE_WASM_COURSE_SLUGS = (
    "python-core",
    "javascript-core",
    "html-core",
    "css-core",
    "sql-core",
)
CORE_WASM_LANG_SLUGS = ("python", "javascript", "html", "css", "sql")
SANDBOX_COURSE_SLUGS = (
    "c-lang-core",
    "cpp-core",
    "rust-core",
    "java-core",
    "php-core",
    "bash-core",
)

FLAGSHIP_GAME_TITLES = {
    "rover-3d": "Mars Rover 3D Pathfinder",
    "drone-flight-3d": "Autonomous Drone 3D Skyway",
    "circuit-defense-2d": "Signal Tower Defense 2D",
    "flexbox-bridge-2d": "Flexbox & Grid Bridge Architect",
    "sql-detective": "SQL Crime Scene Detective",
    "codetype-velocity": "CodeType Velocity Arena",
}

LEGACY_GAME_REDIRECTS = {
    "cyber-grid-rover": "rover-3d",
    "city-builder-3d": "drone-flight-3d",
    "canvas-blaster-2d": "circuit-defense-2d",
    "api-tower-defense": "circuit-defense-2d",
    "flexbox-pond": "flexbox-bridge-2d",
    "grid-builder": "flexbox-bridge-2d",
    "code-typer": "codetype-velocity",
    "tag-match": "flexbox-bridge-2d",
    "bug-hunt": "circuit-defense-2d",
    "output-predictor": "codetype-velocity",
}

USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,30}$")
ALLOWED_AVATAR_SEEDS = {"emerald", "cobalt", "amber", "crimson", "violet", "obsidian"}
VALID_SNIPPET_LANGS = {"python", "javascript", "cpp", "c", "rust", "java", "sql", "php", "bash", "html", "css"}
DAILY_PLAYGROUND_XP_CAP = 50
DAILY_DRILL_XP_CAP = 200
CERT_COMPLETION_THRESHOLD = 0.80


def _resolve_flagship_game_for_course(course, flagship_title_map=None):
    """Map every course/language strictly to one of the 6 real Flagship Games (rust-core -> rover-3d consistently)."""
    title_map = flagship_title_map or FLAGSHIP_GAME_TITLES
    lang_slug = (course.language.slug if course.language_id else "").lower()
    course_slug = (course.slug or "").lower()

    if lang_slug in ("html", "css") or course_slug in ("html-core", "css-core"):
        g_slug = "flexbox-bridge-2d"
    elif lang_slug in ("sql", "mysql", "postgresql", "mongodb") or course_slug in ("sql-core", "mysql-core", "mongodb-core"):
        g_slug = "sql-detective"
    elif lang_slug in ("javascript", "react", "java") or course_slug in ("javascript-core", "react-core", "java-core"):
        g_slug = "circuit-defense-2d"
    elif lang_slug in ("c", "c-lang", "cpp") or course_slug in ("c-lang-core", "cpp-core"):
        g_slug = "drone-flight-3d"
    elif lang_slug in ("php", "bash") or course_slug in ("php-core", "bash-core"):
        g_slug = "codetype-velocity"
    else:
        # python-core & rust-core map consistently to Mars Rover 3D Pathfinder
        g_slug = "rover-3d"

    return g_slug, title_map.get(g_slug) or FLAGSHIP_GAME_TITLES[g_slug]


def _invalidate_leaderboard_cache():
    ver = cache.get("cq_lb_ver", 1)
    cache.set("cq_lb_ver", ver + 1, timeout=3600)


def _compute_cert_hash(cert):
    """Keyed HMAC-SHA256 verification digest preventing offline forgery."""
    payload = f"CODEQUEST-BD|{cert.credential_id}|{cert.student_name}|{cert.track_slug}|{cert.mastery_score}"
    signing_key = getattr(settings, "CERT_SIGNING_SECRET", settings.SECRET_KEY).encode("utf-8")
    return hmac.new(signing_key, payload.encode("utf-8"), hashlib.sha256).hexdigest()[:24].upper()


def _safe_next_url(request, fallback="/courses/"):
    raw = (request.GET.get("next") or request.POST.get("next") or "").strip()
    if raw and url_has_allowed_host_and_scheme(
        url=raw,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return raw
    return fallback


def _record_run_history(user, source, language, engine, code, ok, exec_ms):
    """Persist execution run history for authenticated users, bounded to the 100 latest runs."""
    if not user or not user.is_authenticated:
        return
    try:
        CodeRunHistory.objects.create(
            user=user,
            source=source,
            language=(language or "python")[:24],
            engine=(engine or "")[:80],
            code_excerpt=(code or "")[:2000],
            ok=bool(ok),
            execution_time_ms=max(0, int(exec_ms or 0)),
        )
        old_ids = list(
            CodeRunHistory.objects.filter(user=user)
            .order_by("-created_at", "-id")
            .values_list("id", flat=True)[100:]
        )
        if old_ids:
            CodeRunHistory.objects.filter(id__in=old_ids).delete()
    except Exception:
        pass


def _evaluate_lesson_tests(code, server_stdout, tests_json, exec_ok, client_stdout="", is_real_compiler=True):
    """Server-side verification of lesson tests_json (`code_contains` & `output_contains`)."""
    if not code or not exec_ok:
        return False, []

    checks = tests_json if isinstance(tests_json, list) else []
    if not checks:
        return True, [{"desc": "Runtime executed cleanly", "passed": True}]

    results = []
    haystack_out = server_stdout or ""
    if not is_real_compiler and client_stdout:
        # For client-only WASM/Worker JS fallback when server is structural-only, still require all code_contains
        haystack_out = f"{haystack_out}\n{client_stdout}"

    for chk in checks:
        if not isinstance(chk, dict):
            continue
        ctype = (chk.get("type") or "").strip().lower()
        expected = str(chk.get("expected") or "")
        desc = chk.get("desc") or "Check"
        if ctype == "code_contains":
            passed = expected in code
        elif ctype == "output_contains":
            passed = expected in haystack_out or expected.lower() in haystack_out.lower()
        else:
            passed = bool(exec_ok)
        results.append({"id": chk.get("id", ""), "desc": desc, "passed": passed})

    all_passed = bool(results) and all(r["passed"] for r in results)
    return all_passed, results


def _verify_test_cases_output(code, stdout, test_cases, language="python", exec_ok=True):
    """Verify real stdout (or structural CSS/HTML output) against every expected case in test_cases_json."""
    if not exec_ok or not (code or "").strip():
        return False, []

    cases = test_cases if isinstance(test_cases, list) else []
    expected_items = [c for c in cases if isinstance(c, dict) and c.get("expected")]
    if not expected_items:
        return bool(exec_ok and len(code.strip()) >= 8), []

    lang = (language or "python").lower().strip()
    out_text = (stdout or "").strip()
    search_space = f"{out_text}\n{code}" if lang in ("css", "html", "web") else out_text

    verdicts = []
    for idx, tc in enumerate(expected_items, start=1):
        exp = str(tc.get("expected")).strip()
        matched = (exp in search_space) or (exp.lower() in search_space.lower())
        verdicts.append({
            "case": tc.get("name") or tc.get("input") or f"Case {idx}",
            "expected": exp,
            "passed": matched,
        })
    return all(v["passed"] for v in verdicts), verdicts


def custom_admin_404(request):
    """Strictly return 404 on decoy /admin/ and audit-log scanner probes."""
    security_logger.warning("[SEC] decoy_admin_probe ip=%s path=%s", get_client_ip(request), request.path)
    raise Http404("Not found.")


@ensure_csrf_cookie
def landing(request):
    """Public open overview — zero login wall. Clear value prop, 11 tracks, 6 flagship games & explainer video."""
    all_courses = list(
        Course.objects.select_related("language")
        .annotate(num_lessons=Count("lessons"))
        .order_by("order")
    )
    courses = all_courses[:11]
    core_courses = [c for c in all_courses if c.slug in CORE_WASM_COURSE_SLUGS]
    sandbox_courses = [c for c in all_courses if c.slug in SANDBOX_COURSE_SLUGS]
    flagship_games = list(Game.objects.filter(is_flagship=True).order_by("order")[:6])
    total_courses = Course.objects.count()
    total_lessons = Lesson.objects.count()
    total_languages = Language.objects.filter(is_active=True).count()

    return render(
        request,
        "learn/landing.html",
        {
            "featured_courses": courses,
            "core_courses": core_courses,
            "sandbox_courses": sandbox_courses,
            "flagship_games": flagship_games,
            "total_courses": total_courses,
            "total_lessons": total_lessons,
            "total_languages": total_languages,
            "total_flagship_levels": sum(g.total_levels for g in flagship_games),
        },
    )


@ensure_csrf_cookie
def catalogue(request):
    """Clean 11-Track Course Catalog with 10-15 min modules, category filter & real user progress."""
    languages = list(Language.objects.filter(is_active=True).prefetch_related("courses__lessons").order_by("order"))
    completed_ids = set()
    active_course = None
    continue_lesson = None
    profile = None

    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        completed_ids = set(
            UserProgress.objects.filter(user=request.user, status="COMPLETED").values_list("lesson_id", flat=True)
        )
        last_prog = (
            UserProgress.objects.filter(user=request.user)
            .select_related("lesson__course")
            .order_by("-id")
            .first()
        )
        if last_prog:
            active_course = last_prog.lesson.course
            continue_lesson = last_prog.lesson

    flagship_title_map = dict(Game.objects.filter(is_flagship=True).values_list("slug", "title"))
    courses = []
    for lang in languages:
        for c in lang.courses.all():
            les_list = list(c.lessons.all())
            total_l = len(les_list)
            done_l = sum(1 for l in les_list if l.id in completed_ids)
            c.user_completed = done_l
            c.user_total = total_l
            c.user_pct = int(round((done_l / total_l) * 100)) if total_l else 0
            c.first_lesson = les_list[0] if les_list else None
            slug = lang.slug.lower()
            c.is_wasm_core = (slug in CORE_WASM_LANG_SLUGS) or (c.slug in CORE_WASM_COURSE_SLUGS)
            g_slug, g_title = _resolve_flagship_game_for_course(c, flagship_title_map)
            c.linked_game_slug = g_slug
            c.linked_game_title = g_title
            if slug in ("html", "css", "javascript", "react"):
                c.filter_cat = "frontend"
            elif slug in ("sql", "mysql", "postgresql", "mongodb"):
                c.filter_cat = "database"
            elif slug in ("c", "c-lang", "cpp", "rust", "bash"):
                c.filter_cat = "systems"
            else:
                c.filter_cat = "backend"
            courses.append(c)

    if not continue_lesson and courses and courses[0].first_lesson:
        active_course = courses[0]
        continue_lesson = courses[0].first_lesson

    return render(
        request,
        "learn/catalogue.html",
        {
            "languages": languages,
            "courses": courses,
            "profile": profile,
            "active_course": active_course,
            "continue_lesson": continue_lesson,
            "completed_lesson_ids": completed_ids,
        },
    )


@ensure_csrf_cookie
def course_detail(request, course_slug):
    """Public course overview & syllabus with embedded short explainer video + 10-15 min module roadmap."""
    course = Course.objects.select_related("language").prefetch_related("lessons").filter(slug=course_slug).first()
    if not course:
        clean = course_slug.replace("-foundations", "").replace("-basics", "").replace("-core", "")
        course = Course.objects.select_related("language").prefetch_related("lessons").filter(slug__icontains=clean).first()
        if course:
            return redirect("course_detail", course_slug=course.slug)
        return redirect("catalogue")

    lessons = list(course.lessons.all().order_by("order", "id"))
    completed_ids = set()
    if request.user.is_authenticated:
        completed_ids = set(
            UserProgress.objects.filter(
                user=request.user, lesson__course=course, status="COMPLETED"
            ).values_list("lesson_id", flat=True)
        )

    g_slug, _ = _resolve_flagship_game_for_course(course)
    linked_game = Game.objects.filter(slug=g_slug, is_flagship=True).first()
    if not linked_game and lessons and lessons[0].full_syntax_game_slug:
        linked_game = Game.objects.filter(slug=lessons[0].full_syntax_game_slug, is_flagship=True).first()
    if not linked_game:
        linked_game = Game.objects.filter(is_flagship=True).first()

    total_lessons = len(lessons)
    done_count = len(completed_ids)
    progress_pct = int(round((done_count / total_lessons) * 100)) if total_lessons else 0

    return render(
        request,
        "learn/course_detail.html",
        {
            "course": course,
            "lessons": lessons,
            "completed_ids": completed_ids,
            "linked_game": linked_game,
            "progress_pct": progress_pct,
            "done_count": done_count,
            "total_lessons": total_lessons,
        },
    )


@ensure_csrf_cookie
def lesson_detail(request, course_slug, lesson_slug):
    """
    10-15 min Interactive Lesson Studio:
    - Lesson 1 is open as a free public preview.
    - Full class progression (Lesson 2+) & XP saving unlocks cleanly upon login.
    """
    course = Course.objects.select_related("language").filter(slug=course_slug).first()
    if not course:
        clean_c = course_slug.replace("-foundations", "").replace("-basics", "").replace("-core", "")
        course = Course.objects.select_related("language").filter(slug__icontains=clean_c).first()
    if not course:
        return redirect("catalogue")

    lesson = Lesson.objects.select_related("course").filter(course=course, slug=lesson_slug).first()
    if not lesson:
        clean_slug = lesson_slug
        for p in (f"{course.slug}-", f"{course.language.slug}-", "html-", "css-", "js-", "python-", "sql-", "c-", "java-", "php-", "bash-"):
            if clean_slug.startswith(p):
                clean_slug = clean_slug[len(p):]
                break
        lesson = (
            Lesson.objects.select_related("course").filter(course=course, slug=clean_slug).first()
            or Lesson.objects.select_related("course").filter(course=course, slug__icontains=clean_slug).first()
            or course.lessons.first()
        )
        if lesson:
            return redirect("lesson_detail", course_slug=course.slug, lesson_slug=lesson.slug)
        return redirect("course_detail", course_slug=course.slug)

    all_lessons = list(course.lessons.all().order_by("order", "id"))
    curr_idx = next((i for i, l in enumerate(all_lessons) if l.id == lesson.id), 0)
    prev_lesson = all_lessons[curr_idx - 1] if curr_idx > 0 else None
    next_lesson = all_lessons[curr_idx + 1] if curr_idx < len(all_lessons) - 1 else None

    completed_ids = set()
    is_locked_for_guest = (not request.user.is_authenticated) and (lesson.order > 1)

    if request.user.is_authenticated:
        UserProgress.objects.get_or_create(
            user=request.user,
            lesson=lesson,
            defaults={"status": "IN_PROGRESS", "attempts": 1},
        )
        completed_ids = set(
            UserProgress.objects.filter(
                user=request.user, lesson__course=course, status="COMPLETED"
            ).values_list("lesson_id", flat=True)
        )

    linked_game = None
    if lesson.full_syntax_game_slug:
        linked_game = Game.objects.filter(slug=lesson.full_syntax_game_slug, is_flagship=True).first()
    if not linked_game:
        g_slug, _ = _resolve_flagship_game_for_course(course)
        linked_game = Game.objects.filter(slug=g_slug, is_flagship=True).first() or Game.objects.filter(is_flagship=True).first()

    return render(
        request,
        "learn/lesson_detail.html",
        {
            "course": course,
            "lesson": lesson,
            "prev_lesson": prev_lesson,
            "next_lesson": next_lesson,
            "all_lessons": all_lessons,
            "completed_ids": completed_ids,
            "linked_game": linked_game,
            "is_locked_for_guest": is_locked_for_guest,
            "tests_data": lesson.tests_json or [],
            "hints_data": lesson.hints_json or [],
            "tests_json_str": json.dumps(lesson.tests_json or []),
            "hints_json_str": json.dumps(lesson.hints_json or []),
        },
    )


@require_POST
def api_check_lesson(request, lesson_id):
    """Server-verified lesson checker: NEVER defaults passed=True on empty code, enforces Module 2+ auth."""
    lesson = get_object_or_404(Lesson.objects.select_related("course__language"), pk=lesson_id)
    if lesson.order > 1 and not request.user.is_authenticated:
        return JsonResponse(
            {"ok": False, "passed": False, "error": "Sign in to submit Module 2+ solutions.", "requires_login_to_save": True},
            status=401,
        )

    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "passed": False, "error": "Invalid JSON payload."}, status=400)

    code = (data.get("code") or "").strip()
    if not code:
        return JsonResponse(
            {
                "ok": True,
                "passed": False,
                "xp_awarded": 0,
                "total_xp": 0,
                "streak": 0,
                "error": "Code cannot be empty.",
                "requires_login_to_save": not request.user.is_authenticated,
                "stdout": "",
            }
        )

    lang_slug = lesson.course.language.slug if lesson.course and lesson.course.language else "python"
    client_stdout = str(data.get("stdout") or "")[:4000]
    exec_result = run_polyglot_code(lang_slug, code)

    passed, check_results = _evaluate_lesson_tests(
        code=code,
        server_stdout=exec_result.get("stdout", ""),
        tests_json=lesson.tests_json,
        exec_ok=bool(exec_result.get("ok")),
        client_stdout=client_stdout,
        is_real_compiler=bool(exec_result.get("real_compiler")),
    )

    if request.user.is_authenticated:
        _record_run_history(
            user=request.user,
            source="LESSON",
            language=lang_slug,
            engine=exec_result.get("engine", ""),
            code=code,
            ok=passed,
            exec_ms=exec_result.get("execution_time_ms", 0),
        )

    xp_awarded = 0
    total_xp = 0
    streak = 0
    new_badge = None
    requires_login = not request.user.is_authenticated

    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        prog, created = UserProgress.objects.get_or_create(
            user=request.user,
            lesson=lesson,
            defaults={
                "status": "COMPLETED" if passed else "IN_PROGRESS",
                "completed_at": timezone.now() if passed else None,
                "best_score": 100 if passed else 0,
                "attempts": 1,
            },
        )
        if not created:
            UserProgress.objects.filter(pk=prog.pk).update(attempts=F("attempts") + 1)

        if passed:
            already_done = (not created) and (prog.status == "COMPLETED")
            if not already_done:
                prog.status = "COMPLETED"
                prog.completed_at = timezone.now()
                prog.best_score = max(prog.best_score, 100)
                prog.save(update_fields=["status", "completed_at", "best_score"])
                UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + lesson.xp)
                profile.refresh_from_db()
                profile.record_activity(
                    xp_delta=lesson.xp,
                    minutes_delta=max(3, lesson.est_minutes),
                    module_completed=True,
                )
                xp_awarded = lesson.xp
                _invalidate_leaderboard_cache()
            else:
                xp_awarded = 0

        profile.refresh_from_db()
        total_xp = profile.xp
        streak = max(1, profile.streak)

        if passed and profile.xp >= 100:
            badge = Badge.objects.filter(slug="first-code").first()
            if badge and not badge.earned_by.filter(id=request.user.id).exists():
                badge.earned_by.add(request.user)
                new_badge = badge.name

    return JsonResponse({
        "ok": True,
        "passed": passed,
        "checks": check_results,
        "xp_awarded": xp_awarded,
        "total_xp": total_xp,
        "streak": streak,
        "new_badge": new_badge,
        "requires_login_to_save": requires_login,
        "stdout": exec_result.get("stdout", ""),
    })


@require_POST
def api_sync_guest_progress(request):
    """Restricted guest sync: allows syncing ONLY free Module 1 previews (max 15 IDs), zero raw exception leakage."""
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "error": "Authentication required."}, status=401)
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
        completed_ids = data.get("completed_ids", [])
        if not isinstance(completed_ids, list):
            return JsonResponse({"ok": False, "error": "Invalid sync payload."}, status=400)

        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        synced = 0
        total_xp_added = 0
        for lid in completed_ids[:15]:
            try:
                lid_int = int(lid)
            except (TypeError, ValueError):
                continue
            # Strictly allow Module 1 guest preview lessons only
            lesson = Lesson.objects.filter(pk=lid_int, order=1).first()
            if not lesson:
                continue
            _, created = UserProgress.objects.get_or_create(
                user=request.user,
                lesson=lesson,
                defaults={"status": "COMPLETED", "best_score": 100, "completed_at": timezone.now()},
            )
            if created:
                UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + lesson.xp)
                total_xp_added += lesson.xp
                synced += 1

        profile.refresh_from_db()
        if synced:
            profile.record_activity(xp_delta=total_xp_added, minutes_delta=synced * 5, module_completed=True)
            _invalidate_leaderboard_cache()
        return JsonResponse({"ok": True, "synced_count": synced, "total_xp": profile.xp})
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid sync payload."}, status=400)


@ensure_csrf_cookie
def playground(request):
    """10-Language Polyglot Browser Playground with optional shared/saved snippet loader (?snippet=<token>)."""
    lang_param = request.GET.get("lang", "python").lower().strip()
    valid_langs = ["python", "javascript", "cpp", "c", "rust", "java", "sql", "php", "bash", "html"]
    initial_lang = lang_param if lang_param in valid_langs else "python"
    loaded_snippet = None

    token = (request.GET.get("snippet") or "").strip()
    if token:
        snip = SavedSnippet.objects.filter(share_token=token).first()
        if snip and (snip.is_public or (request.user.is_authenticated and snip.user_id == request.user.id)):
            loaded_snippet = snip
            if snip.language in valid_langs:
                initial_lang = snip.language

    return render(
        request,
        "learn/playground.html",
        {"initial_lang": initial_lang, "loaded_snippet": loaded_snippet},
    )


@ensure_csrf_cookie
def games_hub(request):
    """Curated Gaming Arena showcasing the 6 flagship anti-blocky 2D/3D multi-level studios (36 levels total)."""
    flagship_games = list(Game.objects.filter(is_flagship=True).order_by("order"))
    cleared_by_game = {}
    if request.user.is_authenticated:
        for gp in GameProgress.objects.filter(user=request.user):
            cleared_by_game[gp.game_id] = cleared_by_game.get(gp.game_id, 0) + 1
    for g in flagship_games:
        g.user_cleared_levels = cleared_by_game.get(g.id, 0)
        g.user_progress_pct = int(round((g.user_cleared_levels / max(1, g.total_levels)) * 100))

    return render(
        request,
        "games/hub.html",
        {
            "games": flagship_games,
            "total_games_count": len(flagship_games),
            "total_levels": sum(g.total_levels for g in flagship_games),
        },
    )


@ensure_csrf_cookie
def game_play(request, game_slug):
    """Dedicated Anti-Blocky 2D/3D Multi-Level Game Studio."""
    if game_slug in LEGACY_GAME_REDIRECTS:
        return redirect("game_play", game_slug=LEGACY_GAME_REDIRECTS[game_slug])

    game = Game.objects.filter(slug=game_slug).first()
    if not game:
        game = Game.objects.filter(is_flagship=True).first()
        if game:
            return redirect("game_play", game_slug=game.slug)
        raise Http404("Game not found")

    all_flagship = list(Game.objects.filter(is_flagship=True).order_by("order"))
    cleared_levels = []
    if request.user.is_authenticated:
        cleared_levels = list(
            GameProgress.objects.filter(user=request.user, game=game).values_list("level_number", flat=True)
        )
    template_name = "games/rover_3d.html" if game.engine_type in ("rover_3d", "drone_3d") else "games/arcade_player.html"
    return render(
        request,
        template_name,
        {
            "game": game,
            "all_games": all_flagship,
            "cleared_levels": cleared_levels,
        },
    )


@require_POST
def api_record_game_score(request, game_slug):
    """Server-deduplicated Game Level XP handler: awards XP ONLY once per (user, game, level_number)."""
    game = Game.objects.filter(slug=game_slug).first() or Game.objects.filter(is_flagship=True).first()
    if not game:
        return JsonResponse({"ok": False, "error": "Game not found"}, status=404)

    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        data = {}

    try:
        level_number = int(data.get("level", data.get("level_number", 1)))
    except (TypeError, ValueError):
        level_number = 1
    level_number = max(1, min(game.total_levels or 6, level_number))

    try:
        stars = max(1, min(3, int(data.get("stars", 3))))
    except (TypeError, ValueError):
        stars = 3

    try:
        best_metric = max(0, int(data.get("best_steps_or_wpm", data.get("score", 0))))
    except (TypeError, ValueError):
        best_metric = 0

    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        gp, created = GameProgress.objects.get_or_create(
            user=request.user,
            game=game,
            level_number=level_number,
            defaults={
                "stars": stars,
                "best_steps_or_wpm": best_metric,
                "xp_awarded": game.xp_per_win,
            },
        )
        if created:
            xp_earned = game.xp_per_win
            UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + xp_earned)
            profile.refresh_from_db()
            profile.record_activity(xp_delta=xp_earned, minutes_delta=5, game_cleared=True)
            _invalidate_leaderboard_cache()
        else:
            xp_earned = 0
            changed = []
            if stars > gp.stars:
                gp.stars = stars
                changed.append("stars")
            if best_metric > 0 and (gp.best_steps_or_wpm == 0 or best_metric > gp.best_steps_or_wpm):
                gp.best_steps_or_wpm = best_metric
                changed.append("best_steps_or_wpm")
            if changed:
                gp.save(update_fields=changed)

        return JsonResponse({
            "ok": True,
            "level_number": level_number,
            "stars": gp.stars,
            "already_cleared": not created,
            "xp_earned": xp_earned,
            "total_xp": profile.xp,
            "streak": max(1, profile.streak),
            "game_title": game.title,
            "saved": True,
        })

    return JsonResponse({
        "ok": True,
        "level_number": level_number,
        "stars": stars,
        "already_cleared": False,
        "xp_earned": game.xp_per_win,
        "total_xp": 0,
        "streak": 0,
        "game_title": game.title,
        "saved": False,
        "requires_login_to_save": True,
    })


def _get_paginated_leaderboard(batch_filter="", page_num=1):
    """Optimized indexed + cached leaderboard query (O(log N) via profile_leaderboard_idx)."""
    page_num = max(1, min(200, int(page_num or 1)))
    ver = cache.get("cq_lb_ver", 1)
    safe_batch = re.sub(r"[^a-zA-Z0-9_-]+", "_", batch_filter.strip().lower()).strip("_") or "all"
    cache_key = f"cq_lb_v{ver}_{safe_batch}_p{page_num}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    qs = UserProfile.objects.select_related("user").order_by("-xp", "-streak", "id")
    if batch_filter:
        qs = qs.filter(university_batch__iexact=batch_filter)

    paginator = Paginator(qs, 15)
    page_obj = paginator.get_page(page_num)
    start_rank = (page_obj.number - 1) * 15
    rows = []
    for idx, prof in enumerate(page_obj.object_list, start=1):
        rows.append({
            "rank": start_rank + idx,
            "username": prof.user.username,
            "display_name": prof.display_name or prof.user.get_full_name() or prof.user.username,
            "batch": prof.university_batch or "Open Learner",
            "xp": prof.xp,
            "streak": max(1, prof.streak),
        })

    result = {
        "rows": rows,
        "page": page_obj.number,
        "num_pages": paginator.num_pages,
        "total_learners": paginator.count,
        "has_next": page_obj.has_next(),
        "has_prev": page_obj.has_previous(),
    }
    cache.set(cache_key, result, timeout=30)
    return result


CURATED_MICRO_DRILLS = [
    {
        "id": "drill-py-loop",
        "title": "Array Sum & Even Filter",
        "language": "python",
        "task_type": "Core Syntax",
        "xp_reward": 30,
        "instructions": "Sum all even integers in `nums = [4, 7, 12, 9, 16]` and print the total (32).",
        "starter_code": "nums = [4, 7, 12, 9, 16]\n# TODO: Sum only even numbers in nums and print the result\ntotal = 0\nprint(total)",
        "test_cases": [
            {"label": "Normal", "desc": "Handles mixed odd/even list -> 32", "expected": "32"},
            {"label": "Edge", "desc": "Returns 0 when no even numbers exist"},
            {"label": "Stress", "desc": "Runs in O(N) time under 2.0s"},
        ],
    },
    {
        "id": "drill-cpp-fastio",
        "title": "C++20 Vector Prefix Sum",
        "language": "cpp",
        "task_type": "Edge-Case Opt",
        "xp_reward": 40,
        "instructions": "Compute cumulative sum of `[3, 5, 2, 8]` using a C++ loop and print `18` via `std::cout`.",
        "starter_code": '#include <iostream>\nint main() {\n    int arr[] = {3, 5, 2, 8};\n    int sum = 0;\n    // TODO: Accumulate arr[0..3] into sum\n    std::cout << sum << "\\n";\n    return 0;\n}',
        "test_cases": [
            {"label": "Normal", "desc": "Outputs total sum 18", "expected": "18"},
            {"label": "Edge", "desc": "Handles single-element or zero values"},
            {"label": "Stress", "desc": "Zero heap allocations (O(1) memory)"},
        ],
    },
    {
        "id": "drill-sql-audit",
        "title": "SQL Vault Breach Audit",
        "language": "sql",
        "task_type": "Mini Boss",
        "xp_reward": 50,
        "instructions": "Query `access_logs` to list `suspect_name`, `room`, and `entry_hour` where `cleared = 0`.",
        "starter_code": "-- TODO: Filter access_logs WHERE cleared = 0 ORDER BY entry_hour\nSELECT suspect_name, room FROM access_logs LIMIT 1;",
        "test_cases": [
            {"label": "Normal", "desc": "Filters uncleared entries only", "expected": "Kamrul Hasan"},
            {"label": "Edge", "desc": "Orders chronologically by entry_hour"},
            {"label": "Stress", "desc": "Returns structured rows without full scan crash"},
        ],
    },
]


@ensure_csrf_cookie
def contests_view(request):
    """Optimized Indexed & Paginated Global/Batch Leaderboard + Active Coding Challenges."""
    batch = request.GET.get("batch", "").strip()
    try:
        page_num = max(1, min(200, int(request.GET.get("page", "1"))))
    except ValueError:
        page_num = 1

    lb_data = _get_paginated_leaderboard(batch_filter=batch, page_num=page_num)
    if page_num == 1:
        top_three = lb_data["rows"][:3]
        rest_leaderboard = lb_data["rows"][3:]
    else:
        top_three = _get_paginated_leaderboard(batch_filter=batch, page_num=1)["rows"][:3]
        rest_leaderboard = lb_data["rows"]

    batches = list(
        UserProfile.objects.exclude(university_batch="")
        .values_list("university_batch", flat=True)
        .distinct()
        .order_by("university_batch")[:12]
    )
    active_contests = list(Contest.objects.filter(is_active=True)[:6])

    db_tasks = list(
        MicroTask.objects.select_related("lesson__course__language")
        .order_by("task_number", "id")[:6]
    )
    micro_drills = []
    for mt in db_tasks:
        lang_slug = (
            mt.lesson.course.language.slug
            if mt.lesson_id and mt.lesson.course_id and mt.lesson.course.language_id
            else "python"
        )
        tcs = mt.test_cases_json if isinstance(mt.test_cases_json, list) and len(mt.test_cases_json) >= 1 else [
            {"label": "Normal", "desc": "Core expected output check"},
            {"label": "Edge", "desc": "Boundary / empty input validation"},
            {"label": "Stress", "desc": "Executes cleanly within timeout budget"},
        ]
        micro_drills.append({
            "id": mt.id,
            "title": mt.title,
            "language": lang_slug,
            "task_type": mt.get_task_type_display(),
            "xp_reward": mt.xp_reward,
            "instructions": mt.instructions,
            "starter_code": mt.starter_code,
            "test_cases": tcs[:3],
        })
    for fallback_drill in CURATED_MICRO_DRILLS:
        if len(micro_drills) >= 3:
            break
        micro_drills.append(fallback_drill)

    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        user_rank = UserProfile.objects.filter(xp__gt=profile.xp).count() + 1
        solved_count = UserProgress.objects.filter(user=request.user, status="COMPLETED").count()
        user_rank_info = {
            "authenticated": True,
            "rank": user_rank,
            "display_name": profile.display_name or request.user.get_full_name() or request.user.username,
            "batch": profile.university_batch or "Open Learner",
            "xp": profile.xp,
            "streak": max(1, profile.streak),
            "solved_count": solved_count,
        }
    else:
        user_rank_info = {
            "authenticated": False,
            "rank": "—",
            "display_name": "Guest Challenger",
            "batch": "Preview Mode",
            "xp": 0,
            "streak": 0,
            "solved_count": 0,
        }

    return render(
        request,
        "learn/contests.html",
        {
            "leaderboard": lb_data["rows"],
            "top_three": top_three,
            "rest_leaderboard": rest_leaderboard,
            "lb_meta": lb_data,
            "batches": batches,
            "selected_batch": batch,
            "active_contests": active_contests,
            "micro_drills": micro_drills,
            "micro_drills_json": json.dumps(micro_drills),
            "user_rank_info": user_rank_info,
        },
    )


def api_leaderboard(request):
    batch = request.GET.get("batch", "").strip()
    try:
        page_num = max(1, min(200, int(request.GET.get("page", "1"))))
    except ValueError:
        page_num = 1
    data = _get_paginated_leaderboard(batch_filter=batch, page_num=page_num)
    return JsonResponse({"ok": True, **data})


@ensure_csrf_cookie
def contest_detail_view(request, contest_slug):
    contest = get_object_or_404(Contest, slug=contest_slug)
    submissions = contest.submissions.order_by("-score", "execution_time_ms")[:10]
    return render(request, "learn/contest_detail.html", {"contest": contest, "submissions": submissions})


@require_POST
def api_submit_contest(request, contest_slug):
    """Real test-case verifying contest judge with one-time per-contest XP deduplication."""
    contest = Contest.objects.filter(slug=contest_slug).first() or Contest.objects.first()
    if not contest:
        return JsonResponse({"ok": False, "error": "Contest not found"}, status=404)
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid submission payload."}, status=400)

    user_code = (data.get("code") or "").strip()
    if len(user_code) < 8:
        return JsonResponse(
            {"ok": True, "status": "FAILED", "score": 0, "xp_awarded": 0, "stdout": "Write a complete solution before submitting."}
        )

    lang_slug = contest.language_slug or "python"
    exec_res = run_polyglot_code(lang_slug, user_code)
    passed, verdicts = _verify_test_cases_output(
        code=user_code,
        stdout=exec_res.get("stdout", ""),
        test_cases=contest.test_cases_json,
        language=lang_slug,
        exec_ok=bool(exec_res.get("ok")),
    )
    if verdicts:
        passed_cnt = sum(1 for v in verdicts if v["passed"])
        score = int(round((passed_cnt / len(verdicts)) * 100)) if exec_res.get("ok") else 0
    else:
        score = 100 if passed else 0
    exec_ms = max(1, int(exec_res.get("execution_time_ms", 12)))

    if not request.user.is_authenticated:
        return JsonResponse({
            "ok": True,
            "status": "PASSED" if passed else "FAILED",
            "score": score,
            "verdicts": verdicts,
            "execution_time_ms": exec_ms,
            "stdout": exec_res.get("stdout", ""),
            "requires_login_to_save": True,
            "message": "Code tested! Sign in to submit your verified score to the official leaderboard.",
        })

    _record_run_history(
        user=request.user,
        source="CONTEST",
        language=lang_slug,
        engine=exec_res.get("engine", ""),
        code=user_code,
        ok=passed,
        exec_ms=exec_ms,
    )

    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    already_won = ContestSubmission.objects.filter(contest=contest, user=request.user, score=100).exists()

    sub = ContestSubmission.objects.create(
        contest=contest,
        user=request.user,
        username=request.user.username,
        university_batch=profile.university_batch or "BAIUST CSE",
        score=score,
        execution_time_ms=exec_ms,
        rank=1,
    )

    xp_awarded = 0
    if passed and not already_won:
        xp_awarded = contest.xp_reward
        UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + xp_awarded)
        profile.refresh_from_db()
        profile.record_activity(xp_delta=xp_awarded, minutes_delta=15)
        _invalidate_leaderboard_cache()

    return JsonResponse({
        "ok": True,
        "status": "PASSED" if passed else ("PARTIAL" if score > 0 else "FAILED"),
        "score": score,
        "verdicts": verdicts,
        "execution_time_ms": exec_ms,
        "xp_awarded": xp_awarded,
        "already_awarded": already_won,
        "total_xp": profile.xp,
        "submission_id": sub.id,
        "stdout": exec_res.get("stdout", ""),
        "message": (
            f"All test cases verified: {score}/100 in {exec_ms}ms (+{xp_awarded} XP)!"
            if passed
            else f"Verification incomplete ({score}/100). Check expected test outputs."
        ),
    })


@ensure_csrf_cookie
def certificates_hub_view(request):
    courses = list(Course.objects.select_related("language").annotate(num_lessons=Count("lessons")).order_by("order"))
    profile = None
    user_certs = []
    completed_ids = set()

    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        user_certs = list(Certificate.objects.filter(user=request.user).order_by("-issued_at"))
        completed_ids = set(
            UserProgress.objects.filter(user=request.user, status="COMPLETED").values_list("lesson_id", flat=True)
        )

    course_progress = []
    for c in courses:
        les_ids = list(c.lessons.values_list("id", flat=True))
        total_l = len(les_ids)
        done_l = sum(1 for lid in les_ids if lid in completed_ids)
        pct = int(round((done_l / total_l) * 100)) if total_l else 0
        course_progress.append({
            "course": c,
            "done": done_l,
            "total": total_l,
            "pct": pct,
            "eligible": pct >= int(CERT_COMPLETION_THRESHOLD * 100),
        })

    return render(
        request,
        "learn/certificates.html",
        {
            "profile": profile,
            "courses": courses,
            "course_progress": course_progress,
            "user_certs": user_certs,
            "completed_count": len(completed_ids),
        },
    )


@ensure_csrf_cookie
def verify_certificate_view(request, credential_id):
    cert = Certificate.objects.filter(credential_id=credential_id).first()
    if not cert:
        raise Http404("Certificate credential ID not found in verification ledger.")
    cert_hash = _compute_cert_hash(cert)
    base_url = getattr(settings, "SITE_BASE_URL", "https://codequest-bd.vercel.app").rstrip("/")
    verify_full_url = f"{base_url}/verify/{cert.credential_id}/"
    return render(
        request,
        "learn/verify_cert.html",
        {
            "cert": cert,
            "cert_hash": cert_hash,
            "verify_full_url": verify_full_url,
        },
    )


@require_POST
def api_claim_certificate(request):
    """
    Gated Diploma Engine:
    - Requires >= 80% real completion of the target course (staff bypass permitted for QA only).
    - Computes real mastery_score from actual completed UserProgress rows.
    - Signs verification hash with keyed HMAC-SHA256 & collision-free credential ID.
    """
    if not request.user.is_authenticated:
        return JsonResponse(
            {"ok": False, "success": False, "error": "Please sign in to issue a verified personal diploma."},
            status=401,
        )
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "success": False, "error": "Invalid request payload."}, status=400)

    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    course_id = data.get("course_id")
    track_slug = (data.get("track_slug") or "python-core").strip()

    course = (
        Course.objects.filter(pk=course_id).first()
        if course_id
        else Course.objects.filter(slug=track_slug).first() or Course.objects.filter(slug__icontains=track_slug).first()
    )
    if not course:
        return JsonResponse({"ok": False, "success": False, "error": "Course track not found."}, status=404)

    lesson_ids = list(course.lessons.values_list("id", flat=True))
    total_l = len(lesson_ids)
    completed_qs = UserProgress.objects.filter(
        user=request.user, lesson_id__in=lesson_ids, status="COMPLETED"
    )
    done_l = completed_qs.count()
    ratio = (done_l / total_l) if total_l > 0 else 0.0
    pct = int(round(ratio * 100))

    if not request.user.is_staff and (total_l == 0 or ratio < CERT_COMPLETION_THRESHOLD):
        return JsonResponse(
            {
                "ok": False,
                "success": False,
                "error": f"Complete at least 80% of '{course.title}' ({done_l}/{total_l} modules done, {pct}%) to unlock your verified diploma.",
                "completion_pct": pct,
                "done": done_l,
                "total": total_l,
            },
            status=403,
        )

    avg_score = completed_qs.aggregate(avg=Avg("best_score")).get("avg")
    if avg_score is not None:
        mastery_score = max(80, min(100, int(round(avg_score))))
    else:
        mastery_score = max(80, min(100, pct if pct >= 80 else 95))

    raw_name = (data.get("student_name") or "").strip()
    clean_name = re.sub(r"[<>\"'`]", "", raw_name)[:80].strip()
    student_name = (
        clean_name
        or profile.display_name
        or request.user.get_full_name()
        or request.user.username
    )[:80]
    raw_sid = re.sub(r"[^A-Za-z0-9_-]", "", (data.get("student_id") or "").strip())[:32]
    student_id = raw_sid or f"CQ-{request.user.id:05d}"

    clean_prefix = re.sub(r"[^A-Z0-9]", "", course.slug.replace("-core", "").upper())[:4] or "TRCK"
    slug_hash = hashlib.sha256(course.slug.encode("utf-8")).hexdigest()[:4].upper()
    cred_id = f"CQ-2026-{clean_prefix}-{slug_hash}-{request.user.id:04d}"
    base_url = getattr(settings, "SITE_BASE_URL", "https://codequest-bd.vercel.app").rstrip("/")

    cert, created = Certificate.objects.update_or_create(
        credential_id=cred_id,
        defaults={
            "user": request.user,
            "student_name": student_name,
            "student_id_str": student_id,
            "track_slug": course.slug,
            "track_title": course.title,
            "mastery_score": mastery_score,
            "is_verified": True,
            "qr_data": f"{base_url}/verify/{cred_id}/",
        },
    )
    if created:
        UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + 200)
        profile.refresh_from_db()
        profile.record_activity(xp_delta=200)
        _invalidate_leaderboard_cache()

    return JsonResponse({
        "ok": True,
        "success": True,
        "credential_id": cert.credential_id,
        "cert_hash": _compute_cert_hash(cert),
        "student_name": cert.student_name,
        "track_title": cert.track_title,
        "mastery_score": cert.mastery_score,
        "completion_pct": pct,
        "verify_url": f"/verify/{cert.credential_id}/",
        "total_xp": profile.xp,
    })


def _build_mastery_radar(courses, completed_ids, game_progress_count, total_game_levels):
    """Build 6-axis Mastery Radar dataset & SVG polygon coordinates for the User Panel."""
    buckets = {
        "Python": {"done": 0, "total": 0},
        "JavaScript": {"done": 0, "total": 0},
        "HTML/CSS": {"done": 0, "total": 0},
        "SQL": {"done": 0, "total": 0},
        "Systems": {"done": 0, "total": 0},
    }
    for c in courses:
        les = list(c.lessons.all())
        tot = len(les)
        dn = sum(1 for l in les if l.id in completed_ids)
        if c.slug == "python-core":
            key = "Python"
        elif c.slug == "javascript-core":
            key = "JavaScript"
        elif c.slug in ("html-core", "css-core"):
            key = "HTML/CSS"
        elif c.slug == "sql-core":
            key = "SQL"
        else:
            key = "Systems"
        buckets[key]["done"] += dn
        buckets[key]["total"] += tot

    axes = []
    for label in ("Python", "JavaScript", "HTML/CSS", "SQL", "Systems"):
        b = buckets[label]
        pct = int(round((b["done"] / b["total"]) * 100)) if b["total"] else 0
        axes.append({"label": label, "pct": pct, "done": b["done"], "total": b["total"]})

    games_pct = int(round((game_progress_count / max(1, total_game_levels)) * 100))
    axes.append({"label": "Games", "pct": games_pct, "done": game_progress_count, "total": total_game_levels})

    # Compute SVG polygon points (center 110,110; radius 80)
    cx, cy, max_r = 110.0, 110.0, 80.0
    points = []
    for idx, axis in enumerate(axes):
        angle = math.radians(-90 + idx * 60)
        r = max(8.0, (axis["pct"] / 100.0) * max_r)
        px = round(cx + r * math.cos(angle), 1)
        py = round(cy + r * math.sin(angle), 1)
        axis["x"] = px
        axis["y"] = py
        points.append(f"{px},{py}")

    return {"axes": axes, "polygon_points": " ".join(points)}


def _build_module_matrix(user, courses):
    """Build full 11-track x 50-module progress matrix for Tab 2 and /api/profile/matrix/."""
    prog_map = {
        p.lesson_id: p
        for p in UserProgress.objects.filter(user=user).only("lesson_id", "status", "attempts", "best_score", "completed_at")
    }
    matrix = []
    for c in courses:
        les_items = []
        done_c = 0
        for l in c.lessons.all():
            p = prog_map.get(l.id)
            st = p.status if p else "NOT_STARTED"
            if st == "COMPLETED":
                done_c += 1
            les_items.append({
                "id": l.id,
                "order": l.order,
                "title": l.title,
                "slug": l.slug,
                "course_slug": c.slug,
                "status": st,
                "attempts": p.attempts if p else 0,
                "best_score": p.best_score if p else 0,
                "xp": l.xp,
                "est_minutes": l.est_minutes,
                "execution_type": l.execution_type,
                "has_video": bool(l.video_url),
                "url": f"/learn/{c.slug}/{l.slug}/",
            })
        tot = len(les_items)
        matrix.append({
            "course_id": c.id,
            "course_slug": c.slug,
            "course_title": c.title,
            "language": c.language.name if c.language_id else "",
            "done": done_c,
            "total": tot,
            "pct": int(round((done_c / tot) * 100)) if tot else 0,
            "modules": les_items,
        })
    return matrix


@ensure_csrf_cookie
def profile_view(request):
    """Unified 3-Tier Multi-Level 8-Tab User Panel (Student / Cohort Lead / Instructor-Admin)."""
    if not request.user.is_authenticated:
        return redirect("/login/?next=/profile/")

    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    all_completed_qs = request.user.progress.select_related("lesson__course__language").filter(status="COMPLETED")
    all_completed_ids = set(all_completed_qs.values_list("lesson_id", flat=True))
    progress_list = list(all_completed_qs[:25])
    user_certs = list(Certificate.objects.filter(user=request.user).order_by("-issued_at"))
    certs_by_slug = {c.track_slug: c for c in user_certs}

    courses = list(Course.objects.select_related("language").prefetch_related("lessons").order_by("order"))
    course_progress = []
    track_certificates = []
    for c in courses:
        les_list = list(c.lessons.all())
        total_l = len(les_list)
        done_l = sum(1 for l in les_list if l.id in all_completed_ids)
        pct = int(round((done_l / total_l) * 100)) if total_l else 0
        course_progress.append({"course": c, "done": done_l, "total": total_l, "pct": pct})
        track_certificates.append({
            "course": c,
            "done": done_l,
            "total": total_l,
            "pct": pct,
            "eligible": pct >= int(CERT_COMPLETION_THRESHOLD * 100) or request.user.is_staff,
            "cert": certs_by_slug.get(c.slug),
        })

    # Real 90-day DailyActivityLog heatmap (with 30-day slice for compact widgets)
    today = timezone.now().date()
    start_90 = today - timedelta(days=89)
    daily_logs = {
        dl.date: dl
        for dl in DailyActivityLog.objects.filter(user=request.user, date__gte=start_90)
    }
    activity_90d = []
    for offset in range(89, -1, -1):
        d = today - timedelta(days=offset)
        dl = daily_logs.get(d)
        if dl and dl.used_freeze:
            status = "freeze"
            xp_day = dl.xp_earned
        elif dl and (dl.xp_earned > 0 or dl.modules_completed > 0 or dl.games_cleared > 0 or dl.minutes_coded > 0):
            status = "active"
            xp_day = dl.xp_earned
        else:
            status = "idle"
            xp_day = 0
        activity_90d.append({
            "day": d.strftime("%b %d"),
            "date": d.isoformat(),
            "status": status,
            "xp": xp_day,
            "minutes": dl.minutes_coded if dl else 0,
        })
    activity_30d = activity_90d[-30:]

    # Live Daily Goal Ring (real DailyActivityLog today XP -> exact SVG stroke-dashoffset)
    goal_xp = max(1, profile.daily_goal_xp or 100)
    today_log = daily_logs.get(today)
    today_xp = today_log.xp_earned if today_log else 0
    daily_goal_pct = min(100, int(round((today_xp / goal_xp) * 100)))
    daily_goal_done = (
        today_log.minutes_coded
        if (today_log and today_log.minutes_coded > 0)
        else int(round((daily_goal_pct / 100.0) * (profile.daily_goal_minutes or 15)))
    )
    ring_dashoffset = round(113.1 * (1.0 - (daily_goal_pct / 100.0)), 1)

    active_days_count = sum(1 for d in activity_30d if d["status"] in ("active", "freeze"))
    consistency_pct = round((active_days_count / 30.0) * 100, 1)

    # Game Trophy Vault (6 Studios x 6 Levels = 36 levels)
    flagship_games = list(Game.objects.filter(is_flagship=True).order_by("order"))
    gp_map = {
        (gp.game_id, gp.level_number): gp
        for gp in GameProgress.objects.filter(user=request.user)
    }
    game_trophy_vault = []
    total_levels_cleared = 0
    total_stars_earned = 0
    total_game_levels = 0
    for g in flagship_games:
        lvls = []
        g_cleared = 0
        g_stars = 0
        for lvl_num in range(1, (g.total_levels or 6) + 1):
            total_game_levels += 1
            gp = gp_map.get((g.id, lvl_num))
            if gp:
                g_cleared += 1
                g_stars += gp.stars
                total_levels_cleared += 1
                total_stars_earned += gp.stars
            lvls.append({
                "level": lvl_num,
                "cleared": gp is not None,
                "stars": gp.stars if gp else 0,
                "best": gp.best_steps_or_wpm if gp else 0,
            })
        game_trophy_vault.append({
            "game": g,
            "levels": lvls,
            "cleared_count": g_cleared,
            "total_levels": g.total_levels or 6,
            "stars_earned": g_stars,
            "max_stars": (g.total_levels or 6) * 3,
        })

    mastery_radar = _build_mastery_radar(courses, all_completed_ids, total_levels_cleared, total_game_levels)
    module_matrix = _build_module_matrix(request.user, courses)

    saved_snippets = list(SavedSnippet.objects.filter(user=request.user).order_by("-updated_at")[:50])
    run_history = list(CodeRunHistory.objects.filter(user=request.user).order_by("-created_at")[:50])
    user_badges = list(request.user.badges.all().order_by("xp_required"))
    all_badges = list(Badge.objects.all().order_by("xp_required"))
    earned_badge_ids = {b.id for b in user_badges}

    # Active sessions filtered against live django_session table
    live_session_keys = set(
        Session.objects.filter(expire_date__gte=timezone.now()).values_list("session_key", flat=True)
    )
    current_skey = request.session.session_key or ""
    active_sessions = []
    for sa in UserSessionAudit.objects.filter(user=request.user).order_by("-last_seen")[:20]:
        if sa.session_key in live_session_keys or sa.session_key == current_skey:
            active_sessions.append({
                "id": sa.id,
                "session_key_prefix": sa.session_key[:8],
                "session_key": sa.session_key,
                "ip_address": sa.ip_address or "Unknown",
                "user_agent": sa.user_agent or "Browser Session",
                "last_seen": sa.last_seen,
                "created_at": sa.created_at,
                "is_current": sa.session_key == current_skey,
            })

    led_cohorts = list(Cohort.objects.filter(lead=request.user).annotate(member_count=Count("members")))
    joined_cohorts = list(request.user.cohorts.annotate(member_count=Count("members")))
    if request.user.is_staff:
        led_cohorts = list(Cohort.objects.all().annotate(member_count=Count("members")))

    completed_total = len(all_completed_ids)
    contest_subs_count = ContestSubmission.objects.filter(user=request.user).count()
    streak_now = max(1, profile.streak)
    weekly_quests = [
        {
            "id": "wq-lessons",
            "title": "Complete 3 Interactive Modules",
            "current": min(3, completed_total),
            "target": 3,
            "pct": min(100, int(round((min(3, completed_total) / 3) * 100))),
            "xp": 150,
            "done": completed_total >= 3,
            "action_url": "/courses/",
        },
        {
            "id": "wq-xp",
            "title": "Earn 500 Total XP",
            "current": min(500, profile.xp),
            "target": 500,
            "pct": min(100, int(round((min(500, profile.xp) / 500) * 100))),
            "xp": 200,
            "done": profile.xp >= 500,
            "action_url": "/playground/",
        },
        {
            "id": "wq-arena",
            "title": "Hold a 3-Day Streak or Clear a Game Level",
            "current": min(3, streak_now + min(1, contest_subs_count + total_levels_cleared)),
            "target": 3,
            "pct": min(100, int(round((min(3, streak_now + min(1, contest_subs_count + total_levels_cleared)) / 3) * 100))),
            "xp": 120,
            "done": streak_now >= 3 or contest_subs_count >= 1 or total_levels_cleared >= 1,
            "action_url": "/games/",
        },
    ]

    role_tier = profile.effective_tier
    role_labels = {1: "Student", 2: "Verified Pro / Cohort Lead", 3: "Admin / Instructor"}

    return render(
        request,
        "learn/profile.html",
        {
            "active_tab": request.GET.get("tab", "overview"),
            "profile": profile,
            "role_tier": role_tier,
            "role_label": role_labels[role_tier],
            "progress_list": progress_list,
            "user_certs": user_certs,
            "track_certificates": track_certificates,
            "course_progress": course_progress,
            "completed_count": completed_total,
            "activity_30d": activity_30d,
            "activity_90d": activity_90d,
            "weekly_quests": weekly_quests,
            "daily_goal_pct": daily_goal_pct,
            "daily_goal_done": daily_goal_done,
            "ring_dashoffset": ring_dashoffset,
            "consistency_pct": consistency_pct,
            "mastery_radar": mastery_radar,
            "module_matrix": module_matrix,
            "saved_snippets": saved_snippets,
            "run_history": run_history,
            "game_trophy_vault": game_trophy_vault,
            "total_levels_cleared": total_levels_cleared,
            "total_game_levels": total_game_levels,
            "total_stars_earned": total_stars_earned,
            "user_badges": user_badges,
            "all_badges": all_badges,
            "earned_badge_ids": earned_badge_ids,
            "active_sessions": active_sessions,
            "led_cohorts": led_cohorts,
            "joined_cohorts": joined_cohorts,
        },
    )


# Alias matching architecture blueprint naming
profile_dashboard_view = profile_view


@require_GET
def api_profile_matrix(request):
    """JSON 11-track x 50-module progress matrix for Tab 2."""
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "error": "Authentication required."}, status=401)
    courses = list(Course.objects.select_related("language").prefetch_related("lessons").order_by("order"))
    return JsonResponse({"ok": True, "matrix": _build_module_matrix(request.user, courses)})


@require_http_methods(["GET", "POST"])
def api_snippets_list_create(request):
    """Owner-scoped Saved Snippets CRUD (GET list / POST create or update)."""
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "error": "Authentication required."}, status=401)

    if request.method == "GET":
        lang = (request.GET.get("language") or "").strip().lower()
        qs = SavedSnippet.objects.filter(user=request.user).order_by("-updated_at")
        if lang:
            qs = qs.filter(language=lang)
        items = [
            {
                "id": s.id,
                "title": s.title,
                "language": s.language,
                "code": s.code,
                "lesson_id": s.lesson_id,
                "is_public": s.is_public,
                "share_token": s.share_token,
                "share_url": f"/playground/?snippet={s.share_token}",
                "updated_at": s.updated_at.isoformat(),
            }
            for s in qs[:50]
        ]
        return JsonResponse({"ok": True, "snippets": items})

    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON payload."}, status=400)

    title = (data.get("title") or "").strip()[:120]
    language = (data.get("language") or "python").strip().lower()
    code = (data.get("code") or "")[:16000]
    is_public = bool(data.get("is_public", False))
    lesson = None
    if data.get("lesson_id"):
        try:
            lesson = Lesson.objects.filter(pk=int(data["lesson_id"])).first()
        except (TypeError, ValueError):
            lesson = None

    if not title or not code.strip():
        return JsonResponse({"ok": False, "error": "Snippet title and code are required."}, status=400)
    if language not in VALID_SNIPPET_LANGS:
        language = "python"

    snippet_id = data.get("id")
    if snippet_id:
        snip = SavedSnippet.objects.filter(pk=snippet_id, user=request.user).first()
        if not snip:
            return JsonResponse({"ok": False, "error": "Snippet not found."}, status=404)
        snip.title = title
        snip.language = language
        snip.code = code
        snip.is_public = is_public
        snip.lesson = lesson
        snip.save()
    else:
        if SavedSnippet.objects.filter(user=request.user).count() >= 100:
            return JsonResponse({"ok": False, "error": "Snippet limit reached (max 100 saved snippets)."}, status=400)
        snip = SavedSnippet.objects.create(
            user=request.user,
            title=title,
            language=language,
            code=code,
            lesson=lesson,
            is_public=is_public,
        )

    return JsonResponse({
        "ok": True,
        "snippet": {
            "id": snip.id,
            "title": snip.title,
            "language": snip.language,
            "code": snip.code,
            "is_public": snip.is_public,
            "share_token": snip.share_token,
            "share_url": f"/playground/?snippet={snip.share_token}",
        },
    })


@require_http_methods(["DELETE", "POST"])
def api_snippet_delete(request, pk):
    """Owner-checked snippet deletion (prevents IDOR across users)."""
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "error": "Authentication required."}, status=401)
    snip = SavedSnippet.objects.filter(pk=pk, user=request.user).first()
    if not snip:
        return JsonResponse({"ok": False, "error": "Snippet not found."}, status=404)
    snip.delete()
    return JsonResponse({"ok": True, "deleted_id": pk})


@require_POST
def api_update_profile(request):
    """Tab 6 Identity & Portfolio editor (strictly scoped to request.user)."""
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "error": "Authentication required."}, status=401)
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON payload."}, status=400)

    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if "display_name" in data:
        profile.display_name = re.sub(r"[<>\"'`]", "", str(data.get("display_name") or "")).strip()[:120]
    if "bio" in data:
        profile.bio = str(data.get("bio") or "").strip()[:280]
    if "university_batch" in data:
        profile.university_batch = re.sub(r"[<>\"'`]", "", str(data.get("university_batch") or "")).strip()[:100]
    if "github_username" in data:
        gh = re.sub(r"[^A-Za-z0-9-]", "", str(data.get("github_username") or "").strip())[:64]
        profile.github_username = gh
    if "linkedin_url" in data:
        li = str(data.get("linkedin_url") or "").strip()[:240]
        if li and not (li.startswith("https://www.linkedin.com/") or li.startswith("https://linkedin.com/")):
            return JsonResponse({"ok": False, "error": "LinkedIn URL must start with https://linkedin.com/ or https://www.linkedin.com/."}, status=400)
        profile.linkedin_url = li
    if "avatar_seed" in data:
        seed = str(data.get("avatar_seed") or "emerald").strip().lower()
        if seed in ALLOWED_AVATAR_SEEDS:
            profile.avatar_seed = seed
    if "preferred_lang" in data:
        pl = str(data.get("preferred_lang") or "en").strip().lower()
        if pl in ("en", "bn"):
            profile.preferred_lang = pl

    profile.save()
    _invalidate_leaderboard_cache()
    return JsonResponse({
        "ok": True,
        "profile": {
            "display_name": profile.display_name,
            "bio": profile.bio,
            "university_batch": profile.university_batch,
            "github_username": profile.github_username,
            "linkedin_url": profile.linkedin_url,
            "avatar_seed": profile.avatar_seed,
            "preferred_lang": profile.preferred_lang,
        },
    })


@require_POST
def api_change_password(request):
    """Tab 6 Account Security password change with current-password check, OWASP validators & session hash refresh."""
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "error": "Authentication required."}, status=401)
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON payload."}, status=400)

    current_pw = data.get("current_password") or ""
    new_pw = data.get("new_password") or ""
    confirm_pw = data.get("confirm_password", new_pw)

    if not request.user.check_password(current_pw):
        return JsonResponse({"ok": False, "error": "Current password is incorrect."}, status=400)
    if new_pw != confirm_pw:
        return JsonResponse({"ok": False, "error": "New password and confirmation do not match."}, status=400)

    try:
        validate_password(new_pw, user=request.user)
    except ValidationError as exc:
        return JsonResponse({"ok": False, "error": " ".join(exc.messages)}, status=400)

    request.user.set_password(new_pw)
    request.user.save(update_fields=["password"])
    update_session_auth_hash(request, request.user)
    security_logger.info("[SEC] password_changed user=%s ip=%s", request.user.username, get_client_ip(request))
    return JsonResponse({"ok": True, "message": "Password updated cleanly with Argon2id."})


@require_POST
def api_revoke_session(request):
    """Tab 6 Active Session revocation (single session or all other devices) deleting real django_session rows."""
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "error": "Authentication required."}, status=401)
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON payload."}, status=400)

    current_skey = request.session.session_key or ""
    revoke_others = bool(data.get("revoke_others", False))
    target_key = (data.get("session_key") or "").strip()

    if revoke_others:
        other_keys = list(
            UserSessionAudit.objects.filter(user=request.user)
            .exclude(session_key=current_skey)
            .values_list("session_key", flat=True)
        )
        Session.objects.filter(session_key__in=other_keys).delete()
        deleted_cnt, _ = UserSessionAudit.objects.filter(user=request.user).exclude(session_key=current_skey).delete()
        return JsonResponse({"ok": True, "revoked_count": deleted_cnt})

    if not target_key:
        return JsonResponse({"ok": False, "error": "Specify session_key or revoke_others=true."}, status=400)

    audit = UserSessionAudit.objects.filter(user=request.user, session_key=target_key).first()
    if not audit:
        return JsonResponse({"ok": False, "error": "Session not found."}, status=404)

    Session.objects.filter(session_key=audit.session_key).delete()
    audit.delete()
    return JsonResponse({"ok": True, "revoked_count": 1})


@ensure_csrf_cookie
def public_profile_view(request, username):
    """Public developer proof-of-work portfolio (/u/<username>/) — zero private PII/email/session data."""
    target_user = get_object_or_404(User, username=username, is_active=True)
    profile, _ = UserProfile.objects.get_or_create(user=target_user)
    completed_ids = set(
        UserProgress.objects.filter(user=target_user, status="COMPLETED").values_list("lesson_id", flat=True)
    )
    courses = list(Course.objects.select_related("language").prefetch_related("lessons").order_by("order"))
    track_summary = []
    for c in courses:
        les = list(c.lessons.all())
        tot = len(les)
        dn = sum(1 for l in les if l.id in completed_ids)
        if dn > 0:
            track_summary.append({
                "course": c,
                "done": dn,
                "total": tot,
                "pct": int(round((dn / tot) * 100)) if tot else 0,
            })

    public_snippets = list(
        SavedSnippet.objects.filter(user=target_user, is_public=True).order_by("-updated_at")[:12]
    )
    certs = list(Certificate.objects.filter(user=target_user, is_verified=True).order_by("-issued_at"))
    badges = list(target_user.badges.all().order_by("xp_required"))
    games_cleared = GameProgress.objects.filter(user=target_user).count()

    return render(
        request,
        "learn/public_profile.html",
        {
            "target_user": target_user,
            "profile": profile,
            "completed_count": len(completed_ids),
            "track_summary": track_summary,
            "public_snippets": public_snippets,
            "certs": certs,
            "badges": badges,
            "games_cleared": games_cleared,
        },
    )


@ensure_csrf_cookie
def cohort_detail_view(request, slug):
    """Tier 2 Cohort Lead / Tier 3 Staff batch progress matrix + CSV lab grade export."""
    if not request.user.is_authenticated:
        return redirect(f"/login/?next=/cohort/{slug}/")

    cohort = get_object_or_404(Cohort.objects.select_related("lead"), slug=slug)
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    is_authorized = (
        request.user.is_staff
        or profile.role == "INSTRUCTOR"
        or cohort.lead_id == request.user.id
        or (profile.role == "COHORT_LEAD" and cohort.members.filter(pk=request.user.id).exists())
    )
    if not is_authorized:
        return HttpResponse("Forbidden: Cohort Lead or Instructor role required.", status=403, content_type="text/plain")

    total_modules = max(1, Lesson.objects.count())
    members = list(cohort.members.select_related("profile").order_by("username"))
    rows = []
    for m in members:
        m_prof = getattr(m, "profile", None)
        done = UserProgress.objects.filter(user=m, status="COMPLETED").count()
        games_done = GameProgress.objects.filter(user=m).count()
        certs_cnt = Certificate.objects.filter(user=m, is_verified=True).count()
        rows.append({
            "username": m.username,
            "display_name": (m_prof.display_name if m_prof else "") or m.username,
            "batch": m_prof.university_batch if m_prof else "",
            "xp": m_prof.xp if m_prof else 0,
            "streak": m_prof.streak if m_prof else 0,
            "modules_done": done,
            "modules_pct": int(round((done / total_modules) * 100)),
            "games_cleared": games_done,
            "certificates": certs_cnt,
        })
    rows.sort(key=lambda r: (-r["xp"], r["username"]))

    if request.GET.get("format") == "csv":
        resp = HttpResponse(content_type="text/csv; charset=utf-8")
        resp["Content-Disposition"] = f'attachment; filename="{cohort.slug}_progress.csv"'
        writer = csv.writer(resp)
        writer.writerow(["Username", "Display Name", "Batch", "XP", "Streak", "Modules Done", "Completion %", "Games Cleared", "Certificates"])
        for r in rows:
            writer.writerow([
                r["username"], r["display_name"], r["batch"], r["xp"], r["streak"],
                r["modules_done"], r["modules_pct"], r["games_cleared"], r["certificates"],
            ])
        return resp

    return render(
        request,
        "learn/cohort_detail.html",
        {
            "cohort": cohort,
            "rows": rows,
            "total_modules": total_modules,
        },
    )


@ensure_csrf_cookie
def design_preview_view(request):
    """Reserved route for the 2026–2027 Design System & Interactive 3D Showcase."""
    return render(
        request,
        "learn/design_preview.html",
        {
            "total_courses": Course.objects.count(),
            "total_lessons": Lesson.objects.count(),
            "flagship_games": list(Game.objects.filter(is_flagship=True).order_by("order")[:6]),
        },
    )


def about_view(request):
    return render(request, "learn/about.html")


@ensure_csrf_cookie
def login_view(request):
    """Hardened login: zero demo_login backdoor, dual IP+username 429 lockout, open-redirect guard."""
    if request.user.is_authenticated:
        return redirect("catalogue")
    err = None
    next_url = _safe_next_url(request, fallback="/courses/")

    if request.method == "POST":
        ip = get_client_ip(request)
        # Explicitly reject legacy passwordless demo_login attempts
        if request.POST.get("action") == "demo_login":
            security_logger.warning("[SEC] rejected_demo_login_attempt ip=%s", ip)
            return render(
                request,
                "learn/login.html",
                {"error": "Passwordless demo login has been permanently disabled. Sign in with your account or try Module 1 free.", "next": next_url},
                status=400,
            )

        u = request.POST.get("username", "").strip()
        p = request.POST.get("password", "")  # Never .strip() passwords!

        locked, retry = is_login_locked(ip, u)
        if locked:
            resp = HttpResponse(
                f"Too many failed login attempts. Try again in {retry}s.",
                status=429,
                content_type="text/plain; charset=utf-8",
            )
            resp["Retry-After"] = str(retry)
            return resp

        user = authenticate(request, username=u, password=p)
        if user:
            login(request, user)
            return redirect(next_url)

        # authenticate() already dispatched user_login_failed signal -> check if lockout just engaged
        locked_after, retry_after = is_login_locked(ip, u)
        if locked_after:
            resp = HttpResponse(
                f"Too many failed login attempts. Account/IP temporarily locked for {retry_after}s.",
                status=429,
                content_type="text/plain; charset=utf-8",
            )
            resp["Retry-After"] = str(retry_after)
            return resp

        err = "Invalid username or password. Please check your credentials and try again."
    return render(request, "learn/login.html", {"error": err, "next": next_url})


@ensure_csrf_cookie
def signup_view(request):
    """Hardened signup: zero demo_login, username regex, OWASP 10+ char complexity validators, Argon2id hashing."""
    if request.user.is_authenticated:
        return redirect("catalogue")
    err = None
    next_url = _safe_next_url(request, fallback="/courses/")

    if request.method == "POST":
        if request.POST.get("action") == "demo_login":
            security_logger.warning("[SEC] rejected_demo_signup_attempt ip=%s", get_client_ip(request))
            return render(
                request,
                "learn/signup.html",
                {"error": "Passwordless demo login has been permanently disabled. Create your own free account below.", "next": next_url},
                status=400,
            )

        u = request.POST.get("username", "").strip()
        e = request.POST.get("email", "").strip()
        full_name = re.sub(r"[<>\"'`]", "", request.POST.get("full_name", "")).strip()[:120]
        batch = re.sub(r"[<>\"'`]", "", request.POST.get("university_batch", "")).strip()[:100] or "Open Learner"
        p = request.POST.get("password", "")  # Never .strip() passwords!

        if not u or not p:
            err = "Username and password are required."
        elif not USERNAME_RE.fullmatch(u):
            err = "Username must be 3–30 characters using only letters, digits, underscores, dots, or hyphens."
        elif User.objects.filter(username__iexact=u).exists():
            err = "That username is already taken. Try another one."
        else:
            if e:
                try:
                    validate_email(e)
                except ValidationError:
                    err = "Please enter a valid email address."
            if not err:
                candidate = User(username=u, email=e)
                try:
                    validate_password(p, user=candidate)
                except ValidationError as exc:
                    err = " ".join(exc.messages)

        if not err:
            user = User.objects.create_user(username=u, email=e, password=p)
            if full_name:
                parts = full_name.split(None, 1)
                user.first_name = parts[0]
                user.last_name = parts[1] if len(parts) > 1 else ""
                user.save(update_fields=["first_name", "last_name"])
            UserProfile.objects.update_or_create(
                user=user,
                defaults={"display_name": full_name or u, "university_batch": batch, "xp": 50, "streak": 1},
            )
            _invalidate_leaderboard_cache()
            login(request, user)
            return redirect(next_url)
    return render(request, "learn/signup.html", {"error": err, "next": next_url})


@require_POST
def logout_view(request):
    """CSRF-protected POST-only logout removing active UserSessionAudit entry."""
    skey = request.session.session_key
    if skey:
        UserSessionAudit.objects.filter(session_key=skey).delete()
    logout(request)
    return redirect("landing")


@require_POST
def submit_feedback(request):
    """Validated feedback submission (strict category enum, non-empty message, zero raw exception leak)."""
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid feedback payload."}, status=400)

    valid_categories = dict(Feedback.CATEGORY_CHOICES)
    category = str(data.get("category") or "CONTENT").strip().upper()
    if category not in valid_categories:
        return JsonResponse({"ok": False, "error": "Invalid feedback category."}, status=400)

    message = (data.get("message") or "").strip()[:1500]
    if not message:
        return JsonResponse({"ok": False, "error": "Feedback message cannot be empty."}, status=400)

    email = (data.get("email") or "").strip()[:120]
    if email:
        try:
            validate_email(email)
        except ValidationError:
            email = ""

    lesson = None
    if data.get("lesson_id"):
        try:
            lesson = Lesson.objects.filter(id=int(data["lesson_id"])).first()
        except (TypeError, ValueError):
            lesson = None

    Feedback.objects.create(
        user=request.user if request.user.is_authenticated else None,
        lesson=lesson,
        category=category,
        message=message,
        email=email,
    )
    return JsonResponse({"ok": True})


@require_GET
def api_cloud_db_status(request):
    """Staff-only Cloud PostgreSQL & Security Readiness diagnostics (403 for non-staff/guests)."""
    if not request.user.is_authenticated or not request.user.is_staff:
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)

    db_settings = connection.settings_dict
    engine = db_settings.get("ENGINE", "")
    is_postgres = "postgresql" in engine
    is_vercel = "VERCEL" in os.environ
    tables = connection.introspection.table_names()

    from config.settings import check_prod_security

    return JsonResponse({
        "ok": True,
        "status": (
            "HEALTHY: Cloud PostgreSQL Connected"
            if is_postgres
            else (
                "WARNING: Vercel SQLite Fallback (Configure CODEQUEST_DATABASE_URL for persistence)"
                if is_vercel
                else "LOCAL: SQLite Ready"
            )
        ),
        "engine": engine,
        "persistence_mode": "Persistent Cloud PostgreSQL" if is_postgres else ("Ephemeral /tmp SQLite" if is_vercel else "Local SQLite"),
        "is_postgres": is_postgres,
        "is_vercel": is_vercel,
        "tables_count": len(tables),
        "users_count": User.objects.count() if "auth_user" in tables else 0,
        "courses_count": Course.objects.count() if "learn_course" in tables else 0,
        "lessons_count": Lesson.objects.count() if "learn_lesson" in tables else 0,
        "flagship_games_count": Game.objects.filter(is_flagship=True).count() if "learn_game" in tables else 0,
        "security_readiness": check_prod_security(),
    })


@ensure_csrf_cookie
def admin_panel_view(request):
    """Tier 3 Instructor & Admin Command Center."""
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect("/login/?next=/admin-panel/")

    from config.settings import check_prod_security

    return render(
        request,
        "learn/admin_panel.html",
        {
            "total_languages": Language.objects.filter(is_active=True).count(),
            "total_courses": Course.objects.count(),
            "total_lessons": Lesson.objects.count(),
            "total_micro_tasks": MicroTask.objects.count(),
            "total_games": Game.objects.filter(is_flagship=True).count(),
            "total_contests": Contest.objects.count(),
            "total_certificates": Certificate.objects.count(),
            "total_users": User.objects.count(),
            "courses": Course.objects.select_related("language").all(),
            "contests": Contest.objects.all(),
            "certificates": Certificate.objects.all()[:15],
            "recent_feedback": Feedback.objects.select_related("user", "lesson")[:15],
            "recent_users": UserProfile.objects.select_related("user").order_by("-user__date_joined")[:20],
            "security_checks": check_prod_security(),
        },
    )


@require_GET
def api_admin_stats(request):
    """Staff-only Admin telemetry endpoint (403 for guests and regular students)."""
    if not request.user.is_authenticated or not request.user.is_staff:
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)
    return JsonResponse({
        "ok": True,
        "languages": Language.objects.filter(is_active=True).count(),
        "courses": Course.objects.count(),
        "lessons": Lesson.objects.count(),
        "micro_tasks": MicroTask.objects.count(),
        "flagship_games": Game.objects.filter(is_flagship=True).count(),
        "contests": Contest.objects.count(),
        "certificates": Certificate.objects.count(),
        "users": User.objects.count(),
        "cohorts": Cohort.objects.count(),
        "feedback_count": Feedback.objects.count(),
    })


@require_http_methods(["GET", "POST"])
def api_admin_users(request):
    """Tier 3 Staff-only user directory & role management API (STUDENT / COHORT_LEAD / INSTRUCTOR)."""
    if not request.user.is_authenticated or not request.user.is_staff:
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)

    if request.method == "GET":
        q = (request.GET.get("q") or "").strip()
        qs = UserProfile.objects.select_related("user").order_by("-xp", "user__username")
        if q:
            qs = qs.filter(user__username__icontains=q)
        users_data = [
            {
                "id": p.user.id,
                "username": p.user.username,
                "display_name": p.display_name or p.user.username,
                "role": p.role,
                "is_staff": p.user.is_staff,
                "is_active": p.user.is_active,
                "is_pro_verified": p.is_pro_verified,
                "xp": p.xp,
                "batch": p.university_batch,
            }
            for p in qs[:50]
        ]
        return JsonResponse({"ok": True, "users": users_data})

    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON payload."}, status=400)

    target_id = data.get("user_id")
    target = User.objects.filter(pk=target_id).first()
    if not target:
        return JsonResponse({"ok": False, "error": "User not found."}, status=404)

    prof, _ = UserProfile.objects.get_or_create(user=target)
    valid_roles = {r[0] for r in UserProfile.ROLE_CHOICES}
    if "role" in data:
        new_role = str(data["role"]).strip().upper()
        if new_role not in valid_roles:
            return JsonResponse({"ok": False, "error": "Invalid role."}, status=400)
        if target.id == request.user.id and new_role != "INSTRUCTOR":
            return JsonResponse({"ok": False, "error": "Cannot demote your own staff account."}, status=400)
        prof.role = new_role
        if new_role == "COHORT_LEAD":
            prof.is_pro_verified = True
        prof.save(update_fields=["role", "is_pro_verified"])

    if "is_pro_verified" in data:
        prof.is_pro_verified = bool(data["is_pro_verified"])
        prof.save(update_fields=["is_pro_verified"])

    if "is_active" in data and target.id != request.user.id:
        target.is_active = bool(data["is_active"])
        target.save(update_fields=["is_active"])

    security_logger.info(
        "[SEC] admin_user_update actor=%s target=%s role=%s active=%s",
        request.user.username,
        target.username,
        prof.role,
        target.is_active,
    )
    return JsonResponse({
        "ok": True,
        "user": {
            "id": target.id,
            "username": target.username,
            "role": prof.role,
            "is_pro_verified": prof.is_pro_verified,
            "is_active": target.is_active,
        },
    })


@require_POST
def api_admin_video_url(request):
    """Tier 3 Staff-only CDN video URL updater for per-module or course explainer videos."""
    if not request.user.is_authenticated or not request.user.is_staff:
        return JsonResponse({"ok": False, "error": "Forbidden"}, status=403)
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON payload."}, status=400)

    video_url = (data.get("video_url") or "").strip()[:255]
    if video_url and not (video_url.startswith("https://") or video_url.startswith("/static/")):
        return JsonResponse({"ok": False, "error": "video_url must start with https:// or /static/."}, status=400)

    lesson_id = data.get("lesson_id")
    lesson_slug = (data.get("lesson_slug") or "").strip()
    course_slug = (data.get("course_slug") or "").strip()

    if lesson_id or lesson_slug:
        lesson = (
            Lesson.objects.filter(pk=lesson_id).first()
            if lesson_id
            else Lesson.objects.filter(slug=lesson_slug).first()
        )
        if not lesson:
            return JsonResponse({"ok": False, "error": "Lesson not found."}, status=404)
        lesson.video_url = video_url
        lesson.save(update_fields=["video_url"])
        return JsonResponse({"ok": True, "target": "lesson", "slug": lesson.slug, "video_url": lesson.video_url})

    if course_slug:
        course = Course.objects.filter(slug=course_slug).first()
        if not course:
            return JsonResponse({"ok": False, "error": "Course not found."}, status=404)
        course.video_url = video_url
        course.save(update_fields=["video_url"])
        return JsonResponse({"ok": True, "target": "course", "slug": course.slug, "video_url": course.video_url})

    return JsonResponse({"ok": False, "error": "Specify lesson_id, lesson_slug, or course_slug."}, status=400)


@require_POST
def api_check_micro_task(request):
    """Micro-Task verifier checking real test_cases_json stdout + per-drill XP deduplication."""
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON payload."}, status=400)

    code = (data.get("code") or "").strip()
    if not code:
        return JsonResponse({"ok": True, "passed": False, "stdout": "Write your solution before checking.", "xp_awarded": 0, "total_xp": 0})

    task_id = data.get("task_id") or data.get("drill_id")
    mt = None
    fallback_drill = None
    if task_id is not None:
        if str(task_id).isdigit():
            mt = MicroTask.objects.select_related("lesson__course__language").filter(pk=int(task_id)).first()
        else:
            fallback_drill = next((d for d in CURATED_MICRO_DRILLS if d["id"] == str(task_id)), None)

    lang = data.get("language") or (
        mt.lesson.course.language.slug
        if (mt and mt.lesson_id and mt.lesson.course_id and mt.lesson.course.language_id)
        else (fallback_drill["language"] if fallback_drill else "python")
    )

    exec_res = run_polyglot_code(lang, code)
    test_cases = mt.test_cases_json if mt else (fallback_drill["test_cases"] if fallback_drill else [])
    passed, verdicts = _verify_test_cases_output(
        code=code,
        stdout=exec_res.get("stdout", ""),
        test_cases=test_cases,
        language=lang,
        exec_ok=bool(exec_res.get("ok")),
    )

    if request.user.is_authenticated:
        _record_run_history(
            user=request.user,
            source="CONTEST",
            language=lang,
            engine=exec_res.get("engine", ""),
            code=code,
            ok=passed,
            exec_ms=exec_res.get("execution_time_ms", 0),
        )

    base_xp = mt.xp_reward if mt else (fallback_drill["xp_reward"] if fallback_drill else 30)
    xp_awarded = 0
    total_xp = 0
    already_done = False

    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        if passed:
            drill_key = f"cq:drill_done:{request.user.id}:{task_id or hashlib.sha256(code.encode()).hexdigest()[:12]}"
            today_cap_key = f"cq:drill_xp:{request.user.id}:{timezone.now().date().isoformat()}"
            already_done = bool(cache.get(drill_key))
            earned_today = int(cache.get(today_cap_key) or 0)
            if not already_done and earned_today < DAILY_DRILL_XP_CAP:
                xp_awarded = min(base_xp, DAILY_DRILL_XP_CAP - earned_today)
                UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + xp_awarded)
                profile.refresh_from_db()
                profile.record_activity(xp_delta=xp_awarded, minutes_delta=5)
                cache.set(drill_key, 1, timeout=60 * 60 * 24 * 30)
                cache.set(today_cap_key, earned_today + xp_awarded, timeout=60 * 60 * 24)
                _invalidate_leaderboard_cache()
        total_xp = profile.xp

    return JsonResponse({
        "ok": True,
        "passed": passed,
        "verdicts": verdicts,
        "stdout": exec_res.get("stdout", ""),
        "xp_awarded": xp_awarded,
        "already_awarded": already_done,
        "total_xp": total_xp,
        "requires_login_to_save": not request.user.is_authenticated,
    })


@require_POST
def api_update_daily_goal(request):
    if not request.user.is_authenticated:
        return JsonResponse({"success": False, "error": "Please sign in to save your daily goal."}, status=401)
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"success": False, "error": "Invalid JSON payload."}, status=400)

    try:
        mins = int(data.get("minutes", 15))
    except (TypeError, ValueError):
        return JsonResponse({"success": False, "error": "minutes must be an integer (15, 30, 45, or 60)."}, status=400)

    if mins not in (15, 30, 45, 60):
        mins = 15
    xp_map = {15: 100, 30: 200, 45: 300, 60: 400}

    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    profile.daily_goal_minutes = mins
    profile.daily_goal_xp = xp_map[mins]
    profile.save(update_fields=["daily_goal_minutes", "daily_goal_xp"])

    return JsonResponse({
        "success": True,
        "goal_minutes": profile.daily_goal_minutes,
        "goal_xp": profile.daily_goal_xp,
        "total_xp": profile.xp,
    })


@require_POST
def api_terminal_execute(request):
    """Hardened 10-language Polyglot Compiler & CLI Runner with daily playground XP cap (no client multiplier exploit)."""
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        return JsonResponse({"ok": False, "error": "Invalid JSON payload."}, status=400)

    lang = data.get("language", "python")
    code = data.get("code", "")
    cli_command = data.get("cli_command", "")

    result = run_polyglot_code(lang, code, cli_command=cli_command)
    xp_total = 0
    xp_gained = 0
    streak = 0

    if request.user.is_authenticated:
        _record_run_history(
            user=request.user,
            source="PLAYGROUND",
            language=lang,
            engine=result.get("engine", ""),
            code=code or cli_command,
            ok=bool(result.get("ok")),
            exec_ms=result.get("execution_time_ms", 0),
        )
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        if result.get("ok"):
            cap_key = f"cq:pg_xp:{request.user.id}:{timezone.now().date().isoformat()}"
            earned_today = int(cache.get(cap_key) or 0)
            if earned_today < DAILY_PLAYGROUND_XP_CAP:
                xp_gained = min(5, DAILY_PLAYGROUND_XP_CAP - earned_today)
                UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + xp_gained)
                profile.refresh_from_db()
                profile.record_activity(xp_delta=xp_gained, minutes_delta=1)
                cache.set(cap_key, earned_today + xp_gained, timeout=60 * 60 * 24)
                _invalidate_leaderboard_cache()
        xp_total = profile.xp
        streak = max(1, profile.streak)

    result["xp_gained"] = xp_gained
    result["xp_total"] = xp_total
    result["streak"] = streak
    result["authenticated"] = request.user.is_authenticated
    result["socratic_hint"] = diagnose_socratic_hint(
        lang, code or cli_command, result.get("stdout", ""), bool(result.get("ok", False))
    )
    return JsonResponse(result)


@require_POST
def api_set_theme(request):
    """Persist dark/light UI theme preference to UserProfile (and session for guests)."""
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        data = request.POST or {}

    theme = (data.get("theme") or "dark").strip().lower()
    if theme not in ("dark", "light"):
        theme = "dark"

    request.session["theme_pref"] = theme
    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        profile.theme_pref = theme
        profile.save(update_fields=["theme_pref"])

    return JsonResponse({"ok": True, "theme": theme})


@require_POST
def api_socratic_hint(request):
    """Return bilingual (EN/BN) Socratic debugging guidance without leaking final answers."""
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        data = {}

    language = str(data.get("language") or "python")[:24]
    code = str(data.get("code") or "")[:16000]
    stdout = str(data.get("stdout") or "")[:8000]
    ok = bool(data.get("ok", False))
    hint = diagnose_socratic_hint(language, code, stdout, ok)
    return JsonResponse({"ok": True, "hint": hint, **hint})


@require_GET
def api_portfolio_export(request):
    """Generate a ready-to-paste GitHub Profile README.md proof-of-work summary (authenticated users only)."""
    if not request.user.is_authenticated:
        return JsonResponse(
            {"ok": False, "error": "Sign in to export your verified GitHub Portfolio README."},
            status=401,
        )

    flagship_games = list(Game.objects.filter(is_flagship=True).order_by("order")[:6])
    games_lines = [
        f"- **{g.title}** (`{g.slug}` — {g.total_levels} levels, {g.category})"
        for g in flagship_games
    ] or ["- **Mars Rover 3D Pathfinder** (`rover-3d` — 6 levels)"]

    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    display_name = profile.display_name or request.user.get_full_name() or request.user.username
    batch = profile.university_batch or "Open Learner"
    xp = profile.xp
    streak = max(1, profile.streak)
    completed_ids = set(
        UserProgress.objects.filter(user=request.user, status="COMPLETED").values_list("lesson_id", flat=True)
    )
    completed_lessons_count = len(completed_ids)
    track_lines = []
    for c in Course.objects.select_related("language").prefetch_related("lessons").order_by("order"):
        total_l = c.lessons.count()
        done_l = sum(1 for l in c.lessons.all() if l.id in completed_ids)
        if done_l > 0:
            pct = int(round((done_l / total_l) * 100)) if total_l else 0
            track_lines.append(f"- **{c.title}** (`{c.slug}`): {done_l}/{total_l} modules ({pct}%)")
    if not track_lines:
        track_lines.append("- Active in CodeQuest BD Core Engineering Tracks (0 modules completed yet)")

    base_url = getattr(settings, "SITE_BASE_URL", "https://codequest-bd.vercel.app").rstrip("/")
    cert_items = []
    for cert in Certificate.objects.filter(user=request.user, is_verified=True).order_by("-issued_at"):
        v_url = f"{base_url}/verify/{cert.credential_id}/"
        cert_items.append({
            "credential_id": cert.credential_id,
            "track_title": cert.track_title,
            "verify_url": v_url,
        })

    cert_lines = [
        f"- [{c['track_title']} — `{c['credential_id']}`]({c['verify_url']})"
        for c in cert_items
    ] or ["- No verified credentials issued yet — complete >=80% of a track to mint yours at `/certificates/`"]

    md_lines = [
        f"### CodeQuest BD Engineering Portfolio — {display_name}",
        f"**Batch / Cohort:** {batch} | **Total XP:** {xp} XP | **Active Streak:** {streak} day(s) | **Completed Modules:** {completed_lessons_count}",
        f"**Public Profile:** {base_url}/u/{request.user.username}/",
        "",
        "#### Completed & Active Tracks",
        *track_lines,
        "",
        "#### Flagship Interactive Coding Arenas",
        *games_lines,
        "",
        "#### Verified Credentials",
        *cert_lines,
    ]
    markdown_text = "\n".join(md_lines)

    return JsonResponse({
        "ok": True,
        "authenticated": True,
        "markdown": markdown_text,
        "stats": {
            "display_name": display_name,
            "batch": batch,
            "xp": xp,
            "streak": streak,
            "completed_lessons": completed_lessons_count,
            "certificates_count": len(cert_items),
        },
        "certificates": cert_items,
    })


def api_platform_state(request):
    """Clean JSON directory for Command Palette (Ctrl+K) and authenticated header sync."""
    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        profile_data = {
            "authenticated": True,
            "username": request.user.username,
            "display_name": profile.display_name or request.user.get_full_name() or request.user.username,
            "role": "INSTRUCTOR" if request.user.is_staff else profile.role,
            "xp": profile.xp,
            "streak": max(1, profile.streak),
            "daily_goal_minutes": profile.daily_goal_minutes,
        }
    else:
        profile_data = {"authenticated": False, "xp": 0, "streak": 0}

    courses = list(
        Course.objects.select_related("language")
        .order_by("order")
        .values("id", "title", "slug", "level", "xp_reward", "language__name")
    )
    games = list(
        Game.objects.filter(is_flagship=True)
        .order_by("order")
        .values("id", "title", "slug", "category", "xp_per_win", "total_levels")
    )

    return JsonResponse({
        "ok": True,
        "profile": profile_data,
        "courses": courses,
        "games": games,
    })
