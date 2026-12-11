// Game 6: CodeType Velocity Arena — Gamified Multi-Language Code Typing & Syntax Reflex Studio
// Visual Starship Turbo Track + Live WPM + Accuracy % + Combo Multiplier + 6 Language Stages
(function () {
  const STAGES = [
    {
      title: "Stage 1: Python Comprehension Sprint",
      lang: "Python 3",
      objective: "Type the idiomatic Python function cleanly to ignite the emerald overdrive.",
      snippet: "def filter_active(scores):\n    return [s * 2 for s in scores if s >= 50]\nprint(filter_active([30, 65, 88]))"
    },
    {
      title: "Stage 2: JavaScript Async Pipeline",
      lang: "JavaScript ES2024",
      objective: "Build muscle memory for arrow functions, destructuring, and async fetch syntax.",
      snippet: "const loadUser = async (id) => {\n  const res = await fetch(`/api/users/${id}`);\n  return res.json();\n};"
    },
    {
      title: "Stage 3: C++20 Vector Loop Velocity",
      lang: "C++20",
      objective: "Master C++ brackets, template types, and fast stdout streaming at high WPM.",
      snippet: "for (int i = 0; i < n; i++) {\n    total += sensors[i];\n}\nstd::cout << total << \"\\n\";"
    },
    {
      title: "Stage 4: Rust Ownership & Pattern Match",
      lang: "Rust 1.78",
      objective: "Train clean Rust punctuation: double colons, references, and match arms.",
      snippet: "fn check_temp(t: i32) -> &'static str {\n    match t { 0..=80 => \"NOMINAL\", _ => \"ALERT\" }\n}"
    },
    {
      title: "Stage 5: SQL Indexed Leaderboard Query",
      lang: "SQL / PostgreSQL",
      objective: "Type clean SQL aggregation and ordering syntax with 95%+ accuracy.",
      snippet: "SELECT username, xp FROM profiles\nWHERE streak >= 7\nORDER BY xp DESC LIMIT 10;"
    },
    {
      title: "Stage 6: CSS Grid Responsive Mastery",
      lang: "CSS3 Grid",
      objective: "Build rapid recall for modern 12-column responsive CSS Grid declarations.",
      snippet: ".grid-shell {\n  display: grid;\n  grid-template-columns: repeat(12, 1fr);\n  gap: 1.5rem;\n}"
    }
  ];

  window.initCodeTypeArena = function (opts) {
    const mount = document.getElementById(opts.mountId);
    const levelSelect = document.getElementById(opts.levelSelectId);
    const titleEl = document.getElementById(opts.levelTitleId);
    const objEl = document.getElementById(opts.objectiveId);
    const stepEl = document.getElementById(opts.stepCounterId);
    const outEl = document.getElementById(opts.outputId);
    if (!mount) return;

    let stageIdx = 0;
    let target = "";
    let typed = "";
    let startedAt = null;
    let mistakes = 0;
    let combo = 0;
    let bestCombo = 0;
    let stars = Array.from({ length: 42 }, () => ({ x: Math.random() * 680, y: Math.random() * 140, sp: 1 + Math.random() * 3 }));
    let boostGlow = 0;

    mount.innerHTML = `
      <div class="w-full flex flex-col gap-4">
        <div class="relative rounded-lg overflow-hidden bg-[#070709] border border-[#24242D]">
          <canvas id="cq-type-canvas" width="680" height="140" class="w-full h-[140px] block"></canvas>
          <div class="absolute top-3 left-3 flex items-center gap-2">
            <span id="cq-type-wpm" class="px-2.5 py-1 rounded-md bg-[#0F0F13]/95 text-[#FF5C28] font-mono text-xs font-bold border border-[#FF5C28]/40">0 WPM</span>
            <span id="cq-type-acc" class="px-2.5 py-1 rounded-md bg-[#0F0F13]/95 text-[#22C55E] font-mono text-xs font-bold border border-[#22C55E]/40">100% ACC</span>
            <span id="cq-type-combo" class="px-2.5 py-1 rounded-md bg-[#F59E0B]/15 text-[#F59E0B] font-mono text-xs font-bold border border-[#F59E0B]/40">1x COMBO</span>
          </div>
          <div class="absolute bottom-2 left-3 right-3 h-1.5 rounded-full bg-[#1C1C24] overflow-hidden">
            <div id="cq-type-bar" class="h-full bg-gradient-to-r from-[#FF5C28] to-[#F59E0B] transition-all duration-150" style="width:0%"></div>
          </div>
        </div>

        <div id="cq-type-display" class="p-5 rounded-lg bg-[#08080B] border border-[#24242D] font-mono text-base leading-8 tracking-wide whitespace-pre-wrap select-none cursor-text min-h-[130px]"></div>

        <textarea id="cq-type-input" rows="3" spellcheck="false" autocomplete="off" autocapitalize="off" placeholder="Click here and start typing the code above to ignite thrusters..." class="w-full p-3.5 rounded-lg bg-[#0F0F13] border border-[#24242D] focus:border-[#FF5C28] focus:outline-none font-mono text-sm text-[#EDEBE6] placeholder:text-[#6B6B76]"></textarea>
      </div>
    `;

    const canvas = document.getElementById("cq-type-canvas");
    const ctx = canvas.getContext("2d");
    const disp = document.getElementById("cq-type-display");
    const inp = document.getElementById("cq-type-input");
    const wpmEl = document.getElementById("cq-type-wpm");
    const accEl = document.getElementById("cq-type-acc");
    const comboEl = document.getElementById("cq-type-combo");
    const barEl = document.getElementById("cq-type-bar");

    disp.addEventListener("click", () => inp.focus());

    function escapeHtml(ch) {
      return ch === "&" ? "&amp;" : ch === "<" ? "&lt;" : ch === ">" ? "&gt;" : ch;
    }

    function renderText() {
      let html = "";
      for (let i = 0; i < target.length; i++) {
        const ch = target[i];
        const shown = ch === "\n" ? "↵\n" : escapeHtml(ch);
        if (i < typed.length) {
          if (typed[i] === ch) {
            html += `<span class="text-[#22C55E] font-bold">${shown}</span>`;
          } else {
            html += `<span class="bg-red-500/80 text-white rounded px-0.5">${shown}</span>`;
          }
        } else if (i === typed.length) {
          html += `<span class="bg-[#FF5C28] text-[#070709] font-bold rounded px-0.5">${shown}</span>`;
        } else {
          html += `<span class="text-[#71717A]">${shown}</span>`;
        }
      }
      disp.innerHTML = html;

      const pct = target.length ? Math.min(100, Math.round((typed.length / target.length) * 100)) : 0;
      barEl.style.width = pct + "%";

      const mins = startedAt ? Math.max(0.01, (Date.now() - startedAt) / 60000) : 0.01;
      const wpm = startedAt ? Math.round((typed.length / 5) / mins) : 0;
      const totalTyped = typed.length + mistakes;
      const acc = totalTyped > 0 ? Math.max(0, Math.round((typed.length / totalTyped) * 100)) : 100;
      const mult = combo >= 30 ? 8 : combo >= 18 ? 4 : combo >= 8 ? 2 : 1;

      wpmEl.textContent = `${wpm} WPM`;
      accEl.textContent = `${acc}% ACC`;
      comboEl.textContent = `${mult}x COMBO (${combo})`;
    }

    function loadStage(i) {
      stageIdx = i;
      const st = STAGES[i];
      target = st.snippet;
      typed = "";
      startedAt = null;
      mistakes = 0;
      combo = 0;
      inp.value = "";
      if (titleEl) titleEl.textContent = st.title;
      if (objEl) objEl.textContent = st.objective;
      if (stepEl) stepEl.textContent = `Stage ${i + 1} / ${STAGES.length} • ${st.lang}`;
      if (outEl) outEl.textContent = `Ready on ${st.title}. Start typing inside the box below!`;
      renderText();
    }

    inp.addEventListener("input", () => {
      if (!startedAt) startedAt = Date.now();
      const val = inp.value;
      const lastIdx = val.length - 1;
      if (val.length > typed.length && lastIdx >= 0 && lastIdx < target.length) {
        if (val[lastIdx] === target[lastIdx]) {
          combo++;
          bestCombo = Math.max(bestCombo, combo);
          boostGlow = 1.0;
          if (window.CQSound) window.CQSound.key();
        } else {
          mistakes++;
          combo = 0;
          if (window.CQSound) window.CQSound.error();
        }
      }
      typed = val;
      renderText();

      if (typed === target) {
        const mins = Math.max(0.02, (Date.now() - startedAt) / 60000);
        const wpm = Math.round((target.length / 5) / mins);
        if (window.CQSound) window.CQSound.win();
        if (outEl) outEl.textContent = `STAGE COMPLETE! Speed: ${wpm} WPM | Max Combo: ${bestCombo} | +90 XP`;
        if (opts.onWin) opts.onWin(stageIdx, STAGES.length);
      }
    });

    if (levelSelect) {
      levelSelect.innerHTML = STAGES.map((s, i) => `<option value="${i}">${s.title} (${s.lang})</option>`).join("");
      levelSelect.addEventListener("change", () => loadStage(parseInt(levelSelect.value, 10) || 0));
    }

    const resetBtn = document.getElementById(opts.resetBtnId);
    const nextBtn = document.getElementById(opts.nextLevelBtnId);
    if (resetBtn) resetBtn.addEventListener("click", () => { loadStage(stageIdx); inp.focus(); });
    if (nextBtn) nextBtn.addEventListener("click", () => {
      const nxt = (stageIdx + 1) % STAGES.length;
      if (levelSelect) levelSelect.value = String(nxt);
      loadStage(nxt);
      inp.focus();
    });

    // Starship Velocity Canvas Loop
    function drawTrack() {
      requestAnimationFrame(drawTrack);
      ctx.fillStyle = "#070709";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      const speedBoost = 1 + boostGlow * 6 + Math.min(4, combo * 0.12);
      boostGlow *= 0.92;

      stars.forEach((s) => {
        s.x -= s.sp * speedBoost;
        if (s.x < 0) { s.x = canvas.width; s.y = Math.random() * canvas.height; }
        ctx.fillStyle = boostGlow > 0.3 ? "#FF5C28" : "rgba(154,154,166,0.45)";
        ctx.fillRect(s.x, s.y, 4 + speedBoost * 2.5, 2);
      });

      const progress = target.length ? Math.min(1, typed.length / target.length) : 0;
      const shipX = 70 + progress * 530;
      const shipY = 76;

      // Thruster flame
      ctx.fillStyle = "#F59E0B";
      ctx.beginPath();
      ctx.moveTo(shipX - 18, shipY - 7);
      ctx.lineTo(shipX - 34 - boostGlow * 28, shipY);
      ctx.lineTo(shipX - 18, shipY + 7);
      ctx.closePath();
      ctx.fill();

      // Sleek Carbon-Signal starship
      ctx.fillStyle = "#FF5C28";
      ctx.beginPath();
      ctx.moveTo(shipX + 24, shipY);
      ctx.lineTo(shipX - 16, shipY - 13);
      ctx.lineTo(shipX - 10, shipY);
      ctx.lineTo(shipX - 16, shipY + 13);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = "#EDEBE6";
      ctx.beginPath();
      ctx.arc(shipX + 2, shipY, 4, 0, Math.PI * 2);
      ctx.fill();
    }

    loadStage(0);
    drawTrack();
  };
})();
