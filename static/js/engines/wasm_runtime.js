// CodeQuest BD — Client-Side Browser WASM & Web Worker Polyglot Runtime
// Zero-dependency browser-native execution for Python (Pyodide), JavaScript (Blob Web Worker),
// SQLite (sql.js), HTML5/CSS3 (sandboxed srcdoc iframe), and Cloud Compiler routing (C/C++/Rust/Java/PHP/Bash).
(function (global) {
  "use strict";

  const PYODIDE_BASE_URL = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";
  const PYODIDE_SCRIPT_URL = PYODIDE_BASE_URL + "pyodide.js";
  const SQLJS_BASE_URL = "https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.10.3/";
  const SQLJS_SCRIPT_URL = SQLJS_BASE_URL + "sql-wasm.js";

  const CDN_LOAD_TIMEOUT_MS = 10000;
  const JS_WORKER_TIMEOUT_MS = 2000;
  const MAX_STDOUT_CHARS = 16000;
  const MAX_SQL_ROWS = 100;

  const ENGINE_BADGES = {
    python: "Python 3.12 • Browser WASM (Pyodide)",
    javascript: "JavaScript ES2024 • Browser Web Worker",
    sql: "SQLite 3 • Browser WASM (sql.js)",
    htmlcss: "HTML5 & CSS3 • Live Sandboxed Iframe",
    c: "C17 (GCC) • Cloud Compiler",
    cpp: "C++20 (G++) • Cloud Compiler",
    rust: "Rust 1.78 • Cloud Compiler",
    java: "Java 21 (JDK) • Cloud Compiler",
    php: "PHP 8.3 • Cloud Compiler",
    bash: "Bash / Linux CLI • Cloud Sandbox",
  };

  // Exact CodeQuest SQLite seed tables matching learn/polyglot_engine.py
  const SQL_SEED_SCRIPT = `
    CREATE TABLE students (
      id INTEGER PRIMARY KEY,
      student_id TEXT,
      name TEXT,
      department TEXT,
      batch TEXT,
      cgpa REAL,
      course_streak INTEGER,
      game_streak INTEGER,
      xp INTEGER
    );
    INSERT INTO students VALUES
      (1, '1119003', 'Md Najmus Sakib Rahatul', 'CSE', '19th Batch', 3.88, 14, 9, 2850),
      (2, '1119014', 'Tahmid Hasan', 'CSE', '19th Batch', 3.72, 8, 6, 1890),
      (3, '1119026', 'Nusrat Jahan', 'CSE', '19th Batch', 3.91, 15, 11, 2720),
      (4, '1119031', 'Arifur Rahman', 'EEE', '18th Batch', 3.55, 5, 4, 1340),
      (5, '1119042', 'Sadia Afrin', 'CSE', '19th Batch', 3.81, 10, 8, 2110);

    CREATE TABLE courses (
      id INTEGER PRIMARY KEY,
      code TEXT,
      title TEXT,
      language TEXT,
      category TEXT,
      module_minutes INTEGER,
      active_learners INTEGER
    );
    INSERT INTO courses VALUES
      (1, 'CQ-PY01', 'Python 3 Core & Robotics Logic', 'Python', 'Backend & AI', 12, 342),
      (2, 'CQ-JS01', 'JavaScript ES2024 & Interactive DOM', 'JavaScript', 'Frontend', 14, 298),
      (3, 'CQ-SYS1', 'C / C++20 & Rust Memory Systems', 'C / C++ / Rust', 'Systems', 15, 184),
      (4, 'CQ-DB01', 'SQL & Relational Query Design', 'SQL / PostgreSQL', 'Database', 12, 226);

    CREATE TABLE access_logs (
      id INTEGER PRIMARY KEY,
      badge_code TEXT,
      suspect_name TEXT,
      room TEXT,
      entry_hour INTEGER,
      action TEXT,
      cleared INTEGER
    );
    INSERT INTO access_logs VALUES
      (1, 'B-104', 'Rafiqul Islam', 'Server Vault', 2, 'DOWNLOAD_KEY', 0),
      (2, 'B-209', 'Farhana Akter', 'Robotics Lab', 14, 'CALIBRATE_ROVER', 1),
      (3, 'B-315', 'Kamrul Hasan', 'Server Vault', 3, 'OVERRIDE_LOCK', 0),
      (4, 'B-412', 'Nabila Tasnim', 'Library Archive', 11, 'READ_SPEC', 1),
      (5, 'B-315', 'Kamrul Hasan', 'Roof Helipad', 3, 'EXIT_GATE', 0),
      (6, 'B-501', 'Tariq Mahmud', 'Robotics Lab', 16, 'TEST_DRONE', 1);

    CREATE TABLE evidence_items (
      id INTEGER PRIMARY KEY,
      badge_code TEXT,
      item_name TEXT,
      risk_score INTEGER,
      zone TEXT
    );
    INSERT INTO evidence_items VALUES
      (1, 'B-104', 'Encrypted USB Drive', 72, 'Server Vault'),
      (2, 'B-315', 'Cloned RFID Master Card', 98, 'Server Vault'),
      (3, 'B-315', 'Thermal Bypass Wire', 91, 'Roof Helipad'),
      (4, 'B-209', 'LiDAR Sensor Module', 15, 'Robotics Lab');

    CREATE TABLE competitions (
      id INTEGER PRIMARY KEY,
      code TEXT,
      title TEXT,
      comp_type TEXT,
      status TEXT,
      participants INTEGER,
      prize_xp INTEGER
    );
    INSERT INTO competitions VALUES
      (1, 'IUPC-2026', 'Inter-University Algorithmic Sprint', 'Coding Competition', 'LIVE', 128, 1000),
      (2, 'SQL-CUP26', 'Database Detective Cup', 'SQL Challenge', 'LIVE', 94, 750),
      (3, 'ROVER-3D', 'Autonomous 3D Rover Pathfinding Cup', 'Game Speedrun', 'LIVE', 156, 800);
  `;

  let pyodideInstance = null;
  let pyodideLoadPromise = null;
  let sqlJsModule = null;
  let sqlJsLoadPromise = null;
  const scriptLoadCache = new Map();

  function nowMs() {
    return typeof performance !== "undefined" && typeof performance.now === "function"
      ? performance.now()
      : Date.now();
  }

  function elapsedMs(t0) {
    return Math.round((nowMs() - t0) * 100) / 100;
  }

  function safeStatus(onStatus, msg) {
    if (typeof onStatus === "function") {
      try {
        onStatus(msg);
      } catch (_err) {
        // Ignore status callback errors
      }
    }
  }

  function truncateOutput(str) {
    const s = String(str || "");
    return s.length > MAX_STDOUT_CHARS ? s.slice(0, MAX_STDOUT_CHARS) + "\n... [output truncated]" : s;
  }

  function getCsrfToken(explicitToken) {
    if (explicitToken) return explicitToken;
    if (global.CQ && typeof global.CQ.csrfToken === "function") {
      const t = global.CQ.csrfToken();
      if (t) return t;
    }
    if (typeof document !== "undefined" && document.cookie) {
      const m = document.cookie.match(/(?:^|; )csrftoken=([^;]*)/);
      if (m) return decodeURIComponent(m[1]);
    }
    return "";
  }

  function withTimeout(promise, ms, label) {
    let timer = null;
    const timeoutPromise = new Promise((_, reject) => {
      timer = setTimeout(() => {
        reject(new Error(`${label || "Operation"} timed out after ${ms}ms`));
      }, ms);
    });
    return Promise.race([promise, timeoutPromise]).finally(() => {
      if (timer) clearTimeout(timer);
    });
  }

  function loadExternalScript(url) {
    if (scriptLoadCache.has(url)) {
      return scriptLoadCache.get(url);
    }
    if (typeof document === "undefined") {
      return Promise.reject(new Error("DOM unavailable for external script loading."));
    }
    const existing = Array.from(document.querySelectorAll("script[src]")).find((s) => s.src === url);
    if (existing && existing.dataset.cqLoaded === "1") {
      const resolved = Promise.resolve();
      scriptLoadCache.set(url, resolved);
      return resolved;
    }

    const p = new Promise((resolve, reject) => {
      const script = existing || document.createElement("script");
      if (!existing) {
        script.src = url;
        script.async = true;
        script.crossOrigin = "anonymous";
      }
      const onLoad = () => {
        script.dataset.cqLoaded = "1";
        cleanup();
        resolve();
      };
      const onError = () => {
        cleanup();
        scriptLoadCache.delete(url);
        reject(new Error(`Failed to load CDN script: ${url}`));
      };
      const cleanup = () => {
        script.removeEventListener("load", onLoad);
        script.removeEventListener("error", onError);
      };
      script.addEventListener("load", onLoad);
      script.addEventListener("error", onError);
      if (!existing) {
        (document.head || document.documentElement).appendChild(script);
      }
    });

    scriptLoadCache.set(url, p);
    return p;
  }

  async function ensurePyodide(onStatus) {
    if (pyodideInstance) return pyodideInstance;
    if (pyodideLoadPromise) return pyodideLoadPromise;

    pyodideLoadPromise = (async () => {
      safeStatus(onStatus, "Loading Python 3.12 WASM...");
      const initBudget = (async () => {
        if (typeof global.loadPyodide !== "function") {
          await loadExternalScript(PYODIDE_SCRIPT_URL);
        }
        if (typeof global.loadPyodide !== "function") {
          throw new Error("Pyodide loader did not initialize.");
        }
        const py = await global.loadPyodide({ indexURL: PYODIDE_BASE_URL });
        pyodideInstance = py;
        return py;
      })();

      try {
        return await withTimeout(initBudget, CDN_LOAD_TIMEOUT_MS, "Pyodide WASM");
      } catch (err) {
        pyodideLoadPromise = null;
        throw err;
      }
    })();

    return pyodideLoadPromise;
  }

  async function runPython(code, onStatus) {
    const t0 = nowMs();
    const src = String(code || "");
    if (!src.trim()) {
      return {
        ok: false,
        stdout: "Empty Python script. Write some code and click Run.",
        engine: ENGINE_BADGES.python,
        execution_time_ms: elapsedMs(t0),
        client_side: true,
      };
    }

    let py;
    try {
      py = await ensurePyodide(onStatus);
    } catch (_cdnErr) {
      safeStatus(onStatus, "Browser WASM unavailable — running via server sandbox...");
      return runCloudCompiler("python", src);
    }

    safeStatus(onStatus, "Executing Python 3.12 in Browser WASM...");
    const execStart = nowMs();
    let pyResult = null;
    try {
      py.globals.set("__cq_user_code", src);
      pyResult = py.runPython(`
import sys as _cq_sys
import io as _cq_io
import traceback as _cq_tb

_cq_out_buf = _cq_io.StringIO()
_cq_err_buf = _cq_io.StringIO()
_cq_prev_out, _cq_prev_err = _cq_sys.stdout, _cq_sys.stderr
_cq_sys.stdout, _cq_sys.stderr = _cq_out_buf, _cq_err_buf
_cq_ok = True

try:
    _cq_ns = {"__name__": "__main__"}
    exec(compile(__cq_user_code, "<codequest.py>", "exec"), _cq_ns, _cq_ns)
except BaseException:
    _cq_ok = False
    _cq_tb.print_exc(file=_cq_err_buf)
finally:
    _cq_sys.stdout, _cq_sys.stderr = _cq_prev_out, _cq_prev_err

(_cq_ok, _cq_out_buf.getvalue(), _cq_err_buf.getvalue())
      `);

      const tuple = pyResult && typeof pyResult.toJs === "function" ? pyResult.toJs() : [true, "", ""];
      const ok = Boolean(tuple[0]);
      const outText = String(tuple[1] || "").trimEnd();
      const errText = String(tuple[2] || "").trimEnd();
      let combined = [outText, errText].filter(Boolean).join("\n");
      if (ok && !combined) {
        combined = "[Python 3.12 WASM] Executed cleanly (0 errors, no stdout printed).";
      }

      return {
        ok,
        stdout: truncateOutput(combined),
        engine: ENGINE_BADGES.python,
        execution_time_ms: elapsedMs(execStart),
        client_side: true,
      };
    } catch (err) {
      return {
        ok: false,
        stdout: truncateOutput(err && err.message ? err.message : String(err)),
        engine: ENGINE_BADGES.python,
        execution_time_ms: elapsedMs(execStart),
        client_side: true,
      };
    } finally {
      try {
        if (pyResult && typeof pyResult.destroy === "function") pyResult.destroy();
        if (py && py.globals && typeof py.globals.delete === "function") {
          py.globals.delete("__cq_user_code");
        }
      } catch (_cleanupErr) {
        // Ignore proxy cleanup error
      }
    }
  }

  function runJavaScript(code) {
    const t0 = nowMs();
    const src = String(code || "");
    if (!src.trim()) {
      return Promise.resolve({
        ok: false,
        stdout: "Empty JavaScript code. Write some code and click Run.",
        engine: ENGINE_BADGES.javascript,
        execution_time_ms: elapsedMs(t0),
        client_side: true,
      });
    }

    if (typeof Worker === "undefined" || typeof Blob === "undefined" || typeof URL === "undefined") {
      return runCloudCompiler("javascript", src);
    }

    const workerSource = `
      "use strict";
      const __logs = [];
      function __fmt(v) {
        if (typeof v === "string") return v;
        if (v === null) return "null";
        if (v === undefined) return "undefined";
        if (typeof v === "object") {
          try {
            const seen = new WeakSet();
            return JSON.stringify(v, function (_k, val) {
              if (typeof val === "object" && val !== null) {
                if (seen.has(val)) return "[Circular]";
                seen.add(val);
              }
              return val;
            });
          } catch (_e) {
            return String(v);
          }
        }
        return String(v);
      }
      const console = {
        log: function () { __logs.push(Array.prototype.map.call(arguments, __fmt).join(" ")); },
        info: function () { __logs.push(Array.prototype.map.call(arguments, __fmt).join(" ")); },
        warn: function () { __logs.push("[warn] " + Array.prototype.map.call(arguments, __fmt).join(" ")); },
        error: function () { __logs.push("[error] " + Array.prototype.map.call(arguments, __fmt).join(" ")); },
        table: function (data) { __logs.push(__fmt(data)); },
        clear: function () { __logs.length = 0; }
      };
      self.onmessage = function (ev) {
        const userCode = String((ev && ev.data && ev.data.code) || "");
        let ok = true;
        try {
          const fn = new Function("console", userCode);
          fn(console);
        } catch (err) {
          ok = false;
          const msg = err && err.name ? (err.name + ": " + err.message) : String(err);
          __logs.push(msg);
        }
        self.postMessage({ ok: ok, stdout: __logs.join("\\n") });
      };
    `;

    return new Promise((resolve) => {
      let settled = false;
      let blobUrl = null;
      let worker = null;
      let killerTimer = null;

      function finish(result) {
        if (settled) return;
        settled = true;
        if (killerTimer) clearTimeout(killerTimer);
        if (worker) {
          try {
            worker.terminate();
          } catch (_e) {}
        }
        if (blobUrl) {
          try {
            URL.revokeObjectURL(blobUrl);
          } catch (_e) {}
        }
        resolve(result);
      }

      try {
        const blob = new Blob([workerSource], { type: "application/javascript" });
        blobUrl = URL.createObjectURL(blob);
        worker = new Worker(blobUrl);
      } catch (_workerErr) {
        if (blobUrl) {
          try {
            URL.revokeObjectURL(blobUrl);
          } catch (_e) {}
        }
        runCloudCompiler("javascript", src).then(finish);
        return;
      }

      killerTimer = setTimeout(() => {
        finish({
          ok: false,
          stdout: `TimeoutError: JavaScript execution exceeded ${JS_WORKER_TIMEOUT_MS}ms limit (infinite loop terminated).`,
          engine: ENGINE_BADGES.javascript,
          execution_time_ms: elapsedMs(t0),
          client_side: true,
        });
      }, JS_WORKER_TIMEOUT_MS);

      worker.onmessage = (ev) => {
        const payload = (ev && ev.data) || {};
        const ok = Boolean(payload.ok);
        let out = String(payload.stdout || "").trimEnd();
        if (ok && !out) {
          out = "[JavaScript ES2024] Executed cleanly (0 errors, no console output).";
        }
        finish({
          ok,
          stdout: truncateOutput(out),
          engine: ENGINE_BADGES.javascript,
          execution_time_ms: elapsedMs(t0),
          client_side: true,
        });
      };

      worker.onerror = (ev) => {
        finish({
          ok: false,
          stdout: truncateOutput(ev && ev.message ? ev.message : "JavaScript Worker Error"),
          engine: ENGINE_BADGES.javascript,
          execution_time_ms: elapsedMs(t0),
          client_side: true,
        });
      };

      worker.postMessage({ code: src });
    });
  }

  async function ensureSqlJs(onStatus) {
    if (sqlJsModule) return sqlJsModule;
    if (sqlJsLoadPromise) return sqlJsLoadPromise;

    sqlJsLoadPromise = (async () => {
      safeStatus(onStatus, "Loading SQLite 3 WASM...");
      const initBudget = (async () => {
        if (typeof global.initSqlJs !== "function") {
          await loadExternalScript(SQLJS_SCRIPT_URL);
        }
        if (typeof global.initSqlJs !== "function") {
          throw new Error("sql.js loader did not initialize.");
        }
        const SQL = await global.initSqlJs({
          locateFile: (file) => SQLJS_BASE_URL + file,
        });
        sqlJsModule = SQL;
        return SQL;
      })();

      try {
        return await withTimeout(initBudget, CDN_LOAD_TIMEOUT_MS, "sql.js WASM");
      } catch (err) {
        sqlJsLoadPromise = null;
        throw err;
      }
    })();

    return sqlJsLoadPromise;
  }

  function splitSqlStatements(sql) {
    const statements = [];
    let current = "";
    let inSingle = false;
    let inDouble = false;
    let inLineComment = false;
    let inBlockComment = false;

    for (let i = 0; i < sql.length; i++) {
      const ch = sql[i];
      const next = sql[i + 1];

      if (inLineComment) {
        current += ch;
        if (ch === "\n") inLineComment = false;
        continue;
      }
      if (inBlockComment) {
        current += ch;
        if (ch === "*" && next === "/") {
          current += next;
          i++;
          inBlockComment = false;
        }
        continue;
      }
      if (!inSingle && !inDouble) {
        if (ch === "-" && next === "-") {
          current += "--";
          i++;
          inLineComment = true;
          continue;
        }
        if (ch === "/" && next === "*") {
          current += "/*";
          i++;
          inBlockComment = true;
          continue;
        }
      }
      if (ch === "'" && !inDouble) {
        if (inSingle && next === "'") {
          current += "''";
          i++;
          continue;
        }
        inSingle = !inSingle;
        current += ch;
        continue;
      }
      if (ch === '"' && !inSingle) {
        inDouble = !inDouble;
        current += ch;
        continue;
      }
      if (ch === ";" && !inSingle && !inDouble) {
        const trimmed = current.trim();
        if (trimmed) statements.push(trimmed);
        current = "";
        continue;
      }
      current += ch;
    }

    const tail = current.trim();
    if (tail) statements.push(tail);
    return statements;
  }

  function formatAsciiTable(headers, rows) {
    const widths = headers.map((h) => {
      let maxW = String(h).length;
      for (let i = 0; i < rows.length; i++) {
        const len = String(rows[i][h] === null || rows[i][h] === undefined ? "NULL" : rows[i][h]).length;
        if (len > maxW) maxW = len;
      }
      return maxW;
    });

    const sep = "+-" + widths.map((w) => "-".repeat(w)).join("-+-") + "-+";
    const hdrLine = "| " + headers.map((h, idx) => String(h).padEnd(widths[idx])).join(" | ") + " |";
    const lines = [sep, hdrLine, sep];
    for (let r = 0; r < rows.length; r++) {
      const row = rows[r];
      lines.push(
        "| " +
          headers
            .map((h, idx) => {
              const raw = row[h];
              const txt = raw === null || raw === undefined ? "NULL" : String(raw);
              return txt.padEnd(widths[idx]);
            })
            .join(" | ") +
          " |"
      );
    }
    lines.push(sep);
    lines.push(`(${rows.length} row${rows.length === 1 ? "" : "s"} returned)`);
    return lines.join("\n");
  }

  async function runSql(code, onStatus) {
    const t0 = nowMs();
    const cleaned = String(code || "").trim();
    if (!cleaned) {
      return {
        ok: false,
        stdout: "ERROR: Empty SQL query.",
        headers: [],
        rows: [],
        engine: ENGINE_BADGES.sql,
        execution_time_ms: elapsedMs(t0),
        client_side: true,
      };
    }

    if (/\b(ATTACH|DETACH|LOAD_EXTENSION)\b/i.test(cleaned)) {
      return {
        ok: false,
        stdout: "[Security Sandbox] ATTACH/LOAD_EXTENSION statements are disabled.",
        headers: [],
        rows: [],
        engine: ENGINE_BADGES.sql,
        execution_time_ms: elapsedMs(t0),
        client_side: true,
      };
    }

    let SQL;
    try {
      SQL = await ensureSqlJs(onStatus);
    } catch (_cdnErr) {
      safeStatus(onStatus, "Browser SQLite WASM unavailable — running via server sandbox...");
      return runCloudCompiler("sql", cleaned);
    }

    safeStatus(onStatus, "Running SQLite 3 query in Browser WASM...");
    const execStart = nowMs();
    const db = new SQL.Database();
    try {
      db.run(SQL_SEED_SCRIPT);
      const statements = splitSqlStatements(cleaned);
      const outputBlocks = [];
      let lastHeaders = [];
      let lastRows = [];

      for (let i = 0; i < statements.length; i++) {
        let stmtText = statements[i];
        const upper = stmtText.toUpperCase();
        if (upper.startsWith("SHOW TABLES")) {
          stmtText = "SELECT name AS table_name FROM sqlite_master WHERE type='table' ORDER BY name;";
        } else if (upper.startsWith("DESCRIBE ") || upper.startsWith("DESC ")) {
          const tbl = stmtText.split(/\s+/).pop().replace(/[^a-zA-Z0-9_]/g, "");
          stmtText = `PRAGMA table_info(${tbl});`;
        }

        const stmt = db.prepare(stmtText);
        try {
          const cols = stmt.getColumnNames();
          if (cols && cols.length > 0) {
            const rows = [];
            while (stmt.step() && rows.length < MAX_SQL_ROWS) {
              rows.push(stmt.getAsObject());
            }
            lastHeaders = cols;
            lastRows = rows;
            outputBlocks.push(formatAsciiTable(cols, rows));
          } else {
            stmt.step();
            const modified = typeof db.getRowsModified === "function" ? db.getRowsModified() : 0;
            outputBlocks.push(`[SQL] Query OK, ${modified} row(s) affected.`);
          }
        } finally {
          stmt.free();
        }
      }

      return {
        ok: true,
        stdout: truncateOutput(outputBlocks.join("\n\n")),
        headers: lastHeaders,
        rows: lastRows,
        engine: ENGINE_BADGES.sql,
        execution_time_ms: elapsedMs(execStart),
        client_side: true,
      };
    } catch (err) {
      return {
        ok: false,
        stdout: `[SQL Error]: ${err && err.message ? err.message : String(err)}`,
        headers: [],
        rows: [],
        engine: ENGINE_BADGES.sql,
        execution_time_ms: elapsedMs(execStart),
        client_side: true,
      };
    } finally {
      try {
        db.close();
      } catch (_closeErr) {}
    }
  }

  function resolveElement(elOrSelector) {
    if (!elOrSelector) return null;
    if (typeof elOrSelector === "string" && typeof document !== "undefined") {
      return document.querySelector(elOrSelector);
    }
    return elOrSelector;
  }

  function runHtmlCss(code, iframeEl) {
    const t0 = nowMs();
    const raw = String(code || "");
    const target = resolveElement(iframeEl);
    const isDark = typeof document !== "undefined" && document.documentElement.classList.contains("dark");

    const baseResetCss = `
      <style data-cq-reset="true">
        *, *::before, *::after { box-sizing: border-box; }
        html, body {
          margin: 0;
          padding: 12px;
          font-family: "Plus Jakarta Sans", system-ui, -apple-system, sans-serif;
          background: ${isDark ? "#0b1324" : "#ffffff"};
          color: ${isDark ? "#e2e8f0" : "#0b1c30"};
          line-height: 1.5;
        }
      </style>
    `;

    // If user wrote pure CSS rules with no HTML tags, render a visual demo box styled by their CSS
    const hasHtmlTag = /<[a-zA-Z][\w:-]*(\s|>|\/)/.test(raw);
    let bodyContent = raw;
    if (!hasHtmlTag && raw.trim() && /\{[\s\S]*\}/.test(raw)) {
      bodyContent = `<style>${raw}</style><div class="preview-stage container card box"><p>CodeQuest CSS3 Live Preview</p></div>`;
    }

    let docHtml;
    if (/<!doctype|<html[\s>]/i.test(bodyContent)) {
      if (/<head[\s>]/i.test(bodyContent)) {
        docHtml = bodyContent.replace(/<head([^>]*)>/i, `<head$1>${baseResetCss}`);
      } else {
        docHtml = baseResetCss + bodyContent;
      }
    } else {
      docHtml = `<!DOCTYPE html><html><head><meta charset="utf-8" />${baseResetCss}</head><body>${bodyContent}</body></html>`;
    }

    if (target) {
      target.setAttribute("sandbox", "allow-scripts");
      target.srcdoc = docHtml;
    }

    return Promise.resolve({
      ok: true,
      stdout: "Rendered HTML5/CSS3 live preview in sandboxed iframe.",
      engine: ENGINE_BADGES.htmlcss,
      execution_time_ms: elapsedMs(t0),
      client_side: true,
    });
  }

  function defaultServerBadge(lang) {
    const key = normalizeLanguage(lang);
    return ENGINE_BADGES[key] || `${String(lang || "Code").toUpperCase()} • Cloud Compiler`;
  }

  async function runCloudCompiler(language, code, csrfToken) {
    const t0 = nowMs();
    const langKey = normalizeLanguage(language);
    try {
      const response = await fetch("/api/terminal/execute/", {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCsrfToken(csrfToken),
        },
        body: JSON.stringify({
          language: langKey,
          code: String(code || ""),
        }),
      });

      if (!response.ok) {
        return {
          ok: false,
          stdout: `Cloud compiler request failed (HTTP ${response.status}).`,
          headers: [],
          rows: [],
          engine: defaultServerBadge(langKey),
          execution_time_ms: elapsedMs(t0),
          socratic_hint: "Check your connection and retry.",
          client_side: false,
        };
      }

      const data = await response.json();
      return {
        ok: Boolean(data.ok),
        stdout: String(data.stdout || ""),
        headers: Array.isArray(data.headers) ? data.headers : [],
        rows: Array.isArray(data.rows) ? data.rows : [],
        engine: data.engine || defaultServerBadge(langKey),
        execution_time_ms:
          typeof data.execution_time_ms === "number" ? data.execution_time_ms : elapsedMs(t0),
        socratic_hint: data.socratic_hint || null,
        xp_total: data.xp_total || 0,
        streak: data.streak || 0,
        authenticated: Boolean(data.authenticated),
        client_side: false,
      };
    } catch (err) {
      return {
        ok: false,
        stdout: `Network error contacting /api/terminal/execute/: ${err && err.message ? err.message : String(err)}`,
        headers: [],
        rows: [],
        engine: defaultServerBadge(langKey),
        execution_time_ms: elapsedMs(t0),
        socratic_hint: "Verify local server or internet connection.",
        client_side: false,
      };
    }
  }

  function normalizeLanguage(language) {
    const raw = String(language || "python").toLowerCase().trim();
    if (["py", "python", "python3", "django", "ai", "ai-ml"].includes(raw)) return "python";
    if (["js", "javascript", "es6", "es2024", "node"].includes(raw)) return "javascript";
    if (["sql", "sqlite", "mysql", "postgresql", "postgres"].includes(raw)) return "sql";
    if (["html", "css", "htmlcss", "html5", "css3", "web"].includes(raw)) return "htmlcss";
    if (["c", "c-lang", "c17"].includes(raw)) return "c";
    if (["cpp", "c++", "c++20"].includes(raw)) return "cpp";
    if (["rs", "rust"].includes(raw)) return "rust";
    if (["java", "jdk"].includes(raw)) return "java";
    if (["php", "php8"].includes(raw)) return "php";
    if (["bash", "sh", "shell", "linux", "cli"].includes(raw)) return "bash";
    return raw;
  }

  function stripCommentsAndStrings(src) {
    return String(src || "")
      .replace(/\/\*[\s\S]*?\*\//g, " ")
      .replace(/\/\/[^\n]*/g, " ")
      .replace(/#[^\n]*/g, " ")
      .replace(/(["'`])(?:\\.|(?!\1)[^\\\n])*\1/g, " ");
  }

  function hasRealLoop(code) {
    const cleaned = stripCommentsAndStrings(code);
    return (
      /\bfor\s*\(/.test(cleaned) ||
      /\bfor\s+[a-zA-Z_]\w*(?:\s*,\s*[a-zA-Z_]\w*)*\s+in\b/.test(cleaned) ||
      /\bwhile\b/.test(cleaned) ||
      /\.(forEach|map|filter|reduce)\s*\(/.test(cleaned) ||
      /\bloop\s*\{/.test(cleaned)
    );
  }

  function checkDomExists(code, selector, opts) {
    const sel = String(selector || "").trim();
    if (!sel) return false;
    const minCount = opts && typeof opts.minCount === "number" ? opts.minCount : 1;

    if (typeof DOMParser !== "undefined") {
      try {
        const parser = new DOMParser();
        const doc = parser.parseFromString(String(code || ""), "text/html");
        if (doc.querySelectorAll(sel).length >= minCount) {
          return true;
        }
      } catch (_parseErr) {
        // Invalid selector or parser failure
      }
    }

    const iframeEl = opts && resolveElement(opts.iframeEl || opts.iframe);
    if (iframeEl) {
      try {
        const iDoc = iframeEl.contentDocument;
        if (iDoc && iDoc.querySelectorAll(sel).length >= minCount) {
          return true;
        }
      } catch (_sandboxErr) {
        // Sandboxed iframe without allow-same-origin blocks contentDocument; ignore
      }
    }
    return false;
  }

  function runTests(code, stdout, testsJson, opts = {}) {
    let checks = testsJson;
    if (typeof checks === "string") {
      try {
        checks = JSON.parse(checks);
      } catch (_e) {
        checks = checks
          .split(/\r?\n/)
          .map((line) => line.trim())
          .filter(Boolean)
          .map((line) => ({ type: "output_contains", value: line, desc: line }));
      }
    }

    if (!Array.isArray(checks)) return [];

    const codeStr = String(code || "");
    const outStr = String(stdout || "");

    return checks.map((rawCheck) => {
      const check =
        typeof rawCheck === "string"
          ? { type: "output_contains", value: rawCheck, desc: rawCheck }
          : rawCheck || {};

      const type = String(check.type || check.kind || "output_contains").toLowerCase().trim();
      const targetVal =
        check.value !== undefined
          ? check.value
          : check.expected !== undefined
          ? check.expected
          : check.selector !== undefined
          ? check.selector
          : check.pattern !== undefined
          ? check.pattern
          : "";
      const desc =
        check.desc ||
        check.label ||
        check.description ||
        check.message ||
        `${type}: ${String(targetVal)}`;

      let passed = false;
      if (type === "output_contains") {
        const needle = String(targetVal);
        passed = check.caseInsensitive || check.ignoreCase
          ? outStr.toLowerCase().includes(needle.toLowerCase())
          : outStr.includes(needle);
      } else if (type === "code_contains") {
        const needle = String(targetVal);
        if (check.regex) {
          try {
            passed = new RegExp(needle, check.flags || "").test(codeStr);
          } catch (_rxErr) {
            passed = false;
          }
        } else {
          passed = check.caseInsensitive || check.ignoreCase
            ? codeStr.toLowerCase().includes(needle.toLowerCase())
            : codeStr.includes(needle);
        }
      } else if (type === "ast_loop") {
        passed = hasRealLoop(codeStr);
        if (passed && targetVal) {
          passed = stripCommentsAndStrings(codeStr).includes(String(targetVal));
        }
      } else if (type === "dom_exists") {
        passed = checkDomExists(codeStr, targetVal, {
          minCount: typeof check.min === "number" ? check.min : 1,
          iframeEl: opts.iframeEl || opts.iframe,
        });
      } else if (type === "regex") {
        try {
          const rx = new RegExp(String(targetVal), check.flags || "");
          passed = rx.test(check.target === "code" ? codeStr : outStr);
        } catch (_rxErr) {
          passed = false;
        }
      } else if (type === "not_contains") {
        const hay = check.target === "code" ? codeStr : outStr;
        passed = !hay.includes(String(targetVal));
      }

      return {
        desc,
        passed: Boolean(passed),
        type,
      };
    });
  }

  async function execute(language, code, opts = {}) {
    const lang = normalizeLanguage(language);
    let result;

    if (lang === "python") {
      result = await runPython(code, opts.onStatus);
    } else if (lang === "javascript") {
      result = await runJavaScript(code);
    } else if (lang === "sql") {
      result = await runSql(code, opts.onStatus);
    } else if (lang === "htmlcss") {
      result = await runHtmlCss(code, opts.iframeEl || opts.iframe);
    } else {
      result = await runCloudCompiler(lang, code, opts.csrfToken);
    }

    const testsSpec = opts.testsJson !== undefined ? opts.testsJson : opts.tests;
    if (testsSpec) {
      const checks = runTests(code, result.stdout, testsSpec, opts);
      result.testResults = checks;
      result.allTestsPassed = checks.length > 0 ? checks.every((c) => c.passed) : result.ok;
    }

    return result;
  }

  global.CodeQuestWasm = {
    runPython,
    runJavaScript,
    runSql,
    runHtmlCss,
    runCloudCompiler,
    execute,
    runTests,
    normalizeLanguage,
    hasRealLoop,
    ENGINE_BADGES,
    SQL_SEED_SCRIPT,
  };
})(typeof window !== "undefined" ? window : globalThis);
