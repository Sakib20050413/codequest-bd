// CodeQuest Studio — Three.js 0.170.0 ESM + RoomEnvironment PBR IBL 3D World Engine
// Hero Centerpiece: Sculpted Blender 5.3 Dual-Monitor Coding Workstation + Live Animated Code Screens + Hovering 3D Mars Rover
// Act 3: 10 Interactive RoomEnvironment Clearcoat PBR 3D Physics Language Spheres
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const REDUCED_MOTION =
  typeof window !== "undefined" &&
  window.matchMedia &&
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const IS_MOBILE = typeof window !== "undefined" && window.innerWidth < 768;

function isDark() {
  return document.documentElement.classList.contains("dark");
}

// -----------------------------------------------------------------------------
// 1. SMOOTH LENIS + GSAP SCROLLTRIGGER SYNC
// -----------------------------------------------------------------------------
function initSmoothScroll() {
  if (REDUCED_MOTION || IS_MOBILE || !window.Lenis) return;
  try {
    const lenis = new window.Lenis({
      duration: 1.05,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      orientation: "vertical",
      gestureOrientation: "vertical",
      smoothWheel: true,
      smoothTouch: false,
      wheelMultiplier: 0.95,
    });
    window.__cqLenis = lenis;
    if (window.gsap && window.ScrollTrigger) {
      window.gsap.registerPlugin(window.ScrollTrigger);
      lenis.on("scroll", window.ScrollTrigger.update);
      window.gsap.ticker.add((time) => lenis.raf(time * 1000));
      window.gsap.ticker.lagSmoothing(0);
    } else {
      const raf = (time) => {
        lenis.raf(time);
        requestAnimationFrame(raf);
      };
      requestAnimationFrame(raf);
    }
  } catch (_) {}
}

// -----------------------------------------------------------------------------
// 2. LIVE ANIMATED DUAL-MONITOR SCREEN CANVAS TEXTURES (Screen_Main + Screen_Side)
// -----------------------------------------------------------------------------
function createMainMonitorPainter() {
  const c = document.createElement("canvas");
  c.width = 1024;
  c.height = 512;
  const ctx = c.getContext("2d");
  const tex = new THREE.CanvasTexture(c);
  tex.flipY = false;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;

  const codeLines = [
    { txt: "# CODEQUEST STUDIO // MARS_SECTOR_7G.PY", col: "#71717A" },
    { txt: "from telemetry import MarsRover, Lidar", col: "#FF5C28" },
    { txt: "", col: "#EDEBE6" },
    { txt: "rover = MarsRover(sector='7G', shields=3)", col: "#EDEBE6" },
    { txt: "for step in range(3):", col: "#FF5C28" },
    { txt: "    if rover.scan_crater() < 1.5:", col: "#F59E0B" },
    { txt: "        rover.turn_right()", col: "#EDEBE6" },
    { txt: "    rover.forward(1)", col: "#22C55E" },
    { txt: "rover.lock_beacon()  # +120 XP VERIFIED", col: "#22C55E" },
  ];

  function draw(elapsed) {
    // Deep matte carbon IDE window
    ctx.fillStyle = "#08080B";
    ctx.fillRect(0, 0, 1024, 512);

    // Top studio bar
    ctx.fillStyle = "#121218";
    ctx.fillRect(0, 0, 1024, 46);
    ctx.fillStyle = "#262630";
    ctx.fillRect(0, 45, 1024, 2);

    // Hardware window dots
    ["#FF5C28", "#F59E0B", "#22C55E"].forEach((col, i) => {
      ctx.fillStyle = col;
      ctx.beginPath();
      ctx.arc(28 + i * 22, 23, 6, 0, Math.PI * 2);
      ctx.fill();
    });

    ctx.fillStyle = "#EDEBE6";
    ctx.font = "700 18px 'JetBrains Mono', Consolas, monospace";
    ctx.fillText("CODEQUEST STUDIO  //  rover_pathfinder.py", 104, 29);
    ctx.fillStyle = "#22C55E";
    ctx.fillText("60 FPS  WASM READY", 790, 29);

    // Split divider
    ctx.fillStyle = "#24242D";
    ctx.fillRect(580, 46, 2, 466);

    // Left pane: typing code lines
    const totalChars = Math.floor((elapsed * 22) % 340) + 45;
    let used = 0;
    ctx.font = "600 20px 'JetBrains Mono', Consolas, monospace";
    codeLines.forEach((line, idx) => {
      const y = 94 + idx * 38;
      ctx.fillStyle = "#3F3F46";
      ctx.fillText(String(idx + 1).padStart(2, "0"), 22, y);

      const rem = Math.max(0, totalChars - used);
      const slice = line.txt.slice(0, rem);
      ctx.fillStyle = line.col;
      ctx.fillText(slice, 64, y);
      if (rem > 0 && rem <= line.txt.length) {
        const w = ctx.measureText(slice).width;
        if (Math.floor(elapsed * 3) % 2 === 0) {
          ctx.fillStyle = "#FF5C28";
          ctx.fillRect(66 + w, y - 18, 10, 22);
        }
      }
      used += line.txt.length + 1;
    });

    // Bottom verifier status strip
    ctx.fillStyle = "#101511";
    ctx.fillRect(20, 434, 540, 56);
    ctx.strokeStyle = "#22C55E";
    ctx.lineWidth = 2;
    ctx.strokeRect(20, 434, 540, 56);
    ctx.fillStyle = "#22C55E";
    ctx.font = "700 18px 'JetBrains Mono', Consolas, monospace";
    ctx.fillText("[PASS] 3/3 AUTOMATED CHECKS   +120 XP", 38, 468);

    // Right pane: Live Mars Telemetry Tactical Grid + Sweeping Radar
    const gx = 612;
    const gy = 78;
    const gw = 382;
    const gh = 300;
    ctx.fillStyle = "#0E0C0C";
    ctx.fillRect(gx, gy, gw, gh);
    ctx.strokeStyle = "#2A2424";
    ctx.lineWidth = 1.5;
    for (let i = 0; i <= 6; i++) {
      ctx.beginPath();
      ctx.moveTo(gx + (gw / 6) * i, gy);
      ctx.lineTo(gx + (gw / 6) * i, gy + gh);
      ctx.stroke();
    }
    for (let j = 0; j <= 5; j++) {
      ctx.beginPath();
      ctx.moveTo(gx, gy + (gh / 5) * j);
      ctx.lineTo(gx + gw, gy + (gh / 5) * j);
      ctx.stroke();
    }

    // Animated rover dot traversing grid path
    const prog = (elapsed * 0.28) % 1;
    const rx = gx + 48 + prog * 280;
    const ry = gy + 150 + Math.sin(prog * Math.PI * 2) * 32;
    ctx.strokeStyle = "#FF5C28";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(gx + 48, gy + 150);
    ctx.lineTo(rx, ry);
    ctx.stroke();

    // Pulse beacon ring
    const pulseR = 14 + (elapsed * 18) % 24;
    ctx.strokeStyle = "rgba(255, 92, 40, 0.55)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(gx + 328, gy + 150, pulseR, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = "#FF5C28";
    ctx.beginPath();
    ctx.arc(rx, ry, 8, 0, Math.PI * 2);
    ctx.fill();

    // Right bottom telemetry cards
    ctx.fillStyle = "#14141A";
    ctx.fillRect(612, 398, 182, 92);
    ctx.fillRect(812, 398, 182, 92);
    ctx.fillStyle = "#71717A";
    ctx.font = "600 14px 'JetBrains Mono', Consolas, monospace";
    ctx.fillText("NEON CLOUD PG", 628, 426);
    ctx.fillText("TRACK MODULES", 828, 426);
    ctx.fillStyle = "#FF5C28";
    ctx.font = "700 28px 'JetBrains Mono', Consolas, monospace";
    ctx.fillText("US-EAST-2", 628, 466);
    ctx.fillStyle = "#EDEBE6";
    ctx.fillText("50 / 50 HD", 828, 466);

    tex.needsUpdate = true;
  }

  draw(1.0);
  return { tex, draw };
}

function createSideMonitorPainter() {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 860;
  const ctx = c.getContext("2d");
  const tex = new THREE.CanvasTexture(c);
  tex.flipY = false;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;

  const logs = [
    ["[SYS]", "CodeQuest Engine v3.1", "#FF5C28"],
    ["[WASM]", "Pyodide 3.11 ready", "#22C55E"],
    ["[WASM]", "SQL.js 1.10 ready", "#22C55E"],
    ["[3D]", "Blender PBR GLB x7", "#F59E0B"],
    ["[CDN]", "50/50 AI videos OK", "#22C55E"],
    ["[DB]", "Neon PG 18.7 synced", "#22C55E"],
    ["[SEC]", "OWASP 429 guard ON", "#FF5C28"],
    ["[RUN]", "rover.forward(3)", "#EDEBE6"],
    ["[HUD]", "Shields: 3 / 3", "#22C55E"],
    ["[XP]", "+120 XP banked", "#F59E0B"],
  ];

  function draw(elapsed) {
    ctx.fillStyle = "#08080B";
    ctx.fillRect(0, 0, 512, 860);
    ctx.fillStyle = "#14141A";
    ctx.fillRect(0, 0, 512, 54);
    ctx.fillStyle = "#FF5C28";
    ctx.font = "700 20px 'JetBrains Mono', Consolas, monospace";
    ctx.fillText("TELEMETRY STREAM", 24, 35);

    ctx.font = "600 21px 'JetBrains Mono', Consolas, monospace";
    const activeIdx = Math.floor(elapsed * 1.4) % logs.length;
    logs.forEach(([tag, msg, col], i) => {
      const y = 106 + i * 62;
      if (i === activeIdx) {
        ctx.fillStyle = "rgba(255, 92, 40, 0.14)";
        ctx.fillRect(14, y - 30, 484, 44);
      }
      ctx.fillStyle = col;
      ctx.fillText(tag, 24, y);
      ctx.fillStyle = "#EDEBE6";
      ctx.fillText(msg, 128, y);
    });

    // Audio / Telemetry bar meter at bottom
    for (let b = 0; b < 16; b++) {
      const h = 18 + Math.abs(Math.sin(elapsed * 3.2 + b * 0.55)) * 78;
      ctx.fillStyle = b % 4 === 0 ? "#FF5C28" : "#3F3F46";
      ctx.fillRect(24 + b * 29, 825 - h, 18, h);
    }
    tex.needsUpdate = true;
  }

  draw(0.5);
  return { tex, draw };
}

// -----------------------------------------------------------------------------
// 3. HERO FULL-BLEED 3D SCULPTED WORKSTATION STAGE (Three.js 0.170 + RoomEnvironment)
// -----------------------------------------------------------------------------
function initHero3DStage() {
  const mount = document.getElementById("cq-hero-3d-stage");
  if (!mount) return;

  const w = mount.clientWidth || window.innerWidth;
  const h = mount.clientHeight || 720;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({
      antialias: !IS_MOBILE,
      alpha: true,
      powerPreference: "high-performance",
    });
  } catch (_) {
    return;
  }
  renderer.setSize(w, h);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, IS_MOBILE ? 1.5 : 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  mount.innerHTML = "";
  mount.appendChild(renderer.domElement);

  const scene = new THREE.Scene();

  // Studio IBL Reflections (RoomEnvironment — the exact craft upgrade from sakib.dev!)
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new RoomEnvironment();
  scene.environment = pmrem.fromScene(envScene, 0.04).texture;
  scene.environmentIntensity = isDark() ? 0.42 : 0.78;
  envScene.dispose();
  pmrem.dispose();

  const camera = new THREE.PerspectiveCamera(34, w / Math.max(1, h), 0.1, 60);
  camera.position.set(IS_MOBILE ? 0.25 : 1.15, IS_MOBILE ? 1.05 : 0.92, IS_MOBILE ? 4.4 : 3.35);

  // Sculptural 4-Point Hardware Studio Lighting Rig
  const hemi = new THREE.HemisphereLight(0xfff5ec, 0x121218, isDark() ? 0.55 : 1.1);
  scene.add(hemi);

  const keyLight = new THREE.DirectionalLight(0xfff4ea, isDark() ? 2.4 : 2.9);
  keyLight.position.set(-2.2, 4.2, 3.2);
  keyLight.castShadow = true;
  keyLight.shadow.mapSize.set(IS_MOBILE ? 512 : 1024, IS_MOBILE ? 512 : 1024);
  keyLight.shadow.bias = -0.0004;
  scene.add(keyLight);

  const orangeRim = new THREE.PointLight(0xff5c28, 3.4, 14, 1.5);
  orangeRim.position.set(3.0, 1.8, -1.5);
  scene.add(orangeRim);

  const screenBounce = new THREE.PointLight(0xff6b38, 1.75, 5.5, 1.8);
  screenBounce.position.set(IS_MOBILE ? 0 : 1.15, 0.42, 0.48);
  scene.add(screenBounce);

  const coolFill = new THREE.PointLight(0x8aa8d6, 1.2, 12, 1.6);
  coolFill.position.set(-2.5, 1.9, -1.0);
  scene.add(coolFill);

  // Subtle floating architectural ember motes
  const pCount = IS_MOBILE ? 55 : 130;
  const pPos = new Float32Array(pCount * 3);
  for (let i = 0; i < pCount; i++) {
    pPos[i * 3] = (Math.random() - 0.3) * 7.5;
    pPos[i * 3 + 1] = (Math.random() - 0.3) * 3.8;
    pPos[i * 3 + 2] = (Math.random() - 0.5) * 4.5 - 0.6;
  }
  const pGeo = new THREE.BufferGeometry();
  pGeo.setAttribute("position", new THREE.BufferAttribute(pPos, 3));
  const pMat = new THREE.PointsMaterial({
    color: 0xff5c28,
    size: 0.032,
    transparent: true,
    opacity: 0.48,
  });
  const dust = new THREE.Points(pGeo, pMat);
  scene.add(dust);

  // Workstation Master Group positioned cleanly on the RIGHT side on desktop (zero overlap on left headline!)
  const deskGroup = new THREE.Group();
  deskGroup.position.set(IS_MOBILE ? 0.0 : 1.24, IS_MOBILE ? -0.34 : -0.18, 0.0);
  deskGroup.rotation.y = IS_MOBILE ? -0.22 : -0.32;
  scene.add(deskGroup);

  const mainPainter = createMainMonitorPainter();
  const sidePainter = createSideMonitorPainter();

  // Hovering 3D Mars Rover holder directly above the right-side Holographic Emitter Pad!
  // Blender (0.76, -0.12, 0.0) -> glTF Three.js Y-up (0.76, 0.0, +0.12)
  const roverHolder = new THREE.Group();
  roverHolder.position.set(0.76, 0.10, 0.12);
  deskGroup.add(roverHolder);

  // Subtle Holographic Projection Beam Cone + Spinning Scan Ring around hovering Mars Rover
  const holoRing = new THREE.Mesh(
    new THREE.TorusGeometry(0.24, 0.005, 10, 48),
    new THREE.MeshBasicMaterial({ color: 0xff5c28, transparent: true, opacity: 0.75 })
  );
  holoRing.rotation.x = Math.PI * 0.5;
  holoRing.position.set(0.76, 0.16, 0.12);
  deskGroup.add(holoRing);

  const holoCone = new THREE.Mesh(
    new THREE.CylinderGeometry(0.26, 0.19, 0.24, 32, 1, true),
    new THREE.MeshBasicMaterial({
      color: 0xff5c28,
      transparent: true,
      opacity: 0.09,
      side: THREE.DoubleSide,
      depthWrite: false,
    })
  );
  holoCone.position.set(0.76, 0.14, 0.12);
  deskGroup.add(holoCone);

  const loader = new GLTFLoader();
  loader.load("/static/models/coding_workstation_hero.glb?v=2", (gltf) => {
    const model = gltf.scene;
    model.traverse((obj) => {
      if (!obj.isMesh) return;
      obj.castShadow = true;
      obj.receiveShadow = true;
      if (obj.name === "Screen_Main") {
        obj.material = new THREE.MeshStandardMaterial({
          map: mainPainter.tex,
          emissiveMap: mainPainter.tex,
          emissive: new THREE.Color(0xffffff),
          emissiveIntensity: 1.05,
          roughness: 0.16,
          metalness: 0.08,
        });
      } else if (obj.name === "Screen_Side") {
        obj.material = new THREE.MeshStandardMaterial({
          map: sidePainter.tex,
          emissiveMap: sidePainter.tex,
          emissive: new THREE.Color(0xffffff),
          emissiveIntensity: 0.98,
          roughness: 0.18,
          metalness: 0.08,
        });
      }
    });
    deskGroup.add(model);
  });

  loader.load("/static/models/mars_rover.glb?v=2", (gltf) => {
    const rover = gltf.scene;
    rover.scale.setScalar(0.32);
    rover.traverse((o) => {
      if (o.isMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
      }
    });
    roverHolder.add(rover);
  });

  // Cursor Parallax + Scroll Camera Glide
  const pointer = { x: 0, y: 0, tx: 0, ty: 0 };
  window.addEventListener(
    "pointermove",
    (e) => {
      pointer.tx = (e.clientX / window.innerWidth - 0.5) * 2;
      pointer.ty = (e.clientY / window.innerHeight - 0.5) * 2;
    },
    { passive: true }
  );

  let scrollProg = 0;
  if (window.gsap && window.ScrollTrigger && !REDUCED_MOTION) {
    window.ScrollTrigger.create({
      trigger: "#cq-hero-section",
      start: "top top",
      end: "bottom top",
      scrub: 0.65,
      onUpdate: (self) => {
        scrollProg = self.progress;
      },
    });
  }

  const themeObs = new MutationObserver(() => {
    const dark = isDark();
    scene.environmentIntensity = dark ? 0.42 : 0.85;
    hemi.intensity = dark ? 0.55 : 1.15;
    keyLight.intensity = dark ? 2.4 : 2.9;
  });
  themeObs.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });

  let visible = true;
  if (window.IntersectionObserver) {
    const io = new IntersectionObserver(
      (entries) => {
        visible = entries[0].isIntersecting;
      },
      { threshold: 0.02 }
    );
    io.observe(mount);
  }

  const clock = new THREE.Clock();
  let lastScreenDraw = 0;

  function tick() {
    requestAnimationFrame(tick);
    if (!visible) return;

    const dt = Math.min(clock.getDelta(), 0.05);
    const t = clock.elapsedTime;

    pointer.x += (pointer.tx - pointer.x) * 0.055;
    pointer.y += (pointer.ty - pointer.y) * 0.055;

    if (!REDUCED_MOTION) {
      // Smoothly hover & orbit the sculpted Carbon Mars Rover above the desk HoloPad
      roverHolder.position.y = 0.11 + Math.sin(t * 1.8) * 0.032;
      roverHolder.rotation.y += dt * 0.62;
      holoRing.position.y = 0.12 + Math.sin(t * 2.2) * 0.06;
      holoRing.scale.setScalar(0.95 + Math.sin(t * 2.6) * 0.06);
      dust.rotation.y += dt * 0.025;

      // Update live animated monitor code screens at crisp 10 FPS (ultra low CPU!)
      if (t - lastScreenDraw > 0.1) {
        mainPainter.draw(t);
        sidePainter.draw(t);
        lastScreenDraw = t;
      }
    }

    // Smooth camera choreography around the dual-monitor workstation
    const baseCamX = IS_MOBILE ? 0.18 : 0.42;
    const baseCamY = IS_MOBILE ? 0.96 : 0.88;
    const baseCamZ = IS_MOBILE ? 4.35 : 3.45;
    camera.position.x = baseCamX + pointer.x * 0.28 + scrollProg * 0.72;
    camera.position.y = baseCamY - pointer.y * 0.18 - scrollProg * 0.32;
    camera.position.z = baseCamZ - scrollProg * 0.82;
    camera.lookAt(IS_MOBILE ? 0.0 : 0.56 + scrollProg * 0.18, 0.14 - scrollProg * 0.12, 0.0);

    renderer.render(scene, camera);
  }

  window.addEventListener(
    "resize",
    () => {
      const nw = mount.clientWidth || window.innerWidth;
      const nh = mount.clientHeight || 720;
      camera.aspect = nw / Math.max(1, nh);
      camera.updateProjectionMatrix();
      renderer.setSize(nw, nh);
    },
    { passive: true }
  );

  tick();
}

// -----------------------------------------------------------------------------
// 4. 10 INTERACTIVE 3D PHYSICS LANGUAGE SPHERES (RoomEnvironment Clearcoat PBR)
// -----------------------------------------------------------------------------
const LANG_SPHERES = [
  { code: "PY", name: "Python 3", engine: "Pyodide WASM", color: "#FF5C28", href: "/courses/python-core/" },
  { code: "JS", name: "JavaScript", engine: "Web Worker", color: "#F59E0B", href: "/courses/javascript-core/" },
  { code: "SQL", name: "SQL / PG", engine: "sql.js WASM", color: "#22C55E", href: "/courses/sql-core/" },
  { code: "WEB", name: "HTML & CSS", engine: "Live DOM", color: "#EA580C", href: "/courses/html-core/" },
  { code: "C17", name: "C Systems", engine: "GCC 14 Cloud", color: "#A1A1AA", href: "/courses/c-lang-core/" },
  { code: "C++", name: "C++20", engine: "G++ 14 Cloud", color: "#F97316", href: "/courses/cpp-core/" },
  { code: "RS", name: "Rust 1.85", engine: "rustc Cloud", color: "#FF5C28", href: "/courses/rust-core/" },
  { code: "JVM", name: "Java 17", engine: "OpenJDK Cloud", color: "#EF4444", href: "/courses/java-core/" },
  { code: "PHP", name: "PHP 8.3", engine: "PHP CLI Cloud", color: "#D97706", href: "/courses/php-core/" },
  { code: "SH", name: "Bash 5", engine: "Linux Shell", color: "#22C55E", href: "/courses/bash-core/" },
];

function createSphereTexture(item, dark) {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 256;
  const ctx = c.getContext("2d");

  const grad = ctx.createLinearGradient(0, 0, 512, 256);
  if (dark) {
    grad.addColorStop(0, "#1D1D24");
    grad.addColorStop(0.5, "#0F0F13");
    grad.addColorStop(1, "#070709");
  } else {
    grad.addColorStop(0, "#FFFFFF");
    grad.addColorStop(0.55, "#F2F0EB");
    grad.addColorStop(1, "#DCD8CE");
  }
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 512, 256);

  ctx.fillStyle = item.color;
  ctx.globalAlpha = dark ? 0.2 : 0.14;
  ctx.fillRect(0, 110, 512, 36);
  ctx.globalAlpha = 1;

  ctx.fillStyle = item.color;
  ctx.beginPath();
  ctx.roundRect(174, 74, 164, 108, 18);
  ctx.fill();

  ctx.fillStyle = "#09090B";
  ctx.font = (item.code.length >= 3 ? "800 40px " : "800 54px ") + "'Space Grotesk', 'Plus Jakarta Sans', sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(item.code, 256, 128);

  ctx.fillStyle = dark ? "#EDEBE6" : "#18181B";
  ctx.font = "700 17px 'JetBrains Mono', monospace";
  ctx.fillText(item.name.toUpperCase(), 256, 212);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function initLanguageSpheres3D() {
  const mount = document.getElementById("cq-spheres-3d-stage");
  if (!mount) return;

  const statusBar = document.getElementById("cq-sphere-readout");
  const w = mount.clientWidth || 1200;
  const h = mount.clientHeight || 420;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: !IS_MOBILE, alpha: true, powerPreference: "high-performance" });
  } catch (_) {
    return;
  }
  renderer.setSize(w, h);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, IS_MOBILE ? 1.5 : 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  mount.innerHTML = "";
  mount.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new RoomEnvironment();
  scene.environment = pmrem.fromScene(envScene, 0.04).texture;
  scene.environmentIntensity = 0.55;
  envScene.dispose();
  pmrem.dispose();

  const camera = new THREE.PerspectiveCamera(38, w / Math.max(1, h), 0.1, 80);
  camera.position.set(0, 0, IS_MOBILE ? 14.5 : 11.2);

  scene.add(new THREE.HemisphereLight(0xfff5ec, 0x16161c, 0.95));
  const key = new THREE.DirectionalLight(0xffffff, 1.8);
  key.position.set(8, 10, 10);
  scene.add(key);
  const rim = new THREE.DirectionalLight(0xff5c28, 1.45);
  rim.position.set(-8, -4, -6);
  scene.add(rim);

  const bodies = [];
  const sphereGeo = new THREE.SphereGeometry(1, 36, 28);
  const darkNow = isDark();

  LANG_SPHERES.forEach((item, idx) => {
    const radius = idx < 4 ? 0.96 : 0.82;
    const mat = new THREE.MeshPhysicalMaterial({
      map: createSphereTexture(item, darkNow),
      roughness: 0.2,
      metalness: 0.18,
      clearcoat: 0.85,
      clearcoatRoughness: 0.12,
    });
    const mesh = new THREE.Mesh(sphereGeo, mat);
    mesh.scale.setScalar(radius);

    const cols = 5;
    const col = idx % cols;
    const row = Math.floor(idx / cols);
    const bx = (col - 2) * 2.55 + (row === 1 ? 0.45 : -0.35);
    const by = (row === 0 ? 1.18 : -1.18) + (Math.random() - 0.5) * 0.32;
    const bz = (Math.random() - 0.5) * 1.0;
    mesh.position.set(bx, by, bz);
    mesh.rotation.y = -Math.PI / 2;
    scene.add(mesh);

    bodies.push({
      mesh,
      vel: new THREE.Vector3((Math.random() - 0.5) * 0.015, (Math.random() - 0.5) * 0.015, 0),
      base: new THREE.Vector3(bx, by, bz),
      radius,
      item,
    });
  });

  const themeObs = new MutationObserver(() => {
    const d = isDark();
    bodies.forEach((b) => {
      if (b.mesh.material.map) b.mesh.material.map.dispose();
      b.mesh.material.map = createSphereTexture(b.item, d);
      b.mesh.material.needsUpdate = true;
    });
  });
  themeObs.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });

  const raycaster = new THREE.Raycaster();
  const mouseNdc = new THREE.Vector2(99, 99);
  const cursorWorld = new THREE.Vector3(99, 99, 0);
  let hoveredBody = null;

  renderer.domElement.addEventListener(
    "pointermove",
    (e) => {
      const rect = renderer.domElement.getBoundingClientRect();
      mouseNdc.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouseNdc.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      cursorWorld.set(mouseNdc.x * 6.5, mouseNdc.y * 3.1, 0);
    },
    { passive: true }
  );
  renderer.domElement.addEventListener("pointerleave", () => {
    mouseNdc.set(99, 99);
    cursorWorld.set(99, 99, 0);
    hoveredBody = null;
    renderer.domElement.style.cursor = "grab";
  });
  renderer.domElement.addEventListener("click", () => {
    if (hoveredBody && hoveredBody.item && hoveredBody.item.href) {
      window.location.href = hoveredBody.item.href;
    }
  });

  let visible = true;
  if (window.IntersectionObserver) {
    const io = new IntersectionObserver((entries) => {
      visible = entries[0].isIntersecting;
    }, { threshold: 0.02 });
    io.observe(mount);
  }

  const clock = new THREE.Clock();
  function tick() {
    requestAnimationFrame(tick);
    if (!visible) return;
    const t = clock.elapsedTime;

    raycaster.setFromCamera(mouseNdc, camera);
    const hits = raycaster.intersectObjects(bodies.map((b) => b.mesh));
    hoveredBody = hits.length ? bodies.find((b) => b.mesh === hits[0].object) : null;
    renderer.domElement.style.cursor = hoveredBody ? "pointer" : "grab";
    if (hoveredBody && statusBar) {
      statusBar.innerHTML = `<span class="font-mono font-bold text-primary">${hoveredBody.item.name}</span> &middot; <span>${hoveredBody.item.engine}</span> &middot; <span class="underline text-ink">Click sphere to launch track &rarr;</span>`;
    }

    if (!REDUCED_MOTION) {
      for (let i = 0; i < bodies.length; i++) {
        const a = bodies[i];
        const targetX = a.base.x + Math.sin(t * 0.7 + i) * 0.24;
        const targetY = a.base.y + Math.cos(t * 0.85 + i * 1.3) * 0.22;
        a.vel.x += (targetX - a.mesh.position.x) * 0.014;
        a.vel.y += (targetY - a.mesh.position.y) * 0.014;
        a.vel.z += (a.base.z - a.mesh.position.z) * 0.02;

        const dxC = a.mesh.position.x - cursorWorld.x;
        const dyC = a.mesh.position.y - cursorWorld.y;
        const distC = Math.hypot(dxC, dyC);
        if (distC < 2.2 && distC > 0.01) {
          const push = (2.2 - distC) * 0.014;
          a.vel.x += (dxC / distC) * push;
          a.vel.y += (dyC / distC) * push;
        }

        for (let j = i + 1; j < bodies.length; j++) {
          const b = bodies[j];
          const dx = b.mesh.position.x - a.mesh.position.x;
          const dy = b.mesh.position.y - a.mesh.position.y;
          const dz = b.mesh.position.z - a.mesh.position.z;
          const dist = Math.hypot(dx, dy, dz) || 0.001;
          const minDist = a.radius + b.radius + 0.14;
          if (dist < minDist) {
            const overlap = (minDist - dist) * 0.08;
            const nx = dx / dist;
            const ny = dy / dist;
            const nz = dz / dist;
            a.vel.x -= nx * overlap;
            a.vel.y -= ny * overlap;
            a.vel.z -= nz * overlap;
            b.vel.x += nx * overlap;
            b.vel.y += ny * overlap;
            b.vel.z += nz * overlap;
          }
        }

        a.vel.multiplyScalar(0.9);
        a.mesh.position.add(a.vel);
        a.mesh.rotation.y = -Math.PI / 2 + Math.sin(t * 0.8 + i) * 0.26 + a.vel.x * 2.5;
        a.mesh.rotation.x = Math.cos(t * 0.7 + i) * 0.14 - a.vel.y * 2.0;
        const targetScale = hoveredBody === a ? a.radius * 1.16 : a.radius;
        a.mesh.scale.lerp(new THREE.Vector3(targetScale, targetScale, targetScale), 0.12);
      }
    }

    renderer.render(scene, camera);
  }

  window.addEventListener("resize", () => {
    const nw = mount.clientWidth || 1200;
    const nh = mount.clientHeight || 420;
    camera.aspect = nw / Math.max(1, nh);
    camera.updateProjectionMatrix();
    renderer.setSize(nw, nh);
  }, { passive: true });

  tick();
}

function boot() {
  initSmoothScroll();
  initHero3DStage();
  initLanguageSpheres3D();
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", boot);
} else {
  boot();
}
