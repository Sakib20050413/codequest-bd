# CodeQuest Interactive LMS — Dual-Theme Design System (`DESIGN.md` v2.0)

## 1. Visual Identity & Aesthetic Philosophy
- **Day Mode — "Lively Knowledge Engine"** (from Google Stitch 12-Rule V2): Crisp airy canvas (`#f8f9ff`), pure white tactile cards (`#ffffff`), emerald 3D push CTAs (`#006c49` / `#10b981`), warm amber accents (`#fea619`), sky blue telemetry (`#23acf1`), inspired by Duolingo's tactile joy + Brilliant's breathing room + Linear's sharp layout discipline.
- **Night Mode — "Obsidian Mission-Control"**: Deep obsidian canvas (`#090d16`), dark slate elevated cards (`#111827`), glowing emerald primary (`#34d399` / `#10b981`), luminous amber (`#fbbf24`), and sky cyan (`#38bdf8`), inspired by Boot.dev + Scrimba + developer IDE cockpits. Zero-FOUC boot via `<head>` `localStorage("cq_theme")` + `prefers-color-scheme` sync + `POST /api/theme/`.

## 2. Core Tokens (WCAG 2.2 AA `>=4.5:1` Verified)
| Token | Day Mode (`:root`) | Night Mode (`html.dark`) | Usage |
|---|---|---|---|
| `--cq-surface` | `#f8f9ff` | `#090d16` | Page background canvas |
| `--cq-card` | `#ffffff` | `#111827` | Cards, panels, modals |
| `--cq-low` | `#eff4ff` | `#172133` | Nested pills, filter bars, table headers |
| `--cq-ink` | `#0b1c30` | `#f1f5f9` | Display headings & primary text |
| `--cq-muted` | `#475569` | `#cbd5e1` | Body copy & descriptions |
| `--cq-stroke` | `#dbe4f0` | `#243247` | 1px–2px crisp structural borders |
| `--cq-primary` | `#006c49` | `#34d399` | Primary brand text, active nav, progress |
| `--cq-primary-bright` | `#10b981` | `#10b981` | 3D tactile CTA fill |
| `--cq-secondary` | `#b45309` | `#fbbf24` | Streaks, XP pills, Tips & Tricks Memory Hooks |
| `--cq-tertiary` | `#0284c7` | `#38bdf8` | 3D telemetry, Socratic coach, Linked Game chips |

## 3. Typography & 12 UI/UX Rules Guardrails
- **Fonts**: `Plus Jakarta Sans` (UI & Headings) + `JetBrains Mono` (Code, Telemetry, Credentials) + `Noto Sans Bengali` (1-Click `EN / বাংলা` bilingual concept notes & Socratic coaching).
- **12 UI/UX Rules Enforced**:
  1. Single focal Hero (`Playable Mars Sector 7G Rover`) + zero login wall.
  2. Generous 35–45% whitespace; zero nested-card clutter.
  3. Strict 12-column responsive desktop grid (`max-w-[1240px]`) + 390px mobile 5-tab thumb-zone bottom bar (`>=44px` tap targets).
  4. Hick's Law navigation: strictly 5 desktop links (`Overview`, `Courses`, `Games`, `Playground`, `Leaderboard`) + `Ctrl+K` search + Day/Night toggle.
  5. Honest zero-slop copy (no fake `MIT vs Stanford`, `Alex M. Chen`, or fabricated completion numbers).
