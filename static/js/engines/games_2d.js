// CodeQuest 2D Interactive Game Engines:
// 1. Signal Tower Defense 2D (6 Waves, Canvas 2D Plasma Beams & Algorithm Logic)
// 2. Flexbox & Grid Bridge Architect (6 Levels, Real CSS Layout Engine)
// 3. SQL Crime Scene Detective (6 Cases, Live SQLite Query Execution)
(function () {
  // ============================================================================
  // GAME 3: SIGNAL TOWER DEFENSE 2D (6 ESCALATING WAVES)
  // ============================================================================
  const TOWER_WAVES = [
    { title: "Wave 1: Perimeter Scouts", objective: "Set target_priority = 'closest' and power = 25 to defend the Core against 5 scout bugs.", count: 5, hp: 40, speed: 1.15, reqMode: "closest", minPower: 20, starter: "# Configure Plasma Turret Targeting Algorithm\ntarget_priority = 'closest'\npower = 25\nshield_boost = True\nprint('TURRET_ONLINE')" },
    { title: "Wave 2: Speedster Swarm", objective: "Fast packets incoming! Set target_priority = 'fastest' and power = 30 to intercept them.", count: 7, hp: 45, speed: 1.55, reqMode: "fastest", minPower: 25, starter: "# Prioritize fast-moving bugs before they breach\ntarget_priority = 'fastest'\npower = 30" },
    { title: "Wave 3: Armored Firewalls", objective: "Heavy bugs have high HP! Target 'strongest' with power = 45 to crack their armor.", count: 6, hp: 90, speed: 0.95, reqMode: "strongest", minPower: 40, starter: "# Switch to high-damage armor-piercing mode\ntarget_priority = 'strongest'\npower = 45" },
    { title: "Wave 4: Dual-Lane Surge", objective: "Use target_priority = 'closest' with power = 50 and fire_rate = 2 to hold both lanes.", count: 9, hp: 75, speed: 1.35, reqMode: "closest", minPower: 45, starter: "# Double fire rate against dual-lane bugs\ntarget_priority = 'closest'\npower = 50\nfire_rate = 2" },
    { title: "Wave 5: Stealth Overload", objective: "Enable emp_pulse = True and target_priority = 'fastest' with power = 60.", count: 10, hp: 95, speed: 1.55, reqMode: "fastest", minPower: 55, starter: "# Enable EMP Pulse + high-speed targeting\ntarget_priority = 'fastest'\npower = 60\nemp_pulse = True" },
    { title: "Wave 6: Boss Kernel Intrusion", objective: "Defeat the Boss Wave using target_priority = 'strongest', power = 80, fire_rate = 2, emp_pulse = True.", count: 12, hp: 130, speed: 1.35, reqMode: "strongest", minPower: 70, starter: "# Final Boss Wave Defense\ntarget_priority = 'strongest'\npower = 80\nfire_rate = 2\nemp_pulse = True" }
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
    canvas.className = "w-full h-full object-contain rounded-xl bg-[#0b1324]";
    mount.innerHTML = "";
    mount.appendChild(canvas);
    const ctx = canvas.getContext("2d");

    let waveIdx = 0;
    let enemies = [];
    let beams = [];
    let sparks = [];
    let coreHp = 100;
    let active = false;
    let cfg = { priority: "closest", power: 25, fireRate: 1, emp: false };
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
      if (outEl) outEl.textContent = `Configure your targeting script and click "Run & Defend".`;
    }

    if (levelSelect) {
      levelSelect.innerHTML = TOWER_WAVES.map((w, i) => `<option value="${i}">${w.title}</option>`).join("");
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
        power: mPow ? Math.min(120, Math.max(10, parseInt(mPow[1], 10))) : 20,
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

    function frame() {
      requestAnimationFrame(frame);
      tick++;
      ctx.fillStyle = "#0b1324";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      // Circuit grid lines
      ctx.strokeStyle = "rgba(16, 185, 129, 0.12)";
      ctx.lineWidth = 1;
      for (let gx = 0; gx < canvas.width; gx += 40) {
        ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, canvas.height); ctx.stroke();
      }
      for (let gy = 0; gy < canvas.height; gy += 40) {
        ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(canvas.width, gy); ctx.stroke();
      }

      // Signal lanes
      ctx.strokeStyle = "rgba(35, 172, 241, 0.25)";
      ctx.lineWidth = 18;
      ctx.beginPath(); ctx.moveTo(0, 130); ctx.lineTo(590, 200); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, 270); ctx.lineTo(590, 200); ctx.stroke();

      // Central Energy Core on right
      const pulse = 30 + Math.sin(tick * 0.08) * 3;
      const grad = ctx.createRadialGradient(600, 200, 6, 600, 200, pulse + 16);
      grad.addColorStop(0, "#6ffbbe");
      grad.addColorStop(0.6, "#10b981");
      grad.addColorStop(1, "rgba(16, 185, 129, 0)");
      ctx.fillStyle = grad;
      ctx.beginPath(); ctx.arc(600, 200, pulse + 16, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#ffffff";
      ctx.font = "bold 12px monospace";
      ctx.textAlign = "center";
      ctx.fillText(`CORE ${coreHp}%`, 600, 204);

      // Twin Plasma Turrets
      const turrets = [{ x: 340, y: 76 }, { x: 340, y: 324 }];
      turrets.forEach((tr) => {
        ctx.fillStyle = "#1e293b";
        ctx.beginPath(); ctx.arc(tr.x, tr.y, 20, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = "#10b981";
        ctx.lineWidth = 3;
        ctx.stroke();
        ctx.fillStyle = "#6ffbbe";
        ctx.beginPath(); ctx.arc(tr.x, tr.y, 7, 0, Math.PI * 2); ctx.fill();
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

        // Fire plasma beams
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
          if (coreHp > 0) {
            if (window.CQSound) window.CQSound.win();
            if (outEl) outEl.textContent = `WAVE CLEARED! Core integrity ${coreHp}%. Algorithm verified!`;
            if (opts.onWin) opts.onWin(waveIdx, TOWER_WAVES.length);
          } else {
            if (outEl) outEl.textContent = `Core breached! Increase power or adjust target_priority & retry.`;
          }
        }
      }

      // Draw enemies
      enemies.filter((e) => e.alive && e.x > -20).forEach((e) => {
        ctx.fillStyle = "#f59e0b";
        ctx.beginPath(); ctx.arc(e.x, e.y, 13, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = "#fef3c7"; ctx.lineWidth = 2; ctx.stroke();
        // HP bar
        ctx.fillStyle = "#1e293b";
        ctx.fillRect(e.x - 16, e.y - 22, 32, 5);
        ctx.fillStyle = "#10b981";
        ctx.fillRect(e.x - 16, e.y - 22, 32 * Math.max(0, e.hp / e.maxHp), 5);
      });

      // Draw plasma beams
      beams = beams.filter((b) => b.life > 0);
      beams.forEach((b) => {
        ctx.strokeStyle = `rgba(16, 185, 129, ${b.life / 10})`;
        ctx.lineWidth = 3.5;
        ctx.beginPath(); ctx.moveTo(b.x1, b.y1); ctx.lineTo(b.x2, b.y2); ctx.stroke();
        b.life--;
      });

      // Draw sparks
      sparks = sparks.filter((s) => s.life > 0);
      sparks.forEach((s) => {
        ctx.fillStyle = `rgba(254, 166, 25, ${s.life / 18})`;
        ctx.beginPath(); ctx.arc(s.x, s.y, 3, 0, Math.PI * 2); ctx.fill();
        s.x += s.vx; s.y += s.vy; s.life--;
      });
    }

    loadWave(0);
    frame();
  };

  // ============================================================================
  // GAME 4: FLEXBOX & GRID BRIDGE ARCHITECT (6 LEVELS)
  // ============================================================================
  const FLEX_LEVELS = [
    { title: "Level 1: Center the Crossing", objective: "Align the emerald bridge platform horizontally to the center using justify-content.", targetStyle: "justify-content: center; align-items: center;", check: (s) => /justify-content\s*:\s*center/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  justify-content: center;\n  align-items: center;\n}" },
    { title: "Level 2: Anchor to East Pier", objective: "Push the bridge platform to the far right pier using justify-content: flex-end.", targetStyle: "justify-content: flex-end; align-items: center;", check: (s) => /justify-content\s*:\s*(flex-end|end)/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  justify-content: flex-end;\n  align-items: center;\n}" },
    { title: "Level 3: Twin Span Distribution", objective: "Spread two floating bridge pads evenly with justify-content: space-between.", targetStyle: "justify-content: space-between; align-items: center;", pads: 2, check: (s) => /justify-content\s*:\s*space-between/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  justify-content: space-between;\n  align-items: center;\n}" },
    { title: "Level 4: South Canyon Drop", objective: "Align the bridge to the bottom-center of the canyon using align-items: flex-end.", targetStyle: "justify-content: center; align-items: flex-end;", check: (s) => /align-items\s*:\s*(flex-end|end)/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  justify-content: center;\n  align-items: flex-end;\n}" },
    { title: "Level 5: Vertical Elevator Column", objective: "Stack 3 bridge plates vertically down the center using flex-direction: column.", targetStyle: "flex-direction: column; justify-content: space-around; align-items: center;", pads: 3, check: (s) => /flex-direction\s*:\s*column/i.test(s), starter: ".bridge-lane {\n  display: flex;\n  flex-direction: column;\n  justify-content: space-around;\n  align-items: center;\n}" },
    { title: "Level 6: 3-Column CSS Grid Bridge", objective: "Switch to CSS Grid with 3 equal columns: display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;", targetStyle: "display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; align-items: center;", pads: 3, check: (s) => /display\s*:\s*grid/i.test(s) && /grid-template-columns/i.test(s), starter: ".bridge-lane {\n  display: grid;\n  grid-template-columns: repeat(3, 1fr);\n  gap: 16px;\n  align-items: center;\n}" }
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

    function extractDecls(css) {
      const m = css.match(/\{([\s\S]*)\}/);
      return m ? m[1].trim() : css.trim();
    }

    function renderStage(levelIdx, userCss) {
      const lvl = FLEX_LEVELS[levelIdx];
      const pads = lvl.pads || 1;
      const decls = extractDecls(userCss || lvl.starter);
      const padHtml = Array.from({ length: pads }, (_, i) => `
        <div class="w-24 h-16 rounded-2xl bg-gradient-to-br from-[#10b981] to-[#006c49] border-2 border-[#6ffbbe] shadow-[0_6px_0_0_#00422b] flex flex-col items-center justify-center text-white font-mono text-xs font-bold transition-all duration-300">
          <span class="material-symbols-outlined text-[20px]">directions_run</span>
          <span>PAD ${i + 1}</span>
        </div>
      `).join("");

      const targetHtml = Array.from({ length: pads }, () => `
        <div class="w-24 h-16 rounded-2xl border-2 border-dashed border-[#fea619] bg-[#fea619]/15 flex items-center justify-center text-[#fea619] font-mono text-[10px] font-bold">
          TARGET
        </div>
      `).join("");

      mount.innerHTML = `
        <div class="relative w-full h-full min-h-[360px] rounded-xl overflow-hidden bg-gradient-to-b from-[#0f172a] via-[#13293d] to-[#0c4a6e] p-6">
          <div class="absolute inset-0 opacity-20 pointer-events-none" style="background-image: radial-gradient(#38bdf8 1px, transparent 1px); background-size: 20px 20px;"></div>
          <div class="absolute inset-6 flex pointer-events-none" style="${lvl.targetStyle}">${targetHtml}</div>
          <div id="cq-flex-user-layer" class="relative z-10 w-full h-full min-h-[310px] flex" style="${decls}">${padHtml}</div>
        </div>
      `;
    }

    function loadLevel(i) {
      idx = i;
      const lvl = FLEX_LEVELS[i];
      if (titleEl) titleEl.textContent = lvl.title;
      if (objEl) objEl.textContent = lvl.objective;
      if (stepEl) stepEl.textContent = `Level ${i + 1} / ${FLEX_LEVELS.length}`;
      if (editor) editor.value = lvl.starter;
      renderStage(i, lvl.starter);
      if (outEl) outEl.textContent = "Edit CSS rules in real time and click Verify Bridge.";
    }

    if (levelSelect) {
      levelSelect.innerHTML = FLEX_LEVELS.map((l, i) => `<option value="${i}">${l.title}</option>`).join("");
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
          if (outEl) outEl.textContent = "Bridge misaligned! Check the objective property and retry.";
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
  // GAME 5: SQL CRIME SCENE DETECTIVE (6 REAL SQLITE CASES)
  // ============================================================================
  const SQL_CASES = [
    { title: "Case 1: Inspect the Vault Logs", objective: "Retrieve all rows from the access_logs table to inspect who entered the facility.", starter: "SELECT id, badge_code, suspect_name, room, entry_hour, action\nFROM access_logs;", verify: (rows) => rows.length >= 5 },
    { title: "Case 2: Late-Night Intrusion", objective: "Filter access_logs where cleared = 0 and room = 'Server Vault'.", starter: "SELECT badge_code, suspect_name, entry_hour, action\nFROM access_logs\nWHERE cleared = 0 AND room = 'Server Vault';", verify: (rows) => rows.length === 2 && rows.every((r) => String(r.suspect_name || "").length > 0) },
    { title: "Case 3: Highest Risk Evidence", objective: "Find evidence_items with risk_score > 85 ordered by risk_score DESC.", starter: "SELECT badge_code, item_name, risk_score, zone\nFROM evidence_items\nWHERE risk_score > 85\nORDER BY risk_score DESC;", verify: (rows) => rows.length === 2 && Number(rows[0].risk_score) === 98 },
    { title: "Case 4: Cross-Check Suspect & Evidence (INNER JOIN)", objective: "JOIN access_logs and evidence_items on badge_code where risk_score >= 90.", starter: "SELECT a.suspect_name, a.room, e.item_name, e.risk_score\nFROM access_logs a\nINNER JOIN evidence_items e ON a.badge_code = e.badge_code\nWHERE e.risk_score >= 90;", verify: (rows) => rows.length >= 2 && rows.some((r) => String(r.suspect_name).includes("Kamrul")) },
    { title: "Case 5: Count Suspicious Events per Badge", objective: "Use GROUP BY badge_code to count total unauthorized events (cleared = 0).", starter: "SELECT badge_code, COUNT(*) AS incidents\nFROM access_logs\nWHERE cleared = 0\nGROUP BY badge_code\nORDER BY incidents DESC;", verify: (rows) => rows.length >= 2 && Number(rows[0].incidents) >= 2 },
    { title: "Case 6: Final Arrest Warrant", objective: "Identify the single prime suspect badge_code with the highest combined risk_score across evidence_items.", starter: "SELECT badge_code, SUM(risk_score) AS total_risk\nFROM evidence_items\nGROUP BY badge_code\nORDER BY total_risk DESC\nLIMIT 1;", verify: (rows) => rows.length === 1 && rows[0].badge_code === "B-315" }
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
      let tableHtml = `<div class="p-6 text-center text-slate-400 font-mono text-xs">Run your SQL query to inspect live database evidence rows.</div>`;
      if (headers && headers.length && rows) {
        tableHtml = `
          <div class="overflow-x-auto">
            <table class="w-full text-left font-mono text-xs">
              <thead class="bg-[#1e293b] text-[#6ffbbe]">
                <tr>${headers.map((h) => `<th class="px-3 py-2">${h}</th>`).join("")}</tr>
              </thead>
              <tbody class="divide-y divide-slate-800 text-slate-200">
                ${rows.map((r) => `<tr class="hover:bg-slate-800/50">${headers.map((h) => `<td class="px-3 py-2">${r[h]}</td>`).join("")}</tr>`).join("")}
              </tbody>
            </table>
          </div>
        `;
      }
      mount.innerHTML = `
        <div class="w-full h-full min-h-[360px] rounded-xl bg-[#0f172a] border border-slate-700 p-4 flex flex-col gap-3">
          <div class="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-slate-800">
            <span class="font-mono text-xs font-bold text-[#6ffbbe]">LIVE SQLITE EVIDENCE LEDGER</span>
            <span class="font-mono text-[11px] text-amber-300">Tables: access_logs • evidence_items • students</span>
          </div>
          <div class="flex-1 rounded-lg bg-[#090f1d] border border-slate-800 overflow-hidden">${tableHtml}</div>
          <div class="font-mono text-xs text-emerald-400">${statusMsg || "Ready to query."}</div>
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
      renderBoard([], [], `Loaded ${c.title}. Click Run Query to interrogate the database.`);
    }

    if (levelSelect) {
      levelSelect.innerHTML = SQL_CASES.map((c, i) => `<option value="${i}">${c.title}</option>`).join("");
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
          renderBoard(res.headers || [], res.rows || [], passed ? "CASE SOLVED! Evidence verified!" : `Returned ${(res.rows || []).length} rows — refine query to satisfy case objective.`);
          if (outEl) outEl.textContent = res.stdout || "";
          if (passed) {
            if (window.CQSound) window.CQSound.win();
            if (opts.onWin) opts.onWin(idx, SQL_CASES.length);
          } else {
            if (window.CQSound) window.CQSound.step();
          }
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
