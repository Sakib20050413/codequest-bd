// CodeQuest Studio — Full-Viewport Atmospheric 3D Game Engine (Three.js 0.170.0 ESM + RoomEnvironment IBL)
// Mars Rover 3D  : Real Martian Canyon Terrain + Gradient Mars Sunset Sky Dome + Glowing Signal Orange Laser Grid + Exhaust Dust Particles
// Drone Skyway 3D: Procedural Illuminated Night Cyber Skyline + Volumetric Dusk Fog + Ducted Thrust Glow + Blender Skyway Rings
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const ROVER_LEVELS = [
  {
    title: "Level 1: First Lunar Straight",
    objective: "Drive the Carbon Rover 3 sectors East to lock onto the Energy Beacon at (4, 1).",
    grid: 6, start: [1, 1, 0], goal: [4, 1], hazards: [[2, 3], [3, 4]],
    starter: "# Mission 01: Drive 3 sectors East to reach the Beacon!\n# TODO: Fix the range(...) count so the rover moves 3 steps\nfor step in range(1):\n    rover.forward(1)\n",
    hint: "Change range(1) to range(3), or call rover.forward(3)."
  },
  {
    title: "Level 2: Crater L-Turn",
    objective: "Drive forward 3 tiles, turn right 90 degrees, then drive 3 tiles to bypass the basalt ridge.",
    grid: 6, start: [1, 1, 0], goal: [4, 4], hazards: [[2, 2], [3, 2], [1, 3]],
    starter: "# Mission 02: Bypass the volcanic craters to reach (4, 4)\nrover.forward(3)\n# TODO: Turn right and drive 3 more sectors South\n",
    hint: "Add rover.turn_right() followed by rover.forward(3)."
  },
  {
    title: "Level 3: Zig-Zag Canyon",
    objective: "Weave past volcanic craters using right and left turns to reach coordinates (4, 4).",
    grid: 6, start: [0, 1, 0], goal: [4, 4], hazards: [[2, 1], [2, 2], [4, 2], [1, 4]],
    starter: "# Mission 03: Weave safely around the canyon vents\nrover.forward(1)\nrover.turn_right()\nrover.forward(2)\n# TODO: Turn left, go 3 sectors East, turn right, go 1 South\n",
    hint: "Add rover.turn_left(), rover.forward(3), rover.turn_right(), rover.forward(1)."
  },
  {
    title: "Level 4: Perimeter Loop Patrol",
    objective: "Use two clean loops to traverse the northern ridge and descend the eastern rim to (5, 5).",
    grid: 6, start: [0, 0, 0], goal: [5, 5], hazards: [[1, 1], [2, 1], [3, 2], [2, 3], [3, 3], [4, 3]],
    starter: "# Mission 04: Patrol outer edge to (5, 5) with loops\nfor _ in range(5):\n    rover.forward(1)\n# TODO: Turn right and loop 5 steps South\n",
    hint: "Add rover.turn_right(), then a second loop: for _ in range(5): rover.forward(1)."
  },
  {
    title: "Level 5: Twin Crater Slalom",
    objective: "Thread the northern corridor between twin craters to capture the summit beacon at (5, 2).",
    grid: 6, start: [0, 4, 0], goal: [5, 2], hazards: [[1, 3], [2, 4], [3, 1], [3, 2], [4, 3]],
    starter: "# Mission 05: Slalom North around the craters, then East to col 5\nrover.forward(1)\nrover.turn_left()\nrover.forward(2)\nrover.turn_right()\n# TODO: Step East 1, turn left, go North 2, turn right, cross East 3, then South 2\n",
    hint: "forward(1) -> turn_left() -> forward(2) -> turn_right() -> forward(3) -> turn_right() -> forward(2)."
  },
  {
    title: "Level 6: Autonomous Spiral Mastery",
    objective: "Navigate the full outer spiral gauntlet without hitting any crater to reach center (3, 3).",
    grid: 6, start: [0, 0, 0], goal: [3, 3], hazards: [[1, 1], [2, 1], [3, 1], [4, 1], [1, 2], [4, 2], [1, 3], [4, 3], [1, 4], [2, 4]],
    starter: "# Boss Mission 06: Complete the Mars Spiral to (3, 3)\nrover.forward(5)\nrover.turn_right()\nrover.forward(5)\n# TODO: Turn right, go West 2, turn right, go North 2\n",
    hint: "Add rover.turn_right(), rover.forward(2), rover.turn_right(), rover.forward(2)."
  }
];

const DRONE_LEVELS = [
  {
    title: "Level 1: Skyway Takeoff",
    objective: "Ascend 1 altitude level and fly 3 sectors forward through the glowing Skyway Ring.",
    grid: 6, start: [1, 2, 0, 0], goal: [4, 2, 1], hazards: [[2, 1, 1], [3, 3, 1]],
    starter: "# Flight Plan 01: Climb to altitude 1, then fly 3 sectors East\ndrone.ascend(1)\n# TODO: Fly forward 3 tiles to lock the Skyway Ring\n",
    hint: "Add drone.forward(3) after drone.ascend(1)."
  },
  {
    title: "Level 2: High-Altitude Overpass",
    objective: "Climb to altitude 2 to clear the relay spire at (2, 2), then fly 5 sectors East to (5, 2, alt=2).",
    grid: 6, start: [0, 2, 0, 0], goal: [5, 2, 2], hazards: [[2, 2, 0], [2, 2, 1], [3, 2, 0]],
    starter: "# Flight Plan 02: Climb above the relay tower!\ndrone.ascend(1)  # Bug: altitude 1 still hits the spire at (2, 2)!\nfor _ in range(5):\n    drone.forward(1)\n",
    hint: "Change drone.ascend(1) to drone.ascend(2) so you fly cleanly over the spire."
  },
  {
    title: "Level 3: Rooftop Corner Delivery",
    objective: "Ascend to level 1, fly 3 tiles East, yaw right, and fly 3 tiles South to the helipad at (4, 4, alt=1).",
    grid: 6, start: [1, 1, 0, 0], goal: [4, 4, 1], hazards: [[2, 2, 1], [3, 2, 1], [3, 3, 1]],
    starter: "# Flight Plan 03: Corner rooftop delivery\ndrone.ascend(1)\ndrone.forward(3)\n# TODO: Yaw right and fly 3 sectors South\n",
    hint: "Add drone.turn_right() and drone.forward(3)."
  },
  {
    title: "Level 4: Dive & Drop Supply",
    objective: "Climb over the relay ridge at altitude 2, fly 4 tiles East, then descend to ground pad (4, 1, alt=0).",
    grid: 6, start: [0, 1, 0, 0], goal: [4, 1, 0], hazards: [[2, 1, 0], [2, 1, 1]],
    starter: "# Flight Plan 04: Clear the ridge then land at altitude 0\ndrone.ascend(2)\ndrone.forward(4)\n# TODO: Descend 2 levels onto the ground pad\n",
    hint: "Call drone.descend(2) at the end to land at alt=0."
  },
  {
    title: "Level 5: Skyline Zig-Zag",
    objective: "Climb to altitude 1, weave past relay towers with right/left yaw, and ascend to (5, 4, alt=2).",
    grid: 6, start: [1, 1, 0, 0], goal: [5, 4, 2], hazards: [[3, 1, 1], [3, 2, 1], [2, 4, 1]],
    starter: "# Flight Plan 05: Navigate the skyline corridor\ndrone.ascend(1)\ndrone.forward(1)\ndrone.turn_right()\ndrone.forward(3)\n# TODO: Turn left, fly 3 East, then ascend(1) to alt=2\n",
    hint: "Add drone.turn_left(), drone.forward(3), drone.ascend(1)."
  },
  {
    title: "Level 6: Orbital Relay Boss",
    objective: "Climb above the central storm spires (alt=1) to reach the high-altitude orbital ring at (4, 4, alt=2).",
    grid: 6, start: [0, 0, 0, 0], goal: [4, 4, 2], hazards: [[2, 0, 1], [2, 1, 1], [2, 2, 1], [3, 2, 1], [2, 3, 1]],
    starter: "# Boss Flight Plan 06: Reach (4, 4, alt=2) above the storm spires!\ndrone.ascend(1)  # Too low for the storm spires!\ndrone.forward(4)\n# TODO: Climb to alt=2, turn right, and fly 4 sectors South\n",
    hint: "Use drone.ascend(2), drone.forward(4), drone.turn_right(), drone.forward(4)."
  }
];

function parseCommands(code, isDrone) {
  const actions = [];
  const lines = (code || "").split(/\r?\n/);
  let i = 0;

  function extractCalls(line, mult) {
    const repeat = Math.max(1, Math.min(12, mult || 1));
    const clean = line.replace(/#.*$/, "").replace(/\/\/.*$/, "").trim();
    if (!clean) return;
    const mFwd = clean.match(/(?:rover|drone)\.(?:forward|move_forward|move)\s*\(\s*(\d*)\s*\)/i);
    const mRight = clean.match(/(?:rover|drone)\.(?:turn_right|yaw_right|right)\s*\(/i);
    const mLeft = clean.match(/(?:rover|drone)\.(?:turn_left|yaw_left|left)\s*\(/i);
    const mUp = clean.match(/drone\.(?:ascend|up|climb)\s*\(\s*(\d*)\s*\)/i);
    const mDown = clean.match(/drone\.(?:descend|down|drop)\s*\(\s*(\d*)\s*\)/i);

    for (let r = 0; r < repeat; r++) {
      if (mFwd) {
        const n = Math.max(1, Math.min(8, parseInt(mFwd[1] || "1", 10) || 1));
        for (let k = 0; k < n; k++) actions.push({ type: "forward" });
      } else if (mRight) {
        actions.push({ type: "right" });
      } else if (mLeft) {
        actions.push({ type: "left" });
      } else if (isDrone && mUp) {
        const n = Math.max(1, Math.min(3, parseInt(mUp[1] || "1", 10) || 1));
        for (let k = 0; k < n; k++) actions.push({ type: "ascend" });
      } else if (isDrone && mDown) {
        const n = Math.max(1, Math.min(3, parseInt(mDown[1] || "1", 10) || 1));
        for (let k = 0; k < n; k++) actions.push({ type: "descend" });
      }
    }
  }

  while (i < lines.length) {
    const ln = lines[i];
    const pyLoop = ln.match(/^\s*for\s+\w+\s+in\s+range\s*\(\s*(\d+)\s*\)\s*:/);
    const cLoop = ln.match(/for\s*\([^;]*;\s*\w+\s*<\s*(\d+)/);
    const rsLoop = ln.match(/for\s+\w+\s+in\s+0\.\.(\d+)/);
    const loopCount = pyLoop ? parseInt(pyLoop[1], 10) : (cLoop ? parseInt(cLoop[1], 10) : (rsLoop ? parseInt(rsLoop[1], 10) : 0));

    if (loopCount > 0) {
      const body = [];
      let j = i + 1;
      while (j < lines.length) {
        const nxt = lines[j];
        if (pyLoop) {
          if (/^\s+\S/.test(nxt)) { body.push(nxt); j++; } else break;
        } else {
          body.push(nxt);
          j++;
          if (nxt.includes("}")) break;
        }
      }
      for (let r = 0; r < Math.min(loopCount, 12); r++) {
        body.forEach((bl) => extractCalls(bl, 1));
      }
      i = j;
    } else {
      extractCalls(ln, 1);
      i++;
    }
  }
  return actions;
}

function easeOutCubic(t) { return 1 - Math.pow(1 - t, 3); }

function createSkyDome(mode) {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext("2d");
  const g = ctx.createLinearGradient(0, 0, 0, 512);
  if (mode === "drone") {
    g.addColorStop(0.0, "#050508");
    g.addColorStop(0.45, "#0B0B12");
    g.addColorStop(0.78, "#1A1214");
    g.addColorStop(1.0, "#2A1510");
  } else {
    // Cinematic Martian Twilight Sky Dome (deep obsidian zenith -> dusty vermilion horizon)
    g.addColorStop(0.0, "#09070B");
    g.addColorStop(0.42, "#191012");
    g.addColorStop(0.72, "#3A1C16");
    g.addColorStop(0.88, "#6E2E1D");
    g.addColorStop(1.0, "#1E110E");
  }
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 512, 512);

  // Crisp stars in upper hemisphere
  ctx.fillStyle = "rgba(237, 235, 230, 0.72)";
  for (let i = 0; i < 160; i++) {
    const sx = (i * 197) % 512;
    const sy = (i * 79) % 210;
    const sr = (i % 3 === 0) ? 1.5 : 0.9;
    ctx.beginPath();
    ctx.arc(sx, sy, sr, 0, Math.PI * 2);
    ctx.fill();
  }

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return new THREE.Mesh(
    new THREE.SphereGeometry(75, 32, 24),
    new THREE.MeshBasicMaterial({ map: tex, side: THREE.BackSide, fog: false })
  );
}

function createAtmosphericEnvironment(mode) {
  const envGroup = new THREE.Group();
  if (mode === "rover") {
    // Real Sculpted Martian Canyon Basin & Jagged Perimeter Cliffs surrounding the mission grid!
    const geo = new THREE.PlaneGeometry(110, 110, 72, 72);
    geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const z = pos.getZ(i);
      const dist = Math.hypot(x, z);
      if (dist < 6.4) {
        pos.setY(i, -0.22);
      } else {
        const edge = Math.min(1, (dist - 6.4) / 10.0);
        const ridge =
          Math.abs(Math.sin(x * 0.16 + z * 0.11)) * 3.8 +
          Math.cos(x * 0.31 - z * 0.27) * 1.4 +
          Math.sin(dist * 0.22) * 1.8;
        pos.setY(i, -0.22 + edge * edge * (2.6 + ridge));
      }
    }
    geo.computeVertexNormals();
    const terrainMat = new THREE.MeshStandardMaterial({
      color: 0x3b1f19,
      roughness: 0.92,
      metalness: 0.06,
      flatShading: true,
    });
    const terrain = new THREE.Mesh(geo, terrainMat);
    terrain.receiveShadow = true;
    envGroup.add(terrain);

    // Scattered basalt monolith rocks around outer Martian perimeter
    const rockGeo = new THREE.DodecahedronGeometry(1.0, 0);
    const rockMat = new THREE.MeshStandardMaterial({ color: 0x261512, roughness: 0.88, flatShading: true });
    for (let k = 0; k < 24; k++) {
      const ang = (k / 24) * Math.PI * 2 + 0.2;
      const rad = 8.6 + (k % 5) * 2.4;
      const rock = new THREE.Mesh(rockGeo, rockMat);
      rock.position.set(Math.cos(ang) * rad, 0.2 + (k % 3) * 0.4, Math.sin(ang) * rad);
      rock.scale.set(0.6 + (k % 4) * 0.35, 0.5 + (k % 3) * 0.4, 0.7 + (k % 2) * 0.4);
      rock.rotation.set(k * 0.5, k * 1.1, 0);
      rock.castShadow = true;
      rock.receiveShadow = true;
      envGroup.add(rock);
    }
  } else {
    // Illuminated Obsidian Night Cyber Skyline below & around the Drone Flight Corridor!
    const ground = new THREE.Mesh(
      new THREE.PlaneGeometry(130, 130),
      new THREE.MeshStandardMaterial({ color: 0x06060a, roughness: 0.85, metalness: 0.3 })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -7.5;
    envGroup.add(ground);

    const bldgMat = new THREE.MeshStandardMaterial({ color: 0x101017, roughness: 0.35, metalness: 0.72 });
    const stripOrange = new THREE.MeshBasicMaterial({ color: 0xff5c28 });
    const stripAmber = new THREE.MeshBasicMaterial({ color: 0xf59e0b });
    const boxGeo = new THREE.BoxGeometry(1, 1, 1);

    for (let i = 0; i < 64; i++) {
      const ring = i < 28 ? 11.5 : 22.0;
      const ang = (i / (i < 28 ? 28 : 36)) * Math.PI * 2 + (i % 3) * 0.14;
      const rad = ring + (i % 5) * 3.1;
      const bw = 1.8 + (i % 4) * 0.9;
      const bd = 1.8 + ((i + 2) % 4) * 0.85;
      const bh = 5.5 + (i % 7) * 2.4;
      const bx = Math.cos(ang) * rad;
      const bz = Math.sin(ang) * rad;

      const b = new THREE.Mesh(boxGeo, bldgMat);
      b.scale.set(bw, bh, bd);
      b.position.set(bx, -7.5 + bh * 0.5, bz);
      envGroup.add(b);

      const trim = new THREE.Mesh(boxGeo, i % 3 === 0 ? stripAmber : stripOrange);
      trim.scale.set(bw + 0.06, 0.14, bd + 0.06);
      trim.position.set(bx, -7.5 + bh - 0.35, bz);
      envGroup.add(trim);
    }
  }
  return envGroup;
}

window.initCodeQuest3DGame = function (opts) {
  const mode = opts.engineType === "drone_3d" ? "drone" : "rover";
  const levels = mode === "drone" ? DRONE_LEVELS : ROVER_LEVELS;
  const mount = document.getElementById(opts.mountId);
  const editor = document.getElementById(opts.editorId);
  const outEl = document.getElementById(opts.outputId);
  const levelSelect = document.getElementById(opts.levelSelectId);
  const titleEl = document.getElementById(opts.levelTitleId);
  const objEl = document.getElementById(opts.objectiveId);
  const stepEl = document.getElementById(opts.stepCounterId);
  const livesEl = document.getElementById(opts.livesId || "g3d-lives");

  if (!mount) return;

  const getCode = () => (typeof opts.getCode === "function" ? opts.getCode() : (editor ? editor.value : ""));
  const setCode = (txt) => {
    if (typeof opts.setCode === "function") opts.setCode(txt);
    else if (editor) editor.value = txt;
  };

  const isMob = window.innerWidth < 768;
  let currentLevelIdx = 0;
  let running = false;
  let speedMult = 1;
  let shields = 3;
  let state = { x: 0, z: 0, alt: 0, dir: 0 };
  let animTarget = null;
  let hazardTemplate = null;

  function updateLivesUi() {
    if (!livesEl) return;
    const hearts = [];
    for (let i = 0; i < 3; i++) {
      hearts.push(
        `<span class="material-symbols-outlined text-[16px] ${i < shields ? "text-[#FF5C28]" : "text-zinc-600 opacity-35"}" style="font-variation-settings:'FILL' 1">favorite</span>`
      );
    }
    livesEl.innerHTML = hearts.join("");
  }

  // Atmospheric Carbon / Martian 3D World
  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(mode === "drone" ? 0x07070c : 0x1a0e0b, mode === "drone" ? 0.020 : 0.022);
  scene.add(createSkyDome(mode));
  scene.add(createAtmosphericEnvironment(mode));

  const w = mount.clientWidth || window.innerWidth;
  const h = mount.clientHeight || 640;
  const camera = new THREE.PerspectiveCamera(40, w / Math.max(1, h), 0.1, 180);
  // Slight left-offset target so the translucent left CodeMirror drawer never blocks the center of the arena!
  camera.position.set(isMob ? 7.2 : 6.4, isMob ? 8.2 : 7.6, isMob ? 10.6 : 10.4);

  const renderer = new THREE.WebGLRenderer({ antialias: !isMob, alpha: false, powerPreference: "high-performance" });
  renderer.setSize(w, h);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, isMob ? 1.5 : 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  mount.innerHTML = "";
  mount.appendChild(renderer.domElement);

  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new RoomEnvironment();
  scene.environment = pmrem.fromScene(envScene, 0.04).texture;
  scene.environmentIntensity = 0.42;
  envScene.dispose();
  pmrem.dispose();

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.07;
  controls.maxPolarAngle = Math.PI * 0.47;
  controls.minDistance = 5.0;
  controls.maxDistance = 24;
  controls.target.set(isMob ? 0 : -1.35, 0.35, 0.2);

  // Cinematic 3-Point Hardware / Sunset Studio Lighting
  scene.add(new THREE.HemisphereLight(mode === "drone" ? 0xdbeafe : 0xffdfd2, 0x140d0c, 0.85));

  const sunLight = new THREE.DirectionalLight(mode === "drone" ? 0xfff5ec : 0xffc699, 2.5);
  sunLight.position.set(12, 16, 8);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.set(isMob ? 512 : 1024, isMob ? 512 : 1024);
  sunLight.shadow.camera.near = 2;
  sunLight.shadow.camera.far = 42;
  sunLight.shadow.camera.left = -10;
  sunLight.shadow.camera.right = 10;
  sunLight.shadow.camera.top = 10;
  sunLight.shadow.camera.bottom = -10;
  sunLight.shadow.bias = -0.0005;
  scene.add(sunLight);

  const rimOrange = new THREE.DirectionalLight(0xff5c28, 1.85);
  rimOrange.position.set(-12, 7, -10);
  scene.add(rimOrange);

  const beaconGlow = new THREE.PointLight(0xff5c28, 2.2, 12, 1.6);
  scene.add(beaconGlow);

  // Subtle floating dust / neon atmosphere embers
  const dustCount = isMob ? 90 : 200;
  const dustPos = new Float32Array(dustCount * 3);
  for (let i = 0; i < dustCount; i++) {
    dustPos[i * 3] = (Math.random() - 0.5) * 32;
    dustPos[i * 3 + 1] = 0.4 + Math.random() * 11;
    dustPos[i * 3 + 2] = (Math.random() - 0.5) * 32;
  }
  const dustGeo = new THREE.BufferGeometry();
  dustGeo.setAttribute("position", new THREE.BufferAttribute(dustPos, 3));
  const dustField = new THREE.Points(
    dustGeo,
    new THREE.PointsMaterial({ color: 0xff7347, size: 0.08, transparent: true, opacity: 0.55 })
  );
  scene.add(dustField);

  // Live trail particles spawned behind moving Rover / Drone
  const trailGroup = new THREE.Group();
  const trailPuffs = [];
  const puffGeo = new THREE.SphereGeometry(0.11, 8, 8);
  const puffMat = new THREE.MeshBasicMaterial({ color: 0xff5c28, transparent: true, opacity: 0.7 });

  function spawnTrailPuff(worldPos) {
    const m = new THREE.Mesh(puffGeo, puffMat.clone());
    m.position.copy(worldPos);
    m.position.y += mode === "drone" ? -0.18 : 0.14;
    trailGroup.add(m);
    trailPuffs.push({ mesh: m, age: 0 });
  }

  const worldGroup = new THREE.Group();
  const hazardGroup = new THREE.Group();
  const actorGroup = new THREE.Group();
  const beaconGroup = new THREE.Group();
  scene.add(worldGroup, hazardGroup, actorGroup, beaconGroup, trailGroup);

  const loader = new GLTFLoader();
  const actorUrl = mode === "drone" ? "/static/models/cyber_drone.glb?v=2" : "/static/models/mars_rover.glb?v=2";
  const goalUrl = mode === "drone" ? "/static/models/drone_skyway_ring.glb" : "/static/models/beacon_crystal.glb";
  const hazardUrl = mode === "drone" ? "/static/models/skyline_relay_tower.glb" : "/static/models/mars_crater_hazard.glb";

  function loadModel(url, targetGroup, scaleVal, rotYOffset) {
    loader.load(url, (gltf) => {
      const root = gltf.scene;
      root.scale.setScalar(scaleVal);
      root.rotation.y = rotYOffset || 0;
      root.traverse((obj) => {
        if (obj.isMesh) { obj.castShadow = true; obj.receiveShadow = true; }
      });
      targetGroup.clear();
      targetGroup.add(root);
    });
  }

  // Our new Blender Carbon Rover & Drone face +Z in glTF, so +Math.PI/2 points them cleanly +X (East)!
  loadModel(actorUrl, actorGroup, mode === "drone" ? 0.85 : 0.82, Math.PI / 2);
  loadModel(goalUrl, beaconGroup, mode === "drone" ? 0.78 : 0.92, 0);

  loader.load(hazardUrl, (gltf) => {
    hazardTemplate = gltf.scene;
    hazardTemplate.traverse((obj) => {
      if (obj.isMesh) { obj.castShadow = true; obj.receiveShadow = true; }
    });
    populateHazards(levels[currentLevelIdx]);
  });

  function tileToWorld(gx, gz, alt, gridSize) {
    const offset = (gridSize - 1) * 0.5;
    return new THREE.Vector3((gx - offset) * 1.45, (alt || 0) * 1.35 + (mode === "drone" ? 0.55 : 0.03), (gz - offset) * 1.45);
  }

  function populateHazards(lvl) {
    hazardGroup.clear();
    lvl.hazards.forEach((h) => {
      const hx = h[0], hz = h[1], halt = h[2] || 0;
      const pos = tileToWorld(hx, hz, halt, lvl.grid);
      if (hazardTemplate) {
        const inst = hazardTemplate.clone(true);
        if (mode === "drone") {
          inst.scale.setScalar(0.64);
          inst.position.set(pos.x, pos.y - 0.45, pos.z);
        } else {
          inst.scale.setScalar(0.68);
          inst.position.set(pos.x, 0.02, pos.z);
        }
        hazardGroup.add(inst);
      }
    });
  }

  function buildLevel(idx) {
    currentLevelIdx = idx;
    running = false;
    animTarget = null;
    shields = 3;
    updateLivesUi();

    const lvl = levels[idx];
    worldGroup.clear();

    const span = lvl.grid * 1.45;
    // Recessed Carbon-Basalt Tactical Mission Deck inlaid directly into Mars Canyon / Cyber Skyline
    const deckMat = new THREE.MeshStandardMaterial({
      color: mode === "drone" ? 0x0b0b11 : 0x16100f,
      metalness: 0.62,
      roughness: 0.42,
    });
    const deck = new THREE.Mesh(new THREE.BoxGeometry(span + 0.9, 0.34, span + 0.9), deckMat);
    deck.position.y = -0.18;
    deck.receiveShadow = true;
    worldGroup.add(deck);

    // Glowing Signal Orange #FF5C28 Tactical Perimeter Laser Frame + Corner Beacons
    const railMat = new THREE.MeshBasicMaterial({ color: 0xff5c28 });
    const half = span * 0.5 + 0.45;
    [
      [span + 0.94, 0.05, 0.05, 0, 0.01, -half],
      [span + 0.94, 0.05, 0.05, 0, 0.01, half],
      [0.05, 0.05, span + 0.94, -half, 0.01, 0],
      [0.05, 0.05, span + 0.94, half, 0.01, 0],
    ].forEach(([sx, sy, sz, px, py, pz]) => {
      const rail = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), railMat);
      rail.position.set(px, py, pz);
      worldGroup.add(rail);
    });

    // Precision Inlaid Carbon / Basalt Mission Tiles
    const tileGeo = new THREE.BoxGeometry(1.32, 0.05, 1.32);
    const tileMatA = new THREE.MeshStandardMaterial({
      color: mode === "drone" ? 0x12121a : 0x1f1614,
      roughness: 0.52,
      metalness: 0.32,
    });
    const tileMatB = new THREE.MeshStandardMaterial({
      color: mode === "drone" ? 0x171722 : 0x261a17,
      roughness: 0.56,
      metalness: 0.28,
    });
    const goalTileMat = new THREE.MeshStandardMaterial({
      color: 0x1a120c,
      emissive: 0xff5c28,
      emissiveIntensity: 0.65,
      roughness: 0.28,
    });

    for (let x = 0; x < lvl.grid; x++) {
      for (let z = 0; z < lvl.grid; z++) {
        const isGoal = x === lvl.goal[0] && z === lvl.goal[1];
        const tile = new THREE.Mesh(tileGeo, isGoal ? goalTileMat : ((x + z) % 2 === 0 ? tileMatA : tileMatB));
        const pos = tileToWorld(x, z, 0, lvl.grid);
        tile.position.set(pos.x, -0.005, pos.z);
        tile.receiveShadow = true;
        worldGroup.add(tile);
      }
    }

    populateHazards(lvl);

    const goalAlt = lvl.goal[2] || 0;
    const goalPos = tileToWorld(lvl.goal[0], lvl.goal[1], goalAlt, lvl.grid);
    beaconGroup.position.copy(goalPos);
    beaconGlow.position.set(goalPos.x, goalPos.y + 0.9, goalPos.z);

    state = { x: lvl.start[0], z: lvl.start[1], dir: lvl.start[2] || 0, alt: lvl.start[3] || 0 };
    actorGroup.position.copy(tileToWorld(state.x, state.z, state.alt, lvl.grid));
    actorGroup.rotation.set(0, -state.dir * (Math.PI / 2), 0);

    if (titleEl) titleEl.textContent = lvl.title;
    if (objEl) objEl.textContent = lvl.objective;
    if (stepEl) stepEl.textContent = `LVL ${idx + 1}/${levels.length}`;
    setCode(lvl.starter);
    if (outEl) outEl.textContent = `READY // ${lvl.title}. Complete the # TODO block and click DEPLOY & RUN.`;
  }

  if (levelSelect) {
    levelSelect.innerHTML = levels.map((l, i) => `<option value="${i}">${l.title}</option>`).join("");
    levelSelect.addEventListener("change", () => buildLevel(parseInt(levelSelect.value, 10) || 0));
  }

  function executeActions(actions) {
    const lvl = levels[currentLevelIdx];
    state = { x: lvl.start[0], z: lvl.start[1], dir: lvl.start[2] || 0, alt: lvl.start[3] || 0 };
    actorGroup.position.copy(tileToWorld(state.x, state.z, state.alt, lvl.grid));
    actorGroup.rotation.set(0, -state.dir * (Math.PI / 2), 0);

    if (!actions.length) {
      if (outEl) outEl.textContent = "ERR // No valid movement commands found. Try rover.forward(3) or drone.ascend(1).";
      return;
    }

    running = true;
    let idx = 0;

    function nextStep() {
      if (!running) return;
      if (idx >= actions.length) {
        running = false;
        const goalAlt = lvl.goal[2] || 0;
        const won = state.x === lvl.goal[0] && state.z === lvl.goal[1] && (mode !== "drone" || state.alt === goalAlt);
        if (won) {
          if (window.CQSound) window.CQSound.win();
          if (outEl) outEl.textContent = `VICTORY // Beacon locked at (${lvl.goal[0]}, ${lvl.goal[1]}) in ${actions.length} steps!`;
          if (opts.onWin) opts.onWin(currentLevelIdx, levels.length, actions.length);
        } else {
          if (window.CQSound) window.CQSound.error();
          if (outEl) outEl.textContent = `HALTED at (${state.x}, ${state.z}${mode === "drone" ? ", alt=" + state.alt : ""}). Target: (${lvl.goal[0]}, ${lvl.goal[1]}${mode === "drone" ? ", alt=" + goalAlt : ""}). Hint: ${lvl.hint}`;
        }
        return;
      }

      const act = actions[idx++];
      const prevPos = actorGroup.position.clone();
      const prevRotY = actorGroup.rotation.y;
      const dx = [1, 0, -1, 0][state.dir];
      const dz = [0, 1, 0, -1][state.dir];

      if (act.type === "forward") {
        const nx = state.x + dx;
        const nz = state.z + dz;
        const outBounds = nx < 0 || nz < 0 || nx >= lvl.grid || nz >= lvl.grid;
        const hitHazard = lvl.hazards.some((h) => h[0] === nx && h[1] === nz && (mode !== "drone" || (h[2] || 0) === state.alt));
        if (outBounds || hitHazard) {
          running = false;
          shields = Math.max(0, shields - 1);
          updateLivesUi();
          if (window.CQSound) window.CQSound.error();
          if (outEl) {
            outEl.textContent = outBounds
              ? `IMPACT // Out of sector bounds at step ${idx}. Shields: ${shields}/3.`
              : `COLLISION // Hazard at (${nx}, ${nz}). Shields: ${shields}/3. Adjust trajectory.`;
          }
          if (shields === 0) setTimeout(() => buildLevel(currentLevelIdx), 1300);
          return;
        }
        state.x = nx;
        state.z = nz;
      } else if (act.type === "right") {
        state.dir = (state.dir + 1) % 4;
      } else if (act.type === "left") {
        state.dir = (state.dir + 3) % 4;
      } else if (act.type === "ascend") {
        state.alt = Math.min(3, state.alt + 1);
      } else if (act.type === "descend") {
        state.alt = Math.max(0, state.alt - 1);
      }

      if (window.CQSound) window.CQSound.step();
      if (stepEl) stepEl.textContent = `STEP ${idx}/${actions.length} • (${state.x},${state.z})`;
      spawnTrailPuff(prevPos);

      animTarget = {
        fromPos: prevPos,
        toPos: tileToWorld(state.x, state.z, state.alt, lvl.grid),
        fromRotY: prevRotY,
        toRotY: prevRotY + (act.type === "right" ? -Math.PI / 2 : act.type === "left" ? Math.PI / 2 : 0),
        elapsed: 0,
        duration: 0.34 / speedMult,
        onDone: nextStep,
      };
    }

    nextStep();
  }

  function triggerRun() {
    const actions = parseCommands(getCode(), mode === "drone");
    executeActions(actions);
  }

  const runBtn = document.getElementById(opts.runBtnId);
  const resetBtn = document.getElementById(opts.resetBtnId);
  const speedBtn = document.getElementById(opts.speedBtnId);
  const nextLvlBtn = document.getElementById(opts.nextLevelBtnId);
  const hintBtn = document.getElementById(opts.hintBtnId);

  if (runBtn) runBtn.addEventListener("click", triggerRun);
  if (resetBtn) resetBtn.addEventListener("click", () => buildLevel(currentLevelIdx));
  if (speedBtn) {
    speedBtn.addEventListener("click", () => {
      speedMult = speedMult === 1 ? 2 : 1;
      speedBtn.textContent = speedMult + "x";
    });
  }
  if (nextLvlBtn) {
    nextLvlBtn.addEventListener("click", () => {
      const nxt = (currentLevelIdx + 1) % levels.length;
      if (levelSelect) levelSelect.value = String(nxt);
      buildLevel(nxt);
    });
  }
  if (hintBtn) {
    hintBtn.addEventListener("click", () => {
      if (outEl) outEl.textContent = "HINT // " + levels[currentLevelIdx].hint;
    });
  }

  // Expose run trigger for Ctrl+Enter from CodeMirror
  window.__cq3DRun = triggerRun;

  let visible = true;
  if (window.IntersectionObserver) {
    const io = new IntersectionObserver((e) => { visible = e[0].isIntersecting; }, { threshold: 0.02 });
    io.observe(mount);
  }

  const clock = new THREE.Clock();
  function animate() {
    requestAnimationFrame(animate);
    if (!visible) return;
    const dt = Math.min(clock.getDelta(), 0.05);
    const t = clock.elapsedTime;

    dustField.rotation.y += dt * 0.02;
    beaconGroup.rotation.y += dt * (mode === "drone" ? 1.0 : 1.5);
    const goalBaseY = (levels[currentLevelIdx].goal[2] || 0) * 1.35 + (mode === "drone" ? 0.55 : 0.06);
    beaconGroup.position.y = goalBaseY + Math.sin(t * 2.6) * 0.09;

    // Fade and expand trail puffs
    for (let i = trailPuffs.length - 1; i >= 0; i--) {
      const p = trailPuffs[i];
      p.age += dt;
      p.mesh.scale.setScalar(1 + p.age * 2.2);
      p.mesh.position.y += dt * 0.35;
      p.mesh.material.opacity = Math.max(0, 0.7 - p.age * 0.9);
      if (p.age > 0.8) {
        trailGroup.remove(p.mesh);
        p.mesh.material.dispose();
        trailPuffs.splice(i, 1);
      }
    }

    if (animTarget) {
      animTarget.elapsed += dt;
      const p = Math.min(1, animTarget.elapsed / animTarget.duration);
      const ep = easeOutCubic(p);
      actorGroup.position.lerpVectors(animTarget.fromPos, animTarget.toPos, ep);
      actorGroup.rotation.y = animTarget.fromRotY + (animTarget.toRotY - animTarget.fromRotY) * ep;
      if (p >= 1) {
        const cb = animTarget.onDone;
        animTarget = null;
        cb();
      }
    } else if (mode === "drone") {
      const basePos = tileToWorld(state.x, state.z, state.alt, levels[currentLevelIdx].grid);
      actorGroup.position.y = basePos.y + Math.sin(t * 3.6) * 0.08;
    }

    controls.update();
    renderer.render(scene, camera);
  }

  function handleResize() {
    const nw = mount.clientWidth || window.innerWidth;
    const nh = mount.clientHeight || 640;
    camera.aspect = nw / Math.max(1, nh);
    camera.updateProjectionMatrix();
    renderer.setSize(nw, nh);
  }
  window.addEventListener("resize", handleResize, { passive: true });
  window.__cq3DResize = handleResize;

  buildLevel(0);
  animate();
};
