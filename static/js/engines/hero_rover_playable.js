// CodeQuest BD — Zero-Signup 15-Second Playable Hero Rover Canvas Engine
// Interactive 5x4 Mars Sector 7G mission with real Python/JS parser, Light & Dark theme support,
// 3 live AST/Logic checkmarks, Time-Travel Execution Scrubber, and 1200x630 Shareable Mission Card PNG.
(function (global) {
  "use strict";

  const GRID_COLS = 5;
  const GRID_ROWS = 4;
  const START_POS = { x: 0, y: 2, facing: 0 }; // 0:East, 1:South, 2:West, 3:North
  const CRATERS = [
    [1, 1],
    [2, 0],
    [3, 2],
  ];
  const CRYSTAL_POS = [2, 2];
  const BEACON_POS = [4, 2];

  const MAX_SIM_STEPS = 80;
  const MAX_LOOP_ITER = 32;
  const STEP_DURATION_MS = 460;

  const DEFAULT_STARTER_CODE = [
    "# Mars Sector 7G — Collect the Crystal & Reach the Beacon!",
    "for step in range(2):",
    "    rover.move_east()",
    "rover.collect()",
    'if rover.scan() == "CRATER":',
    "    rover.move_north()",
    "    for _ in range(2):",
    "        rover.move_east()",
    "    rover.move_south()",
  ].join("\n");

  const DEFAULT_IDS = {
    canvasId: "hero-rover-canvas",
    editorId: "hero-rover-editor",
    runBtnId: "hero-rover-run",
    resetBtnId: "hero-rover-reset",
    shareBtnId: "hero-rover-share",
    scrubberId: "hero-rover-scrubber",
    stepLabelId: "hero-rover-step-label",
    telemetryId: "hero-rover-telemetry",
    statusId: "hero-rover-status",
    checkLoopId: "hero-check-loop",
    checkHazardId: "hero-check-hazard",
    checkBeaconId: "hero-check-beacon",
  };

  function isCrater(x, y) {
    return CRATERS.some((c) => c[0] === x && c[1] === y);
  }

  function inBounds(x, y) {
    return x >= 0 && x < GRID_COLS && y >= 0 && y < GRID_ROWS;
  }

  function dirDelta(facing) {
    switch (((facing % 4) + 4) % 4) {
      case 0:
        return [1, 0]; // East
      case 1:
        return [0, 1]; // South
      case 2:
        return [-1, 0]; // West
      case 3:
        return [0, -1]; // North
      default:
        return [1, 0];
    }
  }

  function facingFromName(name) {
    const k = String(name || "").toLowerCase().trim();
    if (k === "east" || k === "right") return 0;
    if (k === "south" || k === "down") return 1;
    if (k === "west" || k === "left") return 2;
    if (k === "north" || k === "up") return 3;
    return null;
  }

  // Smooth cubic-bezier(0.22, 1, 0.36, 1) approximation for tactile motion
  function easeOutQuintic(t) {
    const clamped = Math.max(0, Math.min(1, t));
    return 1 - Math.pow(1 - clamped, 3.2);
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  function lerpAngle(a, b, t) {
    let diff = ((b - a + Math.PI) % (Math.PI * 2)) - Math.PI;
    if (diff < -Math.PI) diff += Math.PI * 2;
    return a + diff * t;
  }

  function isDarkTheme() {
    if (typeof document === "undefined") return false;
    return document.documentElement.classList.contains("dark");
  }

  // ==========================================================================
  // DETERMINISTIC PYTHON & JAVASCRIPT CODE PARSER -> STEP TIMELINE
  // ==========================================================================
  function stripInlineComment(line) {
    let inSingle = false;
    let inDouble = false;
    let inTick = false;
    let esc = false;
    for (let i = 0; i < line.length; i++) {
      const ch = line[i];
      const next = line[i + 1];
      if (esc) {
        esc = false;
        continue;
      }
      if (ch === "\\" && (inSingle || inDouble || inTick)) {
        esc = true;
        continue;
      }
      if (ch === "'" && !inDouble && !inTick) inSingle = !inSingle;
      else if (ch === '"' && !inSingle && !inTick) inDouble = !inDouble;
      else if (ch === "`" && !inSingle && !inDouble) inTick = !inTick;
      else if (!inSingle && !inDouble && !inTick) {
        if (ch === "#" || (ch === "/" && next === "/")) {
          return line.slice(0, i).trimEnd();
        }
      }
    }
    return line.trimEnd();
  }

  function parsePythonBlock(lines, startIdx, baseIndent) {
    const nodes = [];
    let i = startIdx;
    while (i < lines.length) {
      const item = lines[i];
      if (item.indent < baseIndent) break;
      if (item.indent > baseIndent) {
        // Unexpected indent: attach as sequential node
        nodes.push({ raw: item.text, lineNo: item.lineNo, children: [] });
        i++;
        continue;
      }
      const node = { raw: item.text, lineNo: item.lineNo, children: [] };
      if (item.text.endsWith(":")) {
        const nextItem = lines[i + 1];
        if (nextItem && nextItem.indent > item.indent) {
          const parsedChild = parsePythonBlock(lines, i + 1, nextItem.indent);
          node.children = parsedChild.nodes;
          i = parsedChild.nextIdx;
        } else {
          i++;
        }
      } else {
        i++;
      }
      nodes.push(node);
    }
    return { nodes, nextIdx: i };
  }

  function splitJsStatementsRespectingParens(str) {
    const out = [];
    let cur = "";
    let parenDepth = 0;
    let inSingle = false;
    let inDouble = false;
    let inTick = false;
    let esc = false;

    for (let i = 0; i < str.length; i++) {
      const ch = str[i];
      if (esc) {
        cur += ch;
        esc = false;
        continue;
      }
      if (ch === "\\" && (inSingle || inDouble || inTick)) {
        cur += ch;
        esc = true;
        continue;
      }
      if (ch === "'" && !inDouble && !inTick) inSingle = !inSingle;
      else if (ch === '"' && !inSingle && !inTick) inDouble = !inDouble;
      else if (ch === "`" && !inSingle && !inDouble) inTick = !inTick;
      else if (!inSingle && !inDouble && !inTick) {
        if (ch === "(") parenDepth++;
        else if (ch === ")" && parenDepth > 0) parenDepth--;
        else if (ch === ";" && parenDepth === 0) {
          const trimmed = cur.trim();
          if (trimmed) out.push(trimmed);
          cur = "";
          continue;
        }
      }
      cur += ch;
    }
    const tail = cur.trim();
    if (tail) out.push(tail);
    return out;
  }

  function tokenizeJsCode(code) {
    const clean = String(code || "")
      .replace(/\/\*[\s\S]*?\*\//g, "")
      .split(/\r?\n/)
      .map((l, idx) => ({ lineNo: idx + 1, text: stripInlineComment(l).trim() }))
      .filter((x) => x.text.length > 0);

    const root = [];
    const stack = [root];

    for (let i = 0; i < clean.length; i++) {
      const lineNo = clean[i].lineNo;
      const text = clean[i].text;

      // Split multiple statements on same line around { and }
      const parts = text.split(/([{}])/).map((p) => p.trim()).filter(Boolean);
      for (let p = 0; p < parts.length; p++) {
        const part = parts[p];
        if (part === "{") {
          const currentList = stack[stack.length - 1];
          const lastNode = currentList[currentList.length - 1];
          if (lastNode) {
            stack.push(lastNode.children);
          }
        } else if (part === "}") {
          if (stack.length > 1) stack.pop();
        } else {
          const stmts = splitJsStatementsRespectingParens(part);
          for (let s = 0; s < stmts.length; s++) {
            stack[stack.length - 1].push({ raw: stmts[s], lineNo, children: [] });
          }
        }
      }
    }
    return root;
  }

  function parseCodeToAst(code) {
    const src = String(code || "");
    const looksLikeJs =
      /\{[\s\S]*\}/.test(src) ||
      /\b(?:let|const|var|function)\b/.test(src) ||
      /\b(?:for|while|if)\s*\([^)]*\)\s*\{/.test(src) ||
      /console\.log\s*\(/.test(src);

    if (looksLikeJs) {
      return { lang: "javascript", nodes: tokenizeJsCode(src) };
    }

    const pyLines = src
      .split(/\r?\n/)
      .map((raw, idx) => {
        const stripped = stripInlineComment(raw);
        if (!stripped.trim()) return null;
        const expanded = stripped.replace(/\t/g, "    ");
        const indent = expanded.length - expanded.trimStart().length;
        return { lineNo: idx + 1, indent, text: expanded.trim() };
      })
      .filter(Boolean);

    if (!pyLines.length) return { lang: "python", nodes: [] };
    return { lang: "python", nodes: parsePythonBlock(pyLines, 0, pyLines[0].indent).nodes };
  }

  function astHasLoop(nodes) {
    for (let i = 0; i < nodes.length; i++) {
      const n = nodes[i];
      if (/^(?:for|while)\b/i.test(n.raw)) return true;
      if (n.children && n.children.length && astHasLoop(n.children)) return true;
    }
    return false;
  }

  function simulateCode(code) {
    const parsed = parseCodeToAst(code);
    const loopDetected = astHasLoop(parsed.nodes);

    const state = {
      x: START_POS.x,
      y: START_POS.y,
      facing: START_POS.facing,
      crystalCollected: false,
      trail: [[START_POS.x, START_POS.y]],
      collisions: 0,
      scanUsed: false,
      halted: false,
      vars: Object.create(null),
      stepCount: 0,
      logs: [],
    };

    const frames = [
      {
        stepIndex: 0,
        x: state.x,
        y: state.y,
        prevX: state.x,
        prevY: state.y,
        facing: state.facing,
        prevFacing: state.facing,
        action: "INIT",
        telemetry: "Rover armed at Sector [0, 2] facing East.",
        crystalCollected: false,
        status: "IDLE",
        scanTarget: null,
        scanResult: null,
        trail: [[START_POS.x, START_POS.y]],
        particlesBurst: false,
        lineNo: 1,
      },
    ];

    function pushFrame(info) {
      state.stepCount++;
      frames.push({
        stepIndex: frames.length,
        x: state.x,
        y: state.y,
        prevX: info.prevX !== undefined ? info.prevX : state.x,
        prevY: info.prevY !== undefined ? info.prevY : state.y,
        facing: state.facing,
        prevFacing: info.prevFacing !== undefined ? info.prevFacing : state.facing,
        action: info.action || "STEP",
        telemetry: info.telemetry || "",
        crystalCollected: state.crystalCollected,
        status: info.status || "MOVING",
        scanTarget: info.scanTarget || null,
        scanResult: info.scanResult || null,
        trail: state.trail.map((p) => [p[0], p[1]]),
        particlesBurst: Boolean(info.particlesBurst),
        lineNo: info.lineNo || 1,
      });
    }

    function evalNumExpr(expr) {
      const clean = String(expr || "").trim();
      if (!clean) return 1;
      if (/^-?\d+$/.test(clean)) return parseInt(clean, 10);
      if (Object.prototype.hasOwnProperty.call(state.vars, clean)) {
        return Number(state.vars[clean]) || 0;
      }
      // Simple a + b or a - b
      const arith = clean.match(/^([a-zA-Z_]\w*|-?\d+)\s*([+\-*])\s*([a-zA-Z_]\w*|-?\d+)$/);
      if (arith) {
        const left = evalNumExpr(arith[1]);
        const right = evalNumExpr(arith[3]);
        if (arith[2] === "+") return left + right;
        if (arith[2] === "-") return left - right;
        if (arith[2] === "*") return left * right;
      }
      return 0;
    }

    function performScan(dirOpt, lineNo, emitFrame) {
      state.scanUsed = true;
      const targetFacing = dirOpt !== null && dirOpt !== undefined ? dirOpt : state.facing;
      const [dx, dy] = dirDelta(targetFacing);
      const sx = state.x + dx;
      const sy = state.y + dy;

      let res = "CLEAR";
      if (!inBounds(sx, sy) || isCrater(sx, sy)) {
        res = "CRATER";
      } else if (sx === CRYSTAL_POS[0] && sy === CRYSTAL_POS[1] && !state.crystalCollected) {
        res = "CRYSTAL";
      } else if (sx === BEACON_POS[0] && sy === BEACON_POS[1]) {
        res = "BEACON";
      }

      if (emitFrame) {
        pushFrame({
          action: "SCAN",
          status: "SCANNING",
          scanTarget: [sx, sy],
          scanResult: res,
          telemetry: `LiDAR Scan [${sx}, ${sy}] -> ${res}`,
          lineNo,
        });
      }
      return res;
    }

    function moveStep(dx, dy, newFacing, label, lineNo) {
      if (state.halted || state.stepCount >= MAX_SIM_STEPS) return;
      const prevX = state.x;
      const prevY = state.y;
      const prevFacing = state.facing;
      if (newFacing !== null && newFacing !== undefined) {
        state.facing = newFacing;
      }
      const nx = state.x + dx;
      const ny = state.y + dy;

      if (!inBounds(nx, ny)) {
        state.collisions++;
        state.halted = true;
        pushFrame({
          prevX,
          prevY,
          prevFacing,
          action: label,
          status: "OOB",
          telemetry: `Boundary alert! Rover hit sector edge past [${prevX}, ${prevY}].`,
          lineNo,
        });
        return;
      }

      if (isCrater(nx, ny)) {
        state.collisions++;
        state.halted = true;
        state.x = nx;
        state.y = ny;
        state.trail.push([nx, ny]);
        pushFrame({
          prevX,
          prevY,
          prevFacing,
          action: label,
          status: "COLLISION",
          telemetry: `CRATER IMPACT at [${nx}, ${ny}]! Use rover.scan() to dodge.`,
          particlesBurst: true,
          lineNo,
        });
        return;
      }

      state.x = nx;
      state.y = ny;
      state.trail.push([nx, ny]);
      const atBeacon = nx === BEACON_POS[0] && ny === BEACON_POS[1];
      const atCrystal = nx === CRYSTAL_POS[0] && ny === CRYSTAL_POS[1] && !state.crystalCollected;

      pushFrame({
        prevX,
        prevY,
        prevFacing,
        action: label,
        status: atBeacon ? "WON" : "MOVING",
        telemetry: atBeacon
          ? `Beacon locked at [${nx}, ${ny}]! Mission Cleared!`
          : atCrystal
          ? `Reached Energy Crystal at [${nx}, ${ny}]. Call rover.collect()!`
          : `${label} -> Sector [${nx}, ${ny}]`,
        particlesBurst: atBeacon,
        lineNo,
      });
    }

    function evalCondition(condStr, lineNo) {
      let c = String(condStr || "").trim();
      if (c.startsWith("(") && c.endsWith(")")) {
        c = c.slice(1, -1).trim();
      }
      let negate = false;
      if (/^not\s+/i.test(c)) {
        negate = true;
        c = c.replace(/^not\s+/i, "").trim();
      } else if (c.startsWith("!")) {
        negate = true;
        c = c.slice(1).trim();
      }

      let val = false;
      if (/^True|true|1$/.test(c)) {
        val = true;
      } else if (/^False|false|0$/.test(c)) {
        val = false;
      } else if (/rover\.at_beacon\s*\(\s*\)|rover\.atBeacon\s*\(\s*\)/i.test(c)) {
        val = state.x === BEACON_POS[0] && state.y === BEACON_POS[1];
      } else if (/rover\.can_move\s*\([^)]*\)|rover\.canMove\s*\([^)]*\)/i.test(c)) {
        const argM = c.match(/\(\s*['"]?(\w+)['"]?\s*\)/);
        const f = argM ? facingFromName(argM[1]) : state.facing;
        const [dx, dy] = dirDelta(f !== null ? f : state.facing);
        const nx = state.x + dx;
        const ny = state.y + dy;
        val = inBounds(nx, ny) && !isCrater(nx, ny);
      } else {
        const scanCmp = c.match(
          /rover\.scan\s*\(\s*(?:['"](\w+)['"])?\s*\)\s*(===?|!==?)\s*['"](\w+)['"]/i
        );
        if (scanCmp) {
          const dirOpt = scanCmp[1] ? facingFromName(scanCmp[1]) : null;
          const scanned = performScan(dirOpt, lineNo, true);
          const op = scanCmp[2];
          const expected = scanCmp[3].toUpperCase();
          val = op.startsWith("!") ? scanned !== expected : scanned === expected;
        } else {
          const cmp = c.match(/^([a-zA-Z_]\w*|-?\d+)\s*(===?|!==?|<=|>=|<|>)\s*([a-zA-Z_]\w*|-?\d+)$/);
          if (cmp) {
            const l = evalNumExpr(cmp[1]);
            const r = evalNumExpr(cmp[3]);
            const op = cmp[2];
            if (op === "==" || op === "===") val = l === r;
            else if (op === "!=" || op === "!==") val = l !== r;
            else if (op === "<") val = l < r;
            else if (op === "<=") val = l <= r;
            else if (op === ">") val = l > r;
            else if (op === ">=") val = l >= r;
          }
        }
      }

      return negate ? !val : val;
    }

    function runNodes(nodes) {
      let prevIfMatched = false;

      for (let i = 0; i < nodes.length; i++) {
        if (state.halted || state.stepCount >= MAX_SIM_STEPS) return;
        const node = nodes[i];
        const raw = node.raw.trim();
        const lineNo = node.lineNo;
        if (!raw) continue;

        // Python: for var in range(n) or range(a, b)
        const pyFor = raw.match(
          /^for\s+([a-zA-Z_]\w*)\s+in\s+range\(\s*([^,)]+)(?:\s*,\s*([^)]+))?\s*\)\s*:$/
        );
        if (pyFor) {
          const loopVar = pyFor[1];
          const a = evalNumExpr(pyFor[2]);
          const b = pyFor[3] !== undefined ? evalNumExpr(pyFor[3]) : null;
          const start = b !== null ? a : 0;
          const end = b !== null ? b : a;
          let count = 0;
          for (let v = start; v < end && count < MAX_LOOP_ITER; v++, count++) {
            state.vars[loopVar] = v;
            const sig = runNodes(node.children);
            if (sig === "BREAK") break;
            if (state.halted || state.stepCount >= MAX_SIM_STEPS) return;
          }
          prevIfMatched = false;
          continue;
        }

        // JS: for (let i = 0; i < n; i++)
        const jsFor = raw.match(
          /^for\s*\(\s*(?:let|var|const)?\s*([a-zA-Z_]\w*)\s*=\s*([^;]+);\s*\1\s*(<=|<)\s*([^;]+);\s*\1\s*(\+\+|\+=\s*1)\s*\)\s*:?$/
        );
        if (jsFor) {
          const loopVar = jsFor[1];
          const start = evalNumExpr(jsFor[2]);
          const op = jsFor[3];
          const end = evalNumExpr(jsFor[4]);
          let count = 0;
          for (
            let v = start;
            (op === "<=" ? v <= end : v < end) && count < MAX_LOOP_ITER;
            v++, count++
          ) {
            state.vars[loopVar] = v;
            const sig = runNodes(node.children);
            if (sig === "BREAK") break;
            if (state.halted || state.stepCount >= MAX_SIM_STEPS) return;
          }
          prevIfMatched = false;
          continue;
        }

        // Python / JS while loop
        const whileM = raw.match(/^while\s+(.+?):?$/);
        if (whileM) {
          let guard = 0;
          while (guard < MAX_LOOP_ITER && evalCondition(whileM[1], lineNo)) {
            guard++;
            const sig = runNodes(node.children);
            if (sig === "BREAK") break;
            if (state.halted || state.stepCount >= MAX_SIM_STEPS) return;
          }
          prevIfMatched = false;
          continue;
        }

        // if / elif / else if / else
        const ifM = raw.match(/^if\s+(.+?):?$/);
        if (ifM) {
          prevIfMatched = evalCondition(ifM[1], lineNo);
          if (prevIfMatched) {
            const sig = runNodes(node.children);
            if (sig === "BREAK") return "BREAK";
          }
          continue;
        }
        const elifM = raw.match(/^(?:elif|else\s+if)\s+(.+?):?$/);
        if (elifM) {
          if (!prevIfMatched && evalCondition(elifM[1], lineNo)) {
            prevIfMatched = true;
            const sig = runNodes(node.children);
            if (sig === "BREAK") return "BREAK";
          }
          continue;
        }
        if (/^else\s*:?$/.test(raw)) {
          if (!prevIfMatched) {
            const sig = runNodes(node.children);
            if (sig === "BREAK") return "BREAK";
          }
          prevIfMatched = false;
          continue;
        }

        prevIfMatched = false;

        if (/^break\b/.test(raw)) return "BREAK";

        // Variable assignment or increment
        const incM = raw.match(/^([a-zA-Z_]\w*)\s*(\+\+|--|\+=\s*(\d+)|-=\s*(\d+))$/);
        if (incM) {
          const vn = incM[1];
          const cur = Number(state.vars[vn]) || 0;
          if (incM[2] === "++") state.vars[vn] = cur + 1;
          else if (incM[2] === "--") state.vars[vn] = cur - 1;
          else if (incM[3]) state.vars[vn] = cur + parseInt(incM[3], 10);
          else if (incM[4]) state.vars[vn] = cur - parseInt(incM[4], 10);
          continue;
        }

        const assignM = raw.match(/^(?:let|const|var)?\s*([a-zA-Z_]\w*)\s*=\s*(.+)$/);
        if (assignM && !assignM[2].includes("rover.")) {
          state.vars[assignM[1]] = evalNumExpr(assignM[2]);
          continue;
        }

        // Print / console.log
        const printM = raw.match(/^(?:print|console\.log)\s*\((.+)\)$/);
        if (printM) {
          const msg = printM[1].replace(/^['"]|['"]$/g, "");
          state.logs.push(msg);
          pushFrame({
            action: "LOG",
            status: "IDLE",
            telemetry: `Console: ${msg}`,
            lineNo,
          });
          continue;
        }

        // Rover directional moves
        const moveDirM = raw.match(
          /^rover\.(move_east|moveEast|east|move_west|moveWest|west|move_north|moveNorth|north|move_south|moveSouth|south|forward|move_forward|moveForward)\s*\(\s*([^)]*)\s*\)$/
        );
        if (moveDirM) {
          const fn = moveDirM[1].toLowerCase();
          const steps = moveDirM[2] ? Math.max(1, Math.min(8, evalNumExpr(moveDirM[2]))) : 1;
          for (let s = 0; s < steps; s++) {
            if (fn.includes("east")) moveStep(1, 0, 0, "MOVE EAST", lineNo);
            else if (fn.includes("west")) moveStep(-1, 0, 2, "MOVE WEST", lineNo);
            else if (fn.includes("north")) moveStep(0, -1, 3, "MOVE NORTH", lineNo);
            else if (fn.includes("south")) moveStep(0, 1, 1, "MOVE SOUTH", lineNo);
            else {
              const [dx, dy] = dirDelta(state.facing);
              moveStep(dx, dy, state.facing, "FORWARD", lineNo);
            }
          }
          continue;
        }

        // Turns
        if (/^rover\.(turn_left|turnLeft|left)\s*\(\s*\)$/.test(raw)) {
          const prevFacing = state.facing;
          state.facing = (state.facing + 3) % 4;
          pushFrame({
            prevFacing,
            action: "TURN LEFT",
            status: "MOVING",
            telemetry: "Rotated 90 deg counter-clockwise.",
            lineNo,
          });
          continue;
        }
        if (/^rover\.(turn_right|turnRight|right)\s*\(\s*\)$/.test(raw)) {
          const prevFacing = state.facing;
          state.facing = (state.facing + 1) % 4;
          pushFrame({
            prevFacing,
            action: "TURN RIGHT",
            status: "MOVING",
            telemetry: "Rotated 90 deg clockwise.",
            lineNo,
          });
          continue;
        }

        // Explicit rover.scan()
        const scanCallM = raw.match(/^rover\.scan\s*\(\s*(?:['"](\w+)['"])?\s*\)$/);
        if (scanCallM) {
          const dirOpt = scanCallM[1] ? facingFromName(scanCallM[1]) : null;
          performScan(dirOpt, lineNo, true);
          continue;
        }

        // rover.collect()
        if (/^rover\.collect\s*\(\s*\)$/.test(raw)) {
          if (state.x === CRYSTAL_POS[0] && state.y === CRYSTAL_POS[1] && !state.crystalCollected) {
            state.crystalCollected = true;
            pushFrame({
              action: "COLLECT",
              status: "COLLECTED",
              telemetry: "Energy Crystal absorbed (+100% Rover Core Boost)!",
              particlesBurst: true,
              lineNo,
            });
          } else {
            pushFrame({
              action: "COLLECT",
              status: "IDLE",
              telemetry: `No crystal on tile [${state.x}, ${state.y}].`,
              lineNo,
            });
          }
        }
      }
    }

    runNodes(parsed.nodes);

    const beaconReached =
      state.collisions === 0 &&
      state.x === BEACON_POS[0] &&
      state.y === BEACON_POS[1];
    const hasActions = frames.length > 1;
    const hazardSafe = hasActions && state.collisions === 0;

    return {
      frames,
      checks: {
        loopDetected,
        hazardSafe,
        scanUsed: state.scanUsed,
        beaconReached,
        crystalCollected: state.crystalCollected,
        collisions: state.collisions,
        stepsTaken: frames.length - 1,
      },
    };
  }

  // ==========================================================================
  // 2.5D TACTILE MARS SECTOR 7G RENDERER (LIGHT + DARK MODE)
  // ==========================================================================
  function getPalette(dark) {
    if (dark) {
      return {
        bgTop: "#060c18",
        bgBottom: "#0c172b",
        gridDot: "rgba(56, 189, 248, 0.14)",
        tileTop: "#13203b",
        tileAlt: "#162646",
        tileBorder: "#243b64",
        tileDepth: "#080f1d",
        coordText: "rgba(148, 163, 184, 0.55)",
        trailGlow: "rgba(52, 211, 153, 0.45)",
        trailCore: "#34d399",
        craterRim: "#b45309",
        craterBowl: "#070b14",
        craterWarn: "#f87171",
        crystalGlow: "rgba(34, 211, 238, 0.45)",
        crystalMain: "#22d3ee",
        crystalHighlight: "#cffafe",
        beaconGlow: "rgba(16, 185, 129, 0.5)",
        beaconCore: "#34d399",
        roverBody: "#e2e8f0",
        roverTrim: "#334155",
        roverGold: "#fbbf24",
        roverSolar: "#0284c7",
        roverSolarLine: "#7dd3fc",
        roverWheel: "#0f172a",
        lidarFill: "rgba(34, 211, 238, 0.22)",
        lidarStroke: "rgba(34, 211, 238, 0.72)",
        hudBg: "rgba(15, 23, 42, 0.78)",
        hudBorder: "rgba(51, 65, 85, 0.85)",
        hudText: "#e2e8f0",
      };
    }
    return {
      bgTop: "#f8f9ff",
      bgBottom: "#e2edff",
      gridDot: "rgba(2, 132, 199, 0.14)",
      tileTop: "#ffffff",
      tileAlt: "#f1f5f9",
      tileBorder: "#cbd5e1",
      tileDepth: "#94a3b8",
      coordText: "rgba(71, 85, 105, 0.65)",
      trailGlow: "rgba(16, 185, 129, 0.32)",
      trailCore: "#059669",
      craterRim: "#d97706",
      craterBowl: "#78350f",
      craterWarn: "#dc2626",
      crystalGlow: "rgba(14, 165, 233, 0.35)",
      crystalMain: "#0ea5e9",
      crystalHighlight: "#e0f2fe",
      beaconGlow: "rgba(16, 185, 129, 0.36)",
      beaconCore: "#10b981",
      roverBody: "#1e293b",
      roverTrim: "#475569",
      roverGold: "#f59e0b",
      roverSolar: "#0369a1",
      roverSolarLine: "#38bdf8",
      roverWheel: "#0f172a",
      lidarFill: "rgba(16, 185, 129, 0.22)",
      lidarStroke: "rgba(5, 150, 105, 0.75)",
      hudBg: "rgba(255, 255, 255, 0.88)",
      hudBorder: "rgba(203, 213, 225, 0.9)",
      hudText: "#0b1c30",
    };
  }

  function drawRoundedRect(ctx, x, y, w, h, r) {
    const rad = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + rad, y);
    ctx.arcTo(x + w, y, x + w, y + h, rad);
    ctx.arcTo(x + w, y + h, x, y + h, rad);
    ctx.arcTo(x, y + h, x, y, rad);
    ctx.arcTo(x, y, x + w, y, rad);
    ctx.closePath();
  }

  function renderMarsScene(ctx, width, height, viewState, timeSec, pal) {
    // 1. Backdrop gradient + subtle coordinate dot matrix
    const bgGrad = ctx.createLinearGradient(0, 0, 0, height);
    bgGrad.addColorStop(0, pal.bgTop);
    bgGrad.addColorStop(1, pal.bgBottom);
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, width, height);

    ctx.fillStyle = pal.gridDot;
    for (let gx = 18; gx < width; gx += 26) {
      for (let gy = 18; gy < height; gy += 26) {
        ctx.beginPath();
        ctx.arc(gx, gy, 1.1, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    // Compute board layout centered cleanly
    const padX = Math.max(24, width * 0.065);
    const padTop = Math.max(46, height * 0.14);
    const padBottom = Math.max(26, height * 0.08);
    const availW = width - padX * 2;
    const availH = height - padTop - padBottom;
    const gap = Math.max(6, Math.min(12, availW * 0.018));
    const tileSize = Math.floor(
      Math.min(
        (availW - gap * (GRID_COLS - 1)) / GRID_COLS,
        (availH - gap * (GRID_ROWS - 1)) / GRID_ROWS
      )
    );
    const boardW = tileSize * GRID_COLS + gap * (GRID_COLS - 1);
    const boardH = tileSize * GRID_ROWS + gap * (GRID_ROWS - 1);
    const originX = Math.round((width - boardW) / 2);
    const originY = Math.round(padTop + (availH - boardH) / 2);

    function tileCenter(gx, gy) {
      return {
        cx: originX + gx * (tileSize + gap) + tileSize / 2,
        cy: originY + gy * (tileSize + gap) + tileSize / 2,
        x: originX + gx * (tileSize + gap),
        y: originY + gy * (tileSize + gap),
      };
    }

    // 2. Render 5x4 Beveled Tactile Tiles
    const depth = Math.max(4, Math.round(tileSize * 0.08));
    for (let ry = 0; ry < GRID_ROWS; ry++) {
      for (let rx = 0; rx < GRID_COLS; rx++) {
        const tc = tileCenter(rx, ry);
        // 3D beveled shadow lip
        drawRoundedRect(ctx, tc.x, tc.y + depth, tileSize, tileSize, 12);
        ctx.fillStyle = pal.tileDepth;
        ctx.fill();

        // Tile top face
        drawRoundedRect(ctx, tc.x, tc.y, tileSize, tileSize, 12);
        ctx.fillStyle = (rx + ry) % 2 === 0 ? pal.tileTop : pal.tileAlt;
        ctx.fill();
        ctx.lineWidth = 1.5;
        ctx.strokeStyle = pal.tileBorder;
        ctx.stroke();

        // Subtle Martian pebble texture & coordinate micro-label
        ctx.fillStyle = pal.coordText;
        ctx.font = `600 ${Math.max(9, Math.round(tileSize * 0.14))}px "JetBrains Mono", monospace`;
        ctx.textAlign = "left";
        ctx.textBaseline = "top";
        ctx.fillText(`${rx},${ry}`, tc.x + 7, tc.y + 6);
      }
    }

    // 3. Render 3D-Shaded Beveled Craters ([1,1], [2,0], [3,2])
    for (let i = 0; i < CRATERS.length; i++) {
      const [cxGrid, cyGrid] = CRATERS[i];
      const tc = tileCenter(cxGrid, cyGrid);
      const rOuter = tileSize * 0.36;

      ctx.save();
      // Outer rocky rim
      ctx.beginPath();
      ctx.ellipse(tc.cx, tc.cy + 2, rOuter, rOuter * 0.82, 0, 0, Math.PI * 2);
      ctx.fillStyle = pal.craterRim;
      ctx.fill();

      // Inner shaded bowl
      const bowlGrad = ctx.createRadialGradient(
        tc.cx - rOuter * 0.22,
        tc.cy - rOuter * 0.15,
        rOuter * 0.1,
        tc.cx,
        tc.cy + 3,
        rOuter * 0.85
      );
      bowlGrad.addColorStop(0, pal.craterBowl);
      bowlGrad.addColorStop(1, pal.craterRim);
      ctx.beginPath();
      ctx.ellipse(tc.cx, tc.cy + 3, rOuter * 0.78, rOuter * 0.62, 0, 0, Math.PI * 2);
      ctx.fillStyle = bowlGrad;
      ctx.fill();

      // Dashed hazard ring
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.ellipse(tc.cx, tc.cy + 2, rOuter * 1.04, rOuter * 0.86, 0, 0, Math.PI * 2);
      ctx.strokeStyle = pal.craterWarn;
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();
    }

    // 4. Render Glowing Trail Path
    if (viewState.trail && viewState.trail.length > 1) {
      ctx.save();
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath();
      for (let tIdx = 0; tIdx < viewState.trail.length; tIdx++) {
        const pt = tileCenter(viewState.trail[tIdx][0], viewState.trail[tIdx][1]);
        if (tIdx === 0) ctx.moveTo(pt.cx, pt.cy);
        else ctx.lineTo(pt.cx, pt.cy);
      }
      ctx.strokeStyle = pal.trailGlow;
      ctx.lineWidth = Math.max(8, tileSize * 0.18);
      ctx.stroke();

      ctx.strokeStyle = pal.trailCore;
      ctx.lineWidth = Math.max(3, tileSize * 0.065);
      ctx.stroke();
      ctx.restore();
    }

    // 5. Render Glowing Cyan Energy Crystal at [2, 2] (unless collected)
    if (!viewState.crystalCollected) {
      const tc = tileCenter(CRYSTAL_POS[0], CRYSTAL_POS[1]);
      const bob = Math.sin(timeSec * 3.4) * 4;
      const pulse = 0.85 + Math.sin(timeSec * 4) * 0.15;

      ctx.save();
      const aura = ctx.createRadialGradient(tc.cx, tc.cy + bob, 2, tc.cx, tc.cy + bob, tileSize * 0.42);
      aura.addColorStop(0, pal.crystalGlow);
      aura.addColorStop(1, "rgba(34, 211, 238, 0)");
      ctx.fillStyle = aura;
      ctx.beginPath();
      ctx.arc(tc.cx, tc.cy + bob, tileSize * 0.42, 0, Math.PI * 2);
      ctx.fill();

      const cRad = tileSize * 0.24 * pulse;
      ctx.translate(tc.cx, tc.cy + bob);
      // Left facet
      ctx.beginPath();
      ctx.moveTo(0, -cRad);
      ctx.lineTo(-cRad * 0.68, 0);
      ctx.lineTo(0, cRad);
      ctx.closePath();
      ctx.fillStyle = pal.crystalHighlight;
      ctx.fill();
      // Right facet
      ctx.beginPath();
      ctx.moveTo(0, -cRad);
      ctx.lineTo(cRad * 0.68, 0);
      ctx.lineTo(0, cRad);
      ctx.closePath();
      ctx.fillStyle = pal.crystalMain;
      ctx.fill();
      ctx.restore();
    }

    // 6. Render Glowing Emerald Finish Beacon at [4, 2]
    {
      const tc = tileCenter(BEACON_POS[0], BEACON_POS[1]);
      const ringPulse = (timeSec * 0.9) % 1;

      ctx.save();
      // Expanding radar ring
      ctx.beginPath();
      ctx.arc(tc.cx, tc.cy, tileSize * (0.2 + ringPulse * 0.25), 0, Math.PI * 2);
      ctx.strokeStyle = pal.beaconCore;
      ctx.globalAlpha = Math.max(0, 0.75 * (1 - ringPulse));
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.globalAlpha = 1;

      // Beacon pad glow
      const bGrad = ctx.createRadialGradient(tc.cx, tc.cy, 2, tc.cx, tc.cy, tileSize * 0.44);
      bGrad.addColorStop(0, pal.beaconGlow);
      bGrad.addColorStop(1, "rgba(16, 185, 129, 0)");
      ctx.fillStyle = bGrad;
      ctx.beginPath();
      ctx.arc(tc.cx, tc.cy, tileSize * 0.44, 0, Math.PI * 2);
      ctx.fill();

      // Hexagonal landing pad
      const padR = tileSize * 0.26;
      ctx.beginPath();
      for (let h = 0; h < 6; h++) {
        const ang = (Math.PI / 3) * h - Math.PI / 6;
        const hx = tc.cx + Math.cos(ang) * padR;
        const hy = tc.cy + Math.sin(ang) * padR;
        if (h === 0) ctx.moveTo(hx, hy);
        else ctx.lineTo(hx, hy);
      }
      ctx.closePath();
      ctx.fillStyle = pal.beaconCore;
      ctx.fill();
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 1.5;
      ctx.stroke();

      // Core energy spire
      ctx.beginPath();
      ctx.arc(tc.cx, tc.cy, padR * 0.36, 0, Math.PI * 2);
      ctx.fillStyle = "#ffffff";
      ctx.fill();
      ctx.restore();
    }

    // 7. Highlight Scan Target Tile if scanning
    if (viewState.scanTarget && inBounds(viewState.scanTarget[0], viewState.scanTarget[1])) {
      const st = tileCenter(viewState.scanTarget[0], viewState.scanTarget[1]);
      ctx.save();
      drawRoundedRect(ctx, st.x + 2, st.y + 2, tileSize - 4, tileSize - 4, 10);
      ctx.strokeStyle = viewState.scanResult === "CRATER" ? pal.craterWarn : pal.crystalMain;
      ctx.lineWidth = 2.5;
      ctx.setLineDash([5, 4]);
      ctx.stroke();
      ctx.restore();
    }

    // 8. Render Multi-Part Mars Rover (6 wheels, solar wings, LiDAR beam)
    {
      const rCx = originX + viewState.renderX * (tileSize + gap) + tileSize / 2;
      const rCy = originY + viewState.renderY * (tileSize + gap) + tileSize / 2;
      const scale = tileSize / 72;

      ctx.save();
      ctx.translate(rCx, rCy);
      ctx.scale(scale, scale);

      // Rotating LiDAR Scanner Cone
      const lidarAngle =
        viewState.status === "SCANNING"
          ? viewState.renderAngle
          : viewState.renderAngle + Math.sin(timeSec * 2.1) * 0.42;
      const lidarSpread = viewState.status === "SCANNING" ? 0.44 : 0.28;
      const lidarLen = viewState.status === "SCANNING" ? 72 : 46;

      ctx.save();
      ctx.rotate(lidarAngle);
      ctx.beginPath();
      ctx.moveTo(8, 0);
      ctx.arc(8, 0, lidarLen, -lidarSpread, lidarSpread);
      ctx.closePath();
      ctx.fillStyle = pal.lidarFill;
      ctx.fill();
      ctx.strokeStyle = pal.lidarStroke;
      ctx.lineWidth = 1.2;
      ctx.stroke();
      ctx.restore();

      // Rover Chassis oriented along renderAngle
      ctx.rotate(viewState.renderAngle);

      // Shadow underneath rover
      ctx.fillStyle = "rgba(0, 0, 0, 0.24)";
      drawRoundedRect(ctx, -20, -17, 42, 36, 9);
      ctx.fill();

      // 6 Rocker-Bogie Wheels (3 top, 3 bottom)
      const wheelXs = [-14, 0, 14];
      ctx.fillStyle = pal.roverWheel;
      for (let w = 0; w < wheelXs.length; w++) {
        drawRoundedRect(ctx, wheelXs[w] - 5, -21, 10, 5, 2);
        ctx.fill();
        drawRoundedRect(ctx, wheelXs[w] - 5, 16, 10, 5, 2);
        ctx.fill();
      }

      // Solar Wings (left/right side panels)
      ctx.fillStyle = pal.roverSolar;
      drawRoundedRect(ctx, -16, -15, 20, 6, 2);
      ctx.fill();
      drawRoundedRect(ctx, -16, 9, 20, 6, 2);
      ctx.fill();
      ctx.strokeStyle = pal.roverSolarLine;
      ctx.lineWidth = 0.9;
      ctx.beginPath();
      ctx.moveTo(-10, -15);
      ctx.lineTo(-10, -9);
      ctx.moveTo(-3, -15);
      ctx.lineTo(-3, -9);
      ctx.moveTo(-10, 9);
      ctx.lineTo(-10, 15);
      ctx.moveTo(-3, 9);
      ctx.lineTo(-3, 15);
      ctx.stroke();

      // Main Brushed Titanium Chassis
      drawRoundedRect(ctx, -17, -11, 34, 22, 6);
      ctx.fillStyle = pal.roverBody;
      ctx.fill();
      ctx.strokeStyle = pal.roverTrim;
      ctx.lineWidth = 1.5;
      ctx.stroke();

      // Gold Foil Thermal Core
      drawRoundedRect(ctx, -11, -7, 13, 14, 3);
      ctx.fillStyle = pal.roverGold;
      ctx.fill();

      // Mast Camera & Headlight Visor (front right)
      drawRoundedRect(ctx, 5, -6, 10, 12, 3);
      ctx.fillStyle = pal.roverTrim;
      ctx.fill();
      ctx.beginPath();
      ctx.arc(13, -3, 2, 0, Math.PI * 2);
      ctx.arc(13, 3, 2, 0, Math.PI * 2);
      ctx.fillStyle = "#34d399";
      ctx.fill();

      ctx.restore();
    }

    // 9. Particle Bursts
    if (viewState.particles && viewState.particles.length) {
      for (let p = 0; p < viewState.particles.length; p++) {
        const pt = viewState.particles[p];
        const pc = tileCenter(pt.gx, pt.gy);
        ctx.save();
        ctx.globalAlpha = Math.max(0, pt.life);
        ctx.fillStyle = pt.color;
        ctx.beginPath();
        ctx.arc(pc.cx + pt.ox, pc.cy + pt.oy, pt.size, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
    }

    // 10. Top Floating Sector HUD Pill
    ctx.save();
    const hudText = `MARS SECTOR 7G • [${Math.round(viewState.renderX)}, ${Math.round(viewState.renderY)}] • ${viewState.actionLabel}`;
    ctx.font = '700 11px "JetBrains Mono", monospace';
    const textW = ctx.measureText(hudText).width;
    const pillW = Math.min(width - 24, textW + 28);
    drawRoundedRect(ctx, 14, 12, pillW, 26, 13);
    ctx.fillStyle = pal.hudBg;
    ctx.fill();
    ctx.strokeStyle = pal.hudBorder;
    ctx.lineWidth = 1;
    ctx.stroke();

    ctx.fillStyle = pal.hudText;
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(hudText, 28, 25);
    ctx.restore();
  }

  // ==========================================================================
  // 1200x630 SHAREABLE "MISSION CLEARED" REPLAY CARD GENERATOR
  // ==========================================================================
  function generateMissionCardCanvas(code, timeline, checks) {
    const card = document.createElement("canvas");
    card.width = 1200;
    card.height = 630;
    const ctx = card.getContext("2d");

    // Rich Obsidian gradient background
    const bg = ctx.createLinearGradient(0, 0, 1200, 630);
    bg.addColorStop(0, "#050b16");
    bg.addColorStop(0.55, "#0b1528");
    bg.addColorStop(1, "#062c22");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, 1200, 630);

    // Subtle dot grid
    ctx.fillStyle = "rgba(52, 211, 153, 0.1)";
    for (let x = 24; x < 1200; x += 28) {
      for (let y = 24; y < 630; y += 28) {
        ctx.beginPath();
        ctx.arc(x, y, 1.2, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    // Outer frame border
    drawRoundedRect(ctx, 20, 20, 1160, 590, 24);
    ctx.strokeStyle = checks.beaconReached ? "rgba(52, 211, 153, 0.5)" : "rgba(56, 189, 248, 0.4)";
    ctx.lineWidth = 2;
    ctx.stroke();

    // Header brand + Mission Badge
    ctx.fillStyle = "#34d399";
    ctx.font = '800 22px "Plus Jakarta Sans", system-ui, sans-serif';
    ctx.fillText("CODEQUEST BD", 52, 68);

    const badgeLabel = checks.beaconReached ? "MISSION CLEARED • MARS SECTOR 7G" : "ROVER TELEMETRY REPLAY • SECTOR 7G";
    drawRoundedRect(ctx, 255, 44, 415, 34, 17);
    ctx.fillStyle = checks.beaconReached ? "rgba(16, 185, 129, 0.2)" : "rgba(56, 189, 248, 0.2)";
    ctx.fill();
    ctx.strokeStyle = checks.beaconReached ? "#34d399" : "#38bdf8";
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.fillStyle = checks.beaconReached ? "#6ffbbe" : "#7dd3fc";
    ctx.font = '700 13px "JetBrains Mono", monospace';
    ctx.fillText(badgeLabel, 275, 66);

    // Left Panel: Student Code Snippet
    drawRoundedRect(ctx, 50, 102, 570, 390, 18);
    ctx.fillStyle = "rgba(9, 15, 29, 0.92)";
    ctx.fill();
    ctx.strokeStyle = "#1e293b";
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = "#94a3b8";
    ctx.font = '700 12px "JetBrains Mono", monospace';
    ctx.fillText("STUDENT SOLUTION • PYTHON / JS", 74, 134);

    const codeLines = String(code || DEFAULT_STARTER_CODE).split(/\r?\n/).slice(0, 12);
    ctx.font = '500 15px "JetBrains Mono", monospace';
    for (let i = 0; i < codeLines.length; i++) {
      const y = 172 + i * 26;
      ctx.fillStyle = "#475569";
      ctx.fillText(String(i + 1).padStart(2, "0"), 74, y);
      ctx.fillStyle = codeLines[i].trim().startsWith("#") || codeLines[i].trim().startsWith("//")
        ? "#64748b"
        : "#e2e8f0";
      ctx.fillText(codeLines[i].slice(0, 52), 112, y);
    }

    // Right Panel: Mini Mars Grid Snapshot
    const mapX = 648;
    const mapY = 102;
    const mapW = 502;
    const mapH = 390;
    drawRoundedRect(ctx, mapX, mapY, mapW, mapH, 18);
    ctx.save();
    ctx.clip();
    const lastFrame = timeline[timeline.length - 1] || timeline[0];
    ctx.translate(mapX, mapY);
    renderMarsScene(
      ctx,
      mapW,
      mapH,
      {
        renderX: lastFrame.x,
        renderY: lastFrame.y,
        renderAngle: lastFrame.facing * (Math.PI / 2),
        crystalCollected: lastFrame.crystalCollected,
        trail: lastFrame.trail,
        scanTarget: lastFrame.scanTarget,
        scanResult: lastFrame.scanResult,
        status: lastFrame.status,
        actionLabel: `${checks.stepsTaken} STEPS`,
        particles: [],
      },
      0.8,
      getPalette(true)
    );
    ctx.restore();

    drawRoundedRect(ctx, mapX, mapY, mapW, mapH, 18);
    ctx.strokeStyle = "#1e3a5f";
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.textAlign = "left";
    ctx.textBaseline = "alphabetic";

    // Bottom AST Checkmark Pills
    const pills = [
      { ok: checks.loopDetected, label: "Loop / Control Flow" },
      { ok: checks.hazardSafe, label: "Zero Collisions" },
      { ok: checks.beaconReached, label: "Beacon Reached" },
      { ok: checks.crystalCollected, label: "Crystal Boost" },
    ];
    let px = 50;
    for (let i = 0; i < pills.length; i++) {
      const p = pills[i];
      const pw = 212;
      drawRoundedRect(ctx, px, 518, pw, 44, 12);
      ctx.fillStyle = p.ok ? "rgba(16, 185, 129, 0.16)" : "rgba(51, 65, 85, 0.35)";
      ctx.fill();
      ctx.strokeStyle = p.ok ? "#34d399" : "#475569";
      ctx.lineWidth = 1.5;
      ctx.stroke();

      ctx.fillStyle = p.ok ? "#6ffbbe" : "#94a3b8";
      ctx.font = '700 14px "Plus Jakarta Sans", system-ui, sans-serif';
      ctx.fillText((p.ok ? "✓  " : "•  ") + p.label, px + 16, 545);
      px += pw + 14;
    }

    // Footer Branding
    ctx.fillStyle = "#cbd5e1";
    ctx.font = '700 15px "JetBrains Mono", monospace';
    ctx.textAlign = "right";
    ctx.fillText("codequest-bd.vercel.app", 1150, 545);
    ctx.textAlign = "left";

    return card;
  }

  // ==========================================================================
  // INSTANCE CONTROLLER
  // ==========================================================================
  function createHeroRoverController(opts) {
    const cfg = Object.assign({}, DEFAULT_IDS, opts || {});
    const canvas = document.getElementById(cfg.canvasId);
    if (!canvas) return null;

    const editor = document.getElementById(cfg.editorId);
    const runBtn = document.getElementById(cfg.runBtnId);
    const resetBtn = document.getElementById(cfg.resetBtnId);
    const shareBtn = document.getElementById(cfg.shareBtnId);
    const scrubber = document.getElementById(cfg.scrubberId);
    const stepLabel = document.getElementById(cfg.stepLabelId);
    const telemetryEl = document.getElementById(cfg.telemetryId);
    const statusEl = document.getElementById(cfg.statusId);
    const checkLoopEl = document.getElementById(cfg.checkLoopId);
    const checkHazardEl = document.getElementById(cfg.checkHazardId);
    const checkBeaconEl = document.getElementById(cfg.checkBeaconId);

    const ctx = canvas.getContext("2d");
    let rafId = null;
    let resizeObs = null;
    let sim = simulateCode(editor && editor.value ? editor.value : DEFAULT_STARTER_CODE);
    let currentFrameIdx = 0;
    let isPlaying = false;
    let animStartMs = 0;
    let particles = [];
    let lastBurstedFrame = -1;

    function spawnParticles(gx, gy, color, count) {
      for (let i = 0; i < count; i++) {
        const ang = (Math.PI * 2 * i) / count + Math.random() * 0.4;
        const speed = 0.6 + Math.random() * 1.8;
        particles.push({
          gx,
          gy,
          ox: 0,
          oy: 0,
          vx: Math.cos(ang) * speed,
          vy: Math.sin(ang) * speed,
          size: 2.2 + Math.random() * 2.5,
          life: 1,
          color,
        });
      }
    }

    function updateCheckEl(el, passed, activeLabel, idleLabel) {
      if (!el) return;
      el.dataset.passed = passed ? "true" : "false";
      el.setAttribute("aria-checked", passed ? "true" : "false");
      if (el.classList) {
        el.classList.toggle("cq-check-pass", Boolean(passed));
        el.classList.toggle("cq-check-pending", !passed);
      }
      const textNode = el.querySelector("[data-check-text]");
      if (textNode) {
        textNode.textContent = passed ? activeLabel : idleLabel;
      }
      const iconNode = el.querySelector("[data-check-icon]");
      if (iconNode) {
        iconNode.textContent = passed ? "check_circle" : "radio_button_unchecked";
      }
    }

    function syncUiToFrame(idx, checksOverride) {
      const frames = sim.frames;
      const clamped = Math.max(0, Math.min(frames.length - 1, idx));
      const frame = frames[clamped];
      const checks = checksOverride || sim.checks;

      if (scrubber) {
        scrubber.min = "0";
        scrubber.max = String(Math.max(0, frames.length - 1));
        scrubber.value = String(clamped);
      }
      if (stepLabel) {
        stepLabel.textContent = `Step ${clamped} / ${Math.max(0, frames.length - 1)}`;
      }
      if (telemetryEl) {
        telemetryEl.textContent = frame.telemetry || "Ready for launch.";
      }
      if (statusEl) {
        if (frame.status === "WON") statusEl.textContent = "MISSION CLEARED ✓";
        else if (frame.status === "COLLISION" || frame.status === "OOB") statusEl.textContent = "HAZARD HIT";
        else if (isPlaying) statusEl.textContent = "EXECUTING";
        else statusEl.textContent = "READY";
      }

      // Live AST/Logic checkmarks: Beacon + Hazard reflect timeline progress when scrubbing
      const reachedAtFrame =
        checks.collisions === 0 &&
        frame.x === BEACON_POS[0] &&
        frame.y === BEACON_POS[1];
      updateCheckEl(
        checkLoopEl,
        checks.loopDetected,
        "Loop / Control Flow Detected",
        "Add a for/while loop"
      );
      updateCheckEl(
        checkHazardEl,
        frames.length > 1 && frame.status !== "COLLISION" && frame.status !== "OOB" && checks.hazardSafe,
        checks.scanUsed ? "Hazard Scan & Zero Collisions" : "Zero Collisions",
        frame.status === "COLLISION" || frame.status === "OOB"
          ? "Crater Collision Detected"
          : "Run code to verify route"
      );
      updateCheckEl(
        checkBeaconEl,
        reachedAtFrame,
        "Emerald Beacon Reached",
        "Reach Beacon [4, 2]"
      );
    }

    function syncCanvasSize() {
      const rect = canvas.getBoundingClientRect();
      const dpr = Math.min(2, global.devicePixelRatio || 1);
      const targetW = Math.max(320, Math.round((rect.width || canvas.width || 560) * dpr));
      const targetH = Math.max(240, Math.round((rect.height || canvas.height || 400) * dpr));
      if (canvas.width !== targetW || canvas.height !== targetH) {
        canvas.width = targetW;
        canvas.height = targetH;
      }
    }

    function renderLoop(now) {
      syncCanvasSize();
      const dpr = Math.min(2, global.devicePixelRatio || 1);
      const cssW = canvas.width / dpr;
      const cssH = canvas.height / dpr;
      const timeSec = now * 0.001;
      const pal = getPalette(isDarkTheme());

      // Advance timeline playback smoothly
      let renderX = START_POS.x;
      let renderY = START_POS.y;
      let renderAngle = START_POS.facing * (Math.PI / 2);
      const frames = sim.frames;

      if (isPlaying && frames.length > 1) {
        const elapsed = now - animStartMs;
        const floatStep = Math.min(frames.length - 1, elapsed / STEP_DURATION_MS);
        const targetIdx = Math.min(frames.length - 1, Math.ceil(floatStep));
        const prevIdx = Math.max(0, targetIdx - 1);
        const segT = targetIdx === prevIdx ? 1 : easeOutQuintic(floatStep - prevIdx);

        const fPrev = frames[prevIdx];
        const fCurr = frames[targetIdx];
        renderX = lerp(fPrev.x, fCurr.x, segT);
        renderY = lerp(fPrev.y, fCurr.y, segT);
        renderAngle = lerpAngle(
          fPrev.facing * (Math.PI / 2),
          fCurr.facing * (Math.PI / 2),
          segT
        );

        if (targetIdx !== currentFrameIdx) {
          currentFrameIdx = targetIdx;
          syncUiToFrame(currentFrameIdx);
        }

        if (fCurr.particlesBurst && lastBurstedFrame !== targetIdx) {
          lastBurstedFrame = targetIdx;
          const burstColor =
            fCurr.status === "COLLISION"
              ? pal.craterWarn
              : fCurr.status === "COLLECTED"
              ? pal.crystalMain
              : pal.beaconCore;
          spawnParticles(fCurr.x, fCurr.y, burstColor, fCurr.status === "WON" ? 26 : 16);
        }

        if (floatStep >= frames.length - 1) {
          isPlaying = false;
          currentFrameIdx = frames.length - 1;
          syncUiToFrame(currentFrameIdx);
          if (typeof cfg.onComplete === "function") {
            cfg.onComplete(sim.checks, frames);
          }
        }
      } else {
        const f = frames[currentFrameIdx] || frames[0];
        renderX = f.x;
        renderY = f.y;
        renderAngle = f.facing * (Math.PI / 2);
      }

      // Update active particles
      for (let i = particles.length - 1; i >= 0; i--) {
        const pt = particles[i];
        pt.ox += pt.vx;
        pt.oy += pt.vy;
        pt.life -= 0.025;
        if (pt.life <= 0) particles.splice(i, 1);
      }

      const activeFrame = frames[currentFrameIdx] || frames[0];
      ctx.save();
      ctx.scale(dpr, dpr);
      renderMarsScene(
        ctx,
        cssW,
        cssH,
        {
          renderX,
          renderY,
          renderAngle,
          crystalCollected: activeFrame.crystalCollected,
          trail: activeFrame.trail,
          scanTarget: activeFrame.scanTarget,
          scanResult: activeFrame.scanResult,
          status: activeFrame.status,
          actionLabel: activeFrame.action,
          particles,
        },
        timeSec,
        pal
      );
      ctx.restore();

      rafId = global.requestAnimationFrame(renderLoop);
    }

    function run(customCode) {
      const code = customCode !== undefined ? customCode : editor ? editor.value : DEFAULT_STARTER_CODE;
      sim = simulateCode(code);
      particles = [];
      lastBurstedFrame = -1;
      currentFrameIdx = 0;

      if (sim.frames.length > 1) {
        isPlaying = true;
        animStartMs = typeof performance !== "undefined" ? performance.now() : Date.now();
        syncUiToFrame(0);
      } else {
        isPlaying = false;
        syncUiToFrame(0);
      }
      return sim;
    }

    function scrubTo(index) {
      isPlaying = false;
      const target = Math.max(0, Math.min(sim.frames.length - 1, Number(index) || 0));
      currentFrameIdx = target;
      syncUiToFrame(target);
      return sim.frames[target];
    }

    function buildIdleState(code) {
      const parsed = parseCodeToAst(code);
      return {
        frames: [
          {
            stepIndex: 0,
            x: START_POS.x,
            y: START_POS.y,
            prevX: START_POS.x,
            prevY: START_POS.y,
            facing: START_POS.facing,
            prevFacing: START_POS.facing,
            action: "INIT",
            telemetry: "Rover armed at Sector [0, 2] facing East.",
            crystalCollected: false,
            status: "IDLE",
            scanTarget: null,
            scanResult: null,
            trail: [[START_POS.x, START_POS.y]],
            particlesBurst: false,
            lineNo: 1,
          },
        ],
        checks: {
          loopDetected: astHasLoop(parsed.nodes),
          hazardSafe: false,
          scanUsed: false,
          beaconReached: false,
          crystalCollected: false,
          collisions: 0,
          stepsTaken: 0,
        },
      };
    }

    function reset() {
      if (editor) editor.value = DEFAULT_STARTER_CODE;
      isPlaying = false;
      particles = [];
      lastBurstedFrame = -1;
      sim = buildIdleState(DEFAULT_STARTER_CODE);
      currentFrameIdx = 0;
      syncUiToFrame(0);
    }

    function exportMissionCard(exportOpts = {}) {
      const code = editor ? editor.value : DEFAULT_STARTER_CODE;
      const currentSim = sim.frames.length > 1 ? sim : simulateCode(code);
      const cardCanvas = generateMissionCardCanvas(code, currentSim.frames, currentSim.checks);
      const dataUrl = cardCanvas.toDataURL("image/png");

      if (exportOpts.download !== false && typeof document !== "undefined") {
        const a = document.createElement("a");
        a.href = dataUrl;
        a.download = exportOpts.filename || "codequest-mars-mission-cleared.png";
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
      }

      return {
        dataUrl,
        width: cardCanvas.width,
        height: cardCanvas.height,
        checks: currentSim.checks,
        steps: currentSim.frames.length - 1,
        missionCleared: currentSim.checks.beaconReached,
      };
    }

    function destroy() {
      if (rafId) global.cancelAnimationFrame(rafId);
      if (resizeObs) resizeObs.disconnect();
    }

    // Bind interactive DOM hooks cleanly
    if (editor && !editor.value.trim()) {
      editor.value = DEFAULT_STARTER_CODE;
    }
    if (runBtn) {
      runBtn.addEventListener("click", () => run());
    }
    if (resetBtn) {
      resetBtn.addEventListener("click", () => reset());
    }
    if (shareBtn) {
      shareBtn.addEventListener("click", () => exportMissionCard());
    }
    if (scrubber) {
      scrubber.addEventListener("input", (e) => scrubTo(e.target.value));
    }
    if (editor) {
      editor.addEventListener("keydown", (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
          e.preventDefault();
          run();
        }
      });
    }

    if (typeof ResizeObserver !== "undefined") {
      resizeObs = new ResizeObserver(() => syncCanvasSize());
      resizeObs.observe(canvas);
    }

    // Initialize in idle state at frame 0 (or auto-run if requested)
    if (cfg.autoRun) {
      run();
    } else {
      sim = buildIdleState(editor ? editor.value : DEFAULT_STARTER_CODE);
      syncUiToFrame(0);
    }

    rafId = global.requestAnimationFrame(renderLoop);

    return {
      run,
      reset,
      scrubTo,
      exportMissionCard,
      destroy,
      getFrames: () => sim.frames.slice(),
      getChecks: () => Object.assign({}, sim.checks),
      play: () => {
        if (sim.frames.length <= 1) return run();
        isPlaying = true;
        animStartMs =
          (typeof performance !== "undefined" ? performance.now() : Date.now()) -
          currentFrameIdx * STEP_DURATION_MS;
      },
      pause: () => {
        isPlaying = false;
      },
    };
  }

  let activeInstance = null;

  function init(opts) {
    if (activeInstance) activeInstance.destroy();
    activeInstance = createHeroRoverController(opts);
    return activeInstance;
  }

  if (typeof document !== "undefined") {
    document.addEventListener("DOMContentLoaded", () => {
      if (!activeInstance && document.getElementById(DEFAULT_IDS.canvasId)) {
        init();
      }
    });
  }

  global.CodeQuestHeroRover = {
    init,
    create: createHeroRoverController,
    simulateCode,
    exportMissionCard: (opts) => (activeInstance ? activeInstance.exportMissionCard(opts) : null),
    run: (code) => (activeInstance ? activeInstance.run(code) : null),
    reset: () => (activeInstance ? activeInstance.reset() : null),
    scrubTo: (idx) => (activeInstance ? activeInstance.scrubTo(idx) : null),
    getInstance: () => activeInstance,
    DEFAULT_STARTER_CODE,
    DEFAULT_IDS,
    GRID: { cols: GRID_COLS, rows: GRID_ROWS, start: START_POS, craters: CRATERS, crystal: CRYSTAL_POS, beacon: BEACON_POS },
  };
})(typeof window !== "undefined" ? window : globalThis);
