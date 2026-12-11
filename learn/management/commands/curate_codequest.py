from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from learn.models import (
    Language, Course, Lesson, Game, UserProfile, UserProgress,
    Badge, Contest, ContestSubmission, Certificate
)

FLAGSHIP_GAMES = [
    {
        "slug": "rover-3d",
        "title": "Mars Rover 3D Pathfinder",
        "tagline": "Write loops & conditionals to steer a 3D exploration rover across craters to the energy beacon.",
        "description": "Control an articulated 6-wheel 3D Mars Rover using Python, JavaScript, C++, or Rust commands. Navigate hazards, optimize step loops, and unlock beacons across 6 progressively challenging planetary terrains.",
        "category": "3D WebGL • Python / JS / C++ / Rust",
        "difficulty": "6 Levels • Beginner to Pro",
        "xp_per_win": 120,
        "order": 1,
        "is_flagship": True,
        "engine_type": "rover_3d",
        "total_levels": 6,
    },
    {
        "slug": "drone-flight-3d",
        "title": "Autonomous Drone 3D Skyway",
        "tagline": "Program 3D altitude, yaw, and flight vectors to pilot a quadcopter through skyway rings.",
        "description": "Write structured flight routines and sensor loops to steer a 3D quadcopter through glowing aerial checkpoints above a skyline across 6 multi-elevation levels.",
        "category": "3D WebGL • Vectors & Functions",
        "difficulty": "6 Levels • Intermediate",
        "xp_per_win": 130,
        "order": 2,
        "is_flagship": True,
        "engine_type": "drone_3d",
        "total_levels": 6,
    },
    {
        "slug": "circuit-defense-2d",
        "title": "Signal Tower Defense 2D",
        "tagline": "Code array filtering & priority targeting algorithms to stop bug waves in real-time 2D Canvas.",
        "description": "Write target-selection logic in Python, JavaScript, Java, or C++ to aim plasma turrets at the fastest or strongest incoming bugs across 6 escalating waves.",
        "category": "2D Canvas • Algorithms & Arrays",
        "difficulty": "6 Levels • Logic & Loops",
        "xp_per_win": 110,
        "order": 3,
        "is_flagship": True,
        "engine_type": "circuit_2d",
        "total_levels": 6,
    },
    {
        "slug": "flexbox-bridge-2d",
        "title": "Flexbox & Grid Bridge Architect",
        "tagline": "Write real CSS Flexbox & Grid rules to align floating bridges and guide the scout safely across.",
        "description": "Master real CSS layout properties (justify-content, align-items, flex-direction, gap, grid-template-columns) by aligning animated energy bridges across 6 visual stages.",
        "category": "2D Interactive • CSS3 Flexbox & Grid",
        "difficulty": "6 Levels • Visual Frontend",
        "xp_per_win": 100,
        "order": 4,
        "is_flagship": True,
        "engine_type": "flexbox_2d",
        "total_levels": 6,
    },
    {
        "slug": "sql-detective",
        "title": "SQL Crime Scene Detective",
        "tagline": "Run real SQL queries on access logs and evidence tables to crack 6 escalating mystery cases.",
        "description": "Write authentic SELECT, WHERE, ORDER BY, GROUP BY, and INNER JOIN queries against a live SQLite relational database to uncover the intruder across 6 investigative dossiers.",
        "category": "Database Lab • SQL / MySQL / PostgreSQL",
        "difficulty": "6 Cases • Real SQL Engine",
        "xp_per_win": 120,
        "order": 5,
        "is_flagship": True,
        "engine_type": "sql_detective",
        "total_levels": 6,
    },
    {
        "slug": "codetype-velocity",
        "title": "CodeType Velocity Arena",
        "tagline": "Build muscle memory typing real Python, JS, C++, Rust & SQL syntax with live starship combo boosters.",
        "description": "Practice coding speed and syntax accuracy on real idioms across 6 language stages. Every accurate streak fires plasma thrusters, boosts your WPM multiplier, and trains clean typing habits.",
        "category": "Syntax Reflex • Multi-Language Typing",
        "difficulty": "6 Stages • WPM & Accuracy",
        "xp_per_win": 90,
        "order": 6,
        "is_flagship": True,
        "engine_type": "codetype",
        "total_levels": 6,
    },
]

COURSE_VIDEO_MAP = {
    "python-core": ("/static/videos/02_python_loops_rover.mp4", "/static/img/videos/02_python_loops_rover.jpg", "0:29"),
    "ai-ml-core": ("/static/videos/02_python_loops_rover.mp4", "/static/img/videos/02_python_loops_rover.jpg", "0:29"),
    "django-core": ("/static/videos/02_python_loops_rover.mp4", "/static/img/videos/02_python_loops_rover.jpg", "0:29"),
    "html-core": ("/static/videos/03_web_flexbox_dom.mp4", "/static/img/videos/03_web_flexbox_dom.jpg", "0:36"),
    "css-core": ("/static/videos/03_web_flexbox_dom.mp4", "/static/img/videos/03_web_flexbox_dom.jpg", "0:36"),
    "javascript-core": ("/static/videos/03_web_flexbox_dom.mp4", "/static/img/videos/03_web_flexbox_dom.jpg", "0:36"),
    "react-core": ("/static/videos/03_web_flexbox_dom.mp4", "/static/img/videos/03_web_flexbox_dom.jpg", "0:36"),
    "sql-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "mysql-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "mongodb-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "c-lang-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "cpp-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "rust-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "java-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "php-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "bash-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
}

EXTRA_CPP_RUST_LESSONS = {
    "cpp-core": [
        {
            "slug": "cpp-loops-conditions",
            "order": 2,
            "title": "For Loops & Guard Conditions in C++20",
            "est_minutes": 10,
            "xp": 60,
            "execution_type": "PREDICT",
            "body_md": "### 10-Minute Module: Deterministic Loops in C++20\n- C++ `for` loops compile directly to CPU register increments (`O(1)` overhead).\n- Pair `if` guards inside loops to filter sensor telemetry or array bounds safely.",
            "task_prompt": "Print the rover step index from 1 to 3 using a C++ `for` loop and `std::cout`.",
            "starter_code": '#include <iostream>\nusing namespace std;\n\nint main() {\n    for (int step = 1; step <= 3; step++) {\n        cout << "Rover Step " << step << endl;\n    }\n    return 0;\n}',
            "solution": '#include <iostream>\nusing namespace std;\n\nint main() {\n    for (int step = 1; step <= 3; step++) {\n        cout << "Rover Step " << step << endl;\n    }\n    return 0;\n}',
            "tips_tricks": "Prefer `\\n` over `std::endl` in competitive programming to avoid flushing stdout on every line.",
            "full_syntax_game_slug": "rover-3d",
        },
        {
            "slug": "cpp-functions-references",
            "order": 3,
            "title": "Functions & Pass-by-Reference (&)",
            "est_minutes": 12,
            "xp": 70,
            "execution_type": "PREDICT",
            "body_md": "### 12-Minute Module: Zero-Copy References\n- Passing large vectors by value copies memory; passing `const vector<int>&` shares the memory address safely.\n- Keep helper functions short, single-purpose, and cleanly typed.",
            "task_prompt": "Declare integer variables `speed = 12` and `boost = 8` and output their sum using `std::cout`.",
            "starter_code": '#include <iostream>\nusing namespace std;\n\nint main() {\n    int speed = 12;\n    int boost = 8;\n    int total = speed + boost;\n    cout << "Total Velocity: " << total << endl;\n    return 0;\n}',
            "solution": '#include <iostream>\nusing namespace std;\n\nint main() {\n    int speed = 12;\n    int boost = 8;\n    int total = speed + boost;\n    cout << "Total Velocity: " << total << endl;\n    return 0;\n}',
            "tips_tricks": "Use `const auto&` when iterating over containers so you never trigger accidental deep copies.",
            "full_syntax_game_slug": "circuit-defense-2d",
        },
    ],
    "rust-core": [
        {
            "slug": "rust-loops-ranges",
            "order": 3,
            "title": "Safe Range Loops & Mutability",
            "est_minutes": 12,
            "xp": 70,
            "execution_type": "PREDICT",
            "body_md": "### 12-Minute Module: Rust Range Iteration\n- `for step in 1..=3` iterates inclusively with zero off-by-one pointer bugs.\n- Variables stay immutable unless explicitly marked `let mut`.",
            "task_prompt": "Loop `step` from `1` through `3` inclusive and print each rover checkpoint.",
            "starter_code": 'fn main() {\n    for step in 1..=3 {\n        println!("Checkpoint {} verified", step);\n    }\n}',
            "solution": 'fn main() {\n    for step in 1..=3 {\n        println!("Checkpoint {} verified", step);\n    }\n}',
            "tips_tricks": "`1..4` excludes 4, while `1..=3` includes 3. Both compile to identical machine code.",
            "full_syntax_game_slug": "rover-3d",
        },
    ],
}


class Command(BaseCommand):
    help = "Curate CodeQuest BD: 6 flagship multi-level 2D/3D games, course videos, clean modules & realistic leaderboard."

    def handle(self, *args, **options):
        # 1. Mark all existing games non-flagship, then upsert our 6 flagship multi-level games
        Game.objects.all().update(is_flagship=False)
        for gdata in FLAGSHIP_GAMES:
            Game.objects.update_or_create(slug=gdata["slug"], defaults=gdata)

        # 2. Wire course video URLs & posters cleanly and fix est_minutes to realistic 10-15 min modules
        for course in Course.objects.all():
            v_url, v_poster, v_dur = COURSE_VIDEO_MAP.get(
                course.slug,
                ("/static/videos/01_platform_overview.mp4", "/static/img/videos/01_platform_overview.jpg", "0:42"),
            )
            course.video_url = v_url
            course.video_poster = v_poster
            course.video_duration_label = v_dur
            course.save(update_fields=["video_url", "video_poster", "video_duration_label"])

            # Ensure clean flagship game slugs on lessons
            for les in course.lessons.all():
                if course.slug in ("css-core", "html-core"):
                    les.full_syntax_game_slug = "flexbox-bridge-2d"
                elif course.slug in ("sql-core", "mysql-core", "mongodb-core"):
                    les.full_syntax_game_slug = "sql-detective"
                elif course.slug in ("javascript-core", "react-core", "java-core"):
                    les.full_syntax_game_slug = "circuit-defense-2d"
                elif course.slug in ("c-lang-core", "cpp-core", "rust-core"):
                    les.full_syntax_game_slug = "drone-flight-3d"
                else:
                    les.full_syntax_game_slug = "rover-3d"
                les.video_url = v_url
                les.save(update_fields=["full_syntax_game_slug", "video_url"])

        # 3. Add extra C++ & Rust modules
        for cslug, lessons_data in EXTRA_CPP_RUST_LESSONS.items():
            course = Course.objects.filter(slug=cslug).first()
            if not course:
                continue
            v_url, _, _ = COURSE_VIDEO_MAP.get(cslug, ("/static/videos/04_systems_sql_memory.mp4", "", "0:44"))
            for ld in lessons_data:
                Lesson.objects.update_or_create(
                    course=course,
                    slug=ld["slug"],
                    defaults={**ld, "video_url": v_url},
                )

        # 4. Seed realistic learner profiles for a clean, authentic leaderboard (no fake MIT/Stanford slop!)
        sample_learners = [
            ("demo_learner", "Demo Student", "demo@codequest-bd.com", "CodeQuest Open Batch", 1450, 9),
            ("tanvir_cse", "Tanvir Ahmed", "tanvir@codequest-bd.com", "BAIUST CSE", 3120, 21),
            ("farhana_dev", "Farhana Akter", "farhana@codequest-bd.com", "DU CSE", 2890, 18),
            ("mahmud_sys", "Mahmudul Hasan", "mahmud@codequest-bd.com", "BUET CSE", 2640, 15),
            ("sadia_py", "Sadia Rahman", "sadia@codequest-bd.com", "BAIUST CSE", 2410, 14),
            ("rafiq_rust", "Rafiqul Islam", "rafiq@codequest-bd.com", "KUET CSE", 2180, 12),
            ("nabila_sql", "Nabila Tasnim", "nabila@codequest-bd.com", "CUET CSE", 1960, 11),
            ("imran_js", "Imran Hossain", "imran@codequest-bd.com", "NSU ECE", 1740, 8),
        ]
        for uname, dname, email, batch, xp, streak in sample_learners:
            user, created = User.objects.get_or_create(
                username=uname,
                defaults={"email": email, "first_name": dname.split()[0], "last_name": " ".join(dname.split()[1:])},
            )
            if created:
                user.set_password("CodeQuest2026!")
                user.save()
            prof, _ = UserProfile.objects.get_or_create(user=user)
            if not prof.display_name:
                prof.display_name = dname
            if not prof.university_batch or prof.university_batch == "BAIUST CSE":
                prof.university_batch = batch
            if prof.xp < xp:
                prof.xp = xp
            if prof.streak < streak:
                prof.streak = streak
            prof.save()

        # Ensure demo_learner has a predictable password for 1-click demo login
        demo_u = User.objects.filter(username="demo_learner").first()
        if demo_u:
            demo_u.set_password("DemoCodeQuest2026!")
            demo_u.save()

        self.stdout.write(self.style.SUCCESS(
            f"Curated CodeQuest BD: {Game.objects.filter(is_flagship=True).count()} flagship games (36 levels), "
            f"{Course.objects.count()} courses with videos, {Lesson.objects.count()} lessons, "
            f"{UserProfile.objects.count()} indexed learner profiles."
        ))
