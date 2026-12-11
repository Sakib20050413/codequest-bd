// CodeQuest Anti-Blocky 3D WebGL Game Engine (Mars Rover 3D & Autonomous Drone 3D)
// Loads real Blender PBR .glb assets via Three.js GLTFLoader with ACESFilmic lighting & 6 handcrafted levels each.
(function () {
  const ROVER_LEVELS = [
    {
      title: "Level 1: First Lunar Straight",
      objective: "Move the Mars Rover 3 tiles forward to lock onto the Emerald Energy Beacon.",
      grid: 6, start: [1, 1, 0], goal: [4, 1], hazards: [[2, 3], [3, 4]],
      starter: "# Steer the 3D Mars Rover to the glowing Beacon\nfor step in range(3):\n    rover.forward(1)\nprint('BEACON_LOCKED')",
      hint: "Call rover.forward(3) or loop rover.forward(1) 3 times."
    },
    {
      title: "Level 2: Crater L-Turn",
      objective: "Drive forward 3 tiles, turn right 90 degrees, then drive 3 tiles to bypass the crater ridge.",
      grid: 6, start: [1, 1, 0], goal: [4, 4], hazards: [[2, 2], [3, 2], [1, 3]],
      starter: "# Navigate around the center crater ridge\nrover.forward(3)\nrover.turn_right()\nrover.forward(3)",
      hint: "Go forward(3), turn_right(), then forward(3)."
    },
    {
      title: "Level 3: Zig-Zag Canyon",
      objective: "Weave past volcanic vents using right and left turns to reach coordinates (4, 4).",
      grid: 6, start: [0, 1, 0], goal: [4, 4], hazards: [[2, 1], [2, 2], [4, 2], [1, 4]],
      starter: "# Weave through the canyon safely\nrover.forward(1)\nrover.turn_right()\nrover.forward(2)\nrover.turn_left()\nrover.forward(3)\nrover.turn_right()\nrover.forward(1)",
      hint: "Forward(1) -> right -> forward(2) -> left -> forward(3) -> right -> forward(1)."
    },
    {
      title: "Level 4: Perimeter Loop Patrol",
      objective: "Use a clean loop to traverse the outer ridge around the hazard core to (5, 5).",
      grid: 6, start: [0, 0, 0], goal: [5, 5], hazards: [[1, 1], [2, 1], [3, 2], [2, 3], [3, 3], [4, 3]],
      starter: "# Travel along the northern ridge then south to (5, 5)\nfor _ in range(5):\n    rover.forward(1)\nrover.turn_right()\nfor _ in range(5):\n    rover.forward(1)",
      hint: "Move 5 steps East along row 0, turn_right(), then 5 steps South along col 5."
    },
    {
      title: "Level 5: Twin Crater Slalom",
      objective: "Thread the narrow corridor between twin craters to capture the summit beacon at (5, 2).",
      grid: 6, start: [0, 4, 0], goal: [5, 2], hazards: [[1, 3], [2, 4], [3, 1], [3, 2], [4, 3]],
      starter: "# Thread the twin craters cleanly\nrover.forward(1)\nrover.turn_left()\nrover.forward(2)\nrover.turn_right()\nrover.forward(1)\nrover.turn_left()\nrover.forward(2)\nrover.turn_right()\nrover.forward(3)\nrover.turn_right()\nrover.forward(2)",
      hint: "Route north up column 1/2 to row 0, cross to col 5, then descend 2 tiles to (5, 2)."
    },
    {
      title: "Level 6: Autonomous Spiral Mastery",
      objective: "Navigate the full outer spiral gauntlet without hitting any rocky hazard to reach (3, 3).",
      grid: 6, start: [0, 0, 0], goal: [3, 3], hazards: [[1, 1], [2, 1], [3, 1], [4, 1], [1, 2], [4, 2], [1, 3], [4, 3], [1, 4], [2, 4]],
      starter: "# Complete the Mars Spiral Boss Stage!\nrover.forward(5)\nrover.turn_right()\nrover.forward(5)\nrover.turn_right()\nrover.forward(2)\nrover.turn_right()\nrover.forward(2)",
      hint: "East 5 -> South 5 -> West 2 -> North 2 reaches (3, 3)!"
    }
  ];

  const DRONE_LEVELS = [
    {
      title: "Level 1: Skyway Takeoff",
      objective: "Ascend 1 level and fly 3 sectors forward through the aerial skyway checkpoint.",
      grid: 6, start: [1, 2, 0, 0], goal: [4, 2, 1], hazards: [[2, 1, 1], [3, 3, 1]],
      starter: "# Pilot the 3D Quadcopter through the glowing ring\ndrone.ascend(1)\ndrone.forward(3)\nprint('SKYWAY_CLEARED')",
      hint: "Call drone.ascend(1) then drone.forward(3)."
    },
    {
      title: "Level 2: High-Altitude Overpass",
      objective: "Climb to altitude 2 to fly over the signal tower at (2, 2), then lock onto the beacon at (5, 2).",
      grid: 6, start: [0, 2, 0, 0], goal: [5, 2, 2], hazards: [[2, 2, 0], [2, 2, 1], [3, 2, 0]],
      starter: "# Climb above the lower tower obstacle\ndrone.ascend(2)\nfor _ in range(5):\n    drone.forward(1)",
      hint: "Ascend 2 units first, then fly forward 5 tiles."
    },
    {
      title: "Level 3: Rooftop Corner Delivery",
      objective: "Ascend to level 1, fly 3 tiles East, yaw right, and fly 3 tiles South to the helipad.",
      grid: 6, start: [1, 1, 0, 0], goal: [4, 4, 1], hazards: [[2, 2, 1], [3, 2, 1], [3, 3, 1]],
      starter: "# Corner delivery flight plan\ndrone.ascend(1)\ndrone.forward(3)\ndrone.turn_right()\ndrone.forward(3)",
      hint: "ascend(1) -> forward(3) -> turn_right() -> forward(3)."
    },
    {
      title: "Level 4: Dive & Drop Supply",
      objective: "Fly over the ridge at altitude 2, then descend to ground pad (4, 1, alt=0).",
      grid: 6, start: [0, 1, 0, 0], goal: [4, 1, 0], hazards: [[2, 1, 0], [2, 1, 1]],
      starter: "# Clear the ridge and descend smoothly\ndrone.ascend(2)\ndrone.forward(4)\ndrone.descend(2)",
      hint: "ascend(2) -> forward(4) -> descend(2)."
    },
    {
      title: "Level 5: Skyline Zig-Zag",
      objective: "Climb to altitude 1, dodge twin towers using turn_right & turn_left, and reach (5, 4, alt=2).",
      grid: 6, start: [1, 1, 0, 0], goal: [5, 4, 2], hazards: [[3, 1, 1], [3, 2, 1], [2, 4, 1]],
      starter: "# Navigate the skyline corridor\ndrone.ascend(1)\ndrone.forward(1)\ndrone.turn_right()\ndrone.forward(3)\ndrone.turn_left()\ndrone.forward(3)\ndrone.ascend(1)",
      hint: "ascend(1) -> forward(1) -> right -> forward(3) -> left -> forward(3) -> ascend(1)."
    },
    {
      title: "Level 6: Orbital Relay Boss",
      objective: "Navigate around the central storm spire to reach the high-altitude relay at (4, 4, alt=2).",
      grid: 6, start: [0, 0, 0, 0], goal: [4, 4, 2], hazards: [[2, 0, 1], [2, 1, 1], [2, 2, 1], [3, 2, 1], [2, 3, 1]],
      starter: "# Climb above the storm spire and vector to (4, 4, 2)\ndrone.ascend(2)\ndrone.forward(4)\ndrone.turn_right()\ndrone.forward(4)",
      hint: "Climbing to altitude 2 puts you cleanly above the altitude-1 storm hazards!"
    }
  ];

  // Parse Python / JS / C++ / Rust movement commands into deterministic action list
  function parseCommands(code, isDrone) {
    const actions = [];
    const lines = (code || "").split(/\r?\n/);
    let i = 0;

    function extractCalls(line, mult) {
      const repeat = Math.max(1, Math.min(12, mult || 1));
      const clean = line.trim();
      if (!clean || clean.startsWith("#") || clean.startsWith("//")) return;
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
          body.forEach(bl => extractCalls(bl, 1));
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

    if (!mount || !window.THREE) {
      if (outEl) outEl.textContent = "WebGL initializing...";
      return;
    }

    let currentLevelIdx = 0;
    let running = false;
    let speedMult = 1;
    let scene, camera, renderer, controls, clock;
    let actorGroup, beaconGroup, worldGroup, trailParticles = [];
    let state = { x: 0, z: 0, alt: 0, dir: 0 }; // dir: 0=East(+X), 1=South(+Z), 2=West(-X), 3=North(-Z)
    let animTarget = null;

    // Setup Three.js Renderer with PBR AgX/ACESFilmic lighting
    scene = new THREE.Scene();
    scene.background = new THREE.Color(mode === "drone" ? 0x0d1b2a : 0x161b2e);
    scene.fog = new THREE.FogExp2(mode === "drone" ? 0x0d1b2a : 0x161b2e, 0.032);

    const w = mount.clientWidth || 640;
    const h = mount.clientHeight || 420;
    camera = new THREE.PerspectiveCamera(44, w / h, 0.1, 120);
    camera.position.set(7.5, 8.2, 10.5);

    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: "high-performance" });
    renderer.setSize(w, h);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.25;
    mount.innerHTML = "";
    mount.appendChild(renderer.domElement);

    if (THREE.OrbitControls) {
      controls = new THREE.OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true;
      controls.dampingFactor = 0.07;
      controls.maxPolarAngle = Math.PI * 0.46;
      controls.minDistance = 5;
      controls.maxDistance = 20;
    }

    // 3-Point Studio Lighting (Key, Fill, Emerald Rim)
    const hemi = new THREE.HemisphereLight(0xdff6ff, 0x1c2541, 0.9);
    scene.add(hemi);

    const keyLight = new THREE.DirectionalLight(0xfff5e4, 1.55);
    keyLight.position.set(10, 16, 8);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.set(1024, 1024);
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0x10b981, 0.9);
    rimLight.position.set(-10, 8, -8);
    scene.add(rimLight);

    worldGroup = new THREE.Group();
    scene.add(worldGroup);

    actorGroup = new THREE.Group();
    scene.add(actorGroup);

    beaconGroup = new THREE.Group();
    scene.add(beaconGroup);

    // Load real Blender-exported PBR .glb models!
    const loader = THREE.GLTFLoader ? new THREE.GLTFLoader() : null;
    const actorUrl = mode === "drone" ? "/static/models/cyber_drone.glb" : "/static/models/mars_rover.glb";

    function loadModel(url, targetGroup, scaleVal, rotYOffset) {
      if (!loader) return;
      loader.load(
        url,
        function (gltf) {
          const root = gltf.scene;
          root.scale.setScalar(scaleVal);
          root.rotation.y = rotYOffset || 0;
          root.traverse((obj) => {
            if (obj.isMesh) {
              obj.castShadow = true;
              obj.receiveShadow = true;
            }
          });
          targetGroup.clear();
          targetGroup.add(root);
        },
        undefined,
        function () {
          // Graceful fallback sculpted geometry only if GLB fails to fetch
          const mat = new THREE.MeshStandardMaterial({ color: 0x10b981, metalness: 0.5, roughness: 0.25 });
          const mesh = new THREE.Mesh(new THREE.OctahedronGeometry(0.42, 1), mat);
          mesh.position.y = 0.45;
          targetGroup.add(mesh);
        }
      );
    }

    loadModel(actorUrl, actorGroup, mode === "drone" ? 0.68 : 0.72, Math.PI / 2);
    loadModel("/static/models/beacon_crystal.glb", beaconGroup, 0.85, 0);

    function tileToWorld(gx, gz, alt, gridSize) {
      const offset = (gridSize - 1) * 0.5;
      return new THREE.Vector3((gx - offset) * 1.4, (alt || 0) * 1.35 + (mode === "drone" ? 0.55 : 0.02), (gz - offset) * 1.4);
    }

    function buildLevel(idx) {
      currentLevelIdx = idx;
      running = false;
      animTarget = null;
      const lvl = levels[idx];
      worldGroup.clear();

      // Base sculpted planetary slab / skyline deck
      const sizeW = lvl.grid * 1.4 + 1.2;
      const slabGeo = new THREE.CylinderGeometry(sizeW * 0.78, sizeW * 0.84, 0.45, 32);
      const slabMat = new THREE.MeshStandardMaterial({
        color: mode === "drone" ? 0x132238 : 0x26293d,
        metalness: 0.35,
        roughness: 0.65,
      });
      const slab = new THREE.Mesh(slabGeo, slabMat);
      slab.position.y = -0.26;
      slab.receiveShadow = true;
      worldGroup.add(slab);

      // Subtle glowing tiles
      const tileGeo = new THREE.BoxGeometry(1.24, 0.08, 1.24);
      const tileMatA = new THREE.MeshStandardMaterial({ color: 0x1e2c44, roughness: 0.5, metalness: 0.2 });
      const tileMatB = new THREE.MeshStandardMaterial({ color: 0x253552, roughness: 0.5, metalness: 0.2 });
      const goalTileMat = new THREE.MeshStandardMaterial({ color: 0x065f46, emissive: 0x10b981, emissiveIntensity: 0.45, roughness: 0.3 });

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

      // Sculpted organic hazards (crater mounds / signal towers)
      const hazMat = new THREE.MeshStandardMaterial({
        color: mode === "drone" ? 0xd97706 : 0xb45309,
        roughness: 0.42,
        metalness: 0.55,
      });
      const ringMat = new THREE.MeshStandardMaterial({
        color: 0xef4444,
        emissive: 0xef4444,
        emissiveIntensity: 0.8,
      });
      lvl.hazards.forEach((h) => {
        const hx = h[0], hz = h[1], halt = h[2] || 0;
        const pos = tileToWorld(hx, hz, halt, lvl.grid);
        const cone = new THREE.Mesh(new THREE.ConeGeometry(0.46, 0.85, 12), hazMat);
        cone.position.set(pos.x, pos.y + 0.35, pos.z);
        cone.castShadow = true;
        worldGroup.add(cone);

        const warn = new THREE.Mesh(new THREE.TorusGeometry(0.48, 0.04, 10, 24), ringMat);
        warn.rotation.x = Math.PI / 2;
        warn.position.set(pos.x, pos.y + 0.06, pos.z);
        worldGroup.add(warn);
      });

      // Goal beacon position
      const goalAlt = lvl.goal[2] || 0;
      const gPos = tileToWorld(lvl.goal[0], lvl.goal[1], goalAlt, lvl.grid);
      beaconGroup.position.copy(gPos);

      // Reset actor state
      state = { x: lvl.start[0], z: lvl.start[1], dir: lvl.start[2] || 0, alt: lvl.start[3] || 0 };
      const sPos = tileToWorld(state.x, state.z, state.alt, lvl.grid);
      actorGroup.position.copy(sPos);
      actorGroup.rotation.set(0, -state.dir * (Math.PI / 2), 0);

      if (titleEl) titleEl.textContent = lvl.title;
      if (objEl) objEl.textContent = lvl.objective;
      if (stepEl) stepEl.textContent = `Level ${idx + 1} / ${levels.length}`;
      if (editor) editor.value = lvl.starter;
      if (outEl) outEl.textContent = `Ready on ${lvl.title}. Write code or click "Run & Play 3D".`;
    }

    // Populate level selector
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
        if (outEl) outEl.textContent = "No movement commands detected. Try rover.forward(2) or drone.ascend(1).";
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
            if (outEl) outEl.textContent = `MISSION COMPLETE! Reached Beacon at (${lvl.goal[0]}, ${lvl.goal[1]}) in ${actions.length} steps.`;
            if (opts.onWin) opts.onWin(currentLevelIdx, levels.length);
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
            if (window.CQSound) window.CQSound.error();
            if (outEl) outEl.textContent = outBounds
              ? `Boundary Collision at step ${idx}! Stay inside the ${lvl.grid}x${lvl.grid} sector.`
              : `Hazard Collision at (${nx}, ${nz})! Reroute around obstacles.`;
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
          duration: 0.36 / speedMult,
          onDone: nextStep,
        };
      }

      nextStep();
    }

    // Wire buttons
    const runBtn = document.getElementById(opts.runBtnId);
    const resetBtn = document.getElementById(opts.resetBtnId);
    const speedBtn = document.getElementById(opts.speedBtnId);
    const nextLvlBtn = document.getElementById(opts.nextLevelBtnId);
    const hintBtn = document.getElementById(opts.hintBtnId);

    if (runBtn) {
      runBtn.addEventListener("click", () => {
        const code = editor ? editor.value : "";
        const actions = parseCommands(code, mode === "drone");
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
        const lvl = levels[currentLevelIdx];
        if (outEl) outEl.textContent = "Hint: " + lvl.hint;
      });
    }

    clock = new THREE.Clock();
    function animate() {
      requestAnimationFrame(animate);
      const dt = Math.min(clock.getDelta(), 0.05);
      const t = clock.elapsedTime;

      // Floating beacon animation + drone hover breathing
      beaconGroup.rotation.y += dt * 1.4;
      beaconGroup.position.y = (levels[currentLevelIdx].goal[2] || 0) * 1.35 + Math.sin(t * 2.6) * 0.08;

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
      const nw = mount.clientWidth || 640;
      const nh = mount.clientHeight || 420;
      camera.aspect = nw / nh;
      camera.updateProjectionMatrix();
      renderer.setSize(nw, nh);
    });

    buildLevel(0);
    animate();
  };
})();
