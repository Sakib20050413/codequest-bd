// CodeQuest 2D Interactive Game Engines (2026-2027 Hardened Edition):
// - Zero pre-solved starter code across all 18 levels (learners must solve real engineering tasks!)
// - Zero innerHTML Self-XSS in Flexbox Bridge (strict CSS property allowlist via CSSStyleDeclaration)
// - Safe textContent/DOM table rendering in SQL Detective + IntersectionObserver rAF pause in Circuit Defense
(function () {
  "use strict";

  function escapeHtml(str) {
    return String(str == null ? "" : str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  // ============================================================================
  // GAME 3: SIGNAL TOWER DEFENSE 2D (6 ESCALATING WAVES — REAL PUZZLES)
  // ============================================================================
  const TOWER_WAVES = [
    { title: "Wave 1: Perimeter Scouts", objective: "Set target_priority = 'closest' and power = 25 to defend the Core against 5 scout bugs.", count: 5, hp: 40, speed: 1.15, reqMode: "closest", minPower: 20, starter: "# Wave 1: Turret power is too low to stop scouts!\ntarget_priority = 'closest'\npower = 8  # TODO: Increase power to at least 25\n" },
    { title: "Wave 2: Speedster Swarm", objective: "Fast packets incoming! Switch target_priority = 'fastest' and power = 30 to intercept them.", count: 7, hp: 45, speed: 1.55, reqMode: "fastest", minPower: 25, starter: "# Wave 2: Fast bugs slip past 'closest' targeting!\ntarget_priority = 'closest'  # TODO: Change to 'fastest'\npower = 15  # TODO: Boost power to 30\n" },
    { title: "Wave 3: Armored Firewalls", objective: "Heavy bugs have high HP! Set target_priority = 'strongest' with power = 45 to crack their armor.", count: 6, hp: 90, speed: 0.95, reqMode: "strongest", minPower: 40, starter: "# Wave 3: Heavy armor absorbs low-power hits\ntarget_priority = 'closest'  # TODO: Target 'strongest'\npower = 20  # TODO: Increase to 45\n" },
    { title: "Wave 4: Dual-Lane Surge", objective: "Hold both lanes using target_priority = 'closest', power = 50, and fire_rate = 2.", count: 9, hp: 75, speed: 1.35, reqMode: "closest", minPower: 45, starter: "# Wave 4: Dual-lane surge requires higher fire_rate\ntarget_priority = 'closest'\npower = 30\nfire_rate = 1  # TODO: Set fire_rate = 2 and power = 50\n" },
    { title: "Wave 5: Stealth Overload", objective: "Enable emp_pulse = True with target_priority = 'fastest' and power = 60.", count: 10, hp: 95, speed: 1.55, reqMode: "fastest", minPower: 55, starter: "# Wave 5: Enable EMP slow-down + fast targeting\ntarget_priority = 'closest'\npower = 40\nemp_pulse = False  # TODO: Set True, 'fastest', power = 60\n" },
    { title: "Wave 6: Boss Kernel Intrusion", objective: "Defeat the Boss Wave using target_priority = 'strongest', power = 80, fire_rate = 2, emp_pulse = True.", count: 12, hp: 130, speed: 1.35, reqMode: "strongest", minPower: 70, starter: "# Wave 6 BOSS: Combine all defenses!\ntarget_priority = 'closest'\npower = 45\nfire_rate = 1\nemp_pulse = False\n" }
  ];

  window.initCircuitDefense2D = function (opts) {
    const mount = document.getElementById(opts.mountId);
    const editor = document.getElementById(opts.editorId);
    const outEl = document.getElementById(opts.outputId);
    const levelSelect = document.getElementById(opts.levelSelectId);
    const titleEl = document.getElementById(opts.levelTitleId);
    const objEl = document.getElementById(opts.objectiveId);
    const stepEl = document.getElementById(opts.stepCounterId);
    if (!mount) return;

    const canvas = document.createElement("canvas");
    canvas.width = 680;
    canvas.height = 400;
    canvas.className = "w-full h-full object-contain rounded-lg bg-[#070709] border border-[#24242D]";
    mount.innerHTML = "";
    mount.appendChild(canvas);
    const ctx = canvas.getContext("2d");

    let waveIdx = 0;
    let enemies = [];
    let beams = [];
    let sparks = [];
    let coreHp = 100;
    let active = false;
    let cfg = { priority: "closest", power: 10, fireRate: 1, emp: false };
    let tick = 0;

    function loadWave(idx) {
      waveIdx = idx;
      active = false;
      enemies = [];
      beams = [];
      sparks = [];
      coreHp = 100;
      const w = TOWER_WAVES[idx];
      if (titleEl) titleEl.textContent = w.title;
      if (objEl) objEl.textContent = w.objective;
      if (stepEl) stepEl.textContent = `Wave ${idx + 1} / ${TOWER_WAVES.length}`;
      if (editor) editor.value = w.starter;
      if (outEl) outEl.textContent = `Update the targeting parameters per the # TODO comments, then click Run & Verify.`;
    }

    if (levelSelect) {
      levelSelect.innerHTML = TOWER_WAVES.map((w, i) => `<option value="${i}">${escapeHtml(w.title)}</option>`).join("");
      levelSelect.addEventListener("change", () => loadWave(parseInt(levelSelect.value, 10) || 0));
    }

    function startWave() {
      const code = editor ? editor.value : "";
      const mPrio = code.match(/target_priority\s*=\s*['"](closest|fastest|strongest)['"]/i);
      const mPow = code.match(/power\s*=\s*(\d+)/i);
      const mRate = code.match(/fire_rate\s*=\s*(\d+)/i);
      const mEmp = /emp_pulse\s*=\s*(True|true|1)/i.test(code);

      cfg = {
        priority: mPrio ? mPrio[1].toLowerCase() : "closest",
        power: mPow ? Math.min(120, Math.max(5, parseInt(mPow[1], 10))) : 10,
        fireRate: mRate ? Math.min(3, Math.max(1, parseInt(mRate[1], 10))) : 1,
        emp: mEmp
      };

      const w = TOWER_WAVES[waveIdx];
      coreHp = 100;
      enemies = [];
      beams = [];
      sparks = [];
      for (let i = 0; i < w.count; i++) {
        enemies.push({
          x: -30 - i * 58,
          y: i % 2 === 0 ? 130 : 270,
          hp: w.hp + (i === w.count - 1 ? 35 : 0),
          maxHp: w.hp + (i === w.count - 1 ? 35 : 0),
          speed: w.speed * (i % 3 === 0 ? 1.25 : 0.95),
          alive: true
        });
      }
      active = true;
      if (outEl) outEl.textContent = `Engaging ${w.title} [priority=${cfg.priority}, power=${cfg.power}, EMP=${cfg.emp}]...`;
    }

    const runBtn = document.getElementById(opts.runBtnId);
    const resetBtn = document.getElementById(opts.resetBtnId);
    const nextBtn = document.getElementById(opts.nextLevelBtnId);
    if (runBtn) runBtn.addEventListener("click", startWave);
    if (resetBtn) resetBtn.addEventListener("click", () => loadWave(waveIdx));
    if (nextBtn) nextBtn.addEventListener("click", () => {
      const nxt = (waveIdx + 1) % TOWER_WAVES.length;
      if (levelSelect) levelSelect.value = String(nxt);
      loadWave(nxt);
    });

    let visible = true;
    if (window.IntersectionObserver) {
      const io = new IntersectionObserver((e) => { visible = e[0].isIntersecting; }, { threshold: 0.02 });
      io.observe(mount);
    }

    function frame() {
      requestAnimationFrame(frame);
      if (!visible) return;
      tick++;
      ctx.fillStyle = "#070709";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      ctx.strokeStyle = "rgba(255, 92, 40, 0.08)";
      ctx.lineWidth = 1;
      for (let gx = 0; gx < canvas.width; gx += 40) {
        ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, canvas.height); ctx.stroke();
      }
      for (let gy = 0; gy < canvas.height; gy += 40) {
        ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(canvas.width, gy); ctx.stroke();
      }

      ctx.strokeStyle = "rgba(255, 92, 40, 0.22)";
      ctx.lineWidth = 18;
      ctx.beginPath(); ctx.moveTo(0, 130); ctx.lineTo(590, 200); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, 270); ctx.lineTo(590, 200); ctx.stroke();

      const pulse = 30 + Math.sin(tick * 0.08) * 3;
      const grad = ctx.createRadialGradient(600, 200, 6, 600, 200, pulse + 16);
      grad.addColorStop(0, "#FFB088");
      grad.addColorStop(0.55, "#FF5C28");
      grad.addColorStop(1, "rgba(255, 92, 40, 0)");
      ctx.fillStyle = grad;
      ctx.beginPath(); ctx.arc(600, 200, pulse + 16, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#070709";
      ctx.font = "bold 12px monospace";
      ctx.textAlign = "center";
      ctx.fillText(`CORE ${coreHp}%`, 600, 204);

      const turrets = [{ x: 340, y: 76 }, { x: 340, y: 324 }];
      turrets.forEach((tr) => {
        ctx.fillStyle = "#14141A";
        ctx.beginPath(); ctx.arc(tr.x, tr.y, 20, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = "#FF5C28";
        ctx.lineWidth = 3;
        ctx.stroke();
        ctx.fillStyle = "#EDEBE6";
        ctx.beginPath(); ctx.arc(tr.x, tr.y, 6, 0, Math.PI * 2); ctx.fill();
      });

      if (active) {
        const alive = enemies.filter((e) => e.alive);
        alive.forEach((e) => {
          const slow = cfg.emp ? 0.72 : 1.0;
          e.x += e.speed * slow;
          e.y += (200 - e.y) * 0.004;
          if (e.x >= 575) {
            e.alive = false;
            coreHp = Math.max(0, coreHp - 25);
            if (window.CQSound) window.CQSound.error();
          }
        });

        const interval = cfg.fireRate >= 2 ? 18 : 28;
        if (tick % interval === 0 && alive.length) {
          const inRange = alive.filter((e) => e.x > 20);
          if (inRange.length) {
            let target = inRange[0];
            if (cfg.priority === "closest") target = inRange.reduce((a, b) => (a.x > b.x ? a : b));
            else if (cfg.priority === "fastest") target = inRange.reduce((a, b) => (a.speed > b.speed ? a : b));
            else if (cfg.priority === "strongest") target = inRange.reduce((a, b) => (a.hp > b.hp ? a : b));

            const tr = target.y < 200 ? turrets[0] : turrets[1];
            target.hp -= cfg.power;
            beams.push({ x1: tr.x, y1: tr.y, x2: target.x, y2: target.y, life: 10 });
            if (window.CQSound) window.CQSound.laser();
            if (target.hp <= 0) {
              target.alive = false;
              for (let s = 0; s < 10; s++) {
                sparks.push({ x: target.x, y: target.y, vx: (Math.random() - 0.5) * 5, vy: (Math.random() - 0.5) * 5, life: 18 });
              }
            }
          }
        }

        if (enemies.every((e) => !e.alive)) {
          active = false;
          const w = TOWER_WAVES[waveIdx];
          if (coreHp > 0 && cfg.priority === w.reqMode && cfg.power >= w.minPower) {
            if (window.CQSound) window.CQSound.win();
            if (outEl) outEl.textContent = `WAVE CLEARED! Core integrity ${coreHp}%. Algorithm verified!`;
            if (opts.onWin) opts.onWin(waveIdx, TOWER_WAVES.length);
          } else {
            if (outEl) outEl.textContent = `Defense suboptimal (Core ${coreHp}%). Match objective priority='${w.reqMode}' & power>=${w.minPower}.`;
          }
        }
      }

      enemies.filter((e) => e.alive && e.x > -20).forEach((e) => {
        ctx.fillStyle = "#FBBF24";
        ctx.beginPath(); ctx.arc(e.x, e.y, 13, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = "#FEF3C7"; ctx.lineWidth = 2; ctx.stroke();
        ctx.fillStyle = "#181F2F";
        ctx.fillRect(e.x - 16, e.y - 22, 32, 5);
        ctx.fillStyle = "#34D399";
        ctx.fillRect(e.x - 16, e.y - 22, 32 * Math.max(0, e.hp / e.maxHp), 5);
      });

      beams = beams.filter((b) => b.life > 0);
      beams.forEach((b) => {
        ctx.strokeStyle = `rgba(255, 92, 40, ${b.life / 10})`;
        ctx.lineWidth = 3.5;
        ctx.beginPath(); ctx.moveTo(b.x1, b.y1); ctx.lineTo(b.x2, b.y2); ctx.stroke();
        b.life--;
      });

      sparks = sparks.filter((s) => s.life > 0);
      sparks.forEach((s) => {
        ctx.fillStyle = `rgba(251, 191, 36, ${s.life / 18})`;
        ctx.beginPath(); ctx.arc(s.x, s.y, 3, 0, Math.PI * 2); ctx.fill();
        s.x += s.vx; s.y += s.vy; s.life--;
      });
    }

    loadWave(0);
    frame();
  };

  // ============================================================================
  // GAME 4: FLEXBOX & GRID BRIDGE ARCHITECT (6 LEVELS — XSS-SAFE + REAL PUZZLES)
  // ============================================================================
  const ALLOWED_CSS_PROPS = new Set([
    "display", "flex-direction", "justify-content", "align-items", "align-content",
    "flex-wrap", "gap", "row-gap", "column-gap", "grid-template-columns",
    "grid-template-rows", "place-items", "place-content"
  ]);

  function applySafeCss(el, cssText) {
    const match = (cssText || "").match(/\{([\s\S]*)\}/);
    const body = match ? match[1] : (cssText || "");
    body.split(";").forEach((decl) => {
      const idx = decl.indexOf(":");
      if (idx === -1) return;
      const prop = decl.slice(0, idx).trim().toLowerCase();
      const val = decl.slice(idx + 1).trim();
      if (!ALLOWED_CSS_PROPS.has(prop)) return;
      if (/[<>;"'\\]|url\s*\(|expression\s*\(|javascript:/i.test(val)) return;
      el.style.setProperty(prop, val);
    });
  }

  const FLEX_LEVELS = [
    { title: "Level 1: Center the Crossing", objective: "Align the signal-orange bridge platform horizontally to the center using justify-content: center.", targetStyle: "justify-content: center; align-items: center;", check: (s) => /justify-content\s*:\s*center/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  /* TODO: Center horizontally with justify-content */\n  align-items: center;\n}" },
    { title: "Level 2: Anchor to East Pier", objective: "Push the bridge platform to the far right pier using justify-content: flex-end.", targetStyle: "justify-content: flex-end; align-items: center;", check: (s) => /justify-content\s*:\s*(flex-end|end)/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  justify-content: flex-start;\n  align-items: center;\n}" },
    { title: "Level 3: Twin Span Distribution", objective: "Spread two floating bridge pads evenly to opposite edges using justify-content: space-between.", targetStyle: "justify-content: space-between; align-items: center;", pads: 2, check: (s) => /justify-content\s*:\s*space-between/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  /* TODO: Distribute pads with space-between */\n  align-items: center;\n}" },
    { title: "Level 4: South Canyon Drop", objective: "Align the bridge to the bottom-center of the canyon using align-items: flex-end.", targetStyle: "justify-content: center; align-items: flex-end;", check: (s) => /align-items\s*:\s*(flex-end|end)/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  justify-content: center;\n  align-items: flex-start;\n}" },
    { title: "Level 5: Vertical Elevator Column", objective: "Stack 3 bridge plates vertically down the center using flex-direction: column.", targetStyle: "flex-direction: column; justify-content: space-around; align-items: center;", pads: 3, check: (s) => /flex-direction\s*:\s*column/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  flex-direction: row;\n  justify-content: space-around;\n  align-items: center;\n}" },
    { title: "Level 6: 3-Column CSS Grid Bridge", objective: "Switch to CSS Grid with 3 equal columns: display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;", targetStyle: "display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; align-items: center;", pads: 3, check: (s) => /display\s*:\s*grid/i.test(s) && /grid-template-columns/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  /* TODO: Convert to 3-column CSS Grid */\n  align-items: center;\n}" }
  ];

  window.initFlexboxBridge2D = function (opts) {
    const mount = document.getElementById(opts.mountId);
    const editor = document.getElementById(opts.editorId);
    const outEl = document.getElementById(opts.outputId);
    const levelSelect = document.getElementById(opts.levelSelectId);
    const titleEl = document.getElementById(opts.levelTitleId);
    const objEl = document.getElementById(opts.objectiveId);
    const stepEl = document.getElementById(opts.stepCounterId);
    if (!mount) return;

    let idx = 0;

    function renderStage(levelIdx, userCss) {
      const lvl = FLEX_LEVELS[levelIdx];
      const pads = lvl.pads || 1;
      const padHtml = Array.from({ length: pads }, (_, i) => `
        <div class="w-24 h-16 rounded-lg bg-gradient-to-br from-[#FF5C28] to-[#C83B12] border border-[#FF9470] shadow-lg flex flex-col items-center justify-center text-[#070709] font-mono text-xs font-extrabold transition-all duration-300">
          <span class="material-symbols-outlined text-[20px]">directions_run</span>
          <span>PAD ${i + 1}</span>
        </div>
      `).join("");

      const targetHtml = Array.from({ length: pads }, () => `
        <div class="w-24 h-16 rounded-lg border-2 border-dashed border-[#F59E0B] bg-[#F59E0B]/12 flex items-center justify-center text-[#F59E0B] font-mono text-[10px] font-bold">
          TARGET
        </div>
      `).join("");

      mount.innerHTML = `
        <div class="relative w-full h-full min-h-[380px] rounded-lg overflow-hidden bg-[#0B0B0F] border border-[#24242D] p-6">
          <div class="absolute inset-0 opacity-20 pointer-events-none" style="background-image: radial-gradient(#FF5C28 1px, transparent 1px); background-size: 22px 22px;"></div>
          <div id="cq-flex-target-layer" class="absolute inset-6 flex pointer-events-none">${targetHtml}</div>
          <div id="cq-flex-user-layer" class="relative z-10 w-full h-full min-h-[330px] flex">${padHtml}</div>
        </div>
      `;
      const targetLayer = mount.querySelector("#cq-flex-target-layer");
      const userLayer = mount.querySelector("#cq-flex-user-layer");
      if (targetLayer) applySafeCss(targetLayer, lvl.targetStyle);
      if (userLayer) applySafeCss(userLayer, userCss || lvl.starter);
    }

    function loadLevel(i) {
      idx = i;
      const lvl = FLEX_LEVELS[i];
      if (titleEl) titleEl.textContent = lvl.title;
      if (objEl) objEl.textContent = lvl.objective;
      if (stepEl) stepEl.textContent = `Level ${i + 1} / ${FLEX_LEVELS.length}`;
      if (editor) editor.value = lvl.starter;
      renderStage(i, lvl.starter);
      if (outEl) outEl.textContent = "Edit CSS rules in real time and click Run & Verify.";
    }

    if (levelSelect) {
      levelSelect.innerHTML = FLEX_LEVELS.map((l, i) => `<option value="${i}">${escapeHtml(l.title)}</option>`).join("");
      levelSelect.addEventListener("change", () => loadLevel(parseInt(levelSelect.value, 10) || 0));
    }

    if (editor) {
      editor.addEventListener("input", () => renderStage(idx, editor.value));
    }

    const runBtn = document.getElementById(opts.runBtnId);
    const resetBtn = document.getElementById(opts.resetBtnId);
    const nextBtn = document.getElementById(opts.nextLevelBtnId);
    if (runBtn) {
      runBtn.addEventListener("click", () => {
        const css = editor ? editor.value : "";
        renderStage(idx, css);
        if (FLEX_LEVELS[idx].check(css)) {
          if (window.CQSound) window.CQSound.win();
          if (outEl) outEl.textContent = "BRIDGE LOCKED! Explorer crossed safely!";
          if (opts.onWin) opts.onWin(idx, FLEX_LEVELS.length);
        } else {
          if (window.CQSound) window.CQSound.error();
          if (outEl) outEl.textContent = "Bridge misaligned! Follow the objective CSS rule and retry.";
        }
      });
    }
    if (resetBtn) resetBtn.addEventListener("click", () => loadLevel(idx));
    if (nextBtn) nextBtn.addEventListener("click", () => {
      const nxt = (idx + 1) % FLEX_LEVELS.length;
      if (levelSelect) levelSelect.value = String(nxt);
      loadLevel(nxt);
    });

    loadLevel(0);
  };

  // ============================================================================
  // GAME 5: SQL CRIME SCENE DETECTIVE (6 REAL SQLITE CASES — REAL PUZZLES)
  // ============================================================================
  const SQL_CASES = [
    { title: "Case 1: Inspect the Vault Logs", objective: "Retrieve all rows from the access_logs table to inspect who entered the facility.", starter: "-- Case 1: Select all columns from access_logs\nSELECT *\nFROM ;\n", verify: (rows) => rows.length >= 5 },
    { title: "Case 2: Late-Night Intrusion", objective: "Filter access_logs where cleared = 0 and room = 'Server Vault'.", starter: "-- Case 2: Add a WHERE clause for cleared = 0 AND room = 'Server Vault'\nSELECT badge_code, suspect_name, entry_hour, action\nFROM access_logs\nWHERE cleared = 1;\n", verify: (rows) => rows.length === 2 && rows.every((r) => String(r.suspect_name || "").length > 0) },
    { title: "Case 3: Highest Risk Evidence", objective: "Find evidence_items with risk_score > 85 ordered by risk_score DESC.", starter: "-- Case 3: Filter risk_score > 85 and sort descending\nSELECT badge_code, item_name, risk_score, zone\nFROM evidence_items\n-- TODO: Add WHERE and ORDER BY risk_score DESC\n;", verify: (rows) => rows.length === 2 && Number(rows[0].risk_score) === 98 },
    { title: "Case 4: Cross-Check Suspect & Evidence (INNER JOIN)", objective: "INNER JOIN access_logs and evidence_items on badge_code where risk_score >= 90.", starter: "-- Case 4: Join access_logs (a) with evidence_items (e) on badge_code\nSELECT a.suspect_name, a.room, e.item_name, e.risk_score\nFROM access_logs a\n-- TODO: Add INNER JOIN evidence_items e ON ... WHERE e.risk_score >= 90\n;", verify: (rows) => rows.length >= 2 && rows.some((r) => String(r.suspect_name).includes("Kamrul")) },
    { title: "Case 5: Count Suspicious Events per Badge", objective: "Use GROUP BY badge_code to count unauthorized events (cleared = 0), ordered by incidents DESC.", starter: "-- Case 5: Count incidents per badge_code where cleared = 0\nSELECT badge_code, COUNT(*) AS incidents\nFROM access_logs\nWHERE cleared = 0\n-- TODO: GROUP BY badge_code ORDER BY incidents DESC\n;", verify: (rows) => rows.length >= 2 && Number(rows[0].incidents) >= 2 },
    { title: "Case 6: Final Arrest Warrant", objective: "Identify the single prime suspect badge_code with highest SUM(risk_score) across evidence_items (LIMIT 1).", starter: "-- Case 6: Find the top 1 suspect by SUM(risk_score)\nSELECT badge_code, SUM(risk_score) AS total_risk\nFROM evidence_items\n-- TODO: GROUP BY, ORDER BY total_risk DESC, LIMIT 1\n;", verify: (rows) => rows.length === 1 && rows[0].badge_code === "B-315" }
  ];

  window.initSqlDetective = function (opts) {
    const mount = document.getElementById(opts.mountId);
    const editor = document.getElementById(opts.editorId);
    const outEl = document.getElementById(opts.outputId);
    const levelSelect = document.getElementById(opts.levelSelectId);
    const titleEl = document.getElementById(opts.levelTitleId);
    const objEl = document.getElementById(opts.objectiveId);
    const stepEl = document.getElementById(opts.stepCounterId);
    if (!mount) return;

    let idx = 0;

    function renderBoard(headers, rows, statusMsg) {
      let tableHtml = `<div class="p-6 text-center text-slate-400 font-mono text-xs">Complete the SQL query and click Run & Verify to inspect live evidence rows.</div>`;
      if (headers && headers.length && rows) {
        tableHtml = `
          <div class="overflow-x-auto">
            <table class="w-full text-left font-mono text-xs">
              <thead class="bg-[#16161D] text-[#FF5C28]">
                <tr>${headers.map((h) => `<th class="px-3 py-2">${escapeHtml(h)}</th>`).join("")}</tr>
              </thead>
              <tbody class="divide-y divide-[#24242D] text-[#EDEBE6]">
                ${rows.map((r) => `<tr class="hover:bg-[#16161D]/60">${headers.map((h) => `<td class="px-3 py-2">${escapeHtml(r[h])}</td>`).join("")}</tr>`).join("")}
              </tbody>
            </table>
          </div>
        `;
      }
      mount.innerHTML = `
        <div class="w-full h-full min-h-[380px] rounded-lg bg-[#0C0C10] border border-[#24242D] p-4 flex flex-col gap-3">
          <div class="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-[#24242D]">
            <span class="font-mono text-xs font-bold text-[#FF5C28]">LIVE SQLITE EVIDENCE LEDGER</span>
            <span class="font-mono text-[11px] text-[#F59E0B]">Tables: access_logs • evidence_items • students</span>
          </div>
          <div class="flex-1 rounded-md bg-[#070709] border border-[#24242D] overflow-hidden">${tableHtml}</div>
          <div class="font-mono text-xs text-[#22C55E]">${escapeHtml(statusMsg || "Ready to query.")}</div>
        </div>
      `;
    }

    function loadCase(i) {
      idx = i;
      const c = SQL_CASES[i];
      if (titleEl) titleEl.textContent = c.title;
      if (objEl) objEl.textContent = c.objective;
      if (stepEl) stepEl.textContent = `Case ${i + 1} / ${SQL_CASES.length}`;
      if (editor) editor.value = c.starter;
      renderBoard([], [], `Loaded ${c.title}. Complete the SQL query and click Run & Verify.`);
    }

    if (levelSelect) {
      levelSelect.innerHTML = SQL_CASES.map((c, i) => `<option value="${i}">${escapeHtml(c.title)}</option>`).join("");
      levelSelect.addEventListener("change", () => loadCase(parseInt(levelSelect.value, 10) || 0));
    }

    const runBtn = document.getElementById(opts.runBtnId);
    const resetBtn = document.getElementById(opts.resetBtnId);
    const nextBtn = document.getElementById(opts.nextLevelBtnId);
    if (runBtn) {
      runBtn.addEventListener("click", () => {
        const sql = editor ? editor.value : "";
        fetch("/api/terminal/execute/", {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-CSRFToken": window.CQ ? window.CQ.csrfToken() : "" },
          body: JSON.stringify({ language: "sql", code: sql })
        })
        .then((r) => r.json())
        .then((res) => {
          if (!res.ok) {
            if (window.CQSound) window.CQSound.error();
            renderBoard([], [], res.stdout || "SQL Syntax Error");
            if (outEl) outEl.textContent = res.stdout || "SQL Error";
            return;
          }
          const passed = SQL_CASES[idx].verify(res.rows || []);
          renderBoard(res.headers || [], res.rows || [], passed ? "CASE SOLVED! Evidence verified!" : `Returned ${(res.rows || []).length} rows — refine your SQL query to match the case objective.`);
          if (outEl) outEl.textContent = res.stdout || "";
          if (passed) {
            if (window.CQSound) window.CQSound.win();
            if (opts.onWin) opts.onWin(idx, SQL_CASES.length);
          } else {
            if (window.CQSound) window.CQSound.step();
          }
        })
        .catch(() => {
          renderBoard([], [], "Network error executing SQL query.");
        });
      });
    }
    if (resetBtn) resetBtn.addEventListener("click", () => loadCase(idx));
    if (nextBtn) nextBtn.addEventListener("click", () => {
      const nxt = (idx + 1) % SQL_CASES.length;
      if (levelSelect) levelSelect.value = String(nxt);
      loadCase(nxt);
    });

    loadCase(0);
  };
})();
