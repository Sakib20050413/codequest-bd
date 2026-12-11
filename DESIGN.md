# CodeQuest Interactive LMS — 2026–2027 Design System ("Carbon Studio")

> **Visual Identity:** Teenage Engineering × Nothing Tech × Raycast × Studio 3D Editorial  
> **Anti-Slop Guarantee:** ZERO generic dark-navy `#090C12` + electric cyan/purple SaaS slop. ZERO cartoon rounded-full candy buttons. ZERO spinning abstract grey circles.

---

## 1. Color Architecture (Dual Theme, WCAG 2.2 AA/AAA Verified)

### Default Mode — **Carbon Obsidian (`html.dark`)**
| Role | Token | Hex | Contrast / Usage |
|:---|:---|:---|:---|
| Primary Canvas | `--cq-surface` | `#070709` | True matte carbon black |
| Elevated Panel | `--cq-card` | `#0F0F13` | Brushed anodized studio surface |
| Recessed Bay / IDE | `--cq-low` | `#16161C` | Inset controls, secondary strip |
| Deep Code Stage | `--cq-ide` | `#0A0A0D` | CodeMirror 5 syntax canvas |
| Hairline Grid Rule | `--cq-stroke` | `#24242D` | 1px crisp architectural divider |
| Primary Ink | `--cq-ink` | `#EDEBE6` | Sculptural warm bone ivory (`16.8:1`) |
| Secondary Ink | `--cq-muted` | `#A1A1AA` | Brushed titanium gray (`7.4:1`) |
| Subtle Telemetry | `--cq-subtle` | `#71717A` | Coordinates & labels (`4.6:1`) |
| **Focal Hardware Accent** | `--cq-primary` | `#FF5C28` | **Signal Hardware Orange** (CTAs, active switches, 3D rim light) |
| Signal Amber (XP/Streak) | `--cq-secondary` | `#F59E0B` | Telemetry amber badges |
| Phosphor Pass | `--cq-pass` | `#22C55E` | Verified test pass, online pulse |
| Signal Fail | `--cq-fail` | `#EF4444` | Errors, shield damage |

### Day Mode Toggle — **Alabaster Hardware Studio (`:root`)**
| Role | Token | Hex |
|:---|:---|:---|
| Paper Canvas | `--cq-surface` | `#F2F0EB` |
| Elevated Card | `--cq-card` | `#FFFFFF` |
| Recessed Surface | `--cq-low` | `#E8E5DE` |
| Hairline Border | `--cq-stroke` | `#D6D2C9` |
| Carbon Ink | `--cq-ink` | `#0C0C0E` |
| Hardware Vermilion CTA | `--cq-primary` | `#D94616` (`4.7:1` white text) |

---

## 2. Typography & Motion Grammar
- **Display:** `Space Grotesk` (`700`, tight tracking `-0.035em`, dramatic `clamp(2.8rem, 6vw, 5.2rem)` scale)
- **UI & Bilingual Body:** `Plus Jakarta Sans` + `Noto Sans Bengali`
- **Telemetry & Code:** `JetBrains Mono` (`tabular-nums`)
- **3D Engine Standard:** Three.js `0.170.0` native ESM `<script type="importmap">` + `RoomEnvironment` PBR IBL + `PCFSoftShadowMap` + sculptural Blender 5.3 `coding_workstation_hero.glb` + live `CanvasTexture` monitor code + Lenis + GSAP ScrollTrigger camera choreography.
- **Game Engine Standard:** Full-Viewport `calc(100vh - 64px)` atmospheric 3D/2D world (Martian canyon terrain / Cyber skyline / bloom glow / cast shadows) + translucent collapsible **CodeMirror 5 syntax-highlighted code drawer** + floating top telemetry HUD.
