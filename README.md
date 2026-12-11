# CodeQuest Interactive LMS

> **Learn Software Engineering by Commanding Real 2D & 3D Games** — A startup-grade full-stack coding LMS combining **Browser-Native WebAssembly execution (`\$0` server compute)**, **live cloud compilers (GCC 14 / Rust 1.85 / JDK 17)**, **6 curated 2D & 3D coding studios (36 levels)**, **bilingual English + বাংলা (`EN / বাংলা`) study modules**, and **SHA-256 verifiable 300-DPI diplomas**.

- **Live Production App:** [https://codequest-bd.vercel.app/](https://codequest-bd.vercel.app/)
- **Creator:** Md. Najmus Sakib Rahatul ([GitHub](https://github.com/Sakib20050413) | [Portfolio](https://sakib-portfolio-green.vercel.app/))

---

## Key Engineering Architecture

| Layer | Technology & Real Implementation |
|---|---|
| **Backend & Auth** | Django 5 MVT, PostgreSQL (Supabase/Neon Cloud) + SQLite local/serverless fallback, persistent 30-day session auth, composite DB indexes (`profile_leaderboard_idx`, `profile_batch_xp_idx`), cached `O(log N)` paginated leaderboards |
| **Browser-Native WASM (`\$0` Scale)** | **Python 3.12** via Pyodide WebAssembly, **SQL** via `sql.js` WebAssembly, **JavaScript ES2024** via isolated `Blob` Web Workers (2s infinite-loop guard), **HTML5 & CSS3** via sandboxed `srcdoc` live iframes |
| **Live Cloud Compilers** | Multi-provider failover (`Judge0 CE` -> `Wandbox API`) executing real **C (GCC 14.1)**, **C++20 (G++ 14.1)**, **Rust 1.85**, **Java 17 (JDK 17)**, **PHP 8.3**, and **Bash 5** |
| **2D & 3D Game Studios (6 Games • 36 Levels)** | **Three.js + Blender PBR `.glb` models** (`Mars Rover 3D Pathfinder`, `Autonomous Drone 3D Skyway`), 60 FPS HTML5 Canvas (`Signal Tower Defense 2D`), live CSS engine (`Flexbox & Grid Bridge Architect`), relational SQL mystery (`SQL Crime Scene Detective`), and `CodeType Velocity Arena` |
| **Dual Theme Design System** | Zero-FOUC Day Mode (**Lively Knowledge Engine**) + Night Mode (**Obsidian Mission-Control**), WCAG 2.2 AA (`>=4.5:1`), 12 UI/UX Rules, responsive Desktop (`1440px`) + Mobile (`390px` 5-tab thumb-zone bar) |
| **Learning Intelligence** | 50 deep bilingual (`EN / বাংলা`) 10–15 min modules, `Tips & Tricks / Memory Hook` boxes, deterministic **Socratic Debugging Coach**, Time-Travel Execution Scrubber on Hero Rover, 1-click **GitHub Portfolio README Export**, and **300-DPI PNG / PDF Certificates** |
| **Security (OWASP 2026)** | Custom `CodeQuestSecurityMiddleware` (sliding-window rate limits, 64KB API payload cap, strict CSP with `wasm-unsafe-eval` + `blob:` Worker scoping, `X-Frame-Options`, `nosniff`, decoy `/admin/` 404 trap, Python AST sandbox blocking RCE/dunder traversal) |

---

## Local Setup & Verification

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Apply migrations & curate the deep bilingual curriculum + 6 flagship studios
python manage.py migrate
python manage.py curate_codequest

# 3. Collect static files & run full verification test suite
python manage.py collectstatic --noinput
python manage.py test learn

# 4. Run development server
python manage.py runserver
```

---

## Project Structure

```text
codequest-bd/
├── config/                     # Django settings, WSGI, cloud Postgres + Vercel routing
├── content/
│   └── deep_curriculum_v2.py   # 50 deep bilingual (EN + বাংলা) 10-15 min modules
├── learn/
│   ├── middleware.py           # OWASP 2026 headers, CSP, rate limiting, payload guard
│   ├── models.py               # Indexed models (Course, Lesson, Game, UserProfile, Certificate)
│   ├── polyglot_engine.py      # Judge0 CE + Wandbox real compilers + Python AST + Socratic Coach
│   ├── views.py / urls.py      # Full-stack views + REST APIs (theme, socratic, portfolio export)
│   └── tests.py                # Automated security, execution, curriculum & API test suite
├── static/
│   ├── js/engines/             # wasm_runtime.js, hero_rover_playable.js, games_3d.js, games_2d.js, cert_hd.js
│   ├── models/                 # Blender PBR .glb assets (mars_rover, cyber_drone, beacon_crystal)
│   └── videos/                 # Narrated 720p platform & track explainer MP4s
├── templates/                  # 12-Rule Dual-Theme (Light + Obsidian Dark) PC & Mobile templates
└── DESIGN.md                   # Complete Dual-Theme Design Token Specification
```
