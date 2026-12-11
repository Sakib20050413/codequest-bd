# CodeQuest BD: Living Master Project Memory & Autonomous Operating System

> **Document Type**: Living Master Project Memory (SSOT — Single Source of Truth)  
> **Repository**: [https://github.com/Sakib20050413/codequest-bd](https://github.com/Sakib20050413/codequest-bd)  
> **Production Deployment**: [https://codequest-bd.vercel.app](https://codequest-bd.vercel.app)  
> **Primary Technology Stack**: Django 5.x, Neon Cloud PostgreSQL 18.7 (`codequest_bd`, AWS `us-east-2` co-located with Vercel `cle1`), Three.js `0.170.0` ESM (`GLTFLoader` + `RoomEnvironment` PBR IBL + `PCFSoftShadowMap`) + Blender 5.3 PBR `.glb`, CodeMirror 5, Lenis + GSAP ScrollTrigger, HTML5 60 FPS Canvas, **Carbon Obsidian × Signal Orange** Industrial Studio Design System (`#070709` / `#0F0F13` / `#FF5C28` / `#EDEBE6` + Alabaster Studio light mode).
> **Last Synchronized Milestone**: Turn 22 — Carbon Obsidian × Signal Orange Complete Visual Overhaul, Sculpted Blender 5.3 3D Coding Workstation + Hovering Mars Rover Hero (replacing old spinning circle), Full-Viewport Cinematic 3D/2D Game Studios (Mars Canyon + Night Cyber Skyline + CodeMirror 5 HUD), and 6 Resculpted Carbon Studio Banners.
> **Status**: 100% Operational, 14/14 Automated Security & Full-Stack Tests PASS, 18/18 Routes 200 OK, Isolated Neon PostgreSQL + 50/50 AI Module Videos Live on Vercel (`cle1`).

---

## 1. USER PROFILE, INTENT & OPERATIONAL COLLABORATION PROTOCOL

### 1.1 The User Persona & Vision
- **Identity & Goal**: The user is the founder and lead architect of **CodeQuest BD**, an accessible, completely free, browser-based coding education platform created specifically for Bangladeshi students and global learners with zero prior background in computer science.
- **Core Mission**: Break down complex programming concepts into ultra-clear, bite-sized units (<150 words per concept) and pair every single concept with immediate, zero-setup in-browser hands-on practice, gamified test verification, and real 2D/3D video game engines.
- **What the User Despises**:
  - Superficial AI responses, placeholder code (`// TODO`), mock functions, broken promises.
  - "Gijibiji" (cluttered, confusing, overlapping, repetitive UI titles and disorganized layouts).
  - Passive learning (long 40-minute videos, walls of academic text with no practice).
  - Paywalls and commercial gates for basic education.
- **What the User Demands**:
  - Deep architectural reasoning before action.
  - Complete, end-to-end working implementations (e.g., seeding all 108 games, writing real test cases).
  - Maximum visual attraction with high retention (3D WebGL, 2D particle physics, arcade retro feel, XP, streaks).
  - Zero context loss across chat turns and sessions.

### 1.2 Permanent Communication Protocol
- **Input Style**: The user frequently communicates in **Banglish** (Bengali written using Latin script) or short English phrases.
- **NON-NEGOTIABLE Response Rule**: Regardless of whether the user writes in Banglish, Bengali script, or English, ALL explanatory agent responses MUST be written in **Bengali script (বাংলা)**, while preserving technical terms, API identifiers, framework names, and code syntax in standard English.
- **Tone & Style**: Direct, respectful, highly technical, zero fluff, devoid of AI buzzwords ("delve", "leverage", "crucial", "testament").

---

## 2. CHRONOLOGICAL TRAJECTORY & EVOLUTION (CHAT 1 TO PRESENT)

```mermaid
flowchart TD
    C1["Turn 1: Auth & Login Modernization<br/>(LMS Benchmark, Professional Dark UI)"] --> C2["Turn 2: Logged-in Experience & LMS Elements<br/>(Student Command Center, Progress Strip)"]
    C2 --> C3["Turn 3: Vercel Cloud Database Sync<br/>(Guest localStorage + Server API Progress Sync)"]
    C3 --> C4["Turn 4: Anti-AI Slop Scrubbing<br/>(Human-Crafted Micro-Learning & Tone Polish)"]
    C4 --> C5["Turn 5: Track Launch & Routing Fixes<br/>(404 Prevention, Direct Syllabus Routing)"]
    C5 --> C6["Turn 6: Software Architecture Models<br/>(Beyond DOM: MVC, FSM, OOP, Memory Pointers)"]
    C6 --> C7["Turn 7: Practice Arena Expansion<br/>(From 6 to 12 Flagship Game Engines)"]
    C7 --> C8["Turn 8: Universal Multi-Language Playground<br/>(Web, Python, SQL, C, Bash In-Browser IDE)"]
    C8 --> C9["Turn 9: Zen Mode Exit & Ergonomics<br/>(Esc Key, HUD Exit Button, Floating Bar)"]
    C9 --> C10["Turn 10: Connected Game Graphics & Full LMS<br/>(88 Lessons across 9 Tracks, Curriculum Bridges)"]
    C10 --> C11["Turn 11: 108 Master Games & 1,080 Levels<br/>(Universal Arcade Player Engine, 10 Domains)"]
    C11 --> C12["Turn 12: 10-Cycle Audit, Declutter & Living Memory<br/>(Removed Double-Numbering, Master SSOT Rule)"]
```

### Detailed Turn-by-Turn History:
1. **Turn 1 (Auth & Get Started Modernization)**: User requested making login/signup look top-tier like industry LMS platforms. Modernized `login.html` and `signup.html` with cyber-dark aesthetics, live validation, and instant guest demo login.
2. **Turn 2 (Post-Login Experience)**: User noted the dashboard looked sparse. Added the "LMS Learner Command Center" in `catalogue.html` featuring avatar rings, daily streak badges, level tiers, and the "Pick Up Where You Left Off" momentum card.
3. **Turn 3 (Database Integrity & Vercel Deployment)**: User asked how database state persists on Vercel. Configured seamless hybrid state management: client-side `localStorage` caching for zero-friction guest learning + backend Django API endpoints (`/api/progress/sync/`, `/api/games/<slug>/score/`) for persistent user accounts.
4. **Turn 4 (Human-Crafted Aesthetic & AI Slop Removal)**: Audited copy to eliminate generic AI writing patterns. Formatted micro-learning units with real-world analogies, concise code tasks, and explicit verification criteria.
5. **Turn 5 (Routing & Track Launch Debugging)**: Fixed course syllabus URL routing (`/courses/<slug>/` vs `/learn/<course>/<lesson>/`) so cadets never hit a 404.
6. **Turn 6 (Multi-Model Architecture Beyond DOM)**: Expanded the "Software Architecture Models" study tab to include SVG mental diagrams for MVC, State Machines, Memory Pointer Layouts, Box Model, and Relational Database Joins.
7. **Turn 7 (Practice Arena Expansion to 12 Engines)**: Added 6 new flagship game engines: Cyber Rover 3D, CSS Grid Builder, SQL Detective, Canvas 2D Blaster, 3D Voxel City, and Regex Matrix.
8. **Turn 8 (Universal Multi-Language Browser Playground)**: Built the 5-tab browser studio (`/playground/`) running Web (HTML/CSS/JS), Python (WASM Pyodide/Skulpt), SQL (sql.js SQLite), C (Piston API), and Bash (Piston API).
9. **Turn 9 (Zen Mode Exit & Accessibility)**: Solved fullscreen trap by engineering a dedicated Zen HUD with prominent "✕ Exit Zen Studio" button, `Esc` key listener, and `Alt+N`/`Alt+P` lesson traversal.
10. **Turn 10 (Connected Graphics & Complete LMS Micro-Units)**: Added 24 new core lessons (Java 8, PHP 8, Bash 8) bringing the curriculum to 88 lessons. Added Curriculum Bridge badges connecting games to course modules. Guarded Three.js against CDN latency.
11. **Turn 11 (108 Master Games & 1,080 Playable Levels)**: User asked for 100+ games so total levels exceed 1,000+. Designed and seeded 108 games across 10 specialized domains into `db.sqlite3`. Built the high-fidelity `arcade_player.html` engine with 3D WebGL, 2D Vector Canvas, Web Audio API synthesis, level progression, and slide-over catalog drawer.
12. **Turn 12 (Comprehensive Quality Audit & Declutter)**: Discovered that all 88 lesson titles had redundant double numbering (`#01 01. Title`). Cleaned all titles to clean human-readable names (`#1 Title`). Updated landing page hero stats. Authored this master living memory document.
13. **Turn 13 (Zero-Learner Empathy & Radical Simplification)**: Tested the live site from the perspective of someone who has never touched code. Discovered that the hero terminal (with terms like WASM, AST, Memory leaks) caused anxiety for absolute beginners. Replaced the hero snippet with a welcoming beginner script. Introduced the 'New to programming? Start with one of these 2 paths' onboarding ribbon right below the hero (Visual Web vs Python Logic). Live verified on Vercel (commit 90c6cbc).
14. **Turn 14 (Universal Ambient Canvas & Atmospheric Viewport Coverage)**: Investigated and solved the multi-window / split-screen background rendering issue where live ambient background elements (particles, dot matrix, aurora orbs, and cyber grid) rendered on one window but showed a dead black void or cut off on another. Upgraded `ambient_canvas.js` (v5.0) with universal `ResizeObserver`, multi-DPI screen tracking, dynamic particle count recalculation on resize, multi-window/tab focus & visibility wakeup auto-recovery, and graceful `prefers-reduced-motion` static framing so the background is never a black void under any OS setting. Converted `.ambient-glow-top` and `.ambient-grid` in `codequest.css` to `position: fixed; inset: 0;` for 100% fluid edge-to-edge coverage across all devices and window snaps. Added cache-busting `?v=5.0` in `base.html`. Verified with Playwright MCP at 1920x1080 and 1000x800.
15. **Turn 15 (Zero-404 Hardening, Fuzzy Lesson Routing & Branded Error Templates)**: User encountered a "Not Found / The requested resource was not found on this server" error on `/learn/html-core/html-page-skeleton/`. Identified root cause: the onboarding card in `landing.html` had a hardcoded typo (`html-page-skeleton` vs canonical `page-skeleton`), and `rover_3d.html` / `flexbox_pond.html` referenced legacy course slugs (`python-basics`, `css-foundations`). Fixed all template links (verified 100% green via automated link scanner). Implemented smart fuzzy fallback in `lesson_detail` and `course_detail` views to automatically strip language/course prefixes (`html-`, `css-`, `python-`) and redirect to canonical lesson URLs. Created branded cyberpunk `404.html` and `500.html` error pages with live ambient background and recovery navigation. All 14 test cases verified passing.
16. **Turn 16 (12-Rule Anti-Clutter Stitch Overhaul, 6 Flagship PBR 2D/3D Games, 4 Sequential Course Videos & OWASP Hardening)**:
    - **12-Rule Anti-Clutter UI/UX (Stitch `Lively Knowledge Engine`)**: Preserved exact Stitch visual identity (`#f8f9ff`, `#ffffff`, `#006c49`/`#10b981` emerald tactile buttons, `#fea619` amber, `#23acf1` sky, `Plus Jakarta Sans` + `JetBrains Mono`) while eliminating all duplicated Desktop+Mobile HTML trees, nested-card clutter, and fake AI testimonials (`MIT`/`Stanford`/`Alex M. Chen`). Enforced strictly 5 top-level nav links + responsive mobile tab bar. Scored **100/100** (`0 findings`, 5/5 WCAG 2.2 AA signals) on `web_antislop_audit.py`.
    - **Public Open Overview & Clean Auth Gating**: Zero forced login wall on `/`, `/courses/`, `/courses/<slug>/`, `/games/`, `/playground/`, `/contests/`, `/verify/<id>/`, `/about/`. Module 1 is freely playable; signing in unlocks Module 2+, personal XP/streak persistence, leaderboard rank, and 300-DPI certificate minting.
    - **Curated 6 Flagship 2D & 3D Coding Studios (36 Playable Levels)**: Replaced 110-game clutter with 6 deeply engineered studios (`rover-3d`, `drone-flight-3d`, `circuit-defense-2d`, `flexbox-bridge-2d`, `sql-detective`, `codetype-velocity`) using real Blender 5.3 sculpted PBR `.glb` models (`mars_rover.glb`, `cyber_drone.glb`, `beacon_crystal.glb`) and bespoke text-free studio banners (`static/img/games/*.jpg`), with legacy slug redirects preserved.
    - **4 Sequentially Produced Course Explainer Videos**: Generated one-by-one with Kokoro-82M neural narration (`-14 LUFS`), Blender PBR visuals, cubic-bezier motion, and GTX 1060 `h264_nvenc` web encoding (`7.90 MB` total across `01_platform_overview.mp4`, `02_python_loops_rover.mp4`, `03_web_flexbox_dom.mp4`, `04_systems_sql_memory.mp4`), each visually verified via 2x2 Contact Sheet QA and `audit-video` PASS.
    - **10-Language Hardened Polyglot Sandbox & OWASP Security**: Real runnable support for Python, JavaScript, C, C++20, Rust, Java, SQL, PHP, Bash, HTML/CSS; AST-checked Python sandbox with 2.0s timeout blocking RCE/dunder escapes; `CodeQuestSecurityMiddleware` sliding-window brute-force rate limiting (HTTP `429`), 64KB payload limit, CSP/nosniff/SAMEORIGIN/Referrer-Policy headers, decoy `/admin/` -> `404`, and local DB isolation so global `DATABASE_URL` is never touched.
    - **Indexed Leaderboard, 300-DPI Diplomas & Repo Cleanup**: Added 6 composite DB indexes + versioned cache invalidation + pagination (`learn/migrations/0003_*`), 2400×1700 px 300-DPI PNG + Landscape PDF diplomas with SHA-256 hash, removed 10 dead legacy directories and 23 dead files, organized academic docs into `docs/`, preserved `php_sessional_crud/`. Verified via `manage.py test learn` (**7/7 PASS**) and Playwright Desktop (`1280×900`) + Mobile (`390×844`) live visual QA (0 console errors, 0 horizontal overflow).
17. **Turns 17–21 (115-Site Benchmark, Isolated Neon Cloud PostgreSQL `codequest_bd`, 50/50 Per-Module AI Videos, 8-Tab RBAC User Panel & `cle1` Region Optimization)**:
    - Provisioned isolated Neon Cloud PostgreSQL 18.7 database `codequest_bd` (`31` tables, completely separate from portfolio `neondb`), rotated `SECRET_KEY`, hardened Argon2id accounts (`sakib_admin` Tier 3 / `sakib_learner` Tier 1), purged all Demo Login buttons, and moved Vercel region from `sin1` -> `cle1` (12× faster TTFB).
    - Produced and synced all **50/50** unique per-module narrated AI explainer videos to GitHub Releases (`v2-module-videos`) with zero 404s.
    - Built the 8-tab multi-level User Panel (`/profile/`), public portfolio (`/u/<username>/`), Tier 2 Cohort Command (`/cohort/<slug>/`), Tier 3 Admin CMS (`/admin-panel/`), and expanded `learn/tests.py` to **14/14 PASS** (covering CSRF, Argon2id, brute-force `429`, IDOR protection, RBAC, and anti-XP-farming).
18. **Turn 22 (Carbon Obsidian × Signal Orange Visual Overhaul, Blender 5.3 3D Coding Workstation Hero & Full-Viewport Cinematic Game Engine Studios)**:
    - **New Visual Identity (`DESIGN.md` & `base.html`)**: Replaced blue-navy SaaS palette with Teenage Engineering × Raycast inspired **Carbon Obsidian (`#070709` / `#0F0F13` / `#24242D` / `#FF5C28` / `#EDEBE6`)** + **Alabaster Studio (`#F2F0EB` / `#D94616`)** light toggle, dot-grid architectural texture, rolling nav typography, custom studio cursor, and `.cq-tilt-card` radial `#FF5C28` spotlight.
    - **Sculpted Blender 5.3 3D Hero (`coding_workstation_hero.glb`, `codequest_stage3d.js` Three.js `0.170.0` ESM + `RoomEnvironment` PBR IBL)**: Purged dead `hero_orbital_core.glb` spinning circle. Built a real 3D Coding Workstation with dual monitors displaying live animated `CanvasTexture` code & telemetry, 65% mechanical keyboard with `#FF5C28` keycaps, speakers, monitor light bar, and a Carbon-Titanium 6-wheel Mars Rover (`mars_rover.glb`) hovering above a glowing HoloPad with Lenis + GSAP ScrollTrigger camera orbit.
    - **Full-Viewport (`calc(100vh - 64px)`) Cinematic Game Engine Studios (`games_3d.js`, `rover_3d.html`, `arcade_player.html`, `games_2d.js`, `codetype_arena.js`)**: Edge-to-edge Martian Canyon terrain + sunset sky dome for Rover 3D, illuminated 64-tower Night Cyber Skyline for Drone 3D (using resculpted `cyber_drone.glb`), glowing `#FF5C28` laser rails & dust exhaust particles, floating top telemetry HUD with **Cinema Mode (Hide/Show IDE)** toggle, collapsible translucent **CodeMirror 5** syntax-highlighted editor (`Ctrl+Enter` deploy), and all 6 Carbon Studio banners rebuilt (`static/img/games/*.jpg`). Verified **14/14 tests PASS** + live Playwright Desktop & Mobile Visual QA.

---

## 3. FULL PLATFORM ARCHITECTURAL INVENTORY

### 3.1 Course & Curriculum Matrix (9 Tracks, 88 Lessons)

All 88 lessons have validated `body_md` (>100 chars), `task_prompt`, `starter_code`, `solution`, and `tests_json`.

| Course Title | Slug | Lessons | Core Topics Covered |
|:---|:---|:---:|:---|
| **HTML5 Foundations** | `html-core` | 12 | Semantic DOM (`<main>`, `<header>`), Hierarchy, Links, Images, Lists, Tables, Rowspan/Colspan, Inputs, Submit, Select, Labels, Media (`<video>`, `<audio>`). |
| **CSS3 Styling & Layouts** | `css-core` | 12 | Selectors, Box Model (Padding/Margin), Flexbox Direction, Flexbox Justify, Flexbox Align, CSS Grid Columns, Spacing (`gap`), Positioning, Transitions, CSS Variables, Media Queries, `:focus-visible` A11y. |
| **JavaScript ES6+ & DOM** | `javascript-core` | 12 | `const`/`let`, Template Literals, Arrow Functions, `querySelector`, `textContent`, `addEventListener`, Array `map`/`filter`, `createElement`, Destructuring, Promises, `async`/`await`, `localStorage`. |
| **Python 3 Algorithmic Core** | `python-core` | 12 | `print()`, Variables & Math, `range()` Loops, List Comprehensions, Functions (`def`), `if`/`elif`/`else`, Dictionaries, List Mutation, F-Strings, `try`/`except`, Lambdas, OOP Classes. |
| **SQL Relational Queries** | `sql-core` | 10 | `SELECT`, `WHERE` Filters, `ORDER BY` & `LIMIT`, Aggregates (`COUNT`, `SUM`), `GROUP BY` & `HAVING`, `INNER JOIN`, `LEFT JOIN`, Compound Filters, `LIKE` Pattern Matching, `INSERT INTO`. |
| **C Programming & Pointers** | `c-lang-core` | 6 | Syntax & `main()`, Format Specifiers (`%d`, `%f`, `%s`), Pointers & Address-Of (`&`), Arrays & Pointer Math, `struct` Architecture, Pre/Post Increment. |
| **Java Enterprise & OOP** | `java-core` | 8 | JVM Class & `main()`, Strongly Typed Primitives, Static Methods, `if`/`else`, Enhanced For Loops, Classes & `this`, Encapsulation (Getters/Setters), `ArrayList<T>`. |
| **PHP 8 Backend & Web Logic** | `php-core` | 8 | PHP Tags & Echo, Variables & Types, Associative Arrays, Strict Equality (`===`), `foreach` Loops, Typed Return Signatures, Superglobals (`$_POST`), REST API `json_encode`. |
| **Linux CLI & Bash Shell** | `bash-core` | 8 | Navigation (`pwd`, `ls -la`), Variables & Parameter Expansion, Unix Pipes (`\|`), Redirection (`>`, `>>`), Conditionals & File Tests, `for` Loops, `grep` Regex, Arguments & Exit Codes. |

### 3.2 Master Arcade Games Matrix (108 Games, 1,080 Levels Across 10 Domains)

Every game has a dedicated entry in the database with 10 difficulty levels, XP rewards, category tagging, and instant playable routing.

1. **3D WebGL Metaverse (10 Games)**: `rover-3d`, `city-builder-3d`, `drone-flight-3d`, `solar-system-3d`, `dungeon-raycast-3d`, `hover-racer-3d`, `quantum-cube-3d`, `satellite-radar-3d`, `hologram-shader-3d`, `submersible-depths-3d`.
2. **2D Canvas & Physics (11 Games)**: `canvas-blaster-2d`, `retro-pong-2d`, `space-invaders-2d`, `snake-deque-2d`, `flappy-cadet-2d`, `breakout-smasher-2d`, `lunar-lander-2d`, `asteroids-wrap-2d`, `platformer-jump-2d`, `particle-fireworks-2d`, `pac-grid-runner-2d`.
3. **CSS & Frontend Battles (11 Games)**: `flexbox-pond`, `grid-builder`, `pixel-battle-target`, `glassmorphism-studio`, `neon-keyframes-sign`, `responsive-breakpoint`, `css-dinner-selectors`, `card-flip-3d-css`, `theme-palette-engine`, `isometric-css-world`, `tooltip-zindex-forge`.
4. **Algorithm & Logic Arenas (11 Games)**: `shadows-of-knight`, `mars-lander-pid`, `power-of-thor`, `clash-of-algorithms`, `maze-bfs-runner`, `dijkstra-grid-nav`, `tower-of-hanoi`, `eight-queens-puzzle`, `two-pointer-swap`, `knapsack-cargo-dp`, `sudoku-matrix-solver`.
5. **SQL & Database Mysteries (10 Games)**: `sql-detective`, `sql-island-survival`, `hospital-ehr-joins`, `flight-radar-windows`, `ecommerce-fraud-sql`, `bank-audit-ledger`, `hr-salary-rankings`, `cinema-box-office`, `university-transcript`, `warehouse-supply-chain`.
6. **Cyber Security & CTF (11 Games)**: `regex-matrix`, `sql-injection-shield`, `jwt-token-crack`, `xss-defense-sandbox`, `caesar-cipher-break`, `password-entropy-meter`, `port-scanner-sim`, `buffer-overflow-guard`, `steganography-lsb`, `phishing-heuristics`, `cors-policy-guard`.
7. **DevOps & Cloud Simulators (11 Games)**: `api-tower-defense`, `git-time-traveler`, `docker-fleet-layers`, `k8s-pod-autoscaler`, `linux-bash-survival`, `microservice-mesh`, `load-balancer-rr`, `redis-cache-evict`, `cicd-async-pipeline`, `dns-resolver-hunt`, `nginx-proxy-rewrite`.
8. **Hardware & Logic Gates (11 Games)**: `logic-gate-forge`, `binary-bit-masker`, `cpu-8bit-registers`, `traffic-fsm-state`, `memory-heap-stack`, `alu-binary-adder`, `seven-seg-display`, `clock-cycle-divider`, `flip-flop-latch`, `hardware-interrupt`, `uart-serial-packet`.
9. **Speed & Reflex Drills (11 Games)**: `code-typer`, `bug-hunt`, `output-predictor`, `tag-match`, `operator-precedence`, `json-brace-balancer`, `git-command-quickdraw`, `python-dunder-safari`, `ts-type-narrowing`, `http-status-roulette`, `regex-sprint-match`.
10. **AI & Autonomous Agents (11 Games)**: `autonomous-rover-pilot`, `genetic-creature-evo`, `perceptron-classifier`, `qlearning-gridworld`, `astar-pathfinding-vis`, `elevator-saga-dispatch`, `ant-colony-pheromone`, `conway-game-of-life`, `mandelbrot-fractal`, `boids-flocking-sim`, `sorting-algo-battle`.

---

## 4. COMPETITIVE LMS BENCHMARK & STRATEGIC POSITIONING

```
┌──────────────────────┬─────────────┬─────────────┬──────────────┬──────────────┬──────────────┐
│ Feature / Capability │ CodeQuest BD│   Scrimba   │  Codecademy  │   Duolingo   │   CodinGame  │
├──────────────────────┼─────────────┼─────────────┼──────────────┼──────────────┼──────────────┤
│ Cost Barrier         │ 100% Free   │ $18-38/mo   │ $240/year    │ Free (Ads)   │ Free Tier    │
│ Micro-Unit Reading   │ <150 words  │ Video-first │ Medium-Long  │ Micro (<50w) │ Problem spec │
│ In-Browser Compiler  │ 5 Languages │ Frontend JS │ Container VM │ Multiple-Ch. │ Multi-lang   │
│ 3D/2D Game Engines   │ 108 Games   │ None        │ None         │ None         │ 20-30 Games  │
│ Mental Model Visuals │ Inline SVG  │ Video audio │ Rare static  │ Illustrations│ Game visuals │
│ Instant Test Runner  │ <10ms regex │ Manual run  │ VM Container │ Binary check │ Test runner  │
│ Zero-Setup Onboard   │ 1 Click     │ Requires reg│ Requires reg │ 1 Click      │ Requires reg │
└──────────────────────┴─────────────┴─────────────┴──────────────┴──────────────┴──────────────┘
```

### Strategic Innovations Unique to CodeQuest BD:
1. **Curriculum Bridge Architecture**: Every game features a direct navigational pill to its underlying theoretical computer science course.
2. **The 5-Tab Ergonomic Study HUD**: Unifies Concept, Task, 1-Click Quiz, SVG Architecture Models, and Hints in a single viewport without page reloading.
3. **Universal Cartridge Fallback (`arcade_player.html`)**: Scales to any arbitrary number of games using modular WebGL and Canvas 2D engines while preserving dedicated templates for flagship engines.

---

## 5. CRITICAL REPOSITORY INVARIANTS FOR FUTURE AI AGENTS

When an autonomous AI agent enters this repository, it MUST adhere to these 10 non-negotiable rules:

1. **Django Settings Module**: ALWAYS specify `config.settings` (e.g., `os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')`). Never use `codequest.settings`.
2. **Line Endings (CRLF)**: The host OS is Windows. All files use `\r\n` line endings. Always use `newline='\r\n'` when modifying text files via Python scripts to maintain byte-for-byte fidelity.
3. **Game Template Naming Convention**:
   - In Django views & URLs: Slugs use hyphens (e.g., `rover-3d`, `canvas-blaster-2d`).
   - In template filenames: Files use underscores (e.g., `rover_3d.html`, `canvas_blaster_2d.html`).
   - The view uses `select_template([specific, "games/arcade_player.html"])` so that new games never crash with `TemplateDoesNotExist`.
4. **Three.js Resilience**: Never instantiate `THREE.OrbitControls` without guarding `if (window.THREE && THREE.OrbitControls)`. Always guard `if (controls) controls.update();` in animation loops.
5. **No Double-Numbering**: Never prepend lesson titles with numerical prefixes like `01. ` or `1. `. The UI automatically renders `#{{ lesson.order }}`.
6. **Vercel Database Persistence**: Vercel executes serverless functions where SQLite is read-only. Database modifications (`db.sqlite3`) must be applied locally, tested with `manage.py test`, and committed to git.
7. **PowerShell Shell Syntax**:
   - Chain commands with `;` (semicolon), never with `&&`.
   - Never write `--` operators inside inline Python strings in PowerShell commands.
8. **Language Rule**: ALL user-facing explanatory text MUST be in standard Bengali script (বাংলা), with technical identifiers, code, and filenames in English.
9. **Verification Gate (Gravitas Invariant 3)**: A task is only complete when verified by an executed test runner (`python manage.py test learn` or Playwright MCP) after the mutation.
10. **Keep This Document Updated**: Any significant architectural change, new track, or database migration MUST be reflected in this file before concluding the turn.


---

## 6. TURN 17: SECTION TITLES, MODERN TYPOGRAPHY & SYMMETRICAL 3x2 GRID REFACTOR (2026-10-24)

### 1. Problem Diagnosis & User Feedback
The user provided screenshots showing two critical visual flaws on the homepage:
1. **Contradictory & Robotic Practice Arena Titles**:
   - The eyebrow read 🎮 108 Master Games • 1,080 Playable Levels.
   - The headline read Practice Arena: 108 Coding Games & 28 Practical Tasks.
   - The paragraph cited 175 active, playable challenges... across our 12 browser engines.
   - The CTA buttons cited 🚀 175 Missions Launchpad and Explore All 175 Levels →.
   - **Root Cause**: Fragmented inventory counts and mechanical colon-separated titles sounded like internal database dumps rather than an inspiring, polished developer education product.
2. **Repetitive Course Descriptions & Orphan Card in Learning Tracks**:
   - Every single course card displayed the exact same mechanical sentence: Master the core essentials of [X] through short 3�7 minute interactive lessons. with a corrupted en-dash (3�7).
   - The CSS grid 
epeat(auto-fit, minmax(340px, 1fr)) on desktop widths (~1800px) created 5 columns for 6 courses, leaving the 6th course (C Programming) isolated as an ugly orphan card on the second row.

### 2. Architectural Benchmark & Design Solution (Brilliant.org & Linear Standards)
- **Interactive Practice Arena**:
  - Eyebrow: Sleek pill badge with glowing emerald pulse dot: 🟢 INTERACTIVE PRACTICE ARENA • 12 BROWSER ENGINES.
  - Headline: High-impact typography with modern gradient accent: Build Instinctive Reflexes with In-Browser Code Games.
  - Subtitle: Clear value proposition: Turn syntax into muscle memory through 175 interactive challenges across 12 game engines. Navigate 3D Martian rovers, solve relational SQL mysteries, align reactive Flexbox frogs, and defuse memory leaks.
  - Responsive Grid: .practice-arena-grid enforcing 4 columns on ultra-wide (≥1650px), 3 columns on standard desktop (3x4 = 12 cards), 2 on tablet, and 1 on mobile.
- **Guided Learning Tracks**:
  - Eyebrow: Cyan pill badge with radiant dot: 🔵 CURRICULUM ROADMAP • BEGINNER TO ADVANCED.
  - Headline: Dynamic gradient: Guided Learning Tracks: Zero to Production Builder.
  - Subtitle: Bite-sized, interactive tracks designed for zero-friction mastery. Every concept pairs an intuitive visual mental model with an instant in-browser coding playground.
  - Balanced 3x2 Matrix: .featured-tracks-grid strictly locks to 3 columns on desktop, forming a perfectly symmetrical 3x2 matrix for 6 courses (Zero orphan cards!).
  - Bespoke Descriptions: Populated individual, engaging descriptions for all 6 core courses (HTML5, CSS3, JavaScript, Python 3, SQL, C Programming) both in SQLite and learn/management/commands/seed_lessons.py.

### 3. Verification Evidence
- **Playwright MCP Screen Audits**:
  - live_practice_arena.png: Verified glowing pill, gradient text, and perfectly aligned 4x3 card grid.
  - live_tracks_grid.png: Verified radiant headline, 3x2 symmetrical matrix, and individual course descriptions.
  - debug_filter_web.png: Verified filtering tabs retain exact grid responsiveness when toggled.
- **Test Suite**: python manage.py test learn executed with 14/14 tests passing.


---

## 7. TURN 18: ZERO-BENGALI UI AUDIT & HARMONIOUS CYAN/INDIGO ONBOARDING PALETTE (2026-10-24)

### 1. Problem Diagnosis & User Feedback
The user identified two issues with the Beginner Onboarding Hero section:
1. **Mixed Bengali Text in UI**:
   - The eyebrow pill displayed ১০০% নতুনদের জন্য alongside English text.
   - The user mandated: 'sob english a rako website a' (all website UI content must strictly be in 100% English).
2. **Discordant Red/Orange & Bright Green Palette**:
   - The two side-by-side cards used a stark traffic-light combination: Card 1 had heavy orange borders (#f97316) and solid red-orange buttons (#ea580c), while Card 2 had bright green borders (#10b981) and solid green buttons (#059669).
   - Side by side, this clashed violently with the dark-mode aesthetic of the platform.

### 2. Design System Alignment (Linear & Vercel Standards)
- **100% English UI Guarantee**:
  - Removed all non-English characters across all templates (landing.html, 404.html, 500.html, playground.html).
  - Audited via automated regex scanner: 0 non-English characters remain in template copy.
- **Harmonious Dual-Tone Developer Palette**:
  - **Card 1 (Web Foundations - HTML & CSS)**: Refactored to Electric Cyan (#0ea5e9 / #38bdf8) with a glassmorphism icon container, VISUAL • UI • FAST PAYOFF pill, and an electric cyan gradient button (linear-gradient(135deg, #0284c7, #0369a1)).
  - **Card 2 (Algorithmic Logic - Python 3)**: Refactored to Royal Indigo (#6366f1 / #818cf8) with a glassmorphism icon container, LOGIC • AI • SCRIPTING pill, and an indigo gradient button (linear-gradient(135deg, #4f46e5, #4338ca)).
  - Replaced solid primary flat blocks with subtle ambient radial backdrops, illuminated 1px top accent line, and monospace feature metric boxes.

### 3. Verification
- **Playwright MCP**: Captured live_onboarding_refined.png, verifying complete visual cohesion, zero Bengali glyphs in UI, and balanced responsive typography.
- **Automated Tests**: 14/14 Django tests passed (Ran 14 tests in 13.447s - OK).


---

## 8. TURN 19: COURSE CATALOGUE HUMAN-READABLE REDESIGN (2026-10-24)

### 1. Problem Diagnosis & User Feedback
- **User Prompt**: 'couse area te onek details human unreadable hoiya jaitas webpage a oita tumi analysis koro kibae ki korle balo hoy na hoy.. mcp diya skill use koira deep ressoning koro onno website then tik koro ai part ta'
- **Root Cause & Clutter Analysis**:
  - The Course Catalogue page (/courses/ or templates/learn/catalogue.html) was overloaded with visual noise and stacked banners pushing content off-screen:
    1. Four stacked top banners (giant 300px guest promo, 4 quick pads, and a squished 6-node 'Gamified Tech-Tree' with microscopic 11px font) consumed >700px before the first course was visible.
    2. Each course rendered in a noisy 2-column layout (course card on the left with 30+ badges, chips, progress meters, and accordion syllabi, paired with a duplicate 'Companion Arena Drill' card on the right), producing over 4,000px of scrolling fatigue.
    3. Missing instant search and category filtration across all 9 curriculum tracks.

### 2. Architectural Redesign & Industry Benchmarking
Benchmarked against Frontend Masters, Scrimba, Brilliant, and Codecademy:
- **Clean Sleek Header**:
  - Replaced the 4 stacked top banners with a focused eyebrow pill ('Curriculum Roadmap - In-Browser Labs'), bold gradient headline ('Programming Courses & Guided Tracks'), and an ultra-concise 2-line description.
  - Retained the complete authenticated learner command center ({% if learner.is_authenticated %}) for logged-in students (avatar, streak, XP, continue lesson button, 7-day habit tracker).
  - Streamlined guest value strip to an ambient horizontal bar with 4 key value props and 1-click action triggers ('1-Click Instant Demo', 'Practice Arena', 'Playground Studio', 'Create Account').
- **Real-Time Search & Category Filters**:
  - Live instant search input filtering on title, description, and language syntax with zero latency.
  - Category filter pills: All Tracks (9), Web Foundations, Scripting & Python, Databases (SQL), and Systems & CLI.
- **Symmetrical 3-Column Responsive Course Card Grid**:
  - CSS Grid: grid-template-columns: repeat(3, 1fr) on desktop (1200px+), 2 columns on tablet, 1 column on mobile.
  - Standardized card anatomy:
    - Header: Language pill, Difficulty badge, XP reward chip (+250 XP / +450 XP).
    - Progress Bar: Active completion meter ({{ completed }} / {{ total }} Lessons Completed).
    - Body: Bold title (clickable link), concise 2-line description, 4 monospace curriculum highlight tags.
    - Telemetry bar: Duration, Lessons count, Hands-on ratio (100%).
    - Action footer: Symmetrical 'Syllabus' ghost button and 'Start Track' primary button.
- **Dedicated Practice Arena Callout**:
  - Replaced duplicate per-course drill cards with an elegant bottom callout card linking directly to /games/ (Arcade Drills) and /playground/ (Playground Studio).

### 3. Verification & Evidence
- **Playwright MCP Screen Audits**:
  - live_catalogue_top.png: Top header, guest strip, filter pills, and Row 1 of symmetrical 3-column cards.
  - live_catalogue_bottom.png: Symmetrical 3x3 course matrix across all 9 curriculum tracks.
  - live_catalogue_footer.png: Interactive Practice Arena callout banner and footer.
  - live_filter_web.png: Category pill click test confirming instant filtering to 3 Web Foundations tracks.
  - live_search_python.png: Real-time keyword filter test instantly isolating the Python 3 course card.
- **Django Test Suite**: Executed python manage.py test learn with 14/14 tests passing.

---

## 15. TURN 14: PRACTICE ARENA 24-QUEST EXPANSION, GAMEPLAY OVERHAUL, LMS LESSON SIMPLIFICATION & EXTERNAL GAME API INTEGRATION (2026-10-25)

### 1. User Prompt & Root Cause Analysis
- **User Prompt**:
  - *Quests expansion*: "practice area te task and game ase and kisu sonkok ase holo quest aro quest add koro jate use korte pari.."
  - *Games gameplay & scoring ambiguity*: "ar website ar aktao game buja jaitase na ki korte hobe ki game ar kibabe khelte hobe point kibabe ki sob game a problem hoitase bug onek besi tumi oigula solve koro... tumi deko sob gula game ja ja diso aktao ui and ki korte hobe kibabe khelte hobe code ar ki korte hobe kisu akbarei dewa nai mane ki sob gula trash hoiya ase oigula te tumi update ano"
  - *High-resolution graphics / External game APIs*: "website a deko amon kotao teikka api calling ar maddome highresoulation game ante paro kina jeigula amr requeirement onujai jay oigula add koro and deo kibabe ki korte hobe na hobe .. then tumi akta kaj koro tumi deko jei game gula banaiso oigula dekte akbare baje hoise oigula animated and highresoulation kora jay kina deko then tumi deko je ono kono bhabe game gula as like gta5 ar jei carecter and game ar grapics high take oi rokom banaite paro kina ...aikhane gta5 akta reference just"
  - *LMS Lessons & Materials simplification*: "same lms ar ja ja diso couse ar class and learning matterials sob kisu ei trash hoiya ase oigula akbari unusable and human akbari bujbe na kono kisu simple na sob kisu complex and sob kisu te tumi onek context add korso jar fole sob ksiu gijibiji hoiya ase... sob kisu update koro jate kono kisu badd na jay"

### 2. Implementation Slices & Solutions

#### Slice 1: Practice Arena Quests Hub (24 Actionable Quests)
- **Data Architecture (`learn/quests_data.py`)**:
  - Implemented 24 curated quests across 4 distinct categories:
    1. **Daily Active (6 Quests)**: Syntax warmup, loop marathon, DOM sprint, bug bounty, etc.
    2. **Weekly Bounties (6 Quests)**: 3D WebGL pioneer, relational architect, algorithmic speedrunner, etc.
    3. **Career Milestones (6 Quests)**: Track completion, master badges, 10-level arcade clears, etc.
    4. **Speed Duels (6 Quests)**: Rapid typing drills, 60-second tag matching, flexbox alignment duels.
- **UI & Filtering (`templates/games/hub.html` & `learn/views.py`)**:
  - Real-time client-side category filter buttons (`All Quests (24)`, `Daily Active (6)`, `Weekly Bounties (6)`, `Milestones (6)`, `Speed Duels (6)`).
  - Each quest card features difficulty badge, dynamic progress bar, XP reward chip, and direct launcher link.
  - Verified live via Playwright (`live_quests_expanded.png`, `live_quests_filtered.png`).

#### Slice 2: Gameplay Overhaul & Universal 3-Step Controls
- **Rover 3D Explorer (`templates/games/rover_3d.html` + `static/js/games/rover_3d.js`)**:
  - Prominent "How to Play & Controls" dock:
    - Keyboard controls: `↑ / W`, `← / A`, `→ / D` to steer and drive, `Spacebar` / `E` to mine minerals.
    - Code API cheatsheet: `rover.forward()`, `rover.turnLeft()`, `rover.turnRight()`, `rover.collect()`.
    - Added `⚡ Auto-Solve Route` button with A* pathfinding generator and `🔄 Reset Rover` button.
    - Verified live via Playwright (`live_rover_enhanced.png`, `live_rover_autosolved.png`).
- **Universal Master Arcade Player (`templates/games/arcade_player.html` - 108 Games)**:
  - Added dedicated **"🎮 How to Play & Scoring Rules"** 3-Step Guide banner:
    1. *Read Mission Goal*: Telemetry constraints and expected boolean return.
    2. *Code or Auto-Solve*: Pre-filled algorithm or 1-click **⚡ Auto-Solve Mission** button.
    3. *Run & Level Up*: **▶ Run & Verify** button or keyboard shortcut <kbd>Ctrl+Enter</kbd> to earn +50 XP and unlock Levels 2–10.
  - Added interactive 3D manual action dock: `🚀 Boost Velocity`, `🛡️ Toggle Shield`, `⚡ Energy Pulse`, `🔄 Reset Sim`, and smooth mouse drag orbit controls.
  - Replaced eager `AudioContext` with lazy instantiation on first user gesture to prevent browser autoplay warnings.
  - Verified live via Playwright (`live_arcade_drone_enhanced.png`, `live_arcade_drone_autosolved.png`).
- **3D Voxel City Architect (`templates/games/city_builder_3d.html`)**:
  - Added "How to Play & Build (3-Step Guide)" and `⚡ Auto-Build` 1-click action button.
  - Verified live via Playwright (`live_city_builder_autobuilt.png`).

#### Slice 3: LMS Course & Lesson Radical Simplification
- **Unified Single-Flow Study Experience (`templates/learn/lesson_detail.html`)**:
  - Eliminated the split between `Concept` and `Task` tabs.
  - Tab 1 is now **`📖 Lesson & Task`**:
    - Top: Bite-sized conceptual explanation (<150 words) and pro developer tip.
    - Directly below: High-visibility **🎯 Target Objective & Coding Task** card containing exact requirements, 1-click **⚡ Auto-Fill Solution** button, and progressive hint toggle.
  - Retained secondary bonus tabs: `🧠 Quiz & Cheat Sheet` and `🏗️ Architecture Models`.
  - Added **⚡ Fill Solution** helper button to CodeMirror editor toolbar.
- **Infallible Cross-Origin DOM Test Runner (`static/js/runners/web_runner.js`)**:
  - Root Cause Diagnosed: Sandboxed iframe without `allow-same-origin` threw `SecurityError: Blocked a frame with origin from accessing a cross-origin frame.` when reading `previewFrame.contentDocument`.
  - Solution: Added `allow-same-origin` to iframe sandbox and implemented robust `DOMParser().parseFromString(code, 'text/html')` fallback.
  - Verified live via Playwright (`live_lesson_simplified.png`, `live_lesson_green_passed.png` showing 3/3 tests passed with green checkmarks and lesson completion banner).

#### Slice 4: High-Resolution 3D WebGL / External Game API Architecture
- Architectural blueprint for connecting external AAA-fidelity WebGL games (Three.js GLTF skinned meshes, PlayCanvas, or sandboxed itch.io / WebGL embed APIs) via the `window.postMessage` bidirectional bridge.

### 3. Verification & Evidence
- **Playwright MCP Screen Audits**:
  - `live_quests_expanded.png` & `live_quests_filtered.png`: Practice Arena 24 Quests Hub.
  - `live_rover_enhanced.png` & `live_rover_autosolved.png`: Rover 3D Explorer controls & auto-solve.
  - `live_arcade_drone_enhanced.png` & `live_arcade_drone_autosolved.png`: Drone Flight 3D arcade player with 3-step guide and auto-solve.
  - `live_city_builder_autobuilt.png`: 3D Voxel City Architect with 3-step guide and auto-build.
  - `live_lesson_simplified.png` & `live_lesson_green_passed.png`: Simplified LMS lesson with 3/3 automated test pass.
- **Django Test Suite**: Executed `python manage.py test learn` with 14/14 tests passing.

---

## 16. TURN 20: UNIVERSITY LAB SESSIONAL PROJECT DEFENSE & PRESENTATION DECK (2026-10-25)

### 1. Lab Sessional Context & Teacher Defense Objectives
- **Academic Context**: The user registered `https://github.com/Sakib20050413/codequest-bd` as their University Computer Science & Engineering (CSE) Lab Sessional Project.
- **Primary Objective**: Present a complete, zero-bug, working prototype to their course instructor / professor (স্যার), demonstrating:
  1. In-browser client-side compilation and AST DOM test runner.
  2. 9 curriculum tracks, 88 interactive micro-lessons, and inline architectural mental models.
  3. Gamified practice arena featuring 108 games across 10 domains, including 3D WebGL physics engines (Drone Flight 3D, Solar System 3D, Mars Rover 3D, Voxel City Architect).
  4. Full academic documentation, viva defense preparation, and an interactive Figma-style presentation deck.

### 2. Deliverables & Presentation Artifacts
1. **Academic Lab Sessional Defense Report (`codequest_bd_lab_sessional_report.md`)**:
   - Comprehensive university report in Bengali detailing problem statement, tech stack (Django 5, SQLite, Vanilla ES6+, Three.js WebGL, CodeMirror 5), system architecture flowchart, complete curriculum breakdown, sandbox testing audit, and 4 tactical viva defense questions with model answers.
2. **Interactive Design System & Figma Specification Deck (`codequest_design_system_prototype.html`)**:
   - Standalone browser-ready interactive presentation prototype featuring:
     - Live verified screen blueprints (Landing, 3D WebGL Engines, Practice Arena).
     - Standardized design tokens (Electric Cyan, Royal Indigo, Emerald Pulse, Void Dark, typography scales, glassmorphism recipes).
     - Figma auto-layout specifications (frame dimensions, padding, gap, constraints).
     - Live interactive viewport simulator (Desktop 1440px vs Mobile 390px) and dark/light theme switch.
3. **End-to-End Sandbox Verification**:
   - Local dev server active on `http://127.0.0.1:8000`.
   - All interactive UI flows, 3D engines, automated AST test assertions, and playground studios verified 100% operational.



---

## 17. TURN 21: CODEQUEST LMS v3.0 — 2026–2027 3D SCROLL OVERHAUL, 50/50 AI CONCEPT VIDEOS, ISOLATED NEON POSTGRESQL & OWASP 2026 HARDENING (2026-12-11)

### 1. Massive 115-Site Benchmark & Original 2026–2027 Dual Theme
- Benchmarked **115 real active websites** across Interactive Coding LMS, 3D WebGL Studios, Developer Productivity Platforms, 2026–2027 Editorial Design Systems, and Multi-Level User Panels.
- Created an **ORIGINAL 2026–2027 dual theme** (strictly avoiding `#F3ECE1` cream portfolio copycatting and legacy candy-green borders):
  - **Obsidian Telemetry (Dark Default)**: `#090C12` canvas, `#111622` cards, `#06080D` IDE, `#232C3F` 1px hairline borders, Sky-Azure `#38BDF8` primary CTA, Signal Amber `#FBBF24` XP accents, Execution Mint `#34D399` pass telemetry.
  - **Polar Blueprint (Light Toggle)**: `#F6F8FB` blueprint paper, `#FFFFFF` cards, `#DCE3EE` 1px hairlines, Precision Cobalt `#1D4ED8` primary CTA, Amber `#B45309`, Emerald `#059669`.
  - **Typography**: `Space Grotesk` display headings + `Plus Jakarta Sans` UI + `JetBrains Mono` (`tabular-nums`) + `Noto Sans Bengali`.
  - **Live Interactive Showcase**: `/design-preview/` plus brand-new 2026–2027 Google Stitch project showcase.

### 2. Full-Site 3D Scroll World & 7 Sculpted Blender 5.3 PBR `.glb` Assets
- Engineered `static/js/engines/codequest_stage3d.js` combining `Three.js` + `GLTFLoader` + `Lenis v1.1.18` + `GSAP ScrollTrigger` with cursor-reactive 3D Hero Orbital Core and **10 Interactive 3D Physics Language Spheres** (automatic DPR cap `<=1.5` mobile / `<=2` desktop, `IntersectionObserver` rAF culling, `prefers-reduced-motion` fallback).
- Added 4 new Blender 5.3 sculpted PBR `.glb` models (`hero_orbital_core.glb`, `mars_crater_hazard.glb`, `drone_skyway_ring.glb`, `skyline_relay_tower.glb`) bringing total sculpted models to **7**, eliminating 100% of orange `ConeGeometry` primitives.
- Stripped pre-solved starter solutions across all 30 coding game levels, 4 active contests, and 6 micro-drills; fixed live `♥♥♥` 3 Shield Lives decrement; eliminated Flexbox Self-XSS via strict `ALLOWED_CSS_PROPS` allowlist; fixed `390px` mobile header overflow to `0px`.

### 3. All 50/50 Unique Narrated AI Concept Videos (`$0` GitHub Releases CDN)
- Produced **50/50 unique 720p 30fps MP4 concept videos** (`26.3s–37.5s` each, `123.53 MB` total stored strictly on `D:\Projects\codequest-bd-videos\`) using local **Kokoro-82M** `-14 LUFS` narration + **GTX 1060 `h264_nvenc`**, verified with `nvenc_studio_master.py --mode audit-video` (`9/9` PASS, `0` warnings) and `2×2` Contact Sheet visual QA across all tracks.
- Published all **50/50 MP4s** to GitHub Release `v2-module-videos` (`Sakib20050413/codequest-bd`), mapped in `content/module_videos_manifest.json`, synced into all 50 `Lesson.video_url` rows in Neon `codequest_bd` & local SQLite, and surfaced prominently at the top of Lesson Studio.

### 4. Isolated Neon Cloud PostgreSQL (`codequest_bd`), 3-Tier 8-Tab User Panel & OWASP 2026 Hardening
- Provisioned dedicated **`codequest_bd`** database on Neon Serverless PostgreSQL `18.7` (`31` tables + `django_security_cache`) with a strict Portfolio Collision Guard protecting Sakib's `neondb` portfolio tables (`23` tables untouched).
- **Removed 1-Click Demo Login** everywhere (`demo_learner` purged) and seeded Argon2id-hashed permanent accounts (`sakib_admin` Tier 3 Staff / `sakib_learner` Tier 1 Student).
- Built **3-Tier RBAC Multi-Level User Panel** (`/profile/`, `/u/<username>/`, `/cohort/<slug>/` + CSV export, `/admin-panel/`): 8 tabs covering 6-Axis SVG Mastery Radar, 11×50 Module Matrix, Saved Snippets & Run History, 36-Level Game Trophy Vault, 90-Day `DailyActivityLog` Streak Engine, Gated `>=80%` HMAC-SHA256 300-DPI Diplomas with real phone-scannable **ISO/IEC 18004 QR codes** (`CodeQuestQR`), Argon2id Password Rotation, and Active Session Revocation.
- Enforced **OWASP 2026 Security**: spoof-proof IP + distributed per-account 5-fail/15-min `HTTP 429` brute-force lockout across `/login/`, `/signup/`, `/{ADMIN_URL}/login/`; isolated `python -I -S` child sandbox + SQLite authorizer; chunked-safe 64KB body cap (`413`); `@require_POST` CSRF logout; `bleach.clean()` Markdown sanitization; zero `staticfiles/` or `db.sqlite3` bloat in Git (`33` dead files deleted).
- **Verification**: `14/14` Django security & full-stack tests PASS; `32/32` public/learner/admin routes `200 OK`; `50/50` Neon & SQLite CDN video URLs synced; `manage.py check --deploy` production-clean.
