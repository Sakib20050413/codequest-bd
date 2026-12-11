// CodeQuest Anti-Blocky 3D WebGL Game Engine (Mars Rover 3D & Autonomous Drone 3D)
// 2026-2027 Obsidian Telemetry Studio Edition:
// - Real Blender 5.3 PBR .glb assets: mars_rover.glb, cyber_drone.glb, beacon_crystal.glb,
//   mars_crater_hazard.glb, skyline_relay_tower.glb, drone_skyway_ring.glb (ZERO orange traffic cones!)
// - Real puzzle scaffolds (ZERO pre-solved press-Run-to-win starters!)
// - Live 3-Shield integrity system + IntersectionObserver rAF culling (0% idle GPU off-screen)
(function () {
  "use strict";

  const ROVER_LEVELS = [
    {
      title: "Level 1: First Lunar Straight",
      objective: "Move the Mars Rover 3 tiles forward to lock onto the Energy Beacon at (4, 1).",
      grid: 6, start: [1, 1, 0], goal: [4, 1], hazards: [[2, 3], [3, 4]],
      starter: "# Mission 01: Drive 3 sectors East to reach the Beacon!\n# TODO: Fix the range(...) count so the rover moves 3 steps\nfor step in range(1):\n    rover.forward(1)\n",
      hint: "Change range(1) to range(3), or call rover.forward(3)."
    },
    {
      title: "Level 2: Crater L-Turn",
      objective: "Drive forward 3 tiles, turn right 90 degrees, then drive 3 tiles to bypass the volcanic ridge.",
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
      objective: "Thread the northern corridor between twin volcanic craters to capture the summit beacon at (5, 2).",
      grid: 6, start: [0, 4, 0], goal: [5, 2], hazards: [[1, 3], [2, 4], [3, 1], [3, 2], [4, 3]],
      starter: "# Mission 05: Slalom North around the craters, then East to col 5\nrover.forward(1)\nrover.turn_left()\nrover.forward(2)\nrover.turn_right()\n# TODO: Step East 1, turn left, go North 2, turn right, cross East 3, then South 2\n",
      hint: "forward(1) -> turn_left() -> forward(2) -> turn_right() -> forward(3) -> turn_right() -> forward(2)."
    },
    {
      title: "Level 6: Autonomous Spiral Mastery",
      objective: "Navigate the full outer spiral gauntlet without hitting any rocky crater to reach center (3, 3).",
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

    if (!mount || !window.THREE) {
      if (outEl) outEl.textContent = "WebGL initializing...";
      return;
    }

    const THREE = window.THREE;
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
          `<span class="material-symbols-outlined text-[16px] ${i < shields ? "text-rose-500" : "text-slate-600 opacity-40"}" style="font-variation-settings:'FILL' 1">favorite</span>`
        );
      }
      livesEl.innerHTML = hearts.join("");
    }

    // Obsidian Telemetry 3D Scene
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(mode === "drone" ? 0x070c16 : 0x090c12);
    scene.fog = new THREE.FogExp2(mode === "drone" ? 0x070c16 : 0x090c12, 0.024);

    const w = mount.clientWidth || 780;
    const h = mount.clientHeight || 520;
    const camera = new THREE.PerspectiveCamera(42, w / h, 0.1, 140);
    camera.position.set(7.8, 8.6, 10.8);

    const renderer = new THREE.WebGLRenderer({ antialias: !isMob, alpha: false, powerPreference: "high-performance" });
    renderer.setSize(w, h);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, isMob ? 1.5 : 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.18;
    mount.innerHTML = "";
    mount.appendChild(renderer.domElement);

    let controls = null;
    if (THREE.OrbitControls) {
      controls = new THREE.OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true;
      controls.dampingFactor = 0.07;
      controls.maxPolarAngle = Math.PI * 0.46;
      controls.minDistance = 5.5;
      controls.maxDistance = 22;
    }

    // 3-Point Cool Key + Amber Rim + Sky Fill (2026-2027 Studio Rig)
    scene.add(new THREE.HemisphereLight(0xe0f2fe, 0x0f172a, 0.95));

    const keyLight = new THREE.DirectionalLight(0xe0f2fe, 2.0);
    keyLight.position.set(11, 17, 9);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.set(1024, 1024);
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0xfbbf24, 1.35);
    rimLight.position.set(-10, 9, -8);
    scene.add(rimLight);

    const skyFill = new THREE.PointLight(0x38bdf8, 1.2, 26);
    skyFill.position.set(0, 6, 0);
    scene.add(skyFill);

    // Subtle Starfield backdrop
    const starPos = new Float32Array(180 * 3);
    for (let i = 0; i < 180; i++) {
      starPos[i * 3] = (Math.random() - 0.5) * 48;
      starPos[i * 3 + 1] = 2 + Math.random() * 20;
      starPos[i * 3 + 2] = (Math.random() - 0.5) * 48;
    }
    const starGeo = new THREE.BufferGeometry();
    starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
    scene.add(new THREE.Points(starGeo, new THREE.PointsMaterial({ color: 0x38bdf8, size: 0.09, transparent: true, opacity: 0.55 })));

    const worldGroup = new THREE.Group();
    const hazardGroup = new THREE.Group();
    const actorGroup = new THREE.Group();
    const beaconGroup = new THREE.Group();
    scene.add(worldGroup, hazardGroup, actorGroup, beaconGroup);

    const loader = THREE.GLTFLoader ? new THREE.GLTFLoader() : null;
    const actorUrl = mode === "drone" ? "/static/models/cyber_drone.glb" : "/static/models/mars_rover.glb";
    const goalUrl = mode === "drone" ? "/static/models/drone_skyway_ring.glb" : "/static/models/beacon_crystal.glb";
    const hazardUrl = mode === "drone" ? "/static/models/skyline_relay_tower.glb" : "/static/models/mars_crater_hazard.glb";

    function loadModel(url, targetGroup, scaleVal, rotYOffset) {
      if (!loader) return;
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

    loadModel(actorUrl, actorGroup, mode === "drone" ? 0.72 : 0.76, Math.PI / 2);
    loadModel(goalUrl, beaconGroup, mode === "drone" ? 0.72 : 0.88, 0);

    // Preload sculpted Blender hazard GLB once and clone per hazard tile (ZERO orange cones!)
    if (loader) {
      loader.load(hazardUrl, (gltf) => {
        hazardTemplate = gltf.scene;
        hazardTemplate.traverse((obj) => {
          if (obj.isMesh) { obj.castShadow = true; obj.receiveShadow = true; }
        });
        populateHazards(levels[currentLevelIdx]);
      });
    }

    function tileToWorld(gx, gz, alt, gridSize) {
      const offset = (gridSize - 1) * 0.5;
      return new THREE.Vector3((gx - offset) * 1.45, (alt || 0) * 1.35 + (mode === "drone" ? 0.55 : 0.02), (gz - offset) * 1.45);
    }

    function populateHazards(lvl) {
      hazardGroup.clear();
      lvl.hazards.forEach((h) => {
        const hx = h[0], hz = h[1], halt = h[2] || 0;
        const pos = tileToWorld(hx, hz, halt, lvl.grid);
        if (hazardTemplate) {
          const inst = hazardTemplate.clone(true);
          if (mode === "drone") {
            inst.scale.setScalar(0.62);
            inst.position.set(pos.x, pos.y - 0.45, pos.z);
          } else {
            inst.scale.setScalar(0.66);
            inst.position.set(pos.x, 0.02, pos.z);
          }
          hazardGroup.add(inst);
        } else {
          // Temporary subtle basalt rock placeholder until GLB resolves
          const rock = new THREE.Mesh(
            new THREE.DodecahedronGeometry(0.42, 0),
            new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.75, metalness: 0.25 })
          );
          rock.position.set(pos.x, pos.y + 0.24, pos.z);
          hazardGroup.add(rock);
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

      // Sculpted obsidian-titanium tactical deck
      const sizeW = lvl.grid * 1.45 + 1.4;
      const slabGeo = new THREE.CylinderGeometry(sizeW * 0.78, sizeW * 0.85, 0.5, 48);
      const slabMat = new THREE.MeshStandardMaterial({
        color: mode === "drone" ? 0x0f172a : 0x161d2e,
        metalness: 0.48,
        roughness: 0.48,
      });
      const slab = new THREE.Mesh(slabGeo, slabMat);
      slab.position.y = -0.28;
      slab.receiveShadow = true;
      worldGroup.add(slab);

      // Glowing outer perimeter bezel ring
      const bezel = new THREE.Mesh(
        new THREE.TorusGeometry(sizeW * 0.78, 0.045, 12, 64),
        new THREE.MeshStandardMaterial({ color: 0x38bdf8, emissive: 0x38bdf8, emissiveIntensity: 0.65, metalness: 0.8, roughness: 0.2 })
      );
      bezel.rotation.x = Math.PI / 2;
      bezel.position.y = -0.02;
      worldGroup.add(bezel);

      // Precision recessed tiles
      const tileGeo = new THREE.BoxGeometry(1.28, 0.08, 1.28);
      const tileMatA = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.42, metalness: 0.35 });
      const tileMatB = new THREE.MeshStandardMaterial({ color: 0x182235, roughness: 0.42, metalness: 0.35 });
      const goalTileMat = new THREE.MeshStandardMaterial({ color: 0x064e3b, emissive: 0x34d399, emissiveIntensity: 0.5, roughness: 0.25 });

      for (let x = 0; x < lvl.grid; x++) {
        for (let z = 0; z < lvl.grid; z++) {
          const isGoal = x === lvl.goal[0] && z === lvl.goal[1];
          const tile = new THREE.Mesh(tileGeo, isGoal ? goalTileMat : ((x + z) % 2 === 0 ? tileMatA : tileMatB));
          const pos = tileToWorld(x, z, 0, lvl.grid);
          tile.position.set(pos.x, -0.02, pos.z);
          tile.receiveShadow = true;
          worldGroup.add(tile);
        }
      }

      populateHazards(lvl);

      const goalAlt = lvl.goal[2] || 0;
      beaconGroup.position.copy(tileToWorld(lvl.goal[0], lvl.goal[1], goalAlt, lvl.grid));

      state = { x: lvl.start[0], z: lvl.start[1], dir: lvl.start[2] || 0, alt: lvl.start[3] || 0 };
      actorGroup.position.copy(tileToWorld(state.x, state.z, state.alt, lvl.grid));
      actorGroup.rotation.set(0, -state.dir * (Math.PI / 2), 0);

      if (titleEl) titleEl.textContent = lvl.title;
      if (objEl) objEl.textContent = lvl.objective;
      if (stepEl) stepEl.textContent = `Level ${idx + 1} / ${levels.length}`;
      if (editor) editor.value = lvl.starter;
      if (outEl) outEl.textContent = `Ready on ${lvl.title}. Complete the # TODO instructions and click Run & Verify 3D.`;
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
        if (outEl) outEl.textContent = "No valid movement commands found. Try rover.forward(2) or drone.ascend(1).";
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
            if (outEl) outEl.textContent = `MISSION COMPLETE! Locked Beacon at (${lvl.goal[0]}, ${lvl.goal[1]}) in ${actions.length} steps.`;
            if (opts.onWin) opts.onWin(currentLevelIdx, levels.length, actions.length);
          } else {
            if (window.CQSound) window.CQSound.error();
            if (outEl) outEl.textContent = `Stopped at (${state.x}, ${state.z}${mode === "drone" ? ", alt=" + state.alt : ""}). Target is (${lvl.goal[0]}, ${lvl.goal[1]}${mode === "drone" ? ", alt=" + goalAlt : ""}). Hint: ${lvl.hint}`;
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
                ? `Boundary impact at step ${idx}! Shields remaining: ${shields}/3.`
                : `Hazard collision at (${nx}, ${nz})! Shields remaining: ${shields}/3. Reroute around obstacle.`;
            }
            if (shields === 0) {
              setTimeout(() => buildLevel(currentLevelIdx), 1400);
            }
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
        if (stepEl) stepEl.textContent = `Step ${idx}/${actions.length} • (${state.x},${state.z})`;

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

    const runBtn = document.getElementById(opts.runBtnId);
    const resetBtn = document.getElementById(opts.resetBtnId);
    const speedBtn = document.getElementById(opts.speedBtnId);
    const nextLvlBtn = document.getElementById(opts.nextLevelBtnId);
    const hintBtn = document.getElementById(opts.hintBtnId);

    if (runBtn) {
      runBtn.addEventListener("click", () => {
        const actions = parseCommands(editor ? editor.value : "", mode === "drone");
        executeActions(actions);
      });
    }
    if (resetBtn) resetBtn.addEventListener("click", () => buildLevel(currentLevelIdx));
    if (speedBtn) {
      speedBtn.addEventListener("click", () => {
        speedMult = speedMult === 1 ? 2 : 1;
        speedBtn.textContent = speedMult + "x Speed";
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
        if (outEl) outEl.textContent = "Hint: " + levels[currentLevelIdx].hint;
      });
    }

    // IntersectionObserver off-screen rAF pause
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

      beaconGroup.rotation.y += dt * (mode === "drone" ? 0.9 : 1.4);
      const goalBaseY = (levels[currentLevelIdx].goal[2] || 0) * 1.35 + (mode === "drone" ? 0.55 : 0.05);
      beaconGroup.position.y = goalBaseY + Math.sin(t * 2.5) * 0.08;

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
        actorGroup.position.y = basePos.y + Math.sin(t * 3.5) * 0.08;
      }

      if (controls) controls.update();
      renderer.render(scene, camera);
    }

    window.addEventListener("resize", () => {
      const nw = mount.clientWidth || 780;
      const nh = mount.clientHeight || 520;
      camera.aspect = nw / nh;
      camera.updateProjectionMatrix();
      renderer.setSize(nw, nh);
    }, { passive: true });

    buildLevel(0);
    animate();
  };
})();
