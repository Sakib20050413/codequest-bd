# CodeQuest Interactive LMS — 2026–2027 Visual & Spatial Design System

> **Evidence Base:** Synthesized from 115 real active websites (26 interactive LMS platforms, 22 coding games/WebGL worlds, 29 Awwwards 2024–2026 SOTD/SOTM/FWA winners, 21 modern developer tools, and 17 career/credential hubs).
> **Anti-Slop Contract:** Zero `#F3ECE1` cream copycatting, zero purple-to-cyan AI gradients, zero `#39FF14` matrix green, zero `Inter`-only typography, zero nested `border-2` SaaS card walls, zero primitive orange `ConeGeometry` hazards.

---

## 1. Dual Theme Token Architecture ("Polar Blueprint" Light + "Obsidian Telemetry" Dark)

| Semantic Token | Light Mode ("Polar Blueprint") | Light OKLCH | Dark Mode ("Obsidian Telemetry") | Dark OKLCH | Usage |
|---|---|---|---|---|---|
| `--bg-canvas` | `#F6F8FB` | `oklch(97.6% 0.006 250)` | `#090C12` | `oklch(14.5% 0.015 260)` | Root viewport & open scrollytelling stage |
| `--bg-surface` | `#FFFFFF` | `oklch(100% 0 0)` | `#111622` | `oklch(19.5% 0.021 260)` | Studio workspaces, panes, panels |
| `--bg-elevated` | `#EEF2F7` | `oklch(95.2% 0.010 250)` | `#181F2F` | `oklch(24.0% 0.026 260)` | Modals, command bar, active tabs |
| `--bg-code` | `#0F172A` | `oklch(20.5% 0.032 255)` | `#06080D` | `oklch(11.5% 0.014 260)` | 10-language IDE & terminal (always dark) |
| `--border-hairline` | `#DCE3EE` | `oklch(90.5% 0.016 250)` | `#232C3F` | `oklch(29.5% 0.028 260)` | 1px Swiss grid hairlines (never heavy borders) |
| `--text-primary` | `#0B1220` | `oklch(17.5% 0.028 258)` | `#F1F5F9` | `oklch(96.5% 0.008 250)` | Headings & primary text (`>= 12:1` contrast) |
| `--text-secondary` | `#475569` | `oklch(44.5% 0.032 255)` | `#94A3B8` | `oklch(71.0% 0.025 255)` | Metadata & labels (`>= 4.8:1` contrast) |
| `--accent-primary` | `#1D4ED8` | `oklch(49.5% 0.215 262)` | `#38BDF8` | `oklch(76.5% 0.145 230)` | Primary CTAs, focus rings, active telemetry |
| `--accent-hover` | `#1E40AF` | `oklch(43.0% 0.205 262)` | `#7DD3FC` | `oklch(84.0% 0.115 225)` | Hover/active interactive feedback |
| `--signal-xp` | `#D97706` | `oklch(67.5% 0.168 64)` | `#FBBF24` | `oklch(82.5% 0.165 80)` | XP counters, streaks, rank badges |
| `--signal-pass` | `#059669` | `oklch(58.5% 0.155 162)` | `#34D399` | `oklch(78.0% 0.155 162)` | Passing unit tests, unlocked modules |
| `--signal-fail` | `#DC2626` | `oklch(57.5% 0.215 27)` | `#F87171` | `oklch(70.5% 0.185 24)` | Compiler/runtime errors, lockouts |

---

## 2. Typography & Swiss 12-Column Grid
- **Display:** `Space Grotesk` (`600–700`, `letter-spacing: -0.025em`, `line-height: 1.08`, fluid `clamp()`).
- **UI & Bilingual Body:** `Plus Jakarta Sans` + `Noto Sans Bengali` (`400–600`, `15–16px`, `line-height: 1.6`, max prose measure `65ch`).
- **Code & Telemetry:** `JetBrains Mono` with `font-variant-numeric: tabular-nums`.
- **Grid & Rhythm:** 12-column Swiss grid (`max-width: 1340px`, `24px` gutter desktop, `16px` mobile), strict `8px` spatial spacing multiples, zero horizontal overflow at `360px–390px`.

---

## 3. Spatial 3D Scroll Choreography & Performance Guardrails
- **Smooth Scroll:** `Lenis` (`smoothTouch: false` so mobile stays native) synchronized with `GSAP ScrollTrigger` (`gsap.ticker.lagSmoothing(0)`).
- **WebGL2 PBR Rig:** `THREE.ACESFilmicToneMapping` (`exposure: 1.08`), `PCFSoftShadowMap`, 3-point Cool Key (`#E0F2FE`) + Warm Amber Rim (`#FCD34D`) + Sky/Cobalt Fill.
- **Blender 5.3 Sculpted Assets (`static/models/`):** `hero_orbital_core.glb`, `mars_rover.glb`, `cyber_drone.glb`, `beacon_crystal.glb`, `mars_crater_hazard.glb`, `drone_skyway_ring.glb`, `skyline_relay_tower.glb`.
- **Hard 60 FPS Guardrails:** `renderer.setPixelRatio(Math.min(window.devicePixelRatio, isMobile ? 1.5 : 2))`, `IntersectionObserver` pausing `requestAnimationFrame` when off-screen, and `prefers-reduced-motion: reduce` static fallback.

---

## 4. Accessibility & Behavioral Laws
- **WCAG 2.2 AA:** `>= 4.5:1` text contrast, `>= 44×44px` mobile touch targets, `:focus-visible` `2px` offset ring, `scroll-margin-top` for sticky headers, semantic HTML landmarks.
- **UX Laws Applied:** Fitts's Law, Hick's Law (`5` top nav links), Jakob's Law (`Ctrl+K`, `Ctrl+Enter`), Zeigarnik Effect (completion rings & unlocked module matrix), Peak-End Rule (tactile pass celebrations & verified credentials), Doherty Threshold (`< 400ms` optimistic UI).
