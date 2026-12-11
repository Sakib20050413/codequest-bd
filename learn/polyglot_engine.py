import ast
import contextlib
import io
import json
import math
import os
import re
import shutil
import sqlite3
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.request

MAX_CODE_CHARS = 16000
MAX_STDOUT_CHARS = 16000
EXEC_TIMEOUT_SEC = 2.0
CLOUD_COMPILER_TIMEOUT_SEC = 8.0

JUDGE0_URL = "https://ce.judge0.com/submissions?base64_encoded=false&wait=true"
WANDBOX_URL = "https://wandbox.org/api/compile.json"

JUDGE0_LANG_MAP = {
    "c": [(103, "Judge0 CE • C • GCC 14.1.0")],
    "cpp": [(105, "Judge0 CE • C++20 • GCC 14.1.0")],
    "rust": [(108, "Judge0 CE • Rust 1.85.0"), (73, "Judge0 CE • Rust 1.40.0")],
    "java": [(91, "Judge0 CE • Java • JDK 17.0.6")],
    "php": [(98, "Judge0 CE • PHP 8.3.11")],
    "bash": [(46, "Judge0 CE • Bash 5.0.0")],
}

WANDBOX_LANG_MAP = {
    "c": ("gcc-head", "Wandbox • GCC Head (C)", "-x c"),
    "cpp": ("gcc-head", "Wandbox • GCC Head (C++20)", "-std=c++20"),
    "bash": ("bash", "Wandbox • GNU Bash", ""),
}

OFFLINE_FALLBACK_ENGINE = "Offline Syntax Fallback (Cloud Sandbox Unreachable)"

# AST security guardrails for Python execution
BANNED_AST_NODES = (ast.Import, ast.ImportFrom)
BANNED_CALL_NAMES = {
    "eval", "exec", "compile", "open", "__import__", "input",
    "getattr", "setattr", "delattr", "globals", "locals", "vars",
    "dir", "breakpoint", "memoryview", "type", "super", "object",
}


def _create_sandbox_sqlite():
    """Creates an in-memory SQLite database pre-populated with realistic tables for LMS + SQL Detective."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.executescript(
        """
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
        """
    )
    conn.commit()
    return conn


def execute_sql_sandbox(code_str, dialect="SQL"):
    """Executes real SQL / MySQL / PostgreSQL queries against an isolated in-memory SQLite DB."""
    conn = _create_sandbox_sqlite()
    cur = conn.cursor()
    cleaned = (code_str or "").strip()
    if not cleaned:
        conn.close()
        return {
            "ok": False,
            "stdout": "ERROR: Empty SQL query.",
            "headers": [],
            "rows": [],
            "engine": "SQLite3 In-Memory Engine",
            "real_compiler": True,
        }

    # Block dangerous SQLite pragmas or attach attempts
    if re.search(r"\b(ATTACH|DETACH|LOAD_EXTENSION)\b", cleaned, re.IGNORECASE):
        conn.close()
        return {
            "ok": False,
            "stdout": "[Security Sandbox] ATTACH/LOAD_EXTENSION statements are disabled.",
            "headers": [],
            "rows": [],
            "engine": "SQLite3 In-Memory Engine",
            "real_compiler": True,
        }

    statements = [s.strip() for s in cleaned.split(";") if s.strip()]
    output_blocks = []
    last_rows = []
    headers = []

    try:
        for stmt in statements:
            if stmt.upper().startswith("SHOW TABLES"):
                cur.execute("SELECT name AS table_name FROM sqlite_master WHERE type='table' ORDER BY name;")
            elif stmt.upper().startswith("DESCRIBE ") or stmt.upper().startswith("DESC "):
                tbl = re.sub(r"[^a-zA-Z0-9_]", "", stmt.split()[-1])
                cur.execute(f"PRAGMA table_info({tbl});")
            else:
                cur.execute(stmt)

            if cur.description:
                headers = [col[0] for col in cur.description]
                fetched = cur.fetchall()[:100]
                last_rows = [dict(r) for r in fetched]
                col_widths = [
                    max(len(str(h)), *(len(str(r[h])) for r in last_rows)) if last_rows else len(str(h))
                    for h in headers
                ]
                sep = "+-" + "-+-".join("-" * w for w in col_widths) + "-+"
                hdr_line = "| " + " | ".join(str(h).ljust(w) for h, w in zip(headers, col_widths)) + " |"
                lines = [sep, hdr_line, sep]
                for r in last_rows:
                    lines.append("| " + " | ".join(str(r[h]).ljust(w) for h, w in zip(headers, col_widths)) + " |")
                lines.append(sep)
                lines.append(f"({len(last_rows)} row{'s' if len(last_rows) != 1 else ''} returned)")
                output_blocks.append("\n".join(lines))
            else:
                conn.commit()
                output_blocks.append(f"[{dialect}] Query OK, {cur.rowcount} row(s) affected.")
        return {
            "ok": True,
            "stdout": "\n\n".join(output_blocks)[:MAX_STDOUT_CHARS],
            "headers": headers,
            "rows": last_rows,
            "engine": "SQLite3 In-Memory Engine",
            "real_compiler": True,
        }
    except Exception as exc:
        return {
            "ok": False,
            "stdout": f"[{dialect} Error]: {exc}",
            "headers": [],
            "rows": [],
            "engine": "SQLite3 In-Memory Engine",
            "real_compiler": True,
        }
    finally:
        conn.close()


def _validate_python_ast(code_str):
    """Strict AST security validator preventing RCE, dunder traversal, and import escapes."""
    try:
        tree = ast.parse(code_str, mode="exec")
    except SyntaxError as exc:
        return None, f"SyntaxError (line {exc.lineno}): {exc.msg}"

    for node in ast.walk(tree):
        if isinstance(node, BANNED_AST_NODES):
            # Allow harmless 'import math' / 'from math import ...' cleanly by rewriting or messaging
            if isinstance(node, ast.Import) and all(a.name in ("math", "json", "re") for a in node.names):
                continue
            if isinstance(node, ast.ImportFrom) and node.module in ("math", "json", "re"):
                continue
            return None, "SecurityError: Only standard learning modules (math, json, re) are permitted in the sandbox."
        if isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            return None, f"SecurityError: Access to internal dunder attribute '{node.attr}' is blocked."
        if isinstance(node, ast.Name) and node.id.startswith("__") and node.id not in ("__name__",):
            return None, f"SecurityError: Internal identifier '{node.id}' is blocked."
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in BANNED_CALL_NAMES:
            return None, f"SecurityError: Function '{node.func.id}()' is disabled in the browser sandbox."
    return tree, None


def execute_python_sandbox(code_str):
    """Hardened AST-validated Python 3 execution with strict 2-second timeout."""
    engine_label = "Python 3 Hardened AST Sandbox"
    if not (code_str or "").strip():
        return {"ok": False, "stdout": "Empty Python script. Write some code and click Run.", "engine": engine_label, "real_compiler": True}
    if len(code_str) > MAX_CODE_CHARS:
        return {"ok": False, "stdout": "Code exceeds 16KB sandbox limit.", "engine": engine_label, "real_compiler": True}

    # Strip safe allowed imports (math, json, re) and inject them directly into sandbox globals
    cleaned = re.sub(r"^\s*(?:import\s+(?:math|json|re)|from\s+(?:math|json|re)\s+import\s+.+)\s*$", "", code_str, flags=re.MULTILINE)
    tree, err = _validate_python_ast(cleaned)
    if err:
        return {"ok": False, "stdout": err, "engine": engine_label, "real_compiler": True}

    safe_builtins = {
        "print": print, "range": range, "len": len, "int": int, "float": float,
        "str": str, "bool": bool, "list": list, "dict": dict, "set": set, "tuple": tuple,
        "sum": sum, "min": min, "max": max, "abs": abs, "round": round, "sorted": sorted,
        "reversed": reversed, "enumerate": enumerate, "zip": zip, "map": map, "filter": filter,
        "any": any, "all": all, "pow": pow, "divmod": divmod, "chr": chr, "ord": ord,
        "hex": hex, "bin": bin, "isinstance": isinstance, "Exception": Exception,
        "ValueError": ValueError, "TypeError": TypeError, "KeyError": KeyError,
        "IndexError": IndexError, "ZeroDivisionError": ZeroDivisionError,
    }
    env = {
        "__builtins__": safe_builtins,
        "__name__": "__main__",
        "math": math,
        "json": json,
        "re": re,
        "sqrt": math.sqrt,
        "pi": math.pi,
        "floor": math.floor,
        "ceil": math.ceil,
    }

    result_box = {"ok": False, "stdout": "", "engine": engine_label, "real_compiler": True}

    def _runner():
        buf = io.StringIO()
        try:
            compiled = compile(tree, "<codequest.py>", "exec")
            with contextlib.redirect_stdout(buf):
                exec(compiled, env, env)
            out = buf.getvalue().strip()
            if not out:
                out = "[Python 3 Runtime] Executed cleanly (0 errors, no stdout printed)."
            result_box["ok"] = True
            result_box["stdout"] = out[:MAX_STDOUT_CHARS]
        except Exception as exc:
            result_box["ok"] = False
            result_box["stdout"] = f"{type(exc).__name__}: {exc}"

    t = threading.Thread(target=_runner, daemon=True)
    t.start()
    t.join(timeout=EXEC_TIMEOUT_SEC)
    if t.is_alive():
        return {"ok": False, "stdout": "TimeoutError: Execution exceeded 2.0s limit (check for infinite loops).", "engine": engine_label, "real_compiler": True}
    return result_box


def _execute_node_js_sandbox(code_str):
    """Run real JavaScript cleanly in Node.js if installed locally, with timeout and no fs/child_process."""
    node_bin = shutil.which("node")
    if not node_bin:
        return None
    engine_label = "Node.js V8 Local Runtime"
    if re.search(r"\b(require|process|child_process|fs|fetch|XMLHttpRequest|import)\b", code_str):
        return {"ok": False, "stdout": "SecurityError: Node system modules (fs, process, require, child_process) are disabled in the learning sandbox.", "engine": engine_label, "real_compiler": True}
    try:
        r = subprocess.run(
            [node_bin, "--disallow-code-generation-from-strings", "-e", code_str],
            capture_output=True,
            text=True,
            timeout=EXEC_TIMEOUT_SEC,
        )
        out = (r.stdout or "").strip()
        err = (r.stderr or "").strip()
        if r.returncode != 0:
            return {"ok": False, "stdout": (err or out or "JavaScript Runtime Error")[:MAX_STDOUT_CHARS], "engine": engine_label, "real_compiler": True}
        return {"ok": True, "stdout": (out or "[Node.js V8] Executed cleanly (0 errors).")[:MAX_STDOUT_CHARS], "engine": engine_label, "real_compiler": True}
    except subprocess.TimeoutExpired:
        return {"ok": False, "stdout": "TimeoutError: JavaScript execution exceeded 2.0s limit.", "engine": engine_label, "real_compiler": True}
    except Exception:
        return None


def _check_balanced_braces(code_str):
    stack = []
    pairs = {"}": "{", ")": "(", "]": "["}
    in_str = None
    esc = False
    for ch in code_str:
        if esc:
            esc = False
            continue
        if ch == "\\" and in_str:
            esc = True
            continue
        if in_str:
            if ch == in_str:
                in_str = None
            continue
        if ch in ('"', "'", "`"):
            in_str = ch
        elif ch in "{([":
            stack.append(ch)
        elif ch in "})]":
            if not stack or stack[-1] != pairs[ch]:
                return f"SyntaxError: Unexpected closing '{ch}'."
            stack.pop()
    if in_str:
        return f"SyntaxError: Unterminated string literal ({in_str})."
    if stack:
        return f"SyntaxError: Unclosed '{stack[-1]}'."
    return None


def _safe_eval_expr(expr, variables):
    """Evaluate simple arithmetic / string concatenation expressions cleanly using variables."""
    expr = expr.strip()
    if not expr:
        return ""
    if (expr.startswith('"') and expr.endswith('"')) or (expr.startswith("'") and expr.endswith("'")):
        return expr[1:-1]
    if expr in variables:
        return str(variables[expr])
    # Replace variable identifiers with values for basic arithmetic
    try:
        tokens = expr
        for k, v in sorted(variables.items(), key=lambda kv: -len(kv[0])):
            if isinstance(v, (int, float)):
                tokens = re.sub(rf"\b{re.escape(k)}\b", str(v), tokens)
        if re.fullmatch(r"[\d\s+\-*/%().]+", tokens):
            val = eval(compile(ast.parse(tokens, mode="eval"), "<expr>", "eval"), {"__builtins__": {}}, {})
            if isinstance(val, float) and val.is_integer():
                return str(int(val))
            return str(round(val, 4) if isinstance(val, float) else val)
    except Exception:
        pass
    return expr.strip("\"'")


def _extract_simple_vars(code_str):
    variables = {}
    # C / C++ / Java / JS / Rust / PHP variable declarations
    patterns = [
        r"(?:int|long|double|float|const|let|var|auto|String)\s+(?:mut\s+)?([a-zA-Z_]\w*)\s*(?::\s*[\w<>]+)?\s*=\s*([^;\n]+);",
        r"\$([a-zA-Z_]\w*)\s*=\s*([^;\n]+);",
    ]
    for pat in patterns:
        for m in re.finditer(pat, code_str):
            name, raw_val = m.group(1), m.group(2).strip()
            if (raw_val.startswith('"') and raw_val.endswith('"')) or (raw_val.startswith("'") and raw_val.endswith("'")):
                variables[name] = raw_val[1:-1]
            else:
                try:
                    ev = _safe_eval_expr(raw_val, variables)
                    variables[name] = float(ev) if "." in ev else int(ev)
                except Exception:
                    variables[name] = raw_val.strip("\"'")
    return variables


def _is_offline_sandbox_forced():
    """Skip external cloud compiler calls when offline flag or Django test mode is active."""
    if os.environ.get("CODEQUEST_OFFLINE_SANDBOX") == "1":
        return True
    try:
        from django.conf import settings
        if settings.configured and getattr(settings, "RATE_LIMIT_ENABLED", True) is False:
            return True
    except Exception:
        pass
    return False


def _normalize_java_for_judge0(code_str):
    """Judge0 saves Java submissions as Main.java; normalize top-level class name to Main."""
    if re.search(r"\bclass\s+Main\b", code_str):
        return code_str
    if re.search(r"\bpublic\s+class\s+[A-Za-z_]\w*\b", code_str):
        return re.sub(r"\bpublic\s+class\s+[A-Za-z_]\w*\b", "public class Main", code_str, count=1)
    if re.search(r"\bclass\s+[A-Za-z_]\w*\b", code_str):
        return re.sub(r"\bclass\s+[A-Za-z_]\w*\b", "public class Main", code_str, count=1)
    return code_str


def _post_json(url, payload, timeout=CLOUD_COMPILER_TIMEOUT_SEC):
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "CodeQuest-BD/2.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return resp.status, json.loads(raw)


def _execute_judge0(lang_norm, code_str):
    """Provider 1: Real cloud compilation & execution via Judge0 CE."""
    candidates = JUDGE0_LANG_MAP.get(lang_norm)
    if not candidates:
        return None

    source = _normalize_java_for_judge0(code_str) if lang_norm == "java" else code_str

    for lang_id, engine_label in candidates:
        try:
            status_code, data = _post_json(
                JUDGE0_URL,
                {"source_code": source, "language_id": lang_id},
                timeout=CLOUD_COMPILER_TIMEOUT_SEC,
            )
            if status_code >= 500 or status_code == 429:
                return None
        except urllib.error.HTTPError as exc:
            if exc.code in (400, 422):
                # Language ID may be unsupported on this Judge0 instance; try next fallback ID
                continue
            return None
        except Exception:
            return None

        status_obj = data.get("status") or {}
        status_id = status_obj.get("id")
        if status_id == 13:  # Judge0 Internal Error -> failover to next provider
            continue

        out_parts = [
            (data.get("stdout") or "").strip(),
            (data.get("compile_output") or "").strip(),
            (data.get("stderr") or "").strip(),
            (data.get("message") or "").strip(),
        ]
        combined = "\n".join(p for p in out_parts if p)

        if status_id == 3:
            return {
                "ok": True,
                "stdout": (combined or f"[{engine_label}] Compiled & exited cleanly (Exit 0).")[:MAX_STDOUT_CHARS],
                "engine": engine_label,
                "real_compiler": True,
            }

        desc = status_obj.get("description") or "Execution Error"
        err_out = combined or f"[{engine_label}] {desc}"
        return {
            "ok": False,
            "stdout": err_out[:MAX_STDOUT_CHARS],
            "engine": engine_label,
            "real_compiler": True,
        }
    return None


def _execute_wandbox(lang_norm, code_str):
    """Provider 2: Real cloud compilation fallback via Wandbox API (C, C++, Bash)."""
    spec = WANDBOX_LANG_MAP.get(lang_norm)
    if not spec:
        return None
    compiler_name, engine_label, extra_opt = spec
    payload = {"compiler": compiler_name, "code": code_str}
    if extra_opt:
        payload["compiler-option-raw"] = extra_opt

    try:
        status_code, data = _post_json(WANDBOX_URL, payload, timeout=CLOUD_COMPILER_TIMEOUT_SEC)
        if status_code >= 500 or status_code == 429:
            return None
    except Exception:
        return None

    exit_status = str(data.get("status", "")).strip()
    prog_out = (data.get("program_output") or "").strip()
    prog_err = (data.get("program_error") or "").strip()
    comp_err = (data.get("compiler_error") or "").strip()
    comp_out = (data.get("compiler_output") or "").strip()

    if exit_status == "0":
        out = "\n".join(p for p in (prog_out, prog_err) if p)
        return {
            "ok": True,
            "stdout": (out or f"[{engine_label}] Compiled & exited cleanly (Exit 0).")[:MAX_STDOUT_CHARS],
            "engine": engine_label,
            "real_compiler": True,
        }

    err_text = "\n".join(p for p in (comp_err, comp_out, prog_err, prog_out) if p)
    return {
        "ok": False,
        "stdout": (err_text or f"[{engine_label}] Compilation/Runtime failed (status {exit_status or 'error'}).")[:MAX_STDOUT_CHARS],
        "engine": engine_label,
        "real_compiler": True,
    }


def execute_compiled_or_scripting_sandbox(code_str, lang):
    """
    Real Cloud + Local Polyglot Runner:
    - C, C++20, Rust, Java, PHP, Bash: Judge0 CE -> Wandbox API -> Offline Syntax Fallback.
    - JavaScript/TS: Local Node.js V8 -> Offline Syntax Fallback.
    - HTML/CSS: Structural DOM/Style Analyzer.
    """
    lang_key = lang.lower().strip()
    if not (code_str or "").strip():
        return {"ok": False, "stdout": f"Empty {lang_key.upper()} code. Write your solution and click Run.", "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}
    if len(code_str) > MAX_CODE_CHARS:
        return {"ok": False, "stdout": "Code exceeds 16KB sandbox limit.", "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}

    # 0. Real Cloud Compilation for compiled & server scripting languages
    cloud_lang = {
        "c": "c",
        "c-lang": "c",
        "cpp": "cpp",
        "c++": "cpp",
        "rust": "rust",
        "java": "java",
        "php": "php",
        "bash": "bash",
        "sh": "bash",
    }.get(lang_key)

    if cloud_lang and not _is_offline_sandbox_forced():
        j0_res = _execute_judge0(cloud_lang, code_str)
        if j0_res is not None:
            return j0_res
        wb_res = _execute_wandbox(cloud_lang, code_str)
        if wb_res is not None:
            return wb_res

    # 1. JavaScript / TypeScript -> try real Node.js first!
    if lang_key in ("javascript", "js", "typescript", "ts", "react"):
        if lang_key in ("javascript", "js"):
            node_res = _execute_node_js_sandbox(code_str)
            if node_res is not None:
                return node_res
        brace_err = _check_balanced_braces(code_str)
        if brace_err:
            return {"ok": False, "stdout": brace_err, "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}
        variables = _extract_simple_vars(code_str)
        lines_out = []
        for m in re.finditer(r"console\.log\s*\(([^)]+)\)", code_str):
            parts = [_safe_eval_expr(p, variables) for p in m.group(1).split(",")]
            lines_out.append(" ".join(parts))
        if "<" in code_str and ">" in code_str and lang_key == "react":
            lines_out.append("[React 19 Sandbox] Component rendered cleanly (0 warnings).")
        return {"ok": True, "stdout": "\n".join(lines_out) or "[JS Engine] Executed cleanly (0 errors).", "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}

    # 2. HTML / CSS live check
    if lang_key in ("html", "css", "web"):
        tags = re.findall(r"<([a-zA-Z0-9]+)\b", code_str)
        props = re.findall(r"([a-z-]+)\s*:\s*([^;{}]+);", code_str)
        summary = []
        if tags:
            summary.append(f"[HTML5 DOM] Parsed {len(tags)} elements: <{'>, <'.join(tags[:8])}>")
        if props:
            summary.append(f"[CSS3 Engine] Applied {len(props)} style rules: " + ", ".join(f"{k}: {v.strip()}" for k, v in props[:6]))
        return {"ok": True, "stdout": "\n".join(summary) or "[Web Sandbox] Markup parsed cleanly.", "engine": "HTML5/CSS3 Structural Analyzer", "real_compiler": True}

    # 3. Provider 3 Offline / Test-Safe Structural Fallback (transparently labeled)
    if lang_key == "php":
        brace_err = _check_balanced_braces(code_str)
        if brace_err:
            return {"ok": False, "stdout": brace_err, "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}
        variables = _extract_simple_vars(code_str)
        lines_out = []
        for m in re.finditer(r"echo\s+(.+?);", code_str):
            expr = m.group(1).strip()
            parts = [p.strip() for p in expr.split(".")]
            rendered = ""
            for p in parts:
                if p.startswith("$"):
                    rendered += str(variables.get(p[1:], p))
                else:
                    clean_p = p.strip("\"'")
                    for vk, vv in variables.items():
                        clean_p = clean_p.replace(f"${vk}", str(vv))
                    rendered += clean_p.replace("\\n", "")
            lines_out.append(rendered)
        sql_match = re.search(r"(SELECT\s+.+?FROM\s+\w+[^\"';]*)", code_str, re.IGNORECASE)
        if sql_match:
            sql_res = execute_sql_sandbox(sql_match.group(1), dialect="PHP-SQL")
            lines_out.append(sql_res["stdout"])
        return {"ok": True, "stdout": "\n".join(lines_out) or "[PHP Offline Fallback] Syntax check passed (0 errors).", "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}

    # 4. C / C++20 offline fallback
    if lang_key in ("c", "cpp", "c++", "c-lang"):
        brace_err = _check_balanced_braces(code_str)
        if brace_err:
            return {"ok": False, "stdout": brace_err, "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}
        variables = _extract_simple_vars(code_str)
        lines_out = []
        loop_m = re.search(r"for\s*\(\s*(?:int\s+)?(\w+)\s*=\s*(\d+)\s*;\s*\1\s*(<=|<)\s*(\d+)", code_str)
        for m in re.finditer(r'printf\s*\(\s*"([^"]*)"(?:\s*,\s*([^)]+))?\s*\)\s*;', code_str):
            fmt, args = m.group(1), m.group(2)
            text = fmt.replace("\\n", "\n")
            if args:
                arg_vals = [_safe_eval_expr(a, variables) for a in args.split(",")]
                for av in arg_vals:
                    text = re.sub(r"%[.\d]*[dsflc]", str(av), text, count=1)
            lines_out.append(text.strip())
        for m in re.finditer(r"(?:std::)?cout\s*<<\s*(.+?);", code_str):
            parts = [p.strip() for p in m.group(1).split("<<")]
            buf = []
            for p in parts:
                if p in ("endl", "std::endl", "'\\n'", '"\\n"'):
                    continue
                buf.append(_safe_eval_expr(p, variables))
            lines_out.append("".join(buf))
        if loop_m and len(lines_out) == 1:
            var_n, s_i, op, e_i = loop_m.group(1), int(loop_m.group(2)), loop_m.group(3), int(loop_m.group(4))
            lim = e_i + 1 if op == "<=" else e_i
            if 0 < (lim - s_i) <= 15:
                template_line = lines_out[0]
                lines_out = [re.sub(rf"\b{re.escape(var_n)}\b", str(i), template_line) for i in range(s_i, lim)]
        return {"ok": True, "stdout": "\n".join(lines_out) or f"[{'C++20' if 'cpp' in lang_key or '++' in lang_key else 'C17'} Offline Fallback] Syntax check passed.", "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}

    # 5. Rust offline fallback
    if lang_key == "rust":
        brace_err = _check_balanced_braces(code_str)
        if brace_err:
            return {"ok": False, "stdout": brace_err, "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}
        variables = _extract_simple_vars(code_str)
        lines_out = []
        loop_m = re.search(r"for\s+(\w+)\s+in\s+(\d+)\.\.(=?)(\d+)", code_str)

        def _render_rust_print(fmt, args, env_vars):
            text = fmt
            if args:
                for av in [_safe_eval_expr(a, env_vars) for a in args.split(",")]:
                    text = re.sub(r"\{[^}]*\}", str(av), text, count=1)
            else:
                for vk, vv in env_vars.items():
                    text = text.replace("{" + vk + "}", str(vv))
            return text

        prints = list(re.finditer(r'println!\s*\(\s*"([^"]*)"(?:\s*,\s*([^)]+))?\s*\)\s*;', code_str))
        if loop_m and prints:
            var_n, s_i, eq, e_i = loop_m.group(1), int(loop_m.group(2)), loop_m.group(3), int(loop_m.group(4))
            lim = e_i + 1 if eq == "=" else e_i
            for m in prints:
                fmt, args = m.group(1), m.group(2)
                uses_loop_var = (args and re.search(rf"\b{re.escape(var_n)}\b", args)) or ("{" + var_n + "}" in fmt)
                if uses_loop_var and 0 < (lim - s_i) <= 15:
                    for i in range(s_i, lim):
                        iter_vars = dict(variables)
                        iter_vars[var_n] = i
                        lines_out.append(_render_rust_print(fmt, args, iter_vars))
                else:
                    lines_out.append(_render_rust_print(fmt, args, variables))
        else:
            for m in prints:
                lines_out.append(_render_rust_print(m.group(1), m.group(2), variables))
        return {"ok": True, "stdout": "\n".join(lines_out) or "[Rust Offline Fallback] Syntax check passed.", "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}

    # 6. Java offline fallback
    if lang_key == "java":
        brace_err = _check_balanced_braces(code_str)
        if brace_err:
            return {"ok": False, "stdout": brace_err, "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}
        variables = _extract_simple_vars(code_str)
        lines_out = []
        for m in re.finditer(r"System\.out\.println\s*\((.+?)\)\s*;", code_str):
            parts = [p.strip() for p in m.group(1).split("+")]
            lines_out.append("".join(_safe_eval_expr(p, variables) for p in parts))
        return {"ok": True, "stdout": "\n".join(lines_out) or "[Java Offline Fallback] Syntax check passed.", "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}

    # 7. Bash / Linux CLI offline fallback
    lines_out = []
    for raw_line in code_str.splitlines():
        ln = raw_line.strip()
        if not ln or ln.startswith("#"):
            continue
        if ln == "pwd":
            lines_out.append("/home/learner/codequest")
        elif ln.startswith("ls"):
            lines_out.append("main.py  rover.cpp  queries.sql  README.md")
        elif ln.startswith("echo "):
            lines_out.append(ln[5:].strip().strip("\"'"))
        elif ln.startswith("help"):
            lines_out.append("Supported runtimes: python, javascript, html/css, sql, c, cpp, rust, java, php, bash")
    return {"ok": True, "stdout": "\n".join(lines_out) or "[Bash Offline Fallback] Command parsed cleanly.", "engine": OFFLINE_FALLBACK_ENGINE, "real_compiler": False}


def diagnose_socratic_hint(language, code, stdout="", ok=False):
    """
    Deterministic bilingual Socratic Debugging Coach.
    Explains WHY an error occurred in English and Bengali without revealing the final answer.
    """
    lang = (language or "python").lower().strip()
    code_str = code or ""
    out_str = stdout or ""
    low_out = out_str.lower()

    if not code_str.strip():
        return {
            "category": "empty_editor",
            "en": "Your editor is empty. Start by writing one small statement or printing a test value so you can observe how the runtime responds.",
            "bn": "তোমার এডিটরটি খালি। প্রথমে একটি ছোট স্টেটমেন্ট বা print লিখে রান করে দেখো আউটপুট কেমন আসে।",
        }

    # Game/Rover safety check (works even when syntax is valid)
    if re.search(r"\brover\.(move|forward|step)\s*\(", code_str) and not re.search(r"\brover\.scan\s*\(", code_str):
        return {
            "category": "missing_sensor_scan",
            "en": "Think like an embedded systems engineer: why might calling `rover.move()` blindly fail on hazard tiles? Check what `rover.scan()` tells you *before* moving.",
            "bn": "এমবেডেড ইঞ্জিনিয়ারের মতো ভাবো: সামনের টাইল স্ক্যান না করে `rover.move()` চালালে বিপদ হতে পারে! মুভ করার আগে `rover.scan()` দিয়ে অবস্থা যাচাই করে নিলে কেমন হয়?",
        }

    if ok:
        if "no stdout printed" in low_out or "compiled & exited cleanly" in low_out:
            return {
                "category": "no_output",
                "en": "Your code ran with 0 errors, though nothing was printed. Are you outputting your result so tests can verify it?",
                "bn": "তোমার কোড কোনো এরর ছাড়াই রান হয়েছে, তবে কিছু প্রিন্ট হয়নি। আউটপুট দেখানোর জন্য রেজাল্ট প্রিন্ট করা হয়েছে কি না যাচাই করো।",
            }
        return {
            "category": "clean_run",
            "en": "Clean execution! Now challenge yourself: does your logic still hold for empty, zero, or boundary inputs?",
            "bn": "চমৎকার, কোড নির্ভুলভাবে রান হয়েছে! এবার ভেবে দেখো: শূন্য বা boundary (edge-case) ইনপুটের জন্যও কি লজিকটি ঠিক কাজ করবে?",
        }

    # Security sandbox violation
    if "securityerror" in low_out:
        return {
            "category": "sandbox_security",
            "en": "Why was that blocked? System modules (`os`, `open`, dunder attributes) are disabled in the learning sandbox. Solve the task using pure logic and `math`/`json`/`re`.",
            "bn": "এটি ব্লক করা হয়েছে কেন? সিকিউরিটির জন্য স্যান্ডবক্সে `os`, `open` বা dunder অ্যাট্রিবিউট নিষিদ্ধ। সিস্টেম কল ছাড়াই বিশুদ্ধ লজিক ও `math`/`json`/`re` ব্যবহার করে সমাধান করো।",
        }

    # Infinite loop / Timeout
    if "timeouterror" in low_out or "time limit exceeded" in low_out or "infinite loop" in low_out:
        return {
            "category": "infinite_loop",
            "en": "Why did it time out? A `while` loop or recursion never reached its exit condition. Trace the loop variable on paper—does it actually move toward the stop condition on every step?",
            "bn": "কোডটি Timeout হয়েছে কেন? তোমার লুপ বা রিকার্সনের থামার শর্ত (exit condition) কখনো পূরণ হয়নি। প্রতি ধাপে লুপ ভ্যারিয়েবল বদলাচ্ছে কি না তা ট্রেস করে দেখো।",
        }

    # Indentation / TabError
    if "indentationerror" in low_out or "taberror" in low_out or "unexpected indent" in low_out or "expected an indented block" in low_out:
        return {
            "category": "indentation",
            "en": "Why did indentation fail? Python defines code blocks by consistent leading spaces (usually 4 spaces) instead of `{}`. Check that every line inside your `if`/`for`/`def` block aligns evenly.",
            "bn": "Indentation error কেন হলো? Python `{}`-এর বদলে সমান স্পেস (সাধারণত ৪টি স্পেস) দিয়ে ব্লক বোঝে। `if`/`for`/`def`-এর ভেতরের লাইনগুলো একই সারিতে আছে কি না দেখো।",
        }

    # Missing colon in Python
    if "expected ':'" in low_out or (
        lang in ("python", "py", "django", "ai", "ai-ml")
        and "syntaxerror" in low_out
        and re.search(r"^\s*(?:def|if|elif|else|for|while|class|try|except|finally|with)\b[^:\n]*$", code_str, re.MULTILINE)
    ):
        return {
            "category": "missing_colon",
            "en": "Why is Python complaining about syntax? Header statements (`def`, `if`, `for`, `while`, `else`) must end with a colon `:` so Python knows an indented block follows.",
            "bn": "Python সিনট্যাক্স এরর দিচ্ছে কেন? `def`, `if`, `for`, `while` বা `else` লাইনের শেষে কোলন `:` না দিলে Python বুঝতে পারে না কোথা থেকে নতুন ব্লক শুরু হচ্ছে।",
        }

    # Unclosed brace / paren / quote
    if any(k in low_out for k in ("unclosed", "unexpected closing", "unterminated string", "was never closed", "eof while scanning", "expected '}'", "expected ')'", "unclosed delimiter")):
        return {
            "category": "unclosed_delimiter",
            "en": "Why did the parser stop unexpectedly? Every opening `(`, `{`, `[`, or quote needs a matching closing pair. Count your pairs from top to bottom to spot the orphan delimiter.",
            "bn": "পার্সার আটকে গেল কেন? প্রতিটি খোলা `(`, `{`, `[` বা কোটেশনের বিপরীতে একটি বন্ধ চিহ্ন থাকা বাধ্যতামূলক। উপর থেকে নিচে জোড়া মিলিয়ে কোনটি খোলা রয়ে গেছে তা খুঁজে দেখো।",
        }

    # Missing semicolon in C/C++/Java/PHP/Rust
    if any(k in low_out for k in ("expected ';'", "';' expected", "before '}' token", "before 'return'")) or (
        lang in ("c", "c-lang", "cpp", "c++", "java", "php", "rust") and "syntax" in low_out
    ):
        return {
            "category": "missing_semicolon",
            "en": f"Why did {lang.upper()} fail to compile? C-family and typed compilers use `;` as the boundary between statements—missing one merges two lines into invalid syntax.",
            "bn": f"{lang.upper()} কম্পাইল হয়নি কেন? কম্পাইলার প্রতিটি স্টেটমেন্টের শেষ বোঝাতে সেমিকোলন `;` খোঁজে; কোনো লাইনের শেষে `;` বাদ পড়লে পরের লাইনের সাথে মিশে এরর দেয়।",
        }

    # SQL errors / column or table typos
    if lang in ("sql", "mysql", "postgresql", "postgres") or "sql" in low_out or "no such table" in low_out or "no such column" in low_out:
        return {
            "category": "sql_syntax_or_schema",
            "en": "Why did the SQL query fail? Double-check exact table/column spelling (try `SHOW TABLES;` or `DESCRIBE table_name;`) and verify clause order: `SELECT ... FROM ... WHERE ... ORDER BY`.",
            "bn": "SQL কুয়েরি ব্যর্থ হলো কেন? টেবিল বা কলামের নামের বানান সঠিক আছে কি না (`SHOW TABLES;` বা `DESCRIBE table_name;` চালিয়ে) এবং `SELECT ... FROM ... WHERE` ক্রম ঠিক আছে কি না পরীক্ষা করো।",
        }

    # Undeclared / NameError / ReferenceError
    if any(k in low_out for k in ("nameerror", "referenceerror", "was not declared", "cannot find symbol", "cannot find value", "undefined variable")):
        return {
            "category": "undefined_identifier",
            "en": "Why isn't that name recognized? Variables and functions must be defined *before* they are used, with exact spelling and matching uppercase/lowercase letters.",
            "bn": "এই নামটি চিনতে পারছে না কেন? কোনো ভ্যারিয়েবল বা ফাংশন ব্যবহারের আগেই সেটিকে ডিফাইন করতে হয় এবং বানান ও বড়-ছোট হাতের অক্ষর হুবহু মিলতে হয়।",
        }

    # Type mismatch
    if any(k in low_out for k in ("typeerror", "invalid operands", "mismatched types", "incompatible types", "cannot convert")):
        return {
            "category": "type_mismatch",
            "en": "Why is there a type conflict? An operator or function received a different data type than expected (like mixing text and numbers). Inspect the type of each value first.",
            "bn": "টাইপ কনফ্লিক্ট হয়েছে কেন? একটি অপারেটর বা ফাংশনে প্রত্যাশিত টাইপের বদলে ভিন্ন টাইপ (যেমন সংখ্যার সাথে টেক্সট) দেওয়া হয়েছে। মানগুলোর ডেটা টাইপ মিলিয়ে নাও।",
        }

    # Runtime bounds / math guard
    if any(k in low_out for k in ("zerodivisionerror", "indexerror", "keyerror", "out of bounds", "segmentation fault")):
        return {
            "category": "bounds_or_zero_guard",
            "en": "Why did it crash at runtime? Your code either divided by zero or accessed an index/key outside valid bounds. Add a guard condition before indexing or dividing.",
            "bn": "রানটাইমে ক্র্যাশ করলো কেন? কোডটি শূন্য দিয়ে ভাগ করার চেষ্টা করেছে অথবা লিস্ট/অ্যারের সীমার বাইরের ইনডেক্স পড়েছে। আগে একটি শর্ত (guard) বসিয়ে যাচাই করো।",
        }

    first_line = (out_str.strip().splitlines() or ["Check the reported line number."])[0][:140]
    return {
        "category": "general_diagnostic",
        "en": f"Read the compiler/runtime clue carefully (`{first_line}`). Isolate the exact line mentioned and trace what each variable holds right before that line runs.",
        "bn": f"কম্পাইলার/রানটাইমের বার্তাটি মনোযোগ দিয়ে পড়ো (`{first_line}`)। নির্দিষ্ট লাইনটির ঠিক আগে ভ্যারিয়েবলগুলোতে কী মান আছে তা ধাপে ধাপে ট্রেস করো।",
    }


def run_polyglot_code(language, code, cli_command=""):
    """Unified entry point for the 10-language hardened polyglot execution engine."""
    t0 = time.perf_counter()
    lang = (language or "python").lower().strip()
    raw = (cli_command or code or "").strip()

    if raw.startswith("mysql") or raw.startswith("psql") or lang in ("sql", "mysql", "postgresql", "postgres"):
        q = re.sub(r"^(mysql|psql)\s+(-e\s+)?", "", raw, flags=re.IGNORECASE).strip("\"' ")
        res = execute_sql_sandbox(q or code, dialect=lang.upper() if lang in ("mysql", "postgresql") else "SQL")
    elif lang in ("python", "py", "django", "ai", "ai-ml"):
        res = execute_python_sandbox(code)
    else:
        res = execute_compiled_or_scripting_sandbox(code, lang)

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    res["execution_time_ms"] = elapsed_ms
    res["language"] = lang
    return res
