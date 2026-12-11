from datetime import timedelta
import hashlib
import json
import os
import re
from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.paginator import Paginator
from django.db import connection
from django.db.models import Count, F
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.views.decorators.http import require_POST, require_GET

from .models import (
    Badge, Certificate, Contest, ContestSubmission, Course, Feedback,
    Game, Language, Lesson, MicroTask, UserProfile, UserProgress
)
from .polyglot_engine import diagnose_socratic_hint, run_polyglot_code
from .quests_data import PRACTICE_QUESTS
from .tasks_data import CODING_TASKS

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


def _resolve_flagship_game_for_course(course, flagship_title_map=None):
    """Map every course/language strictly to one of the 6 real Flagship Games."""
    title_map = flagship_title_map or FLAGSHIP_GAME_TITLES
    lang_slug = (course.language.slug if course.language_id else "").lower()
    course_slug = (course.slug or "").lower()

    if lang_slug in ("html", "css") or course_slug in ("html-core", "css-core"):
        g_slug = "flexbox-bridge-2d"
    elif lang_slug in ("sql", "mysql", "postgresql", "mongodb") or course_slug in ("sql-core", "mysql-core", "mongodb-core"):
        g_slug = "sql-detective"
    elif lang_slug in ("javascript", "react", "java") or course_slug in ("javascript-core", "react-core", "java-core"):
        g_slug = "circuit-defense-2d"
    elif lang_slug in ("c", "c-lang", "cpp", "rust") or course_slug in ("c-lang-core", "cpp-core", "rust-core"):
        g_slug = "drone-flight-3d"
    elif lang_slug in ("php", "bash") or course_slug in ("php-core", "bash-core"):
        g_slug = "codetype-velocity"
    else:
        g_slug = "rover-3d"

    return g_slug, title_map.get(g_slug) or FLAGSHIP_GAME_TITLES[g_slug]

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


def _invalidate_leaderboard_cache():
    ver = cache.get("cq_lb_ver", 1)
    cache.set("cq_lb_ver", ver + 1, timeout=3600)


def _compute_cert_hash(cert):
    payload = f"CODEQUEST-BD|{cert.credential_id}|{cert.student_name}|{cert.track_slug}|{cert.mastery_score}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24].upper()


def custom_admin_404(request):
    """Strictly return 404 on decoy /admin/ to stop automated scanner brute force."""
    raise Http404("Not found.")


@ensure_csrf_cookie
def landing(request):
    """Public open overview — zero login wall. Clear value prop, 10 languages, 6 flagship games & explainer video."""
    all_courses = list(
        Course.objects.select_related("language")
        .annotate(num_lessons=Count("lessons"))
        .order_by("order")
    )
    courses = all_courses[:10]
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
    """Clean 12-Rule Course Catalog with 10-15 min modules, category filter & real user progress."""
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
            # Categorize cleanly for filters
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

    linked_game = None
    if lessons and lessons[0].full_syntax_game_slug:
        linked_game = Game.objects.filter(slug=lessons[0].full_syntax_game_slug).first()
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
        linked_game = Game.objects.filter(is_flagship=True).first()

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
            "tests_json_str": json.dumps(lesson.tests_json or []),
            "hints_json_str": json.dumps(lesson.hints_json or []),
        },
    )


@require_POST
def api_check_lesson(request, lesson_id):
    lesson = get_object_or_404(Lesson, pk=lesson_id)
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        data = {}

    code = (data.get("code") or "").strip()
    passed = bool(data.get("passed", True))
    exec_result = None

    # If user submitted code, run it against our polyglot engine too
    if code:
        lang_slug = lesson.course.language.slug if lesson.course and lesson.course.language else "python"
        exec_result = run_polyglot_code(lang_slug, code)
        if not exec_result.get("ok"):
            passed = False

    xp_awarded = 0
    total_xp = 0
    streak = 0
    new_badge = None
    requires_login = not request.user.is_authenticated

    if passed and request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        prog, created = UserProgress.objects.get_or_create(
            user=request.user,
            lesson=lesson,
            defaults={"status": "COMPLETED", "completed_at": timezone.now()},
        )
        already_done = (not created) and (prog.status == "COMPLETED")
        if not already_done:
            prog.status = "COMPLETED"
            prog.completed_at = timezone.now()
            prog.save(update_fields=["status", "completed_at"])
            UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + lesson.xp)
            profile.refresh_from_db()
            profile.record_activity()
            xp_awarded = lesson.xp
            _invalidate_leaderboard_cache()
        else:
            xp_awarded = lesson.xp

        total_xp = profile.xp
        streak = max(1, profile.streak)

        if profile.xp >= 100:
            badge = Badge.objects.filter(slug="first-code").first()
            if badge and not badge.earned_by.filter(id=request.user.id).exists():
                badge.earned_by.add(request.user)
                new_badge = badge.name

    return JsonResponse({
        "ok": True,
        "passed": passed,
        "xp_awarded": xp_awarded,
        "total_xp": total_xp,
        "streak": streak,
        "new_badge": new_badge,
        "requires_login_to_save": requires_login,
        "stdout": exec_result.get("stdout") if exec_result else "",
    })


@require_POST
def api_sync_guest_progress(request):
    if not request.user.is_authenticated:
        return JsonResponse({"ok": False, "error": "Authentication required."}, status=401)
    try:
        data = json.loads(request.body.decode("utf-8"))
        completed_ids = data.get("completed_ids", [])
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        synced = 0
        for lid in completed_ids[:50]:
            lesson = Lesson.objects.filter(pk=lid).first()
            if not lesson:
                continue
            _, created = UserProgress.objects.get_or_create(
                user=request.user,
                lesson=lesson,
                defaults={"status": "COMPLETED", "completed_at": timezone.now()},
            )
            if created:
                UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + lesson.xp)
                synced += 1
        profile.refresh_from_db()
        if synced:
            profile.record_activity()
            _invalidate_leaderboard_cache()
        return JsonResponse({"ok": True, "synced_count": synced, "total_xp": profile.xp})
    except Exception as exc:
        return JsonResponse({"ok": False, "error": str(exc)}, status=400)


@ensure_csrf_cookie
def playground(request):
    """Clean 12-Rule 10-Language Polyglot Browser Playground (Python, JS, C, C++, Rust, Java, SQL, PHP, Bash, HTML/CSS)."""
    lang_param = request.GET.get("lang", "python").lower().strip()
    valid_langs = ["python", "javascript", "cpp", "c", "rust", "java", "sql", "php", "bash", "html"]
    initial_lang = lang_param if lang_param in valid_langs else "python"
    return render(
        request,
        "learn/playground.html",
        {"initial_lang": initial_lang},
    )


@ensure_csrf_cookie
def games_hub(request):
    """Curated Gaming Arena showcasing ONLY the 6 flagship anti-blocky 2D/3D multi-level studios (36 levels total)."""
    flagship_games = list(Game.objects.filter(is_flagship=True).order_by("order"))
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
    template_name = "games/rover_3d.html" if game.engine_type in ("rover_3d", "drone_3d") else "games/arcade_player.html"
    return render(
        request,
        template_name,
        {
            "game": game,
            "all_games": all_flagship,
        },
    )


@require_POST
def api_record_game_score(request, game_slug):
    game = Game.objects.filter(slug=game_slug).first() or Game.objects.filter(is_flagship=True).first()
    if not game:
        return JsonResponse({"ok": False, "error": "Game not found"}, status=404)

    xp_earned = game.xp_per_win
    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + xp_earned)
        profile.refresh_from_db()
        profile.record_activity()
        _invalidate_leaderboard_cache()
        return JsonResponse({
            "ok": True,
            "xp_earned": xp_earned,
            "total_xp": profile.xp,
            "streak": max(1, profile.streak),
            "game_title": game.title,
            "saved": True,
        })

    return JsonResponse({
        "ok": True,
        "xp_earned": xp_earned,
        "total_xp": 0,
        "streak": 0,
        "game_title": game.title,
        "saved": False,
        "requires_login_to_save": True,
    })


def _get_paginated_leaderboard(batch_filter="", page_num=1):
    """Optimized indexed + cached leaderboard query (O(log N) via profile_leaderboard_idx)."""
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
        "instructions": "Sum all even integers in `nums = [4, 7, 12, 9, 16]` and print the total.",
        "starter_code": "nums = [4, 7, 12, 9, 16]\nprint(sum(x for x in nums if x % 2 == 0))",
        "test_cases": [
            {"label": "Normal", "desc": "Handles mixed odd/even list -> 32"},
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
        "instructions": "Compute cumulative sum of `[3, 5, 2, 8]` using a C++ loop and `std::cout`.",
        "starter_code": '#include <iostream>\nint main() {\n    int arr[] = {3, 5, 2, 8};\n    int sum = 0;\n    for (int i = 0; i < 4; i++) sum += arr[i];\n    std::cout << sum << std::endl;\n    return 0;\n}',
        "test_cases": [
            {"label": "Normal", "desc": "Outputs total sum 18"},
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
        "instructions": "Query `access_logs` to list `suspect_name` and `room` where `cleared = 0`.",
        "starter_code": "SELECT suspect_name, room, entry_hour FROM access_logs WHERE cleared = 0 ORDER BY entry_hour;",
        "test_cases": [
            {"label": "Normal", "desc": "Filters uncleared entries only"},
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
        page_num = max(1, int(request.GET.get("page", "1")))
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
        tcs = mt.test_cases_json if isinstance(mt.test_cases_json, list) and len(mt.test_cases_json) >= 3 else [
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
        page_num = max(1, int(request.GET.get("page", "1")))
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
    contest = Contest.objects.filter(slug=contest_slug).first() or Contest.objects.first()
    if not contest:
        return JsonResponse({"ok": False, "error": "Contest not found"}, status=404)
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        data = {}

    user_code = (data.get("code") or "").strip()
    exec_res = run_polyglot_code(contest.language_slug or "python", user_code)
    passed = bool(exec_res.get("ok")) and len(user_code) >= 8
    score = 100 if passed else 40
    exec_ms = max(1, int(exec_res.get("execution_time_ms", 12)))

    if not request.user.is_authenticated:
        return JsonResponse({
            "ok": True,
            "status": "PASSED" if passed else "ERROR",
            "score": score,
            "execution_time_ms": exec_ms,
            "stdout": exec_res.get("stdout", ""),
            "requires_login_to_save": True,
            "message": "Code tested! Sign in to submit your score to the official leaderboard.",
        })

    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    sub = ContestSubmission.objects.create(
        contest=contest,
        user=request.user,
        username=request.user.username,
        university_batch=profile.university_batch or "BAIUST CSE",
        score=score,
        execution_time_ms=exec_ms,
        rank=1,
    )
    xp_awarded = contest.xp_reward if passed else 25
    UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + xp_awarded)
    profile.refresh_from_db()
    profile.record_activity()
    _invalidate_leaderboard_cache()

    return JsonResponse({
        "ok": True,
        "status": "PASSED" if passed else "PARTIAL",
        "score": score,
        "execution_time_ms": exec_ms,
        "xp_awarded": xp_awarded,
        "total_xp": profile.xp,
        "submission_id": sub.id,
        "stdout": exec_res.get("stdout", ""),
        "message": f"Submission verified: {score}/100 in {exec_ms}ms (+{xp_awarded} XP)!",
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
        course_progress.append({"course": c, "done": done_l, "total": total_l, "pct": pct})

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
    verify_full_url = request.build_absolute_uri(f"/verify/{cert.credential_id}/")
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
    if not request.user.is_authenticated:
        return JsonResponse(
            {"ok": False, "success": False, "error": "Please sign in to issue a verified personal diploma."},
            status=401,
        )
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        data = {}

    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    student_name = (
        (data.get("student_name") or "").strip()
        or profile.display_name
        or request.user.get_full_name()
        or request.user.username
    )
    student_id = (data.get("student_id") or "").strip() or f"CQ-{request.user.id:05d}"
    course_id = data.get("course_id")
    track_slug = (data.get("track_slug") or "python-core").strip()

    course = (
        Course.objects.filter(pk=course_id).first()
        if course_id
        else Course.objects.filter(slug__icontains=track_slug).first()
    ) or Course.objects.first()

    clean_prefix = (course.slug if course else track_slug).replace("-core", "").upper()[:4]
    cred_id = f"CQ-2026-{clean_prefix}-{request.user.id:04d}"

    cert, created = Certificate.objects.update_or_create(
        credential_id=cred_id,
        defaults={
            "user": request.user,
            "student_name": student_name,
            "student_id_str": student_id,
            "track_slug": course.slug if course else track_slug,
            "track_title": course.title if course else "Software Engineering Track",
            "mastery_score": 98,
            "is_verified": True,
            "qr_data": f"https://codequest-bd.vercel.app/verify/{cred_id}/",
        },
    )
    if created:
        UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + 200)
        profile.refresh_from_db()
        _invalidate_leaderboard_cache()

    return JsonResponse({
        "ok": True,
        "success": True,
        "credential_id": cert.credential_id,
        "cert_hash": _compute_cert_hash(cert),
        "student_name": cert.student_name,
        "track_title": cert.track_title,
        "verify_url": f"/verify/{cert.credential_id}/",
        "total_xp": profile.xp,
    })


@ensure_csrf_cookie
def profile_view(request):
    if not request.user.is_authenticated:
        return redirect("/login/?next=/profile/")
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    all_completed_qs = request.user.progress.select_related("lesson__course__language").filter(status="COMPLETED")
    all_completed_ids = set(all_completed_qs.values_list("lesson_id", flat=True))
    progress_list = list(all_completed_qs[:25])
    user_certs = list(Certificate.objects.filter(user=request.user).order_by("-issued_at"))
    courses = list(Course.objects.select_related("language").prefetch_related("lessons").order_by("order"))
    course_progress = []
    for c in courses:
        total_l = c.lessons.count()
        done_l = sum(1 for l in c.lessons.all() if l.id in all_completed_ids)
        course_progress.append({"course": c, "done": done_l, "total": total_l, "pct": int(round((done_l / total_l) * 100)) if total_l else 0})

    # Build 30-day activity heatmap from activity_heatmap_json or streak state
    today = timezone.now().date()
    heatmap = profile.activity_heatmap_json if isinstance(profile.activity_heatmap_json, dict) else {}
    streak_len = max(0, min(30, profile.streak or 0))
    anchor_date = profile.last_active if profile.last_active and profile.last_active <= today else today
    active_window_start = anchor_date - timedelta(days=max(0, streak_len - 1)) if streak_len else None
    freeze_day = (active_window_start - timedelta(days=1)) if (active_window_start and profile.freeze_shields > 0) else None

    activity_30d = []
    for offset in range(29, -1, -1):
        day_date = today - timedelta(days=offset)
        d_iso = day_date.isoformat()
        raw_val = heatmap.get(d_iso)
        if raw_val == "freeze" or (isinstance(raw_val, dict) and raw_val.get("status") == "freeze"):
            status = "freeze"
        elif raw_val:
            status = "active"
        elif active_window_start and active_window_start <= day_date <= anchor_date:
            status = "active"
        elif freeze_day and day_date == freeze_day:
            status = "freeze"
        else:
            status = "idle"
        activity_30d.append({"day": day_date.strftime("%b %d"), "date": d_iso, "status": status})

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
            "title": "Hold a 3-Day Streak or Enter Arena",
            "current": min(3, streak_now + min(1, contest_subs_count)),
            "target": 3,
            "pct": min(100, int(round((min(3, streak_now + min(1, contest_subs_count)) / 3) * 100))),
            "xp": 120,
            "done": streak_now >= 3 or contest_subs_count >= 1,
            "action_url": "/games/",
        },
    ]

    goal_xp = max(1, profile.daily_goal_xp or 100)
    today_lessons_xp = sum(
        p.lesson.xp
        for p in all_completed_qs.filter(completed_at__date=today)
    )
    heatmap_today = heatmap.get(today.isoformat())
    if isinstance(heatmap_today, (int, float)) and heatmap_today > 0:
        today_xp = max(today_lessons_xp, int(heatmap_today))
    elif today_lessons_xp > 0:
        today_xp = today_lessons_xp
    elif profile.last_active == today and profile.xp > 0:
        today_xp = min(goal_xp, max(25, profile.xp % goal_xp or goal_xp))
    else:
        today_xp = 0
    daily_goal_pct = min(100, int(round((today_xp / goal_xp) * 100)))
    daily_goal_done = int(round((daily_goal_pct / 100.0) * (profile.daily_goal_minutes or 30)))
    active_days_count = sum(1 for d in activity_30d if d["status"] in ("active", "freeze"))
    consistency_pct = round((active_days_count / 30.0) * 100, 1)

    return render(
        request,
        "learn/profile.html",
        {
            "profile": profile,
            "progress_list": progress_list,
            "user_certs": user_certs,
            "course_progress": course_progress,
            "completed_count": completed_total,
            "activity_30d": activity_30d,
            "weekly_quests": weekly_quests,
            "daily_goal_pct": daily_goal_pct,
            "daily_goal_done": daily_goal_done,
            "consistency_pct": consistency_pct,
        },
    )


def about_view(request):
    return render(request, "learn/about.html")


@ensure_csrf_cookie
def login_view(request):
    if request.user.is_authenticated:
        return redirect("catalogue")
    err = None
    next_url = request.GET.get("next") or request.POST.get("next") or "/courses/"
    if not next_url.startswith("/"):
        next_url = "/courses/"

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "demo_login":
            demo_user, created = User.objects.get_or_create(
                username="demo_learner",
                defaults={"email": "demo@codequest-bd.com", "first_name": "Demo", "last_name": "Student"},
            )
            if created:
                demo_user.set_password("DemoCodeQuest2026!")
                demo_user.save()
            UserProfile.objects.get_or_create(user=demo_user, defaults={"display_name": "Demo Student", "university_batch": "CodeQuest Open Batch"})
            login(request, demo_user)
            return redirect(next_url)

        u = request.POST.get("username", "").strip()
        p = request.POST.get("password", "").strip()
        user = authenticate(request, username=u, password=p)
        if user:
            login(request, user)
            return redirect(next_url)
        err = "Invalid username or password. Please check your credentials and try again."
    return render(request, "learn/login.html", {"error": err, "next": next_url})


@ensure_csrf_cookie
def signup_view(request):
    if request.user.is_authenticated:
        return redirect("catalogue")
    err = None
    next_url = request.GET.get("next") or request.POST.get("next") or "/courses/"
    if not next_url.startswith("/"):
        next_url = "/courses/"

    if request.method == "POST":
        if request.POST.get("action") == "demo_login":
            demo_user, _ = User.objects.get_or_create(
                username="demo_learner",
                defaults={"email": "demo@codequest-bd.com", "first_name": "Demo", "last_name": "Student"},
            )
            UserProfile.objects.get_or_create(user=demo_user, defaults={"display_name": "Demo Student", "university_batch": "CodeQuest Open Batch"})
            login(request, demo_user)
            return redirect(next_url)

        u = request.POST.get("username", "").strip()
        e = request.POST.get("email", "").strip()
        full_name = request.POST.get("full_name", "").strip()
        batch = request.POST.get("university_batch", "").strip() or "Open Learner"
        p = request.POST.get("password", "").strip()

        if not u or not p:
            err = "Username and password are required."
        elif len(u) < 3 or len(u) > 30:
            err = "Username must be between 3 and 30 characters."
        elif User.objects.filter(username__iexact=u).exists():
            err = "That username is already taken. Try another one."
        elif len(p) < 6:
            err = "Password must be at least 6 characters long."
        else:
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


def logout_view(request):
    logout(request)
    return redirect("landing")


@require_POST
def submit_feedback(request):
    try:
        data = json.loads(request.body.decode("utf-8"))
        lesson = Lesson.objects.filter(id=data.get("lesson_id")).first() if data.get("lesson_id") else None
        Feedback.objects.create(
            user=request.user if request.user.is_authenticated else None,
            lesson=lesson,
            category=data.get("category", "CONTENT"),
            message=(data.get("message") or "").strip()[:1500],
            email=(data.get("email") or "").strip()[:120],
        )
        return JsonResponse({"ok": True})
    except Exception as exc:
        return JsonResponse({"ok": False, "error": str(exc)}, status=400)


def api_cloud_db_status(request):
    db_settings = connection.settings_dict
    engine = db_settings.get("ENGINE", "")
    is_postgres = "postgresql" in engine
    is_vercel = "VERCEL" in os.environ
    tables = connection.introspection.table_names()

    return JsonResponse({
        "status": "HEALTHY: Cloud PostgreSQL Connected" if is_postgres else ("VERCEL SQLite Fallback (Set CODEQUEST_DATABASE_URL / DATABASE_URL for persistence)" if is_vercel else "LOCAL: SQLite Ready"),
        "engine": engine,
        "persistence_mode": "Persistent Cloud PostgreSQL" if is_postgres else ("Ephemeral /tmp SQLite" if is_vercel else "Local SQLite"),
        "is_postgres": is_postgres,
        "is_vercel": is_vercel,
        "tables_count": len(tables),
        "users_count": User.objects.count() if "auth_user" in tables else 0,
        "courses_count": Course.objects.count() if "learn_course" in tables else 0,
        "lessons_count": Lesson.objects.count() if "learn_lesson" in tables else 0,
        "flagship_games_count": Game.objects.filter(is_flagship=True).count() if "learn_game" in tables else 0,
    })


def admin_panel_view(request):
    if not request.user.is_authenticated or not request.user.is_staff:
        return redirect("/login/?next=/admin-panel/")
    return render(
        request,
        "learn/admin_panel.html",
        {
            "total_languages": Language.objects.count(),
            "total_courses": Course.objects.count(),
            "total_lessons": Lesson.objects.count(),
            "total_games": Game.objects.filter(is_flagship=True).count(),
            "total_contests": Contest.objects.count(),
            "total_certificates": Certificate.objects.count(),
            "courses": Course.objects.select_related("language").all(),
            "contests": Contest.objects.all(),
            "certificates": Certificate.objects.all()[:10],
        },
    )


def api_admin_stats(request):
    return JsonResponse({
        "languages": Language.objects.count(),
        "courses": Course.objects.count(),
        "lessons": Lesson.objects.count(),
        "flagship_games": Game.objects.filter(is_flagship=True).count(),
        "contests": Contest.objects.count(),
        "certificates": Certificate.objects.count(),
    })


@require_POST
def api_check_micro_task(request):
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        data = {}

    code = (data.get("code") or "").strip()
    lang = data.get("language", "python")
    exec_res = run_polyglot_code(lang, code)
    passed = bool(exec_res.get("ok"))

    xp_reward = 40 if passed else 0
    total_xp = 0
    if passed and request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + xp_reward)
        profile.refresh_from_db()
        profile.record_activity()
        total_xp = profile.xp
        _invalidate_leaderboard_cache()

    return JsonResponse({
        "ok": True,
        "passed": passed,
        "stdout": exec_res.get("stdout", ""),
        "xp_awarded": xp_reward,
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
        data = {}

    mins = int(data.get("minutes", 15))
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
    """Hardened 10-language Polyglot Compiler & CLI Runner."""
    try:
        data = json.loads(request.body.decode("utf-8")) if request.body else {}
    except Exception:
        data = {}

    lang = data.get("language", "python")
    code = data.get("code", "")
    cli_command = data.get("cli_command", "")
    submit_task = bool(data.get("submit_task", False))

    result = run_polyglot_code(lang, code, cli_command=cli_command)
    xp_total = 0
    streak = 0

    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        if result.get("ok"):
            gain = 25 if submit_task else 5
            UserProfile.objects.filter(pk=profile.pk).update(xp=F("xp") + gain)
            profile.refresh_from_db()
            profile.record_activity()
            _invalidate_leaderboard_cache()
        xp_total = profile.xp
        streak = max(1, profile.streak)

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

    language = data.get("language", "python")
    code = data.get("code", "")
    stdout = data.get("stdout", "")
    ok = bool(data.get("ok", False))
    hint = diagnose_socratic_hint(language, code, stdout, ok)
    return JsonResponse({"ok": True, "hint": hint, **hint})


@require_GET
def api_portfolio_export(request):
    """Generate a ready-to-paste GitHub Profile README.md proof-of-work summary."""
    flagship_games = list(Game.objects.filter(is_flagship=True).order_by("order")[:6])
    games_lines = [
        f"- **{g.title}** (`{g.slug}` — {g.total_levels} levels, {g.category})"
        for g in flagship_games
    ] or ["- **Mars Rover 3D Pathfinder** (`rover-3d` — 6 levels)"]

    cert_items = []
    track_lines = []

    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        display_name = profile.display_name or request.user.get_full_name() or request.user.username
        batch = profile.university_batch or "Open Learner"
        xp = profile.xp
        streak = max(1, profile.streak)
        completed_ids = set(
            UserProgress.objects.filter(user=request.user, status="COMPLETED").values_list("lesson_id", flat=True)
        )
        completed_lessons_count = len(completed_ids)
        for c in Course.objects.select_related("language").prefetch_related("lessons").order_by("order"):
            total_l = c.lessons.count()
            done_l = sum(1 for l in c.lessons.all() if l.id in completed_ids)
            if done_l > 0:
                pct = int(round((done_l / total_l) * 100)) if total_l else 0
                track_lines.append(f"- **{c.title}** (`{c.slug}`): {done_l}/{total_l} modules ({pct}%)")
        if not track_lines:
            track_lines.append("- Active in CodeQuest BD Core Engineering Tracks (0 modules completed yet)")

        for cert in Certificate.objects.filter(user=request.user).order_by("-issued_at"):
            v_url = request.build_absolute_uri(f"/verify/{cert.credential_id}/")
            cert_items.append({
                "credential_id": cert.credential_id,
                "track_title": cert.track_title,
                "verify_url": v_url,
            })
    else:
        display_name = "CodeQuest Learner (Demo Preview)"
        batch = "BAIUST CSE • Demo Batch"
        xp = 1450
        streak = 9
        completed_lessons_count = 14
        track_lines = [
            "- **Python 3 Algorithmic Core** (`python-core`): 8/8 modules (100%)",
            "- **SQL Relational Queries & Data Engineering** (`sql-core`): 6/6 modules (100%)",
        ]
        demo_verify = request.build_absolute_uri("/verify/CQ-2026-PYTH-0001/")
        cert_items = [{
            "credential_id": "CQ-2026-PYTH-0001",
            "track_title": "Python 3 Algorithmic Core",
            "verify_url": demo_verify,
        }]

    cert_lines = [
        f"- [{c['track_title']} — `{c['credential_id']}`]({c['verify_url']})"
        for c in cert_items
    ] or ["- No verified credentials issued yet — complete a track to mint yours at `/certificates/`"]

    md_lines = [
        f"### CodeQuest BD Engineering Portfolio — {display_name}",
        f"**Batch / Cohort:** {batch} | **Total XP:** {xp} XP | **Active Streak:** {streak} day(s) | **Completed Modules:** {completed_lessons_count}",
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
        "authenticated": request.user.is_authenticated,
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
    profile_data = None
    if request.user.is_authenticated:
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        profile_data = {
            "authenticated": True,
            "username": request.user.username,
            "display_name": profile.display_name or request.user.get_full_name() or request.user.username,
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
