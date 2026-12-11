from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from django.utils import timezone

from content.deep_curriculum_v2 import DEEP_TRACKS
from learn.models import (
    Badge,
    Contest,
    ContestSubmission,
    Course,
    Game,
    Language,
    Lesson,
    MicroTask,
    UserProfile,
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
    "html-core": ("/static/videos/03_web_flexbox_dom.mp4", "/static/img/videos/03_web_flexbox_dom.jpg", "0:36"),
    "css-core": ("/static/videos/03_web_flexbox_dom.mp4", "/static/img/videos/03_web_flexbox_dom.jpg", "0:36"),
    "javascript-core": ("/static/videos/03_web_flexbox_dom.mp4", "/static/img/videos/03_web_flexbox_dom.jpg", "0:36"),
    "sql-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "c-lang-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "cpp-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "rust-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "java-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "php-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
    "bash-core": ("/static/videos/04_systems_sql_memory.mp4", "/static/img/videos/04_systems_sql_memory.jpg", "0:32"),
}

CURATED_CONTESTS = [
    {
        "slug": "graph-pathfinder-s4",
        "title": "Graph Pathfinder — Season 4",
        "category": "ALGO_SPRINT",
        "description": (
            "Navigate a weighted campus telemetry graph from node 0 to target using Breadth-First Search (BFS) "
            "or Dijkstra shortest-path invariants. Optimize visited-set checks to O(V + E)."
        ),
        "language_slug": "python",
        "duration_minutes": 45,
        "xp_reward": 600,
        "starter_code": (
            "def shortest_hops(graph, start, goal):\n"
            "    # Return minimum hops from start to goal, or -1 if unreachable\n"
            "    queue = [(start, 0)]\n"
            "    visited = {start}\n"
            "    while queue:\n"
            "        node, dist = queue.pop(0)\n"
            "        if node == goal:\n"
            "            return dist\n"
            "        for nxt in graph.get(node, []):\n"
            "            if nxt not in visited:\n"
            "                visited.add(nxt)\n"
            "                queue.append((nxt, dist + 1))\n"
            "    return -1\n\n"
            "campus = {0: [1, 2], 1: [3], 2: [3, 4], 3: [5], 4: [5], 5: []}\n"
            "print(shortest_hops(campus, 0, 5))\n"
        ),
        "solution_code": (
            "def shortest_hops(graph, start, goal):\n"
            "    queue = [(start, 0)]\n"
            "    visited = {start}\n"
            "    while queue:\n"
            "        node, dist = queue.pop(0)\n"
            "        if node == goal:\n"
            "            return dist\n"
            "        for nxt in graph.get(node, []):\n"
            "            if nxt not in visited:\n"
            "                visited.add(nxt)\n"
            "                queue.append((nxt, dist + 1))\n"
            "    return -1\n\n"
            "campus = {0: [1, 2], 1: [3], 2: [3, 4], 3: [5], 4: [5], 5: []}\n"
            "print(shortest_hops(campus, 0, 5))\n"
        ),
        "test_cases_json": [
            {"input": "campus 0 -> 5", "expected": "3"},
            {"input": "disconnected 0 -> 9", "expected": "-1"},
        ],
    },
    {
        "slug": "sql-vault-heist-s4",
        "title": "SQL Vault Heist — Season 4",
        "category": "SQL_MYSTERY",
        "description": (
            "Cross-reference access_logs and evidence_items via INNER JOIN and risk aggregation "
            "to isolate the un-cleared intruder with the highest cumulative risk score."
        ),
        "language_slug": "sql",
        "duration_minutes": 30,
        "xp_reward": 500,
        "starter_code": (
            "SELECT a.badge_code, a.suspect_name, SUM(e.risk_score) AS total_risk\n"
            "FROM access_logs a\n"
            "INNER JOIN evidence_items e ON a.badge_code = e.badge_code\n"
            "WHERE a.cleared = 0\n"
            "GROUP BY a.badge_code, a.suspect_name\n"
            "ORDER BY total_risk DESC;\n"
        ),
        "solution_code": (
            "SELECT a.badge_code, a.suspect_name, SUM(e.risk_score) AS total_risk\n"
            "FROM access_logs a\n"
            "INNER JOIN evidence_items e ON a.badge_code = e.badge_code\n"
            "WHERE a.cleared = 0\n"
            "GROUP BY a.badge_code, a.suspect_name\n"
            "ORDER BY total_risk DESC;\n"
        ),
        "test_cases_json": [
            {"input": "access_logs + evidence_items", "expected": "Kamrul Hasan"},
        ],
    },
    {
        "slug": "flexbox-grid-showdown-s4",
        "title": "Flexbox & Grid Showdown — Season 4",
        "category": "UI_SHOWDOWN",
        "description": (
            "Architect a responsive multi-track dashboard grid using CSS Grid repeat(auto-fit, minmax(220px, 1fr)) "
            "and Flexbox header alignment with zero mobile horizontal overflow."
        ),
        "language_slug": "css",
        "duration_minutes": 30,
        "xp_reward": 450,
        "starter_code": (
            "<style>\n"
            "  .sprint-grid {\n"
            "    display: grid;\n"
            "    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));\n"
            "    gap: 16px;\n"
            "  }\n"
            "</style>\n"
            "<div class=\"sprint-grid\"><div>A</div><div>B</div><div>C</div></div>\n"
        ),
        "solution_code": (
            "<style>\n"
            "  .sprint-grid {\n"
            "    display: grid;\n"
            "    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));\n"
            "    gap: 16px;\n"
            "  }\n"
            "</style>\n"
            "<div class=\"sprint-grid\"><div>A</div><div>B</div><div>C</div></div>\n"
        ),
        "test_cases_json": [
            {"input": "responsive viewport", "expected": "display: grid"},
        ],
    },
    {
        "slug": "mars-rover-speedrun-s4",
        "title": "Mars Rover 3D Speedrun — Season 4",
        "category": "GAME_SPEEDRUN",
        "description": (
            "Program an energy-aware rover command planner that skips blocked cells and reaches "
            "the planetary beacon using minimum battery ticks."
        ),
        "language_slug": "python",
        "duration_minutes": 40,
        "xp_reward": 550,
        "starter_code": (
            "def simulate_route(steps, hazards):\n"
            "    pos = 0\n"
            "    for step in steps:\n"
            "        if (pos + step) in hazards:\n"
            "            continue\n"
            "        pos += step\n"
            "    return pos\n\n"
            "print('Beacon:', simulate_route([1, 1, 2, 1, 2], {2, 4}))\n"
        ),
        "solution_code": (
            "def simulate_route(steps, hazards):\n"
            "    pos = 0\n"
            "    for step in steps:\n"
            "        if (pos + step) in hazards:\n"
            "            continue\n"
            "        pos += step\n"
            "    return pos\n\n"
            "print('Beacon:', simulate_route([1, 1, 2, 1, 2], {2, 4}))\n"
        ),
        "test_cases_json": [
            {"input": "steps=[1,1,2,1,2], hazards={2,4}", "expected": "Beacon: 5"},
        ],
    },
]

CURATED_MICROTASKS = [
    {
        "lesson_slug": "py-lists-comprehensions",
        "task_number": 1,
        "task_type": "CORE_SYNTAX",
        "title": "Dynamic Matrix Spiral",
        "xp_reward": 40,
        "instructions": "Traverse an N x N matrix in clockwise spiral order (top -> right -> bottom -> left) and print the flattened sequence.",
        "starter_code": (
            "def spiral_order(matrix):\n"
            "    res = []\n"
            "    top, bottom = 0, len(matrix) - 1\n"
            "    left, right = 0, len(matrix[0]) - 1\n"
            "    while top <= bottom and left <= right:\n"
            "        for c in range(left, right + 1):\n"
            "            res.append(matrix[top][c])\n"
            "        top += 1\n"
            "        for r in range(top, bottom + 1):\n"
            "            res.append(matrix[r][right])\n"
            "        right -= 1\n"
            "        if top <= bottom:\n"
            "            for c in range(right, left - 1, -1):\n"
            "                res.append(matrix[bottom][c])\n"
            "            bottom -= 1\n"
            "        if left <= right:\n"
            "            for r in range(bottom, top - 1, -1):\n"
            "                res.append(matrix[r][left])\n"
            "            left += 1\n"
            "    return res\n\n"
            "print(spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]]))\n"
        ),
        "solution_code": (
            "def spiral_order(matrix):\n"
            "    res = []\n"
            "    top, bottom = 0, len(matrix) - 1\n"
            "    left, right = 0, len(matrix[0]) - 1\n"
            "    while top <= bottom and left <= right:\n"
            "        for c in range(left, right + 1):\n"
            "            res.append(matrix[top][c])\n"
            "        top += 1\n"
            "        for r in range(top, bottom + 1):\n"
            "            res.append(matrix[r][right])\n"
            "        right -= 1\n"
            "        if top <= bottom:\n"
            "            for c in range(right, left - 1, -1):\n"
            "                res.append(matrix[bottom][c])\n"
            "            bottom -= 1\n"
            "        if left <= right:\n"
            "            for r in range(bottom, top - 1, -1):\n"
            "                res.append(matrix[r][left])\n"
            "            left += 1\n"
            "    return res\n\n"
            "print(spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]]))\n"
        ),
        "test_cases_json": [
            {"name": "3x3 Matrix Spiral", "expected": "[1, 2, 3, 6, 9, 8, 7, 4, 5]", "hidden": False},
        ],
    },
    {
        "lesson_slug": "py-recursion-backtracking",
        "task_number": 1,
        "task_type": "MINI_BOSS",
        "title": "Recursive Maze Backtracking",
        "xp_reward": 50,
        "instructions": "Use DFS backtracking on a 2D binary grid (0 = open, 1 = wall) to return True if a valid path reaches the bottom-right exit.",
        "starter_code": (
            "def solve_maze(grid, r=0, c=0, seen=None):\n"
            "    if seen is None:\n"
            "        seen = set()\n"
            "    rows, cols = len(grid), len(grid[0])\n"
            "    if r < 0 or c < 0 or r >= rows or c >= cols or grid[r][c] == 1 or (r, c) in seen:\n"
            "        return False\n"
            "    if r == rows - 1 and c == cols - 1:\n"
            "        return True\n"
            "    seen.add((r, c))\n"
            "    return solve_maze(grid, r + 1, c, seen) or solve_maze(grid, r, c + 1, seen)\n\n"
            "print(solve_maze([[0, 0, 1], [1, 0, 0], [1, 1, 0]]))\n"
        ),
        "solution_code": (
            "def solve_maze(grid, r=0, c=0, seen=None):\n"
            "    if seen is None:\n"
            "        seen = set()\n"
            "    rows, cols = len(grid), len(grid[0])\n"
            "    if r < 0 or c < 0 or r >= rows or c >= cols or grid[r][c] == 1 or (r, c) in seen:\n"
            "        return False\n"
            "    if r == rows - 1 and c == cols - 1:\n"
            "        return True\n"
            "    seen.add((r, c))\n"
            "    return solve_maze(grid, r + 1, c, seen) or solve_maze(grid, r, c + 1, seen)\n\n"
            "print(solve_maze([[0, 0, 1], [1, 0, 0], [1, 1, 0]]))\n"
        ),
        "test_cases_json": [
            {"name": "3x3 Open Exit Reachable", "expected": "True", "hidden": False},
        ],
    },
    {
        "lesson_slug": "py-lists-comprehensions",
        "task_number": 2,
        "task_type": "EDGE_CASE_OPT",
        "title": "List Comprehension Refactor",
        "xp_reward": 40,
        "instructions": "Refactor a multi-line append loop into a single filtered list comprehension squaring only positive even telemetry samples.",
        "starter_code": (
            "samples = [-4, 1, 2, 3, 4, -2, 6]\n"
            "even_squares = [x * x for x in samples if x > 0 and x % 2 == 0]\n"
            "print(even_squares)\n"
        ),
        "solution_code": (
            "samples = [-4, 1, 2, 3, 4, -2, 6]\n"
            "even_squares = [x * x for x in samples if x > 0 and x % 2 == 0]\n"
            "print(even_squares)\n"
        ),
        "test_cases_json": [
            {"name": "Filters negative & odd values", "expected": "[4, 16, 36]", "hidden": False},
        ],
    },
    {
        "lesson_slug": "js-arrays-map-filter",
        "task_number": 1,
        "task_type": "CORE_SYNTAX",
        "title": "Sliding Window Threat Analyzer",
        "xp_reward": 40,
        "instructions": "Compute the maximum threat load across any 3 consecutive signal waves in O(N) time.",
        "starter_code": (
            "const loads = [12, 45, 28, 60, 15, 70];\n"
            "const k = 3;\n"
            "let win = loads.slice(0, k).reduce((a, b) => a + b, 0);\n"
            "let best = win;\n"
            "for (let i = k; i < loads.length; i++) {\n"
            "  win += loads[i] - loads[i - k];\n"
            "  if (win > best) best = win;\n"
            "}\n"
            "console.log('Max Window:', best);\n"
        ),
        "solution_code": (
            "const loads = [12, 45, 28, 60, 15, 70];\n"
            "const k = 3;\n"
            "let win = loads.slice(0, k).reduce((a, b) => a + b, 0);\n"
            "let best = win;\n"
            "for (let i = k; i < loads.length; i++) {\n"
            "  win += loads[i] - loads[i - k];\n"
            "  if (win > best) best = win;\n"
            "}\n"
            "console.log('Max Window:', best);\n"
        ),
        "test_cases_json": [
            {"name": "Sliding window sum k=3", "expected": "Max Window: 145", "hidden": False},
        ],
    },
    {
        "lesson_slug": "sql-window-functions",
        "task_number": 1,
        "task_type": "MINI_BOSS",
        "title": "Top Performer Per Department CTE",
        "xp_reward": 50,
        "instructions": "Combine a window RANK() OVER CTE with a WHERE rank = 1 filter to isolate the #1 XP leader in each department.",
        "starter_code": (
            "WITH ranked AS (\n"
            "  SELECT name, department, xp,\n"
            "         RANK() OVER (PARTITION BY department ORDER BY xp DESC) AS rnk\n"
            "  FROM students\n"
            ")\n"
            "SELECT name, department, xp FROM ranked WHERE rnk = 1 ORDER BY xp DESC;\n"
        ),
        "solution_code": (
            "WITH ranked AS (\n"
            "  SELECT name, department, xp,\n"
            "         RANK() OVER (PARTITION BY department ORDER BY xp DESC) AS rnk\n"
            "  FROM students\n"
            ")\n"
            "SELECT name, department, xp FROM ranked WHERE rnk = 1 ORDER BY xp DESC;\n"
        ),
        "test_cases_json": [
            {"name": "Extracts rank-1 leaders", "expected": "2850", "hidden": False},
        ],
    },
    {
        "lesson_slug": "js-promises-async-await",
        "task_number": 1,
        "task_type": "EDGE_CASE_OPT",
        "title": "Async Promise Retry Guard",
        "xp_reward": 45,
        "instructions": "Build an async retry wrapper that retries a flaky Promise up to maxRetries before succeeding cleanly.",
        "starter_code": (
            "async function withRetry(fn, maxRetries = 2) {\n"
            "  for (let attempt = 1; attempt <= maxRetries + 1; attempt++) {\n"
            "    try { return await fn(attempt); }\n"
            "    catch (err) { if (attempt > maxRetries) throw err; }\n"
            "  }\n"
            "}\n"
            "withRetry(async (n) => (n < 2 ? Promise.reject(new Error('Busy')) : 'SYNCED'))\n"
            "  .then(res => console.log('Status:', res));\n"
        ),
        "solution_code": (
            "async function withRetry(fn, maxRetries = 2) {\n"
            "  for (let attempt = 1; attempt <= maxRetries + 1; attempt++) {\n"
            "    try { return await fn(attempt); }\n"
            "    catch (err) { if (attempt > maxRetries) throw err; }\n"
            "  }\n"
            "}\n"
            "withRetry(async (n) => (n < 2 ? Promise.reject(new Error('Busy')) : 'SYNCED'))\n"
            "  .then(res => console.log('Status:', res));\n"
        ),
        "test_cases_json": [
            {"name": "Retries transient failure", "expected": "Status: SYNCED", "hidden": False},
        ],
    },
]

CURATED_BADGES = [
    ("first-code", "First Spark", "Complete your first interactive deep coding module.", 50),
    ("streak-3", "Habit Builder", "Maintain a 3-day consecutive coding streak.", 150),
    ("flexbox-master", "Bridge Architect", "Align Flexbox & Grid bridges in CSS3.", 250),
    ("python-pioneer", "Python Pioneer", "Master Python 3 loops, dicts, and state machines.", 400),
    ("sql-sleuth", "Data Sleuth", "Solve relational JOIN and CTE forensic mysteries.", 500),
    ("polyglot-5", "Polyglot Master", "Execute verified solutions across 5+ programming languages.", 1000),
]


def _build_30day_heatmap(today, seed_offset, base_xp):
    """Build realistic 30-day YYYY-MM-DD -> XP activity heatmap dict."""
    heatmap = {}
    for days_ago in range(29, -1, -1):
        d_str = (today - timedelta(days=days_ago)).isoformat()
        # Deterministic realistic cadence: occasional light/rest days, mostly 50-180 XP/day
        if (days_ago + seed_offset) % 7 == 0:
            xp_val = 0
        else:
            xp_val = 45 + ((days_ago * 17 + seed_offset * 31) % 140)
        if days_ago == 0:
            xp_val = max(60, base_xp % 160)
        if xp_val > 0:
            heatmap[d_str] = xp_val
    return heatmap


class Command(BaseCommand):
    help = (
        "Curate CodeQuest LMS v2: 6 flagship games (36 levels), 11 deep bilingual tracks (50 modules), "
        "4 active contests, 6 micro-task drills & realistic Bangladeshi learner profiles."
    )

    @transaction.atomic
    def handle(self, *args, **options):
        # 1. Purge ALL non-flagship legacy games so Game.objects.count() == 6 (36 levels)
        flagship_slugs = [g["slug"] for g in FLAGSHIP_GAMES]
        deleted_games, _ = Game.objects.exclude(slug__in=flagship_slugs).delete()
        for gdata in FLAGSHIP_GAMES:
            Game.objects.update_or_create(slug=gdata["slug"], defaults=gdata)

        # 2. Upsert all 11 deep bilingual tracks (Languages, Courses, and 50 Lessons)
        curated_lang_slugs = []
        curated_course_slugs = []
        lessons_by_slug = {}

        for track in DEEP_TRACKS:
            lspec = track["language"]
            cspec = track["course"]
            curated_lang_slugs.append(lspec["slug"])
            curated_course_slugs.append(cspec["slug"])

            lang, _ = Language.objects.update_or_create(
                slug=lspec["slug"],
                defaults={
                    "name": lspec["name"],
                    "short_code": lspec["short_code"],
                    "category": lspec["category"],
                    "summary": lspec["summary"],
                    "icon_svg": lspec["icon_svg"],
                    "order": lspec["order"],
                    "is_active": True,
                },
            )

            v_url, v_poster, v_dur = COURSE_VIDEO_MAP.get(
                cspec["slug"],
                ("/static/videos/01_platform_overview.mp4", "/static/img/videos/01_platform_overview.jpg", "0:42"),
            )
            course, _ = Course.objects.update_or_create(
                slug=cspec["slug"],
                defaults={
                    "language": lang,
                    "title": cspec["title"],
                    "description": cspec["description"],
                    "level": cspec["level"],
                    "order": cspec["order"],
                    "xp_reward": cspec["xp_reward"],
                    "video_url": v_url,
                    "video_poster": v_poster,
                    "video_duration_label": v_dur,
                },
            )

            # Remove stale shallow lessons from this course
            new_lesson_slugs = [ld["slug"] for ld in track["lessons"]]
            Lesson.objects.filter(course=course).exclude(slug__in=new_lesson_slugs).delete()

            for ld in track["lessons"]:
                lesson, _ = Lesson.objects.update_or_create(
                    course=course,
                    slug=ld["slug"],
                    defaults={
                        "title": ld["title"],
                        "order": ld["order"],
                        "est_minutes": ld["est_minutes"],
                        "xp": ld["xp"],
                        "execution_type": ld["execution_type"],
                        "body_md": ld["body_md"],
                        "task_prompt": ld["task_prompt"],
                        "starter_code": ld["starter_code"],
                        "solution": ld["solution"],
                        "tests_json": ld["tests_json"],
                        "hints_json": ld["hints_json"],
                        "tips_tricks": ld["tips_tricks"],
                        "full_syntax_game_slug": ld["full_syntax_game_slug"],
                        "video_url": v_url,
                    },
                )
                lessons_by_slug[lesson.slug] = lesson

        # 3. Purge stub courses (django-core, mongodb-core, ai-ml-core, react-core, mysql-core, *-stubs)
        #    and deactivate unused languages
        deleted_courses, _ = Course.objects.exclude(slug__in=curated_course_slugs).delete()
        Language.objects.exclude(slug__in=curated_lang_slugs).update(is_active=False)

        # 4. Seed Badges
        for bslug, bname, bdesc, bxp in CURATED_BADGES:
            Badge.objects.update_or_create(
                slug=bslug,
                defaults={"name": bname, "description": bdesc, "xp_required": bxp},
            )

        # 5. Seed 6 Deep MicroTask Drills (prune stale microtasks first)
        MicroTask.objects.all().delete()
        for mt in CURATED_MICROTASKS:
            lesson = lessons_by_slug.get(mt["lesson_slug"])
            if not lesson:
                continue
            MicroTask.objects.update_or_create(
                lesson=lesson,
                task_number=mt["task_number"],
                defaults={
                    "task_type": mt["task_type"],
                    "title": mt["title"],
                    "instructions": mt["instructions"],
                    "starter_code": mt["starter_code"],
                    "solution_code": mt["solution_code"],
                    "xp_reward": mt["xp_reward"],
                    "test_cases_json": mt["test_cases_json"],
                },
            )

        # 6. Seed 4 Rich Active Contests (incl. Graph Pathfinder — Season 4) & Submissions
        now = timezone.now()
        ends = now + timedelta(days=7)
        contest_slugs = [c["slug"] for c in CURATED_CONTESTS]
        Contest.objects.exclude(slug__in=contest_slugs).delete()

        sample_submissions = [
            ("tanvir_cse", "BAIUST CSE", 100, 11, 1),
            ("farhana_dev", "DU CSE", 100, 14, 2),
            ("nafis_buet", "BUET CSE", 100, 16, 3),
            ("mahmud_sys", "BAIUST CSE", 95, 19, 4),
            ("sadia_py", "DU CSE", 92, 22, 5),
        ]
        for cdata in CURATED_CONTESTS:
            contest, _ = Contest.objects.update_or_create(
                slug=cdata["slug"],
                defaults={
                    "title": cdata["title"],
                    "category": cdata["category"],
                    "description": cdata["description"],
                    "language_slug": cdata["language_slug"],
                    "duration_minutes": cdata["duration_minutes"],
                    "xp_reward": cdata["xp_reward"],
                    "is_active": True,
                    "starts_at": now,
                    "ends_at": ends,
                    "starter_code": cdata["starter_code"],
                    "solution_code": cdata["solution_code"],
                    "test_cases_json": cdata["test_cases_json"],
                },
            )
            ContestSubmission.objects.filter(contest=contest).delete()
            for uname, batch, score, ms, rank in sample_submissions:
                ContestSubmission.objects.create(
                    contest=contest,
                    username=uname,
                    university_batch=batch,
                    score=score,
                    execution_time_ms=ms,
                    rank=rank,
                )

        # 7. Seed realistic Bangladeshi learner profiles with 30-day activity heatmap & 2 freeze shields
        today = timezone.now().date()
        sample_learners = [
            ("tanvir_cse", "Tanvir Ahmed", "tanvir@codequest-bd.com", "BAIUST CSE", 3240, 21),
            ("farhana_dev", "Farhana Akter", "farhana@codequest-bd.com", "DU CSE", 2980, 18),
            ("nafis_buet", "Nafis Rahman", "nafis@codequest-bd.com", "BUET CSE", 2810, 16),
            ("mahmud_sys", "Mahmudul Hasan", "mahmud@codequest-bd.com", "BAIUST CSE", 2640, 15),
            ("sadia_py", "Sadia Islam", "sadia@codequest-bd.com", "DU CSE", 2450, 14),
            ("rafiq_rust", "Rafiqul Alam", "rafiq@codequest-bd.com", "BUET CSE", 2210, 12),
            ("nabila_sql", "Nabila Tasnim", "nabila@codequest-bd.com", "CUET CSE", 1980, 11),
            ("demo_learner", "Demo Learner", "demo@codequest-bd.com", "BAIUST CSE", 1520, 10),
        ]

        # Remove superseded dummy profile imran_js if present
        User.objects.filter(username="imran_js", email="imran@codequest-bd.com").delete()

        for idx, (uname, dname, email, batch, xp, streak) in enumerate(sample_learners, start=1):
            parts = dname.split(None, 1)
            user, created = User.objects.get_or_create(
                username=uname,
                defaults={
                    "email": email,
                    "first_name": parts[0],
                    "last_name": parts[1] if len(parts) > 1 else "",
                },
            )
            if created:
                user.set_password("CodeQuest2026!")
                user.save()

            prof, _ = UserProfile.objects.get_or_create(user=user)
            prof.display_name = dname
            prof.university_batch = batch
            prof.xp = max(prof.xp, xp)
            prof.streak = max(prof.streak, streak)
            prof.freeze_shields = 2
            prof.last_active = today
            prof.activity_heatmap_json = _build_30day_heatmap(today, idx, prof.xp)
            prof.save()

        # Predictable password for 1-click demo login
        demo_u = User.objects.filter(username="demo_learner").first()
        if demo_u:
            demo_u.set_password("DemoCodeQuest2026!")
            demo_u.save()

        self.stdout.write(
            self.style.SUCCESS(
                f"Curated CodeQuest LMS v2: {Game.objects.count()} flagship games "
                f"(purged {deleted_games} legacy games), {Language.objects.filter(is_active=True).count()} active languages, "
                f"{Course.objects.count()} courses (purged {deleted_courses} stub records), "
                f"{Lesson.objects.count()} deep bilingual lessons, {MicroTask.objects.count()} micro-tasks, "
                f"{Contest.objects.filter(is_active=True).count()} active contests, "
                f"{UserProfile.objects.count()} learner profiles."
            )
        )
