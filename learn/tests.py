import json
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.core.cache import cache
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from learn.models import (
    Badge,
    Certificate,
    CodeRunHistory,
    Cohort,
    Contest,
    Course,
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
from learn.templatetags.learn_extras import render_md
from learn.views import _resolve_flagship_game_for_course


@override_settings(RATE_LIMIT_ENABLED=False)
class CodeQuestFullStackTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = Client()
        self.user = User.objects.create_user(username="sakib_test", password="StrongPass2026!")
        self.profile, _ = UserProfile.objects.get_or_create(user=self.user)
        self.profile.display_name = "Sakib Test"
        self.profile.university_batch = "BAIUST CSE"
        self.profile.xp = 200
        self.profile.streak = 5
        self.profile.save()

        self.other_user = User.objects.create_user(username="other_learner", password="OtherPass2026!")
        self.staff_user = User.objects.create_user(
            username="staff_admin", password="StaffPass2026!", is_staff=True, is_superuser=True
        )
        self.staff_profile, _ = UserProfile.objects.get_or_create(user=self.staff_user)
        self.staff_profile.role = "INSTRUCTOR"
        self.staff_profile.save()

        self.lang = Language.objects.create(
            name="Python 3", slug="python", short_code="PY", category="Backend", summary="Python core", order=1
        )
        self.rust_lang = Language.objects.create(
            name="Rust", slug="rust", short_code="RS", category="Systems", summary="Rust core", order=2
        )
        self.course = Course.objects.create(
            language=self.lang,
            title="Python 3 Algorithmic Core",
            slug="python-core",
            description="Focused 10-15 minute Python modules",
            level="Beginner",
            order=1,
            xp_reward=300,
            video_url="/static/videos/02_python_loops_rover.mp4",
        )
        self.rust_course = Course.objects.create(
            language=self.rust_lang,
            title="Rust 1.85 Ownership & Safety",
            slug="rust-core",
            description="Safe systems Rust",
            level="Intermediate",
            order=2,
            xp_reward=260,
        )
        self.lesson1 = Lesson.objects.create(
            course=self.course,
            title="Print & Output",
            slug="print-syntax",
            order=1,
            est_minutes=10,
            xp=50,
            body_md="Use print() to display output.",
            task_prompt="Print Hello",
            starter_code='print("Hello")',
            solution='print("Hello")',
            tests_json=[{"id": "t1", "desc": "Prints Hello", "type": "output_contains", "expected": "Hello"}],
            hints_json=["Use print()"],
        )
        self.lesson2 = Lesson.objects.create(
            course=self.course,
            title="For Loops",
            slug="for-loops",
            order=2,
            est_minutes=12,
            xp=60,
            body_md="Use for loops.",
            task_prompt="Loop 3 times",
            starter_code="for i in range(3):\n    print(i)",
            solution="for i in range(3):\n    print(i)",
            tests_json=[{"id": "t1", "desc": "Prints 2", "type": "output_contains", "expected": "2"}],
            hints_json=["Use range(3)"],
        )
        self.game_3d = Game.objects.create(
            slug="rover-3d",
            title="Mars Rover 3D Pathfinder",
            tagline="Steer a 3D rover",
            description="3D WebGL rover coding studio",
            category="3D WebGL",
            xp_per_win=120,
            order=1,
            is_flagship=True,
            engine_type="rover_3d",
            total_levels=6,
        )
        self.game_type = Game.objects.create(
            slug="codetype-velocity",
            title="CodeType Velocity Arena",
            tagline="Code typing speed",
            description="Gamified multi-language typing",
            category="Syntax Reflex",
            xp_per_win=90,
            order=2,
            is_flagship=True,
            engine_type="codetype",
            total_levels=6,
        )
        self.contest = Contest.objects.create(
            slug="algo-sprint-test",
            title="Algo Sprint",
            category="ALGO_SPRINT",
            description="Print 42",
            language_slug="python",
            xp_reward=250,
            ends_at=timezone.now() + timedelta(days=7),
            test_cases_json=[{"input": "default", "expected": "42"}],
        )
        self.micro_task = MicroTask.objects.create(
            lesson=self.lesson1,
            task_number=1,
            title="Sum Evens",
            instructions="Print 32",
            xp_reward=40,
            test_cases_json=[{"name": "Normal", "expected": "32"}],
        )
        self.cohort = Cohort.objects.create(
            name="BAIUST CSE 19th",
            slug="baiust-19",
            join_code="BAIUST19",
            lead=self.staff_user,
        )
        self.cohort.members.add(self.user)
        Badge.objects.create(slug="first-code", name="First Code", description="100 XP", xp_required=100)

    def test_public_overview_owasp_2026_headers_and_cdn_csp(self):
        res = self.client.get(reverse("landing"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "CodeQuest")
        self.assertContains(res, "Log in")
        self.assertEqual(res["X-Content-Type-Options"], "nosniff")
        self.assertEqual(res["X-Frame-Options"], "DENY")
        self.assertEqual(res["Referrer-Policy"], "strict-origin-when-cross-origin")
        self.assertEqual(res["Cross-Origin-Opener-Policy"], "same-origin")
        self.assertIn("Permissions-Policy", res)
        csp = res["Content-Security-Policy"]
        self.assertIn("form-action 'self'", csp)
        self.assertIn("https://objects.githubusercontent.com", csp)
        self.assertIn("https://*.r2.dev", csp)
        self.assertIn("wasm-unsafe-eval", csp)
        self.assertIn("worker-src", csp)

    def test_decoy_admin_returns_404_and_no_admin_url_context_leak(self):
        res = self.client.get("/admin/")
        self.assertEqual(res.status_code, 404)
        home = self.client.get(reverse("landing"))
        self.assertNotIn("ADMIN_URL", home.context)
        self.assertNotIn("nav_languages", home.context)

    def test_rust_core_linked_game_consistency(self):
        slug, _ = _resolve_flagship_game_for_course(self.rust_course)
        self.assertEqual(slug, "rover-3d")

    def test_course_syllabus_and_guest_vs_auth_lesson_gating(self):
        res = self.client.get(reverse("course_detail", args=[self.course.slug]))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "02_python_loops_rover.mp4")

        r1 = self.client.get(reverse("lesson_detail", args=[self.course.slug, self.lesson1.slug]))
        self.assertEqual(r1.status_code, 200)
        self.assertContains(r1, "lesson-code-editor")

        r2 = self.client.get(reverse("lesson_detail", args=[self.course.slug, self.lesson2.slug]))
        self.assertEqual(r2.status_code, 200)
        self.assertTrue(r2.context["is_locked_for_guest"])
        self.assertContains(r2, "Module 2")
        self.assertContains(r2, "/login/?next=")

        # Guest cannot submit Module 2 API directly
        r2_api = self.client.post(
            reverse("api_check_lesson", args=[self.lesson2.id]),
            data=json.dumps({"code": "for i in range(3):\n    print(i)"}),
            content_type="application/json",
        )
        self.assertEqual(r2_api.status_code, 401)

        self.client.login(username="sakib_test", password="StrongPass2026!")
        r2_auth = self.client.get(reverse("lesson_detail", args=[self.course.slug, self.lesson2.slug]))
        self.assertEqual(r2_auth.status_code, 200)
        self.assertContains(r2_auth, "lesson-code-editor")

    def test_game_progress_deduplication_kills_xp_farming(self):
        self.client.login(username="sakib_test", password="StrongPass2026!")

        # First Level 1 clear awards +120 XP
        r1 = self.client.post(
            reverse("api_record_game_score", args=[self.game_3d.slug]),
            data=json.dumps({"level": 1, "stars": 2, "best_steps_or_wpm": 8}),
            content_type="application/json",
        )
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.json()["xp_earned"], 120)
        self.assertFalse(r1.json()["already_cleared"])
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.xp, 320)

        # Repeat Level 1 clear awards 0 XP (updates stars only)
        r_dup = self.client.post(
            reverse("api_record_game_score", args=[self.game_3d.slug]),
            data=json.dumps({"level": 1, "stars": 3, "best_steps_or_wpm": 6}),
            content_type="application/json",
        )
        self.assertEqual(r_dup.status_code, 200)
        self.assertEqual(r_dup.json()["xp_earned"], 0)
        self.assertTrue(r_dup.json()["already_cleared"])
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.xp, 320)
        gp = GameProgress.objects.get(user=self.user, game=self.game_3d, level_number=1)
        self.assertEqual(gp.stars, 3)

        # Level 2 clear awards fresh +120 XP
        r2 = self.client.post(
            reverse("api_record_game_score", args=[self.game_3d.slug]),
            data=json.dumps({"level": 2, "stars": 3}),
            content_type="application/json",
        )
        self.assertEqual(r2.json()["xp_earned"], 120)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.xp, 440)

    def test_polyglot_execution_isolated_sandbox_and_payload_guard(self):
        samples = [
            ("python", 'print("PY_OK", 2 + 3)'),
            ("javascript", 'const x = 5; console.log(`JS_OK ${x}`)'),
            ("c", '#include <stdio.h>\nint main(){ printf("C_OK\\n"); return 0; }'),
            ("cpp", '#include <iostream>\nint main(){ std::cout << "CPP_OK" << std::endl; return 0; }'),
            ("rust", 'fn main(){ println!("RUST_OK"); }'),
            ("java", 'public class Main{ public static void main(String[] a){ System.out.println("JAVA_OK"); } }'),
            ("sql", "SELECT name FROM students LIMIT 2;"),
            ("php", '<?php echo "PHP_OK"; ?>'),
            ("bash", 'echo "BASH_OK"'),
            ("html", "<h1>HTML_OK</h1>"),
        ]
        for lang, code in samples:
            r = self.client.post(
                reverse("api_terminal_execute"),
                data=json.dumps({"language": lang, "code": code}),
                content_type="application/json",
            )
            self.assertEqual(r.status_code, 200, f"Failed for {lang}")
            self.assertTrue(r.json()["ok"], f"{lang} failed: {r.json()}")

        # Python sandbox blocks RCE, dunders, format_map, exponent bombs, and infinite loops cleanly
        malicious_cases = [
            'import os; os.system("whoami")',
            'open("secret.txt")',
            '().__class__.__bases__',
            '"{0.__class__}".format(1)',
            'print(2 ** 999999)',
        ]
        for malicious in malicious_cases:
            r = self.client.post(
                reverse("api_terminal_execute"),
                data=json.dumps({"language": "python", "code": malicious}),
                content_type="application/json",
            )
            self.assertEqual(r.status_code, 200)
            self.assertFalse(r.json()["ok"], f"Sandbox failed to block: {malicious}")
            self.assertIn("SecurityError", r.json()["stdout"])

        # Infinite loop killed cleanly by isolated subprocess timeout
        r_loop = self.client.post(
            reverse("api_terminal_execute"),
            data=json.dumps({"language": "python", "code": "while True:\n    pass"}),
            content_type="application/json",
        )
        self.assertEqual(r_loop.status_code, 200)
        self.assertFalse(r_loop.json()["ok"])
        self.assertIn("TimeoutError", r_loop.json()["stdout"])

        # SQLite infinite recursive CTE aborted by progress handler
        r_cte = self.client.post(
            reverse("api_terminal_execute"),
            data=json.dumps({
                "language": "sql",
                "code": "WITH RECURSIVE cnt(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM cnt) SELECT MAX(x) FROM cnt;",
            }),
            content_type="application/json",
        )
        self.assertEqual(r_cte.status_code, 200)
        self.assertFalse(r_cte.json()["ok"])

        # >64KB payload rejected with HTTP 413
        huge = json.dumps({"language": "python", "code": "x = '" + ("A" * 70000) + "'"})
        r_413 = self.client.post(reverse("api_terminal_execute"), data=huge, content_type="application/json")
        self.assertEqual(r_413.status_code, 413)

    def test_certificate_completion_gate_and_hmac_verification(self):
        # Guest -> 401
        r_guest = self.client.post(
            reverse("api_claim_certificate"),
            data=json.dumps({"course_id": self.course.id}),
            content_type="application/json",
        )
        self.assertEqual(r_guest.status_code, 401)

        # Authenticated student at 0% completion -> 403 Forbidden!
        self.client.login(username="sakib_test", password="StrongPass2026!")
        r_zero = self.client.post(
            reverse("api_claim_certificate"),
            data=json.dumps({"course_id": self.course.id}),
            content_type="application/json",
        )
        self.assertEqual(r_zero.status_code, 403)
        self.assertFalse(r_zero.json()["success"])

        # Complete both lessons (100% >= 80%) -> Diploma unlocks!
        UserProgress.objects.create(user=self.user, lesson=self.lesson1, status="COMPLETED", best_score=96)
        UserProgress.objects.create(user=self.user, lesson=self.lesson2, status="COMPLETED", best_score=92)
        r_cert = self.client.post(
            reverse("api_claim_certificate"),
            data=json.dumps({"course_id": self.course.id}),
            content_type="application/json",
        )
        self.assertEqual(r_cert.status_code, 200)
        cdata = r_cert.json()
        self.assertTrue(cdata["success"])
        self.assertEqual(cdata["mastery_score"], 94)
        self.assertTrue(Certificate.objects.filter(credential_id=cdata["credential_id"]).exists())

        ver = self.client.get(cdata["verify_url"])
        self.assertEqual(ver.status_code, 200)
        self.assertContains(ver, cdata["cert_hash"])

    def test_anti_exploit_lesson_contest_drill_sync_and_playground_cap(self):
        self.client.login(username="sakib_test", password="StrongPass2026!")

        # 1. Empty lesson check NEVER defaults passed=True
        r_empty = self.client.post(
            reverse("api_check_lesson", args=[self.lesson1.id]),
            data=json.dumps({}),
            content_type="application/json",
        )
        self.assertEqual(r_empty.status_code, 200)
        self.assertFalse(r_empty.json()["passed"])
        self.assertEqual(r_empty.json()["xp_awarded"], 0)

        # 2. Guest sync restricted strictly to Module 1 (skips Module 2)
        r_sync = self.client.post(
            reverse("api_sync_guest_progress"),
            data=json.dumps({"completed_ids": [self.lesson1.id, self.lesson2.id]}),
            content_type="application/json",
        )
        self.assertEqual(r_sync.status_code, 200)
        self.assertEqual(r_sync.json()["synced_count"], 1)
        self.assertFalse(UserProgress.objects.filter(user=self.user, lesson=self.lesson2, status="COMPLETED").exists())

        # 3. Contest judge checks real expected output + deduplicates XP
        r_bad_ct = self.client.post(
            reverse("api_submit_contest", args=[self.contest.slug]),
            data=json.dumps({"code": "print('wrong_output')"}),
            content_type="application/json",
        )
        self.assertEqual(r_bad_ct.json()["score"], 0)
        self.assertEqual(r_bad_ct.json()["xp_awarded"], 0)

        r_ok_ct = self.client.post(
            reverse("api_submit_contest", args=[self.contest.slug]),
            data=json.dumps({"code": "ans = 21 * 2\nprint(ans)"}),
            content_type="application/json",
        )
        self.assertEqual(r_ok_ct.json()["score"], 100)
        self.assertEqual(r_ok_ct.json()["xp_awarded"], 250)

        # Second identical winning contest submission awards 0 XP
        r_dup_ct = self.client.post(
            reverse("api_submit_contest", args=[self.contest.slug]),
            data=json.dumps({"code": "ans = 21 * 2\nprint(ans)"}),
            content_type="application/json",
        )
        self.assertEqual(r_dup_ct.json()["xp_awarded"], 0)

        # 4. Micro-task verifies stdout & deduplicates XP
        r_mt_fail = self.client.post(
            reverse("api_check_micro_task"),
            data=json.dumps({"task_id": self.micro_task.id, "language": "python", "code": "print(999)"}),
            content_type="application/json",
        )
        self.assertFalse(r_mt_fail.json()["passed"])
        self.assertEqual(r_mt_fail.json()["xp_awarded"], 0)

        r_mt_ok = self.client.post(
            reverse("api_check_micro_task"),
            data=json.dumps({"task_id": self.micro_task.id, "language": "python", "code": "print(32)"}),
            content_type="application/json",
        )
        self.assertTrue(r_mt_ok.json()["passed"])
        self.assertEqual(r_mt_ok.json()["xp_awarded"], 40)

        r_mt_dup = self.client.post(
            reverse("api_check_micro_task"),
            data=json.dumps({"task_id": self.micro_task.id, "language": "python", "code": "print(32)"}),
            content_type="application/json",
        )
        self.assertEqual(r_mt_dup.json()["xp_awarded"], 0)

        # 5. Playground ignores submit_task multiplier and caps at 50 XP/day
        xp_before = UserProfile.objects.get(user=self.user).xp
        for _ in range(15):
            r_pg = self.client.post(
                reverse("api_terminal_execute"),
                data=json.dumps({"language": "python", "code": "print(1)", "submit_task": True}),
                content_type="application/json",
            )
            self.assertLessEqual(r_pg.json()["xp_gained"], 5)
        xp_after = UserProfile.objects.get(user=self.user).xp
        self.assertEqual(xp_after - xp_before, 50)
        self.assertGreaterEqual(CodeRunHistory.objects.filter(user=self.user).count(), 1)

        # 6. Daily goal handles non-integer gracefully (400, not 500)
        r_goal_bad = self.client.post(
            reverse("api_update_daily_goal"),
            data=json.dumps({"minutes": "not-a-number"}),
            content_type="application/json",
        )
        self.assertEqual(r_goal_bad.status_code, 400)

        # 7. Feedback validates category & non-empty message
        r_fb_bad = self.client.post(
            reverse("submit_feedback"),
            data=json.dumps({"category": "HACKED", "message": "hi"}),
            content_type="application/json",
        )
        self.assertEqual(r_fb_bad.status_code, 400)
        r_fb_empty = self.client.post(
            reverse("submit_feedback"),
            data=json.dumps({"category": "BUG", "message": "   "}),
            content_type="application/json",
        )
        self.assertEqual(r_fb_empty.status_code, 400)

    def test_auth_hardening_demo_removal_open_redirect_post_logout_and_argon2(self):
        # 1. Demo login completely rejected on both /login/ and /signup/
        r_demo_in = self.client.post(reverse("login_view"), {"action": "demo_login"})
        self.assertEqual(r_demo_in.status_code, 400)
        self.assertFalse(User.objects.filter(username="demo_learner").exists())

        r_demo_up = self.client.post(reverse("signup_view"), {"action": "demo_login"})
        self.assertEqual(r_demo_up.status_code, 400)
        self.assertFalse(User.objects.filter(username="demo_learner").exists())

        # 2. Open redirect guard blocks //evil.example and https://evil.example
        r_redir = self.client.post(
            reverse("login_view"),
            {"username": "sakib_test", "password": "StrongPass2026!", "next": "//evil.example"},
        )
        self.assertRedirects(r_redir, "/courses/", fetch_redirect_response=False)

        # 3. GET /logout/ -> 405 Method Not Allowed; POST /logout/ -> 302
        self.assertEqual(self.client.get(reverse("logout_view")).status_code, 405)
        self.assertEqual(self.client.post(reverse("logout_view")).status_code, 302)

        # 4. Weak passwords rejected on signup; strong 12-char password hashes with Argon2id!
        for weak_pw in ("123456", "password123", "abcdefghij"):
            r_weak = self.client.post(
                reverse("signup_view"),
                {"username": "new_coder", "email": "new@codequest-bd.com", "password": weak_pw},
            )
            self.assertEqual(r_weak.status_code, 200)
            self.assertFalse(User.objects.filter(username="new_coder").exists())

        r_strong = self.client.post(
            reverse("signup_view"),
            {"username": "argon_coder", "email": "argon@codequest-bd.com", "password": "CodeQuest2026!Secure"},
        )
        self.assertRedirects(r_strong, "/courses/", fetch_redirect_response=False)
        created_u = User.objects.get(username="argon_coder")
        self.assertTrue(created_u.password.startswith("argon2$"), f"Expected argon2 hash, got {created_u.password[:15]}")

    def test_rbac_admin_apis_cohort_and_multi_level_user_panel(self):
        # 1. Admin & DB Status APIs deny guests & regular learners (403)
        for url in (
            reverse("api_admin_stats"),
            reverse("api_cloud_db_status"),
            reverse("api_admin_users"),
        ):
            self.assertEqual(self.client.get(url).status_code, 403)

        self.assertEqual(self.client.get(reverse("api_portfolio_export")).status_code, 401)

        self.client.login(username="sakib_test", password="StrongPass2026!")
        for url in (
            reverse("api_admin_stats"),
            reverse("api_cloud_db_status"),
            reverse("api_admin_users"),
        ):
            self.assertEqual(self.client.get(url).status_code, 403)

        # Regular student denied Cohort Command (403)
        self.assertEqual(self.client.get(reverse("cohort_detail_view", args=[self.cohort.slug])).status_code, 403)

        # 2. Profile 8-tab datasets + Cache-Control: no-store
        prof = self.client.get(reverse("profile_view"))
        self.assertEqual(prof.status_code, 200)
        self.assertIn("no-store", prof["Cache-Control"])
        for ctx_key in ("mastery_radar", "module_matrix", "game_trophy_vault", "activity_90d", "ring_dashoffset", "track_certificates"):
            self.assertIn(ctx_key, prof.context)

        # 3. Snippets CRUD + cross-user IDOR protection
        r_sn = self.client.post(
            reverse("api_snippets_list_create"),
            data=json.dumps({"title": "BFS Helper", "language": "python", "code": "print('bfs')", "is_public": True}),
            content_type="application/json",
        )
        self.assertEqual(r_sn.status_code, 200)
        snip_id = r_sn.json()["snippet"]["id"]
        self.assertEqual(len(self.client.get(reverse("api_snippets_list_create")).json()["snippets"]), 1)

        # Other user cannot delete sakib_test's snippet (404 IDOR block)
        other_client = Client()
        other_client.login(username="other_learner", password="OtherPass2026!")
        r_idor = other_client.delete(reverse("api_snippet_delete", args=[snip_id]))
        self.assertEqual(r_idor.status_code, 404)
        self.assertTrue(SavedSnippet.objects.filter(pk=snip_id).exists())

        # 4. Public portfolio /u/<username>/ & Design Preview /design-preview/
        pub = other_client.get(reverse("public_profile_view", args=["sakib_test"]))
        self.assertEqual(pub.status_code, 200)
        self.assertContains(pub, "Sakib Test")
        self.assertEqual(len(pub.context["public_snippets"]), 1)
        self.assertEqual(pub.context["public_snippets"][0].title, "BFS Helper")
        self.assertEqual(self.client.get(reverse("design_preview")).status_code, 200)

        # 5. Profile identity update, password change & session revocation
        r_upd = self.client.post(
            reverse("api_update_profile"),
            data=json.dumps({"display_name": "Sakib Pro", "bio": "Systems Engineer", "github_username": "Sakib20050413", "preferred_lang": "bn"}),
            content_type="application/json",
        )
        self.assertEqual(r_upd.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.preferred_lang, "bn")
        self.assertEqual(self.profile.github_username, "Sakib20050413")

        r_pw = self.client.post(
            reverse("api_change_password"),
            data=json.dumps({
                "current_password": "StrongPass2026!",
                "new_password": "UpdatedPass2026!Ok",
                "confirm_password": "UpdatedPass2026!Ok",
            }),
            content_type="application/json",
        )
        self.assertEqual(r_pw.status_code, 200)

        # Revoke a fake extra session cleanly
        extra_s = Session.objects.create(
            session_key="extra_test_session_key_123456",
            session_data="e30=",
            expire_date=timezone.now() + timedelta(days=1),
        )
        UserSessionAudit.objects.create(user=self.user, session_key=extra_s.session_key, ip_address="127.0.0.1")
        r_rev = self.client.post(
            reverse("api_profile_sessions_revoke") if False else reverse("api_revoke_session"),
            data=json.dumps({"revoke_others": True}),
            content_type="application/json",
        )
        self.assertEqual(r_rev.status_code, 200)
        self.assertFalse(Session.objects.filter(session_key=extra_s.session_key).exists())

        # Owner deletes snippet cleanly
        self.assertEqual(self.client.delete(reverse("api_snippet_delete", args=[snip_id])).status_code, 200)

        # 6. Staff accesses Admin APIs, promotes role, updates video URL & exports Cohort CSV
        staff_client = Client()
        staff_client.login(username="staff_admin", password="StaffPass2026!")
        self.assertEqual(staff_client.get(reverse("api_admin_stats")).status_code, 200)
        self.assertEqual(staff_client.get(reverse("api_cloud_db_status")).status_code, 200)
        self.assertEqual(staff_client.get(reverse("api_admin_users")).status_code, 200)

        r_role = staff_client.post(
            reverse("api_admin_users"),
            data=json.dumps({"user_id": self.user.id, "role": "COHORT_LEAD"}),
            content_type="application/json",
        )
        self.assertEqual(r_role.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.role, "COHORT_LEAD")

        r_vid = staff_client.post(
            reverse("api_admin_video_url"),
            data=json.dumps({"lesson_id": self.lesson1.id, "video_url": "https://objects.githubusercontent.com/demo/mod01.mp4"}),
            content_type="application/json",
        )
        self.assertEqual(r_vid.status_code, 200)
        self.lesson1.refresh_from_db()
        self.assertEqual(self.lesson1.video_url, "https://objects.githubusercontent.com/demo/mod01.mp4")

        r_csv = staff_client.get(reverse("cohort_detail_view", args=[self.cohort.slug]) + "?format=csv")
        self.assertEqual(r_csv.status_code, 200)
        self.assertIn("text/csv", r_csv["Content-Type"])
        self.assertIn("sakib_test", r_csv.content.decode("utf-8"))

        # 7. Bleach XSS sanitization in render_md
        sanitized = str(render_md("Hello `code` <script>alert('xss')</script>"))
        self.assertNotIn("<script>", sanitized)
        self.assertIn("<code>code</code>", sanitized)

    def test_csrf_enforced_on_api_post(self):
        csrf_client = Client(enforce_csrf_checks=True)
        r = csrf_client.post(
            reverse("api_terminal_execute"),
            data=json.dumps({"language": "python", "code": "print(1)"}),
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 403)


@override_settings(RATE_LIMIT_ENABLED=True)
class CodeQuestBruteForceSecurityTest(TestCase):
    def setUp(self):
        cache.clear()
        self.victim = User.objects.create_user(username="victim_learner", password="VictimStrong2026!")

    def test_spoofed_xff_headers_cannot_bypass_login_lockout(self):
        client = Client()
        statuses = []
        for i in range(6):
            r = client.post(
                "/login/",
                {"username": "victim_learner", "password": f"WrongPass{i}!"},
                HTTP_X_FORWARDED_FOR=f"198.51.100.{i + 1}",
                REMOTE_ADDR="203.0.113.50",
            )
            statuses.append(r.status_code)
            if r.status_code == 429:
                self.assertIn("Retry-After", r)
        self.assertIn(429, statuses, f"Spoofed X-Forwarded-For bypassed lockout! Statuses: {statuses}")

    def test_distributed_per_account_lockout_across_distinct_ips(self):
        client = Client()
        # 5 distinct IPs fail against same username -> 6th IP locked BEFORE password verification
        for i in range(5):
            client.post(
                "/login/",
                {"username": "victim_learner", "password": "WrongPassword99!"},
                REMOTE_ADDR=f"10.10.0.{i + 1}",
            )
        r_locked = client.post(
            "/login/",
            {"username": "victim_learner", "password": "VictimStrong2026!"},
            REMOTE_ADDR="10.10.0.99",
        )
        self.assertEqual(r_locked.status_code, 429)
        self.assertIn("Retry-After", r_locked)

    def test_hidden_admin_login_rate_limited_429(self):
        client = Client()
        admin_login_path = f"/{settings.ADMIN_URL}/login/"
        blocked = False
        for i in range(12):
            r = client.post(
                admin_login_path,
                {"username": "root_probe", "password": f"bad{i}"},
                REMOTE_ADDR="192.0.2.77",
            )
            if r.status_code == 429:
                blocked = True
                self.assertIn("Retry-After", r)
                break
        self.assertTrue(blocked, "Hidden Django admin login was not protected by 429 brute-force limiter!")
