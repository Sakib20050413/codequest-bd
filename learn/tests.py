import json
from datetime import timedelta
from django.core.cache import cache
from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from learn.models import (
    Badge, Certificate, Contest, Course, Game, Language, Lesson, UserProfile, UserProgress
)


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
        self.lang = Language.objects.create(
            name="Python 3", slug="python", short_code="PY", category="Backend", summary="Python core", order=1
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
            tests_json=[],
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
            starter_code='for i in range(3):\n    print(i)',
            solution='for i in range(3):\n    print(i)',
            tests_json=[],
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
            description="Solve fast",
            language_slug="python",
            xp_reward=250,
            ends_at=timezone.now() + timedelta(days=7),
        )
        Badge.objects.create(slug="first-code", name="First Code", description="100 XP", xp_required=100)

    def test_public_overview_without_login(self):
        res = self.client.get(reverse("landing"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "CodeQuest")
        self.assertContains(res, "01_platform_overview.mp4")
        self.assertContains(res, "Log in")
        # OWASP security headers check
        self.assertEqual(res["X-Content-Type-Options"], "nosniff")
        self.assertEqual(res["X-Frame-Options"], "SAMEORIGIN")
        self.assertIn("Content-Security-Policy", res)

    def test_decoy_admin_returns_404(self):
        res = self.client.get("/admin/")
        self.assertEqual(res.status_code, 404)

    def test_course_syllabus_and_guest_vs_auth_lesson_gating(self):
        # Public syllabus works without login
        res = self.client.get(reverse("course_detail", args=[self.course.slug]))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "02_python_loops_rover.mp4")

        # Lesson 1 open preview for guests
        r1 = self.client.get(reverse("lesson_detail", args=[self.course.slug, self.lesson1.slug]))
        self.assertEqual(r1.status_code, 200)
        self.assertContains(r1, "lesson-code-editor")

        # Lesson 2 cleanly prompts login for guests
        r2 = self.client.get(reverse("lesson_detail", args=[self.course.slug, self.lesson2.slug]))
        self.assertEqual(r2.status_code, 200)
        self.assertContains(r2, "Sign in to continue Module 2")

        # Logged-in user unlocks Lesson 2
        self.client.login(username="sakib_test", password="StrongPass2026!")
        r2_auth = self.client.get(reverse("lesson_detail", args=[self.course.slug, self.lesson2.slug]))
        self.assertEqual(r2_auth.status_code, 200)
        self.assertContains(r2_auth, "lesson-code-editor")

    def test_curated_flagship_games_and_score_persistence(self):
        hub = self.client.get(reverse("games_hub"))
        self.assertEqual(hub.status_code, 200)
        self.assertContains(hub, "Mars Rover 3D Pathfinder")
        self.assertContains(hub, "CodeType Velocity Arena")

        g3 = self.client.get(reverse("game_play", args=[self.game_3d.slug]))
        self.assertEqual(g3.status_code, 200)
        self.assertContains(g3, "games_3d.js")

        gt = self.client.get(reverse("game_play", args=[self.game_type.slug]))
        self.assertEqual(gt.status_code, 200)
        self.assertContains(gt, "codetype_arena.js")

        self.client.login(username="sakib_test", password="StrongPass2026!")
        sc = self.client.post(reverse("api_record_game_score", args=[self.game_3d.slug]))
        self.assertEqual(sc.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.xp, 320)

    def test_10_language_polyglot_execution_and_security_sandbox(self):
        samples = [
            ("python", 'print("PY_OK", 2 + 3)'),
            ("javascript", 'console.log("JS_OK")'),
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
            data = r.json()
            self.assertTrue(data["ok"], f"{lang} failed: {data}")

        # Verify Python sandbox blocks RCE attempts
        for malicious in ['import os; os.system("whoami")', 'open("secret.txt")', '().__class__.__bases__']:
            r = self.client.post(
                reverse("api_terminal_execute"),
                data=json.dumps({"language": "python", "code": malicious}),
                content_type="application/json",
            )
            self.assertEqual(r.status_code, 200)
            self.assertFalse(r.json()["ok"], f"Sandbox failed to block: {malicious}")
            self.assertIn("SecurityError", r.json()["stdout"])

    def test_optimized_leaderboard_and_certificates(self):
        lb = self.client.get(reverse("api_leaderboard") + "?batch=BAIUST%20CSE")
        self.assertEqual(lb.status_code, 200)
        self.assertGreaterEqual(len(lb.json()["rows"]), 1)

        # Guest cannot claim certificate
        r_guest = self.client.post(
            reverse("api_claim_certificate"),
            data=json.dumps({"course_id": self.course.id}),
            content_type="application/json",
        )
        self.assertEqual(r_guest.status_code, 401)

        # Authenticated learner mints & verifies 300-DPI certificate
        self.client.login(username="sakib_test", password="StrongPass2026!")
        r_cert = self.client.post(
            reverse("api_claim_certificate"),
            data=json.dumps({"course_id": self.course.id}),
            content_type="application/json",
        )
        self.assertEqual(r_cert.status_code, 200)
        cdata = r_cert.json()
        self.assertTrue(cdata["success"])
        self.assertTrue(Certificate.objects.filter(credential_id=cdata["credential_id"]).exists())

        ver = self.client.get(cdata["verify_url"])
        self.assertEqual(ver.status_code, 200)
        self.assertContains(ver, "Download 300-DPI PNG")
        self.assertContains(ver, "Add to LinkedIn")
        self.assertContains(ver, cdata["cert_hash"])

    def test_dual_theme_socratic_coach_wasm_csp_and_portfolio_export(self):
        # 1. Playable Hero Rover + Dual Theme Toggle + WASM CSP headers
        home = self.client.get(reverse("landing"))
        self.assertEqual(home.status_code, 200)
        self.assertContains(home, "hero-rover-canvas")
        self.assertContains(home, "cq-theme-toggle")
        self.assertIn("wasm-unsafe-eval", home["Content-Security-Policy"])
        self.assertIn("worker-src", home["Content-Security-Policy"])

        # 2. Playground loads WASM runtime engine
        pg = self.client.get(reverse("playground"))
        self.assertEqual(pg.status_code, 200)
        self.assertContains(pg, "wasm_runtime.js")

        # 3. Contests page renders Micro-Task Drills + Podium + Your Current Rank bar
        ct = self.client.get(reverse("contests_hub"))
        self.assertEqual(ct.status_code, 200)
        self.assertContains(ct, "Post-Lesson Micro-Task Drills")
        self.assertContains(ct, "Weekly Boss")

        # 4. Bilingual Socratic Debugging Coach API
        hint_res = self.client.post(
            reverse("api_socratic_hint"),
            data=json.dumps({
                "language": "python",
                "code": "for i in range(5)\n    print(i)",
                "stdout": "SyntaxError: expected ':'",
                "ok": False,
            }),
            content_type="application/json",
        )
        self.assertEqual(hint_res.status_code, 200)
        hdata = hint_res.json()
        self.assertTrue(hdata.get("en"))
        self.assertTrue(hdata.get("bn"))

        # 5. Theme persistence + Profile 30-Day Activity Matrix + GitHub Portfolio README export
        self.client.login(username="sakib_test", password="StrongPass2026!")
        th = self.client.post(
            reverse("api_set_theme"),
            data=json.dumps({"theme": "dark"}),
            content_type="application/json",
        )
        self.assertEqual(th.status_code, 200)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.theme_pref, "dark")

        prof = self.client.get(reverse("profile_view"))
        self.assertEqual(prof.status_code, 200)
        self.assertContains(prof, "30-Day Activity Habit Matrix")
        self.assertContains(prof, "Weekly Quests Tracker")
        self.assertContains(prof, "Export GitHub Portfolio")

        exp = self.client.get(reverse("api_portfolio_export"))
        self.assertEqual(exp.status_code, 200)
        self.assertIn("CodeQuest", exp.json().get("markdown", ""))


@override_settings(RATE_LIMIT_ENABLED=True)
class CodeQuestBruteForceSecurityTest(TestCase):
    def test_login_brute_force_rate_limit_blocks_429(self):
        cache.clear()
        client = Client()
        blocked = False
        for _ in range(15):
            r = client.post("/login/", {"username": "attacker", "password": "wrong"})
            if r.status_code == 429:
                blocked = True
                break
        self.assertTrue(blocked, "Anti-brute-force rate limiter did not trigger HTTP 429!")
