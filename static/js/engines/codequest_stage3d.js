// CodeQuest BD — 2026-2027 Full-Site 3D Scroll-Animated World Engine (codequest_stage3d.js)
// Polar Blueprint (Light) + Obsidian Telemetry (Dark) synchronized WebGL2 stage
// Powered by Three.js + GLTFLoader + Lenis Inertial Scroll + GSAP ScrollTrigger
// Hard Guardrails: DPR <= 1.5 mobile / <= 2 desktop, IntersectionObserver rAF culling, prefers-reduced-motion fallback.
(function () {
  "use strict";

  const REDUCED_MOTION =
    typeof window !== "undefined" &&
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const IS_MOBILE = typeof window !== "undefined" && window.innerWidth < 768;

  function isDark() {
    return document.documentElement.classList.contains("dark");
  }

  // ---------------------------------------------------------------------------
  // 1. UNIFIED LENIS + GSAP SCROLLTRIGGER SMOOTH SCROLL
  // ---------------------------------------------------------------------------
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
        function raf(time) {
          lenis.raf(time);
          requestAnimationFrame(raf);
        }
        requestAnimationFrame(raf);
      }
    } catch (_) {}
  }

  // ---------------------------------------------------------------------------
  // 2. HERO FULL-BLEED 3D SCULPTED STAGE (hero_orbital_core.glb + mars_rover.glb)
  // ---------------------------------------------------------------------------
  function initHero3DStage() {
    const mount = document.getElementById("cq-hero-3d-stage");
    if (!mount || !window.THREE) return;

    const THREE = window.THREE;
    const scene = new THREE.Scene();
    const w = mount.clientWidth || window.innerWidth;
    const h = mount.clientHeight || 680;

    const camera = new THREE.PerspectiveCamera(40, w / h, 0.1, 100);
    camera.position.set(0, 0.9, IS_MOBILE ? 6.8 : 5.4);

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
    renderer.toneMappingExposure = 1.15;
    if (THREE.sRGBEncoding) renderer.outputEncoding = THREE.sRGBEncoding;
    mount.innerHTML = "";
    mount.appendChild(renderer.domElement);

    // 3-Point Polar Blueprint / Obsidian Telemetry Studio Rig
    const hemi = new THREE.HemisphereLight(0xe0f2fe, 0x0f172a, 1.05);
    scene.add(hemi);

    const keyLight = new THREE.DirectionalLight(0xe0f2fe, 2.2);
    keyLight.position.set(6, 9, 7);
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0xfbbf24, 1.45);
    rimLight.position.set(-7, 4, -5);
    scene.add(rimLight);

    const fillLight = new THREE.PointLight(0x38bdf8, 1.8, 18);
    fillLight.position.set(3.5, -2, 4);
    scene.add(fillLight);

    const heroGroup = new THREE.Group();
    heroGroup.position.set(IS_MOBILE ? 0 : 2.15, IS_MOBILE ? -0.3 : 0.12, -0.35);
    scene.add(heroGroup);

    // Precision orbital syntax ring + particle constellation
    const ringGeo = new THREE.TorusGeometry(2.15, 0.014, 12, 96);
    const ringMat = new THREE.MeshStandardMaterial({
      color: 0x38bdf8,
      emissive: 0x1d4ed8,
      emissiveIntensity: 0.5,
      metalness: 0.85,
      roughness: 0.2,
    });
    const outerRing = new THREE.Mesh(ringGeo, ringMat);
    outerRing.rotation.set(Math.PI * 0.38, 0.2, 0);
    heroGroup.add(outerRing);

    // Ambient telemetry dust field (Points)
    const pCount = IS_MOBILE ? 90 : 180;
    const pPos = new Float32Array(pCount * 3);
    for (let i = 0; i < pCount; i++) {
      const r = 2.4 + Math.random() * 4.2;
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos(2 * Math.random() - 1);
      pPos[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      pPos[i * 3 + 1] = (Math.random() - 0.5) * 4.5;
      pPos[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta) - 1.5;
    }
    const pGeo = new THREE.BufferGeometry();
    pGeo.setAttribute("position", new THREE.BufferAttribute(pPos, 3));
    const pMat = new THREE.PointsMaterial({
      color: isDark() ? 0x38bdf8 : 0x1d4ed8,
      size: 0.045,
      transparent: true,
      opacity: 0.6,
    });
    const dustField = new THREE.Points(pGeo, pMat);
    scene.add(dustField);

    const coreHolder = new THREE.Group();
    heroGroup.add(coreHolder);

    const roverHolder = new THREE.Group();
    roverHolder.position.set(-0.95, -1.05, 0.78);
    heroGroup.add(roverHolder);

    const loader = THREE.GLTFLoader ? new THREE.GLTFLoader() : null;
    if (loader) {
      loader.load(
        "/static/models/hero_orbital_core.glb",
        (gltf) => {
          const obj = gltf.scene;
          obj.scale.setScalar(IS_MOBILE ? 0.92 : 1.18);
          coreHolder.add(obj);
        },
        undefined,
        () => {
          const fallback = new THREE.Mesh(
            new THREE.IcosahedronGeometry(0.95, 1),
            new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.85, roughness: 0.2, wireframe: true })
          );
          coreHolder.add(fallback);
        }
      );

      loader.load("/static/models/mars_rover.glb", (gltf) => {
        const rover = gltf.scene;
        rover.scale.setScalar(0.42);
        rover.rotation.y = Math.PI * 0.28;
        roverHolder.add(rover);
      });
    }

    // Mouse parallax & Scroll-linked camera choreography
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
        scrub: 0.6,
        onUpdate: (self) => {
          scrollProg = self.progress;
        },
      });
    }

    // Theme reactivity observer
    const themeObs = new MutationObserver(() => {
      const dark = isDark();
      pMat.color.setHex(dark ? 0x38bdf8 : 0x1d4ed8);
      ringMat.color.setHex(dark ? 0x38bdf8 : 0x1d4ed8);
      hemi.intensity = dark ? 1.0 : 1.35;
    });
    themeObs.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });

    // Viewport IntersectionObserver rAF culling (0% idle GPU off-screen)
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
    function tick() {
      requestAnimationFrame(tick);
      if (!visible) return;
      const dt = Math.min(clock.getDelta(), 0.05);
      const t = clock.elapsedTime;

      pointer.x += (pointer.tx - pointer.x) * 0.06;
      pointer.y += (pointer.ty - pointer.y) * 0.06;

      if (!REDUCED_MOTION) {
        coreHolder.rotation.y += dt * 0.34;
        coreHolder.rotation.x = Math.sin(t * 0.6) * 0.14 + pointer.y * 0.18;
        coreHolder.position.y = Math.sin(t * 1.4) * 0.12;
        outerRing.rotation.z -= dt * 0.18;
        roverHolder.position.y = -0.95 + Math.cos(t * 1.6) * 0.08;
        roverHolder.rotation.y = Math.PI * 0.25 + Math.sin(t * 0.7) * 0.18;
        dustField.rotation.y += dt * 0.03;
      }

      // Smooth scroll camera glide (keeps 3D hero core cleanly framed in right column on desktop)
      camera.position.x = pointer.x * 0.35;
      camera.position.y = 0.85 - scrollProg * 1.25 - pointer.y * 0.25;
      camera.position.z = (IS_MOBILE ? 7.2 : 5.8) - scrollProg * 1.05;
      camera.lookAt(0, -scrollProg * 0.35, 0);

      renderer.render(scene, camera);
    }

    window.addEventListener(
      "resize",
      () => {
        const nw = mount.clientWidth || window.innerWidth;
        const nh = mount.clientHeight || 680;
        camera.aspect = nw / nh;
        camera.updateProjectionMatrix();
        renderer.setSize(nw, nh);
      },
      { passive: true }
    );

    tick();
  }

  // ---------------------------------------------------------------------------
  // 3. INTERACTIVE 3D PHYSICS LANGUAGE SPHERES (10 Real Runnable Languages)
  // ---------------------------------------------------------------------------
  const LANG_SPHERES = [
    { code: "PY", name: "Python 3.12", engine: "Browser WASM (Pyodide)", color: "#38BDF8", accent: "#FBBF24", href: "/courses/python-core/" },
    { code: "JS", name: "JavaScript ES2024", engine: "Isolated Web Worker", color: "#FBBF24", accent: "#090C12", href: "/courses/javascript-core/" },
    { code: "SQL", name: "SQL & Relational", engine: "Browser sql.js WASM", color: "#34D399", accent: "#064E3B", href: "/courses/sql-core/" },
    { code: "HTML", name: "HTML5 & CSS3", engine: "Sandboxed Live Iframe", color: "#FB923C", accent: "#1D4ED8", href: "/courses/html-core/" },
    { code: "C17", name: "C17 Systems", engine: "Live GCC 14.1 Cloud", color: "#60A5FA", accent: "#1E3A8A", href: "/courses/c-lang-core/" },
    { code: "C++", name: "C++20 STL", engine: "Live G++ 14.1 Cloud", color: "#3B82F6", accent: "#1D4ED8", href: "/courses/cpp-core/" },
    { code: "RS", name: "Rust 1.85", engine: "Live Rustc Cloud", color: "#F97316", accent: "#431407", href: "/courses/rust-core/" },
    { code: "JVM", name: "Java JDK 17", engine: "Live OpenJDK 17 Cloud", color: "#F87171", accent: "#7F1D1D", href: "/courses/java-core/" },
    { code: "PHP", name: "PHP 8.3", engine: "Live PHP 8.3 Cloud", color: "#818CF8", accent: "#312E81", href: "/courses/php-core/" },
    { code: "SH", name: "Bash 5 CLI", engine: "Live Linux Shell Cloud", color: "#10B981", accent: "#064E3B", href: "/courses/bash-core/" },
  ];

  function createSphereTexture(item, dark) {
    const c = document.createElement("canvas");
    c.width = 512;
    c.height = 256;
    const ctx = c.getContext("2d");

    // Ceramic studio gloss base
    const grad = ctx.createLinearGradient(0, 0, 512, 256);
    if (dark) {
      grad.addColorStop(0, "#1E293B");
      grad.addColorStop(0.5, "#111622");
      grad.addColorStop(1, "#0B1120");
    } else {
      grad.addColorStop(0, "#FFFFFF");
      grad.addColorStop(0.55, "#F6F8FB");
      grad.addColorStop(1, "#E2E8F0");
    }
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, 512, 256);

    // Subtle latitude precision band
    ctx.fillStyle = item.color;
    ctx.globalAlpha = dark ? 0.22 : 0.14;
    ctx.fillRect(0, 108, 512, 40);
    ctx.globalAlpha = 1;

    // Front emblem pill (centered at UV u=0.5, v=0.5)
    ctx.fillStyle = item.color;
    ctx.beginPath();
    ctx.roundRect(178, 72, 156, 112, 24);
    ctx.fill();

    ctx.fillStyle = dark || item.code === "JS" ? "#090C12" : "#FFFFFF";
    ctx.font = (item.code.length >= 3 ? "800 40px " : "800 54px ") + "'Space Grotesk', 'Plus Jakarta Sans', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(item.code, 256, 128);

    // Subtle engine caption under emblem
    ctx.fillStyle = dark ? "#CBD5E1" : "#334155";
    ctx.font = "600 18px 'JetBrains Mono', monospace";
    ctx.fillText(item.name.toUpperCase(), 256, 212);

    const tex = new window.THREE.CanvasTexture(c);
    if (window.THREE.sRGBEncoding) tex.encoding = window.THREE.sRGBEncoding;
    return tex;
  }

  function initLanguageSpheres3D() {
    const mount = document.getElementById("cq-spheres-3d-stage");
    if (!mount || !window.THREE) return;

    const THREE = window.THREE;
    const statusBar = document.getElementById("cq-sphere-readout");
    const w = mount.clientWidth || 1200;
    const h = mount.clientHeight || 420;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, w / h, 0.1, 80);
    camera.position.set(0, 0, IS_MOBILE ? 14.5 : 11.2);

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
    renderer.toneMappingExposure = 1.1;
    mount.innerHTML = "";
    mount.appendChild(renderer.domElement);

    scene.add(new THREE.HemisphereLight(0xf0f9ff, 0x1e293b, 1.15));
    const key = new THREE.DirectionalLight(0xffffff, 1.9);
    key.position.set(8, 10, 10);
    scene.add(key);
    const rim = new THREE.DirectionalLight(0x38bdf8, 1.2);
    rim.position.set(-8, -4, -6);
    scene.add(rim);

    const bodies = [];
    const sphereGeo = new THREE.SphereGeometry(1, 32, 24);
    const darkNow = isDark();

    LANG_SPHERES.forEach((item, idx) => {
      const radius = idx < 4 ? 0.96 : 0.82;
      const mat = new THREE.MeshStandardMaterial({
        map: createSphereTexture(item, darkNow),
        roughness: 0.22,
        metalness: 0.16,
      });
      const mesh = new THREE.Mesh(sphereGeo, mat);
      mesh.scale.setScalar(radius);

      const cols = 5;
      const col = idx % cols;
      const row = Math.floor(idx / cols);
      const bx = (col - 2) * 2.55 + (row === 1 ? 0.45 : -0.35);
      const by = (row === 0 ? 1.18 : -1.18) + (Math.random() - 0.5) * 0.35;
      const bz = (Math.random() - 0.5) * 1.1;
      mesh.position.set(bx, by, bz);
      // Face texture front toward camera
      mesh.rotation.y = -Math.PI / 2;
      mesh.userData = { langItem: item, basePos: new THREE.Vector3(bx, by, bz), radius };
      scene.add(mesh);

      bodies.push({
        mesh,
        vel: new THREE.Vector3((Math.random() - 0.5) * 0.015, (Math.random() - 0.5) * 0.015, 0),
        base: new THREE.Vector3(bx, by, bz),
        radius,
        item,
      });
    });

    // Rebuild sphere textures on theme toggle
    const themeObs = new MutationObserver(() => {
      const d = isDark();
      bodies.forEach((b) => {
        if (b.mesh.material.map) b.mesh.material.map.dispose();
        b.mesh.material.map = createSphereTexture(b.item, d);
        b.mesh.material.needsUpdate = true;
      });
    });
    themeObs.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });

    // Raycaster for hover impulse + click navigation
    const raycaster = new THREE.Raycaster();
    const mouseNdc = new THREE.Vector2(99, 99);
    const cursorWorld = new THREE.Vector3(99, 99, 0);
    let hoveredBody = null;

    function updatePointer(e) {
      const rect = renderer.domElement.getBoundingClientRect();
      mouseNdc.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouseNdc.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      cursorWorld.set(mouseNdc.x * 6.5, mouseNdc.y * 3.1, 0);
    }

    renderer.domElement.addEventListener("pointermove", updatePointer, { passive: true });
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
      const io = new IntersectionObserver(
        (entries) => {
          visible = entries[0].isIntersecting;
        },
        { threshold: 0.02 }
      );
      io.observe(mount);
    }

    const clock = new THREE.Clock();
    function tick() {
      requestAnimationFrame(tick);
      if (!visible) return;
      const t = clock.elapsedTime;

      // Raycast hover
      raycaster.setFromCamera(mouseNdc, camera);
      const hits = raycaster.intersectObjects(bodies.map((b) => b.mesh));
      hoveredBody = hits.length ? bodies.find((b) => b.mesh === hits[0].object) : null;
      renderer.domElement.style.cursor = hoveredBody ? "pointer" : "grab";
      if (hoveredBody && statusBar) {
        statusBar.innerHTML = `<span class="font-mono font-bold text-[var(--accent-primary)]">${hoveredBody.item.name}</span> &middot; <span>${hoveredBody.item.engine}</span> &middot; <span class="underline">Click sphere to launch track &rarr;</span>`;
      }

      if (!REDUCED_MOTION) {
        for (let i = 0; i < bodies.length; i++) {
          const a = bodies[i];
          // Spring toward floating home anchor
          const targetX = a.base.x + Math.sin(t * 0.7 + i) * 0.25;
          const targetY = a.base.y + Math.cos(t * 0.85 + i * 1.3) * 0.24;
          a.vel.x += (targetX - a.mesh.position.x) * 0.014;
          a.vel.y += (targetY - a.mesh.position.y) * 0.014;
          a.vel.z += (a.base.z - a.mesh.position.z) * 0.02;

          // Gentle magnetic cursor repulsion
          const dxC = a.mesh.position.x - cursorWorld.x;
          const dyC = a.mesh.position.y - cursorWorld.y;
          const distC = Math.hypot(dxC, dyC);
          if (distC < 2.2 && distC > 0.01) {
            const push = (2.2 - distC) * 0.014;
            a.vel.x += (dxC / distC) * push;
            a.vel.y += (dyC / distC) * push;
          }

          // Pairwise elastic collision separation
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

          // Keep emblem facing viewer with organic wobble + hover scale
          a.mesh.rotation.y = -Math.PI / 2 + Math.sin(t * 0.8 + i) * 0.26 + a.vel.x * 2.5;
          a.mesh.rotation.x = Math.cos(t * 0.7 + i) * 0.14 - a.vel.y * 2.0;
          const targetScale = hoveredBody === a ? a.radius * 1.16 : a.radius;
          a.mesh.scale.lerp(new THREE.Vector3(targetScale, targetScale, targetScale), 0.12);
        }
      }

      renderer.render(scene, camera);
    }

    window.addEventListener(
      "resize",
      () => {
        const nw = mount.clientWidth || 1200;
        const nh = mount.clientHeight || 420;
        camera.aspect = nw / nh;
        camera.updateProjectionMatrix();
        renderer.setSize(nw, nh);
      },
      { passive: true }
    );

    tick();
  }

  document.addEventListener("DOMContentLoaded", () => {
    initSmoothScroll();
    initHero3DStage();
    initLanguageSpheres3D();
  });
})();
