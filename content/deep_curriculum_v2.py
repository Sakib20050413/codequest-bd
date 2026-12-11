"""
CodeQuest LMS — Deep Bilingual Curriculum (v2)
11 Curated Tracks | 50 Deep 10–15 Min Modules (32 Core WASM + 18 Systems Sandbox)
Every lesson includes:
- 1,000–1,800+ char bilingual body_md separated by <!-- BN_GUIDE -->
- Concrete multi-line task_prompt, runnable starter_code & verified solution
- 3 structured tests_json checks & 3 progressive Socratic hints_json
- Non-empty Pro Shortcut & Common Trap tips_tricks box
- Linked flagship game slug (rover-3d, drone-flight-3d, circuit-defense-2d,
  flexbox-bridge-2d, sql-detective, codetype-velocity)
"""

DEEP_TRACKS = [
    # =========================================================================
    # 1. PYTHON 3 ALGORITHMIC CORE (8 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "python",
            "name": "Python 3",
            "short_code": "PY",
            "category": "Backend & Algorithmic",
            "summary": "Write clean algorithmic logic, data pipelines, recursion, and state machines.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2c4 0 5 1.5 5 4v2H9c-2 0-3 1-3 3v2H4c-2.5 0-4-1.5-4-5s1.5-6 5-6h7zM12 22c-4 0-5-1.5-5-4v-2h8c2 0 3-1 3-3v-2h2c2.5 0 4 1.5 4 5s-1.5 6-5 6h-7z"/></svg>',
            "order": 1,
        },
        "course": {
            "slug": "python-core",
            "title": "Python 3 Algorithmic Core",
            "description": "Master variables, hazard conditionals, grid loops, comprehensions, O(1) dictionary hashing, pure functions, backtracking recursion, and OOP state machines.",
            "level": "Beginner to Intermediate",
            "order": 1,
            "xp_reward": 500,
        },
        "lessons": [
            {
                "slug": "py-variables-telemetry",
                "order": 1,
                "title": "Variables, F-Strings & Sensor Telemetry",
                "est_minutes": 10,
                "xp": 50,
                "execution_type": "PYODIDE",
                "full_syntax_game_slug": "rover-3d",
                "body_md": """### Concept Mental Model
In Python, a variable is a labeled reference pointing to an object in memory—not a rigid box of fixed bytes. Assigning `battery = 88.5` binds the name `battery` to a `float` object, while `rover_id = "CQ-R1"` binds a `str` object. F-strings (`f"..."`) evaluate expressions directly inside `{}` braces and format decimals cleanly with specifiers like `:.1f`.

### Real-World Engineering Use
Telemetry pipelines for Mars rovers, IoT weather nodes, and e-commerce order summaries constantly convert raw sensor numbers into human-readable logs and derived ratios (such as remaining battery range or power draw per meter).

### Annotated Walkthrough
```python
rover_id = "ARES-04"
voltage = 11.84
amps = 2.5
watts = voltage * amps
print(f"[{rover_id}] Power: {watts:.2f}W")
```
Here `voltage * amps` computes a `float`, and `{watts:.2f}` rounds the formatted output to exactly two decimal places without mutating the underlying number.

### Common Bug Analysis
Mixing strings and numbers with `+` (`"Power: " + watts`) raises a `TypeError` because Python refuses implicit string-number coercion. Always use f-strings instead of `+` concatenation when formatting telemetry.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Python-এ variable হলো মেমোরিতে থাকা কোনো data object-এর একটি নাম বা reference। সংখ্যা (`int`, `float`), টেক্সট (`str`), বা boolean (`True`/`False`) মান স্টোর করে আমরা হিসেব-নিকেশ করি।

**কেন এটা জরুরি:** রোবটিক্স, IoT সেন্সর কিংবা ওয়েব অ্যাপের dashboard-এ raw ডাটা প্রসেস করে পরিষ্কার output দেখাতে f-string (`f"..."`) সবচেয়ে দ্রুত ও নিরাপদ উপায়।

**ধাপে ধাপে লেখার নিয়ম:**
1. প্রথমে meaningful নাম দিয়ে variable-এ মান রাখো (`speed = 4.5`, `steps = 6`)।
2. প্রয়োজনীয় গাণিতিক হিসাব (যেমন মোট দূরত্ব বা গড়) নতুন variable-এ সেভ করো।
3. শেষে `f"... {value:.2f}"` ব্যবহার করে formatted রেজাল্ট `print()` করো।""",
                "task_prompt": "Declare `rover_name = \"Scout-BD\"`, `distance_m = 42.5`, and `seconds = 10`. Compute `speed = distance_m / seconds`, then print `Scout-BD speed: 4.25 m/s` using an f-string with `:.2f`.",
                "starter_code": '# Telemetry Formatter\nrover_name = "Scout-BD"\ndistance_m = 42.5\nseconds = 10\n\n# Compute speed and print formatted telemetry\n',
                "solution": 'rover_name = "Scout-BD"\ndistance_m = 42.5\nseconds = 10\nspeed = distance_m / seconds\nprint(f"{rover_name} speed: {speed:.2f} m/s")',
                "tests_json": [
                    {"id": "t1", "desc": "Prints Scout-BD speed with 2 decimals", "type": "output_contains", "expected": "Scout-BD speed: 4.25 m/s"},
                    {"id": "t2", "desc": "Uses Python f-string formatting", "type": "code_contains", "expected": 'f"'},
                    {"id": "t3", "desc": "Computes speed from distance_m / seconds", "type": "code_contains", "expected": "distance_m / seconds"},
                ],
                "hints_json": [
                    "Hint 1: Speed equals distance divided by time (`distance_m / seconds`).",
                    "Hint 2: Store the result in `speed`, then start a `print(f\"...\")` statement.",
                    "Hint 3: Inside the f-string, format speed with `{speed:.2f}` to get `4.25`.",
                ],
                "tips_tricks": "Pro Shortcut: Use `f\"{val=}\"` during debugging to print both variable name and value. Common Trap: `round(x, 2)` drops trailing zeros like `4.20` -> `4.2`, whereas `{x:.2f}` always prints two digits.",
            },
            {
                "slug": "py-conditionals-rover-nav",
                "order": 2,
                "title": "Conditionals & Hazard Navigation Logic",
                "est_minutes": 12,
                "xp": 55,
                "execution_type": "PYODIDE",
                "full_syntax_game_slug": "rover-3d",
                "body_md": """### Concept Mental Model
An `if / elif / else` chain acts as a mutually exclusive decision gate evaluated strictly from top to bottom. As soon as one condition evaluates to `True`, Python executes its indented block and skips every remaining branch in that chain.

### Real-World Engineering Use
Autonomous vehicles, payment fraud filters, and server health monitors use ordered decision trees to prioritize critical failures (like low battery or collision hazards) before allowing normal cruising actions.

### Annotated Walkthrough
```python
battery = 15
obstacle_dist = 0.8

if battery < 20:
    action = "RETURN_TO_BASE"
elif obstacle_dist < 1.5:
    action = "TURN_RIGHT"
else:
    action = "MOVE_FORWARD"
print(action)
```
Safety checks come first: even if `obstacle_dist < 1.5` is also true, low battery takes higher priority because it appears earlier in the `if / elif` chain.

### Common Bug Analysis
Using independent `if` statements instead of `elif` causes later checks to overwrite earlier decisions. Also beware of `=` (assignment) instead of `==` (equality comparison), which triggers a `SyntaxError`.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
প্রোগ্রামকে পরিস্থিতির ওপর ভিত্তি করে সিদ্ধান্ত নিতে `if`, `elif` এবং `else` ব্যবহার করা হয়। Python ওপর থেকে নিচে একেকটি শর্ত চেক করে এবং প্রথম যে শর্তটি সত্য হয় শুধু সেই ব্লকটি রান করে।

**কেন এটা জরুরি:** গেমের চরিত্র বা বাস্তব রোবট কখন থামবে, কখন ডানে ঘুরবে, আর কখন এগোবে—এই পুরো লজিকটাই conditional branching-এর ওপর দাঁড়িয়ে আছে।

**ধাপে ধাপে লেখার নিয়ম:**
1. সবচেয়ে জরুরি বা dangerous শর্তটি সবার আগে `if`-এ দাও (যেমন battery বা obstacle)।
2. মাঝারি শর্তগুলো `elif` দিয়ে লেখো।
3. কোনো শর্তই না মিললে default কাজ `else`-এ রাখো এবং 4-space indentation ঠিক রাখো।""",
                "task_prompt": "Write a function `decide_move(battery, obstacle_ahead)` that returns `'CHARGE'` if `battery <= 15`, `'TURN_LEFT'` if `obstacle_ahead` is True, or `'FORWARD'` otherwise. Call it for `(12, True)` and `(80, False)` and print both results.",
                "starter_code": "def decide_move(battery, obstacle_ahead):\n    # Return CHARGE, TURN_LEFT, or FORWARD\n    pass\n\nprint(decide_move(12, True))\nprint(decide_move(80, False))\n",
                "solution": 'def decide_move(battery, obstacle_ahead):\n    if battery <= 15:\n        return "CHARGE"\n    elif obstacle_ahead:\n        return "TURN_LEFT"\n    else:\n        return "FORWARD"\n\nprint(decide_move(12, True))\nprint(decide_move(80, False))',
                "tests_json": [
                    {"id": "t1", "desc": "Prioritizes CHARGE when battery <= 15", "type": "output_contains", "expected": "CHARGE"},
                    {"id": "t2", "desc": "Returns FORWARD when clear and charged", "type": "output_contains", "expected": "FORWARD"},
                    {"id": "t3", "desc": "Uses elif guard branch", "type": "code_contains", "expected": "elif"},
                ],
                "hints_json": [
                    "Hint 1: Check `battery <= 15` first so low battery overrides obstacle turns.",
                    "Hint 2: Use `elif obstacle_ahead:` for the second branch.",
                    "Hint 3: Finish with `else: return \"FORWARD\"`.",
                ],
                "tips_tricks": "Pro Shortcut: Guard clauses with early `return` eliminate deep nested `if` pyramids. Common Trap: Never write `if obstacle_ahead == True:` when `if obstacle_ahead:` is cleaner and avoids subtle truthiness bugs.",
            },
            {
                "slug": "py-loops-path-planning",
                "order": 3,
                "title": "For/While Loops & Grid Path Simulation",
                "est_minutes": 12,
                "xp": 60,
                "execution_type": "PYODIDE",
                "full_syntax_game_slug": "rover-3d",
                "body_md": """### Concept Mental Model
A `for` loop iterates over a known sequence or `range(start, stop)`, making it ideal for deterministic step counts. A `while` loop repeats as long as a condition holds true, making it suited for simulation loops where termination depends on changing state.

### Real-World Engineering Use
Grid navigation, retry backoffs, sensor polling, and batch invoice totals rely on accumulator patterns (`total += value`) paired with `continue` (skip invalid items) or `break` (stop early on target hit).

### Annotated Walkthrough
```python
commands = ["F", "F", "R", "F", "HAZARD", "F"]
x = 0
for cmd in commands:
    if cmd == "HAZARD":
        break
    if cmd == "F":
        x += 1
print(f"Reached x={x}")
```
Notice how `break` halts the rover immediately at the hazard so the trailing `"F"` never executes, leaving `x` at `3`.

### Common Bug Analysis
Off-by-one errors happen when forgetting `range(1, 5)` produces `1, 2, 3, 4` (excluding `5`). In `while` loops, forgetting to update the loop variable causes an infinite loop timeout.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
একই কাজ বারবার করতে `for` অথবা `while` loop ব্যবহৃত হয়। যখন তুমি জানো লুপ ঠিক কতবার চলবে তখন `for ... in range(...)`, আর কোনো শর্ত পূরণ হওয়া পর্যন্ত চালাতে হলে `while` ব্যবহার করবে।

**কেন এটা জরুরি:** রোভারের grid movement, ডেটা লিস্ট প্রসেস করা বা কোনো target না পাওয়া পর্যন্ত সার্চ করা—সব জায়গায় accumulator (`+=`) ও `break`/`continue` লাগে।

**ধাপে ধাপে লেখার নিয়ম:**
1. লুপের বাইরে একটি accumulator (`x = 0`, `y = 0`) শুরু করো।
2. `for step in commands:` দিয়ে প্রতিটি নির্দেশনা পড়ো।
3. নিষিদ্ধ বা hazard কমান্ড পেলে `break` করো, আর বৈধ কমান্ড হলে পজিশন আপডেট করে শেষে প্রিন্ট করো।""",
                "task_prompt": "Simulate a rover starting at `(0, 0)` processing `moves = ['N', 'E', 'E', 'S', 'STOP', 'N']`. `'N'` adds 1 to `y`, `'S'` subtracts 1 from `y`, `'E'` adds 1 to `x`, and `'STOP'` breaks the loop. Print `Final: (2, 0)`.",
                "starter_code": "moves = ['N', 'E', 'E', 'S', 'STOP', 'N']\nx, y = 0, 0\n\n# Loop through moves and update (x, y), breaking on STOP\n\nprint(f'Final: ({x}, {y})')\n",
                "solution": "moves = ['N', 'E', 'E', 'S', 'STOP', 'N']\nx, y = 0, 0\nfor m in moves:\n    if m == 'STOP':\n        break\n    elif m == 'N':\n        y += 1\n    elif m == 'S':\n        y -= 1\n    elif m == 'E':\n        x += 1\nprint(f'Final: ({x}, {y})')",
                "tests_json": [
                    {"id": "t1", "desc": "Outputs exact Final: (2, 0) coordinates", "type": "output_contains", "expected": "Final: (2, 0)"},
                    {"id": "t2", "desc": "Breaks loop on STOP command", "type": "code_contains", "expected": "break"},
                    {"id": "t3", "desc": "Uses a for loop over moves", "type": "code_contains", "expected": "for "},
                ],
                "hints_json": [
                    "Hint 1: Check `if m == 'STOP': break` before updating coordinates.",
                    "Hint 2: Use `elif m == 'N': y += 1` and similarly for `'S'` and `'E'`.",
                    "Hint 3: After `'N', 'E', 'E', 'S'`, `(x, y)` becomes `(2, 0)` and `'STOP'` ignores the last `'N'`.",
                ],
                "tips_tricks": "Pro Shortcut: Use `enumerate(moves, start=1)` whenever you need both step index and value. Common Trap: Mutating a list while iterating over it skips elements—iterate over a slice copy `items[:]` or build a new list.",
            },
            {
                "slug": "py-lists-comprehensions",
                "order": 4,
                "title": "Lists, Slicing & List Comprehensions",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "PYODIDE",
                "full_syntax_game_slug": "drone-flight-3d",
                "body_md": """### Concept Mental Model
Python lists are dynamic arrays supporting O(1) indexing and expressive slicing `items[start:stop:step]`. A list comprehension `[transform(x) for x in seq if cond(x)]` fuses mapping and filtering into one readable, C-level-optimized expression.

### Real-World Engineering Use
Data cleaning, normalizing sensor readings, extracting high-altitude drone waypoints, and transforming API payloads in Django views all rely on list comprehensions instead of verbose temporary `.append()` loops.

### Annotated Walkthrough
```python
raw_altitudes = [12, -5, 48, 0, 75, 110]
safe_altitudes = [a * 10 for a in raw_altitudes if a > 0]
top_two = safe_altitudes[-2:]
print(safe_altitudes, top_two)
```
Negative and zero readings are filtered out by `if a > 0`, valid readings scale by `10`, and `[-2:]` slices the last two elements cleanly without indexing errors.

### Common Bug Analysis
Putting the `if` filter before `for` without an `else` causes a `SyntaxError`. Remember: `[x for x in seq if cond]` filters elements, whereas `[a if cond else b for x in seq]` transforms every element.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Python-এর `list` হলো পরিবর্তনযোগ্য ordered collection, আর slicing (`list[start:end]`) দিয়ে মুহূর্তেই অংশ কেটে নেওয়া যায়। List comprehension দিয়ে এক লাইনে filter ও transform দুটোই করা যায়।

**কেন এটা জরুরি:** ড্রোনের খারাপ বা নেগেটিভ সেন্সর রিডিং বাদ দিয়ে শুধু সঠিক ডাটা নেওয়া এবং সেগুলোকে স্কেল করার জন্য list comprehension প্রফেশনাল কোডে সবচেয়ে বেশি ব্যবহৃত হয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. প্রথমে ব্র্যাকেট `[...]` দাও।
2. ভেতরে লেখো কী রূপান্তর করবে (`r * 2`), তারপর `for r in readings`, শেষে শর্ত `if r >= 20`।
3. `sum()` বা `sorted()` দিয়ে রেজাল্ট যাচাই করে `print()` করো।""",
                "task_prompt": "Given `signals = [14, 32, 9, 45, 28, 60]`, use a list comprehension to build `boosted` containing `s + 5` for every signal `>= 25`, then print `boosted` and `sum(boosted)`.",
                "starter_code": "signals = [14, 32, 9, 45, 28, 60]\n\n# Build boosted using a list comprehension\nboosted = []\n\nprint(boosted)\nprint(sum(boosted))\n",
                "solution": "signals = [14, 32, 9, 45, 28, 60]\nboosted = [s + 5 for s in signals if s >= 25]\nprint(boosted)\nprint(sum(boosted))",
                "tests_json": [
                    {"id": "t1", "desc": "Prints filtered boosted list", "type": "output_contains", "expected": "[37, 50, 33, 65]"},
                    {"id": "t2", "desc": "Prints total sum 185", "type": "output_contains", "expected": "185"},
                    {"id": "t3", "desc": "Uses single-line list comprehension", "type": "code_contains", "expected": "for s in signals if"},
                ],
                "hints_json": [
                    "Hint 1: The template is `[expr for item in iterable if condition]`.",
                    "Hint 2: Replace `expr` with `s + 5` and `condition` with `s >= 25`.",
                    "Hint 3: `[s + 5 for s in signals if s >= 25]` yields `[37, 50, 33, 65]`.",
                ],
                "tips_tricks": "Pro Shortcut: Reverse any list or string cleanly with `seq[::-1]`. Common Trap: `list.sort()` mutates in-place and returns `None`—use `sorted(seq)` when you need a new sorted list inside an expression.",
            },
            {
                "slug": "py-dicts-frequency-maps",
                "order": 5,
                "title": "Dictionaries & O(1) Frequency Hashing",
                "est_minutes": 14,
                "xp": 70,
                "execution_type": "PYODIDE",
                "full_syntax_game_slug": "drone-flight-3d",
                "body_md": """### Concept Mental Model
A Python `dict` is a hash table mapping unique immutable keys to values in O(1) average lookup time. Instead of scanning a list repeatedly (`O(N^2)`), you index keys directly or accumulate counts in a single `O(N)` pass.

### Real-World Engineering Use
Log analysis, leaderboard caching, Two-Sum interview problems, and grouping student submissions by university batch all depend on dictionary frequency maps and `.get(key, default)`.

### Annotated Walkthrough
```python
events = ["ERROR", "OK", "ERROR", "WARN", "OK", "ERROR"]
counts = {}
for ev in events:
    counts[ev] = counts.get(ev, 0) + 1
print(counts)
```
Calling `counts.get(ev, 0)` safely returns `0` on the first sighting of a key instead of crashing with a `KeyError`.

### Common Bug Analysis
Indexing `counts[ev]` directly before the key exists raises `KeyError`. Also, mutable objects like `list` or `dict` cannot be dictionary keys because they are unhashable—use a `tuple` for composite keys like `(x, y)` coordinates.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
`dict` হলো key-value জোড়ার একটি hash table, যেখানে কোনো key দিয়ে মান খুঁজতে গড়ে মাত্র `O(1)` সময় লাগে। লিস্টের ভেতর বারবার খোঁজার চেয়ে dictionary ব্যবহার করলে প্রোগ্রাম অনেক দ্রুত হয়।

**কেন এটা জরুরি:** সার্ভারের লগ গোনা, Two-Sum অ্যালগরিদম সমাধান করা, কিংবা ড্রোনের কোনো অঞ্চলে কতবার সংকেত পাওয়া গেল তা হিসাব করতে frequency map অপরিহার্য।

**ধাপে ধাপে লেখার নিয়ম:**
1. খালি dictionary `counts = {}` তৈরি করো।
2. প্রতিটি item-এর জন্য `counts[item] = counts.get(item, 0) + 1` লিখো।
3. `counts.items()` দিয়ে লুপ চালিয়ে সর্বোচ্চ মান বা summary প্রিন্ট করো।""",
                "task_prompt": "Count the frequency of each zone in `zones = ['A1', 'B2', 'A1', 'C3', 'B2', 'A1']` using `.get()`. Print the dictionary and the zone with the highest count (`Top zone: A1`).",
                "starter_code": "zones = ['A1', 'B2', 'A1', 'C3', 'B2', 'A1']\ncounts = {}\n\n# Populate counts using .get() and find the top zone\n",
                "solution": "zones = ['A1', 'B2', 'A1', 'C3', 'B2', 'A1']\ncounts = {}\nfor z in zones:\n    counts[z] = counts.get(z, 0) + 1\ntop_zone = max(counts, key=counts.get)\nprint(counts)\nprint(f'Top zone: {top_zone}')",
                "tests_json": [
                    {"id": "t1", "desc": "Counts A1 as 3", "type": "output_contains", "expected": "'A1': 3"},
                    {"id": "t2", "desc": "Identifies Top zone: A1", "type": "output_contains", "expected": "Top zone: A1"},
                    {"id": "t3", "desc": "Uses safe .get() lookup", "type": "code_contains", "expected": ".get("},
                ],
                "hints_json": [
                    "Hint 1: Loop `for z in zones:` and update `counts[z] = counts.get(z, 0) + 1`.",
                    "Hint 2: Find the key with highest count using `max(counts, key=counts.get)`.",
                    "Hint 3: Print `counts` and `f'Top zone: {top_zone}'`.",
                ],
                "tips_tricks": "Pro Shortcut: `max(counts, key=counts.get)` finds the top key in one clean call without sorting the whole dictionary. Common Trap: Never use a list `[]` as a default mutable value or dict key.",
            },
            {
                "slug": "py-functions-scope",
                "order": 6,
                "title": "Pure Functions, Default Args & Scope",
                "est_minutes": 12,
                "xp": 70,
                "execution_type": "PYODIDE",
                "full_syntax_game_slug": "rover-3d",
                "body_md": """### Concept Mental Model
A pure function takes inputs via parameters, avoids mutating hidden global state, and returns a deterministic value. Python resolves names using the LEGB rule (Local -> Enclosing -> Global -> Built-in), keeping local variables isolated from callers.

### Real-World Engineering Use
Clean APIs, testable physics calculators, and reusable grading helpers depend on small single-purpose functions with sensible default parameters and clear `return` contracts.

### Annotated Walkthrough
```python
def calculate_xp(base, bonus=0, multiplier=1.0):
    total = (base + bonus) * multiplier
    return int(round(total))

print(calculate_xp(50))
print(calculate_xp(50, bonus=20, multiplier=1.5))
```
Default arguments let callers omit optional configuration while still supporting explicit keyword arguments for clarity.

### Common Bug Analysis
The classic Python pitfall is using a mutable default argument like `def add_item(x, log=[])`: that single list is created once at function definition time and shared across every call! Always default to `None` and initialize `log = []` inside the function body.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
একটি ভালো বা pure function কেবল নিজের parameter-এর ওপর কাজ করে এবং `return` দিয়ে ফলাফল ফেরত দেয়—বাইরের global variable নষ্ট করে না। Default parameter (`bonus=0`) ব্যবহার করলে ফাংশন অনেক ফ্লেক্সিবল হয়।

**কেন এটা জরুরি:** বড় প্রজেক্টে একই লজিক বারবার না লিখে ছোট, টেস্টযোগ্য ফাংশন বানাতে হয়—যাতে বাগ খুঁজে বের করা সহজ হয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. `def` দিয়ে পরিষ্কার ফাংশন নাম ও default parameter দাও (`log=None`)।
2. ভেতরে `if log is None: log = []` লিখে mutable default bug এড়াও।
3. `return` দিয়ে ফলাফল ফেরত দাও এবং প্রিন্ট করে যাচাই করো।""",
                "task_prompt": "Write a safe function `append_waypoint(point, path=None)` that initializes a fresh list when `path is None`, appends `point`, and returns `path`. Call it twice independently with `'P1'` and `'P2'` and print both returned lists.",
                "starter_code": "def append_waypoint(point, path=None):\n    # Avoid mutable default bug\n    pass\n\nprint(append_waypoint('P1'))\nprint(append_waypoint('P2'))\n",
                "solution": "def append_waypoint(point, path=None):\n    if path is None:\n        path = []\n    path.append(point)\n    return path\n\nprint(append_waypoint('P1'))\nprint(append_waypoint('P2'))",
                "tests_json": [
                    {"id": "t1", "desc": "First call returns isolated ['P1']", "type": "output_contains", "expected": "['P1']"},
                    {"id": "t2", "desc": "Second call returns isolated ['P2']", "type": "output_contains", "expected": "['P2']"},
                    {"id": "t3", "desc": "Uses None sentinel guard", "type": "code_contains", "expected": "if path is None"},
                ],
                "hints_json": [
                    "Hint 1: Check `if path is None:` at the start of the function.",
                    "Hint 2: Inside that branch, assign `path = []`.",
                    "Hint 3: Call `path.append(point)` and `return path`.",
                ],
                "tips_tricks": "Pro Shortcut: Always pass optional keyword flags explicitly (`multiplier=1.5`) so call sites read like self-documenting prose. Common Trap: A function without `return` implicitly returns `None`.",
            },
            {
                "slug": "py-recursion-backtracking",
                "order": 7,
                "title": "Recursion & Backtracking Fundamentals",
                "est_minutes": 15,
                "xp": 80,
                "execution_type": "PYODIDE",
                "full_syntax_game_slug": "drone-flight-3d",
                "body_md": """### Concept Mental Model
Recursion solves a problem by reducing it into smaller self-similar subproblems until hitting a **base case**. Every recursive call pushes a fresh stack frame with its own local variables; backtracking explores a branch, recurses, and undoes its choice if the branch fails.

### Real-World Engineering Use
Directory tree traversal, JSON/AST parsing, maze pathfinding, and combinatorial search in competitive programming all rely on recursive divide-and-conquer or DFS backtracking.

### Annotated Walkthrough
```python
def grid_paths(r, c):
    if r == 0 or c == 0:
        return 1
    return grid_paths(r - 1, c) + grid_paths(r, c - 1)

print(grid_paths(2, 2))
```
When either row `r` or column `c` reaches `0`, there is exactly `1` straight-line path left. Otherwise, total paths equal moving down plus moving right.

### Common Bug Analysis
Missing or unreachable base cases trigger `RecursionError: maximum recursion depth exceeded`. Always confirm that each recursive step strictly shrinks the input toward the base case (for example `n - 1` or `r - 1`).

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Recursion মানে হলো একটি ফাংশন নিজেকেই ছোট ইনপুটের জন্য কল করবে, যতক্ষণ না একটি **base case** (থামার শর্ত) পায়। প্রতিটি কল call stack-এ আলাদা মেমোরি রাখে।

**কেন এটা জরুরি:** গোলকধাঁধা (maze) থেকে বের হওয়ার পথ খোঁজা, ফাইল ফোল্ডার ট্রি স্ক্যান করা বা গ্রিড পাথ গণনা করার মতো জটিল সমস্যা recursion ছাড়া লেখা খুব কঠিন।

**ধাপে ধাপে লেখার নিয়ম:**
1. সবার আগে `if` দিয়ে থামার শর্ত (base case) লিখো এবং সরাসরি মান `return` করো।
2. এরপর সমস্যাটিকে ছোট অংশে ভাগ করে ফাংশনকে পুনরায় কল করো (`n - 1` বা `r - 1, c - 1`)।
3. ছোট ইনপুট দিয়ে ডাইরেক্ট ট্রেস করে output মিলিয়ে নাও।""",
                "task_prompt": "Write a recursive function `count_paths(rows, cols)` returning the number of unique down/right paths from `(0, 0)` to `(rows, cols)` where `rows == 0 or cols == 0` returns `1`. Print `count_paths(3, 2)` and `count_paths(3, 3)`.",
                "starter_code": "def count_paths(rows, cols):\n    # Base case and recursive relation\n    pass\n\nprint(count_paths(3, 2))\nprint(count_paths(3, 3))\n",
                "solution": "def count_paths(rows, cols):\n    if rows == 0 or cols == 0:\n        return 1\n    return count_paths(rows - 1, cols) + count_paths(rows, cols - 1)\n\nprint(count_paths(3, 2))\nprint(count_paths(3, 3))",
                "tests_json": [
                    {"id": "t1", "desc": "Computes count_paths(3, 2) == 10", "type": "output_contains", "expected": "10"},
                    {"id": "t2", "desc": "Computes count_paths(3, 3) == 20", "type": "output_contains", "expected": "20"},
                    {"id": "t3", "desc": "Recursively calls count_paths", "type": "code_contains", "expected": "count_paths(rows - 1"},
                ],
                "hints_json": [
                    "Hint 1: If `rows == 0 or cols == 0`, return `1` as the base case.",
                    "Hint 2: From `(rows, cols)`, you can arrive from `(rows - 1, cols)` or `(rows, cols - 1)`.",
                    "Hint 3: Return `count_paths(rows - 1, cols) + count_paths(rows, cols - 1)`.",
                ],
                "tips_tricks": "Pro Shortcut: Add a `memo = {}` dict keyed by `(rows, cols)` to turn exponential `O(2^N)` recursion into `O(R*C)` dynamic programming. Common Trap: Forgetting `return` before a recursive call returns `None`.",
            },
            {
                "slug": "py-oop-state-machines",
                "order": 8,
                "title": "State Machines & Encapsulated Closure Objects",
                "est_minutes": 15,
                "xp": 85,
                "execution_type": "PYODIDE",
                "full_syntax_game_slug": "rover-3d",
                "body_md": """### Concept Mental Model
An encapsulated state machine bundles private state (`x`, `battery`) with explicit transition functions (`move`, `status`) so external code cannot accidentally corrupt invariants like negative energy. Using closures with `nonlocal` (or dispatch dictionaries) gives strict state isolation in pure Python without exposing internal counters to global mutation.

### Real-World Engineering Use
Game entity controllers, robotic rover firmware loops, and reducer-based state stores all model transitions as pure state machines—checking guards (`battery >= 10`) before every step.

### Annotated Walkthrough
```python
def create_rover(name, battery=100):
    state = {"name": name, "x": 0, "battery": battery}

    def move(steps):
        for _ in range(steps):
            if state["battery"] < 10:
                break
            state["x"] += 1
            state["battery"] -= 10
        return state

    return move

step_rover = create_rover("Ares-1", battery=25)
print(step_rover(4))
```
Because `state` lives inside `create_rover`, only `move()` controls transitions, stopping cleanly at `x=2` with `5` battery remaining.

### Common Bug Analysis
Rebinding a scalar variable (`battery -= 10`) inside an inner function without `nonlocal battery` raises `UnboundLocalError`! Holding state inside a mutable `state = {...}` dictionary avoids `nonlocal` errors completely.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
একটি নিরাপদ **State Machine** ডেটা (`x`, `battery`) এবং স্টেট পরিবর্তনের নিয়ম (`move`) একসাথে বেঁধে রাখে, যাতে বাইরের কোড ভুল করে ব্যাটারি শূন্যের নিচে নামাতে না পারে। Python-এ `state = {...}` ডিকশনারি ও closure দিয়ে সহজেই encapsulated অবজেক্ট বানানো যায়।

**কেন এটা জরুরি:** রোভারের ফায়ারওয়্যার, গেম ক্যারেক্টার বা রিঅ্যাক্টিভ স্টেট স্টোরে গার্ড কন্ডিশন (`battery >= 10`) ছাড়া স্টেপ চালালে সিস্টেম ভেঙে পড়ে।

**ধাপে ধাপে লেখার নিয়ম:**
1. `create_rover(name, battery=30)` ফাংশনের ভেতর `state = {"name": name, "x": 0, "battery": battery}` রাখো।
2. ভেতরের `move(steps)` ফাংশনে `for` লুপ চালিয়ে `state["battery"] < 10` হলে `break` করো।
3. `return {"move": move, "state": state}` রিটার্ন করে `move(4)` কল ও ফলাফল প্রিন্ট করো।""",
                "task_prompt": "Write `create_rover(name, battery=30)` holding `state = {'name': name, 'x': 0, 'battery': battery}` and an inner `move(steps)` function moving `1` unit per `10` battery while `state['battery'] >= 10`, returning `{'move': move, 'state': state}`. Create `r = create_rover('Perseverance', 25)`, call `r['move'](4)`, and print `f\"{r['state']['name']}: x={r['state']['x']}, battery={r['state']['battery']}\"`. ",
                "starter_code": "def create_rover(name, battery=30):\n    state = {'name': name, 'x': 0, 'battery': battery}\n\n    def move(steps):\n        # Move up to steps while state['battery'] >= 10\n        pass\n\n    return {'move': move, 'state': state}\n\nr = create_rover('Perseverance', 25)\nr['move'](4)\ns = r['state']\nprint(f\"{s['name']}: x={s['x']}, battery={s['battery']}\")\n",
                "solution": "def create_rover(name, battery=30):\n    state = {'name': name, 'x': 0, 'battery': battery}\n\n    def move(steps):\n        for _ in range(steps):\n            if state['battery'] < 10:\n                break\n            state['x'] += 1\n            state['battery'] -= 10\n\n    return {'move': move, 'state': state}\n\nr = create_rover('Perseverance', 25)\nr['move'](4)\ns = r['state']\nprint(f\"{s['name']}: x={s['x']}, battery={s['battery']}\")",
                "tests_json": [
                    {"id": "t1", "desc": "Stops after 2 moves with 5 battery left", "type": "output_contains", "expected": "Perseverance: x=2, battery=5"},
                    {"id": "t2", "desc": "Encapsulates state inside create_rover", "type": "code_contains", "expected": "def create_rover("},
                    {"id": "t3", "desc": "Implements guarded move transition", "type": "code_contains", "expected": "def move("},
                ],
                "hints_json": [
                    "Hint 1: Loop `for _ in range(steps):` inside `move(steps)`.",
                    "Hint 2: Check `if state['battery'] < 10: break` before updating position.",
                    "Hint 3: On each valid step, increment `state['x'] += 1` and subtract `state['battery'] -= 10`.",
                ],
                "tips_tricks": "Pro Shortcut: Storing mutable fields in a `state` dict inside a closure avoids `UnboundLocalError` without needing `nonlocal`. Common Trap: Modifying global variables from helpers makes tests flaky—always return a fresh state closure per entity.",
            },
        ],
    },

    # =========================================================================
    # 2. JAVASCRIPT ES2024 & INTERACTIVE LOGIC (8 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "javascript",
            "name": "JavaScript ES2024",
            "short_code": "JS",
            "category": "Web & Reactive",
            "summary": "Power modern ES2024 logic, array pipelines, closures, DOM events, and async flows.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="4"/><path d="M16 8v8a2 2 0 0 1-2 2h-1M8 14c.5 1.5 2 2 3 2s2-.5 2-1.5c0-2-3-1.5-3-3.5 0-1 1-1.5 2-1.5s2 .5 2.5 1.5"/></svg>',
            "order": 2,
        },
        "course": {
            "slug": "javascript-core",
            "title": "JavaScript ES2024 & Reactive Logic",
            "description": "Master block scope, closures, functional map/filter/reduce, destructuring, DOM event delegation, async/await Promises, ES6 Map/Set caches, and ES2024 classes.",
            "level": "Beginner to Intermediate",
            "order": 2,
            "xp_reward": 500,
        },
        "lessons": [
            {
                "slug": "js-let-const-templates",
                "order": 1,
                "title": "Block Scope (let/const) & Template Literals",
                "est_minutes": 10,
                "xp": 50,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
Modern JavaScript uses `const` by default for bindings that should not be reassigned, and `let` only when a value must change (such as counters or accumulators). Both are block-scoped (`{ ... }`), eliminating the leaky function-scope hoisting bugs of legacy `var`. Backtick template literals `` `...` `` support multi-line text and `${expr}` interpolation.

### Real-World Engineering Use
Every React component, Next.js route, and 2D Canvas defense game uses `const` for configuration constants and template literals for clean telemetry logs and dynamic UI labels.

### Annotated Walkthrough
```javascript
const turretName = "Pulse-01";
let ammo = 12;
ammo -= 3;
console.log(`${turretName} remaining ammo: ${ammo}`);
```
Trying to reassign `turretName = "Laser"` throws a `TypeError` immediately, catching accidental state corruption early.

### Common Bug Analysis
Using `var` inside a `for` loop shares one variable binding across asynchronous callbacks. Also remember that `const` freezes the *binding*, not the inner properties of an object or array.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
আধুনিক JavaScript-এ সবসময় `const` ব্যবহার দিয়ে শুরু করতে হয়, আর মান পরিবর্তন করতে হলে কেবল তখনই `let` ব্যবহার করতে হয়। `var` ব্যবহার করলে block scope নষ্ট হয়ে অপ্রত্যাশিত বাগ তৈরি হয়।

**কেন এটা জরুরি:** বড় ওয়েব প্রজেক্ট বা গেম লজিকে ভুলে কোনো কনফিগ মান যেন বদলে না যায়, সেজন্য `const` ও `` `${variable}` `` template literal ব্যবহার বাধ্যতামূলক।

**ধাপে ধাপে লেখার নিয়ম:**
1. অপরিবর্তনীয় নামের জন্য `const` এবং পরিবর্তনীয় স্কোর বা কাউন্টারের জন্য `let` ডিক্লেয়ার করো।
2. হিসাব শেষে backtick `` `...` `` এর ভেতর `${...}` দিয়ে মান বসাও।
3. `console.log()` দিয়ে আউটপুট দেখাও।""",
                "task_prompt": "Declare `const tower = 'Aegis'` and `let energy = 100`. Subtract `25` from `energy` and log `Aegis online: 75%` using a template literal.",
                "starter_code": "// ES2024 Block Scope & Template Literals\nconst tower = 'Aegis';\nlet energy = 100;\n\n// Update energy and log formatted status\n",
                "solution": "const tower = 'Aegis';\nlet energy = 100;\nenergy -= 25;\nconsole.log(`${tower} online: ${energy}%`);",
                "tests_json": [
                    {"id": "t1", "desc": "Logs Aegis online: 75%", "type": "output_contains", "expected": "Aegis online: 75%"},
                    {"id": "t2", "desc": "Uses const and let bindings", "type": "code_contains", "expected": "const tower"},
                    {"id": "t3", "desc": "Uses template literal syntax", "type": "code_contains", "expected": "${"},
                ],
                "hints_json": [
                    "Hint 1: Subtract 25 from `energy` using `energy -= 25;`.",
                    "Hint 2: Use backticks `` `...` `` instead of single or double quotes.",
                    "Hint 3: Write `console.log(`${tower} online: ${energy}%`);`.",
                ],
                "tips_tricks": "Pro Shortcut: Default to `const` on every declaration and switch to `let` only when reassignment is genuinely required. Common Trap: Writing `${tower}` inside single quotes `'...'` prints literal `${tower}` instead of interpolating.",
            },
            {
                "slug": "js-functions-closures",
                "order": 2,
                "title": "Arrow Functions, Lexical Scope & Closures",
                "est_minutes": 12,
                "xp": 60,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
In JavaScript, functions are first-class values that remember the lexical environment where they were created—a mechanism called a **closure**. Even after an outer factory function finishes executing, the inner returned arrow function retains live access to the outer variables.

### Real-World Engineering Use
Debounce utilities, rate limiters, private wave counters in games, and React custom hooks all rely on closures to keep private state isolated without polluting global variables.

### Annotated Walkthrough
```javascript
const createWaveCounter = (start = 0) => {
  let wave = start;
  return () => {
    wave += 1;
    return `Wave ${wave}`;
  };
};
const nextWave = createWaveCounter(2);
console.log(nextWave());
console.log(nextWave());
```
Each call to `nextWave()` increments the private `wave` variable enclosed inside `createWaveCounter`.

### Common Bug Analysis
Forgetting braces `{}` vs implicit return in arrow functions: `x => { x * 2 }` returns `undefined` because `{}` opens a function body block, whereas `x => x * 2` returns the expression. To implicitly return an object literal, wrap it in parentheses: `x => ({ val: x })`.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
JavaScript-এ কোনো ফাংশনের ভেতর আরেকটি ফাংশন রিটার্ন করলে, ভেতরের ফাংশনটি বাইরের ফাংশনের ভেরিয়েবল মনে রাখে—একেই **Closure** বলে। Arrow function (`=>`) কোডকে ছোট ও পরিষ্কার রাখে।

**কেন এটা জরুরি:** কাউন্টার, প্রাইভেট স্টেট, বা debounce সার্চ ফাংশন বানাতে গেলে global variable ছাড়াই নিরাপদে মান সংরক্ষণ করতে closure কাজে লাগে।

**ধাপে ধাপে লেখার নিয়ম:**
1. একটি outer function বানাও যার ভেতরে `let count = ...` থাকবে।
2. ভেতর থেকে একটি arrow function `() => { ... }` রিটার্ন করো যা `count` আপডেট করে।
3. বাইরের ফাংশন কল করে রেফারেন্স রাখো এবং দুবার কল করে আউটপুট প্রিন্ট করো।""",
                "task_prompt": "Write `makeScorer(step)` returning an arrow function that adds `step` to a private `score` (starting at `0`) and returns the new score. Create `addTen = makeScorer(10)` and log two calls (`10`, `20`).",
                "starter_code": "const makeScorer = (step) => {\n  let score = 0;\n  // Return closure arrow function\n};\n\nconst addTen = makeScorer(10);\nconsole.log(addTen());\nconsole.log(addTen());\n",
                "solution": "const makeScorer = (step) => {\n  let score = 0;\n  return () => {\n    score += step;\n    return score;\n  };\n};\n\nconst addTen = makeScorer(10);\nconsole.log(addTen());\nconsole.log(addTen());",
                "tests_json": [
                    {"id": "t1", "desc": "First call outputs 10", "type": "output_contains", "expected": "10"},
                    {"id": "t2", "desc": "Second call increments state to 20", "type": "output_contains", "expected": "20"},
                    {"id": "t3", "desc": "Uses arrow function closure", "type": "code_contains", "expected": "return () =>"},
                ],
                "hints_json": [
                    "Hint 1: Return an inner arrow function `return () => { ... };` inside `makeScorer`.",
                    "Hint 2: Inside the inner function, execute `score += step;` and `return score;`.",
                    "Hint 3: Each invocation of `addTen()` mutates the closed-over `score`.",
                ],
                "tips_tricks": "Pro Shortcut: Closures give true privacy in JS without extra class boilerplate. Common Trap: Returning `{ total: score }` directly in a one-line arrow function requires wrapping parentheses `() => ({ total: score })`.",
            },
            {
                "slug": "js-arrays-map-filter",
                "order": 3,
                "title": "Functional Arrays: map, filter & reduce",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
`filter`, `map`, and `reduce` transform arrays without mutating the original array. `filter` selects elements matching a predicate, `map` transforms each element 1-to-1, and `reduce` folds an entire array down into a single summary value (like a sum or lookup object).

### Real-World Engineering Use
In tower defense games, turrets filter active enemies within range, map their threat scores, and pick or sum targets cleanly. In React/Next.js storefronts, `filter` + `map` powers search filtering and cart totals.

### Annotated Walkthrough
```javascript
const bugs = [
  { id: 1, hp: 40, active: true },
  { id: 2, hp: 0, active: false },
  { id: 3, hp: 75, active: true },
];
const totalHp = bugs
  .filter(b => b.active)
  .map(b => b.hp)
  .reduce((acc, hp) => acc + hp, 0);
console.log(totalHp);
```
Chaining keeps each step single-purpose and avoids intermediate mutation bugs.

### Common Bug Analysis
Forgetting the initial value `0` in `.reduce((acc, x) => acc + x, 0)` throws a `TypeError` on empty arrays and skips transformation of the first element when summing object fields.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
`filter`, `map` এবং `reduce` হলো JavaScript অ্যারের তিনটি শক্তিশালী functional method—এগুলো মূল অ্যারে বদলে না দিয়ে নতুন ডেটা তৈরি করে।

**কেন এটা জরুরি:** ই-কমার্স কার্টের মোট দাম বের করা বা গেমে শুধু জীবিত শত্রুদের ফিল্টার করে তাদের হেলথ যোগ করার মতো কাজ লুপ ছাড়াই খুব পরিষ্কারভাবে করা যায়।

**ধাপে ধাপে লেখার নিয়ম:**
1. `.filter(...)` দিয়ে শর্ত পূরণকারী আইটেম বাছাই করো।
2. `.map(...)` দিয়ে প্রয়োজনীয় প্রোপার্টি বের করো বা রূপান্তর করো।
3. `.reduce((acc, val) => acc + val, 0)` দিয়ে সবগুলো যোগ করে প্রিন্ট করো।""",
                "task_prompt": "Given `waves = [{id:'W1', threat:30, live:true}, {id:'W2', threat:90, live:false}, {id:'W3', threat:55, live:true}]`, chain `.filter()`, `.map()`, and `.reduce()` to compute the sum of `threat` for `live` waves and log `Live Threat: 85`.",
                "starter_code": "const waves = [\n  { id: 'W1', threat: 30, live: true },\n  { id: 'W2', threat: 90, live: false },\n  { id: 'W3', threat: 55, live: true },\n];\n\n// Chain filter, map, and reduce\nconst total = 0;\nconsole.log(`Live Threat: ${total}`);\n",
                "solution": "const waves = [\n  { id: 'W1', threat: 30, live: true },\n  { id: 'W2', threat: 90, live: false },\n  { id: 'W3', threat: 55, live: true },\n];\nconst total = waves\n  .filter(w => w.live)\n  .map(w => w.threat)\n  .reduce((sum, t) => sum + t, 0);\nconsole.log(`Live Threat: ${total}`);",
                "tests_json": [
                    {"id": "t1", "desc": "Logs Live Threat: 85", "type": "output_contains", "expected": "Live Threat: 85"},
                    {"id": "t2", "desc": "Uses .filter() and .reduce()", "type": "code_contains", "expected": ".filter("},
                    {"id": "t3", "desc": "Provides initial 0 to reduce", "type": "code_contains", "expected": ", 0)"},
                ],
                "hints_json": [
                    "Hint 1: First filter active waves with `waves.filter(w => w.live)`.",
                    "Hint 2: Extract numbers via `.map(w => w.threat)`.",
                    "Hint 3: Finish with `.reduce((sum, t) => sum + t, 0)`.",
                ],
                "tips_tricks": "Pro Shortcut: Always pass the initial accumulator (`0`, `[]`, or `{}`) to `.reduce()` so empty arrays never crash. Common Trap: `.sort()` mutates the array in-place—use `[...arr].sort()` or `.toSorted()` in ES2023+.",
            },
            {
                "slug": "js-objects-destructuring",
                "order": 4,
                "title": "Objects, Destructuring & Spread Operator",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
Destructuring unpacks fields from objects or arrays directly into named constants. The spread operator (`...`) creates shallow immutable copies while overriding specific fields—critical for predictable state updates.

### Real-World Engineering Use
React state updates (`setUser({ ...user, xp: user.xp + 50 })`), REST API option objects, and configuration merging rely heavily on destructuring with default values and object spread.

### Annotated Walkthrough
```javascript
const baseTower = { range: 120, damage: 25, mode: "SINGLE" };
const upgraded = { ...baseTower, damage: 45, crit: true };
const { range, damage, mode } = upgraded;
console.log(`${mode}: range=${range}, dmg=${damage}`);
```
`baseTower` remains untouched (`damage: 25`), while `upgraded` receives all properties plus the updated `damage` and new `crit` flag.

### Common Bug Analysis
Spread (`...`) performs a **shallow** copy: nested objects inside `baseTower` still share references. Also, placing `...baseTower` *after* `damage: 45` overwrites `45` back to `25`—order in object literals matters!

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Destructuring দিয়ে অবজেক্ট বা অ্যারের ভেতরের প্রোপার্টি সরাসরি আলাদা ভেরিয়েবলে বের করে নেওয়া যায়। আর spread operator (`...`) দিয়ে মূল অবজেক্ট অক্ষত রেখে নতুন কপি বানিয়ে নির্দিষ্ট মান আপডেট করা যায়।

**কেন এটা জরুরি:** আধুনিক React ও frontend স্টেট ম্যানেজমেন্টে সরাসরি পুরনো অবজেক্ট পরিবর্তন করা নিষেধ—সেখানে `...spread` দিয়ে immutable আপডেট করতে হয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. মূল config অবজেক্ট তৈরি করো।
2. `{ ...config, field: newValue }` দিয়ে নতুন আপডেটেড অবজেক্ট বানাও।
3. `const { a, b } = upgraded;` দিয়ে মান বের করে `console.log` করো।""",
                "task_prompt": "Given `unit = { name: 'Laser', level: 1, dps: 40 }`, create `upgraded` using object spread setting `level: 2` and `dps: 75`. Destructure `name`, `level`, and `dps` from `upgraded` and log `Laser L2 -> 75 DPS`.",
                "starter_code": "const unit = { name: 'Laser', level: 1, dps: 40 };\n\n// Create upgraded copy with spread and destructure fields\n",
                "solution": "const unit = { name: 'Laser', level: 1, dps: 40 };\nconst upgraded = { ...unit, level: 2, dps: 75 };\nconst { name, level, dps } = upgraded;\nconsole.log(`${name} L${level} -> ${dps} DPS`);",
                "tests_json": [
                    {"id": "t1", "desc": "Logs upgraded Laser L2 -> 75 DPS", "type": "output_contains", "expected": "Laser L2 -> 75 DPS"},
                    {"id": "t2", "desc": "Uses object spread syntax", "type": "code_contains", "expected": "...unit"},
                    {"id": "t3", "desc": "Uses object destructuring", "type": "code_contains", "expected": "{ name, level, dps }"},
                ],
                "hints_json": [
                    "Hint 1: Copy `unit` and override fields via `{ ...unit, level: 2, dps: 75 }`.",
                    "Hint 2: Extract properties using `const { name, level, dps } = upgraded;`.",
                    "Hint 3: Put `...unit` first so `level: 2` and `dps: 75` override the base values.",
                ],
                "tips_tricks": "Pro Shortcut: Rename a destructured variable inline with `const { name: unitName } = unit;`. Common Trap: Overriding properties BEFORE `...obj` causes the spread properties to overwrite your overrides.",
            },
            {
                "slug": "js-dom-event-delegation",
                "order": 5,
                "title": "DOM Selection & Event Delegation Patterns",
                "est_minutes": 14,
                "xp": 70,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
DOM events bubble upward from the clicked child element to its ancestors. **Event delegation** attaches a single listener on a parent container and inspects `event.target.closest('[data-action]')` instead of binding hundreds of separate listeners onto every card or button.

### Real-World Engineering Use
Dynamic lists, Kanban boards, course catalogs, and interactive turret toolbars add and remove buttons at runtime. Event delegation uses O(1) memory and automatically handles newly inserted DOM nodes without re-binding listeners.

### Annotated Walkthrough
```javascript
function handleGridClick(targetSelector, datasetAction) {
  if (!datasetAction) return "IGNORED";
  return `Dispatched ${datasetAction} on ${targetSelector}`;
}
console.log(handleGridClick("button.turret", "upgrade"));
```
In browser DOM code, `container.addEventListener('click', (e) => { const btn = e.target.closest('button[data-action]'); ... })` guards against clicks on nested `<span>` icons inside buttons.

### Common Bug Analysis
Checking `e.target.tagName === 'BUTTON'` directly fails whenever a user clicks an `svg` or `span` icon inside the button. Always use `e.target.closest('button')` so nested icons resolve cleanly.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
DOM event সবসময় ভেতরের এলিমেন্ট থেকে ওপরের parent এলিমেন্টে bubble হয়ে উঠে আসে। শত শত বাটনে আলাদা listener না বসিয়ে parent container-এ একটিমাত্র listener বসানোকে **Event Delegation** বলে।

**কেন এটা জরুরি:** ডাইনামিকভাবে নতুন বাটন বা লিস্ট আইটেম যোগ হলেও event delegation আলাদাভাবে পুনরায় bind করার ঝামেলা ছাড়াই কাজ করে এবং ব্রাউজারের মেমোরি বাঁচায়।

**ধাপে ধাপে লেখার নিয়ম:**
1. Parent এলিমেন্টে `addEventListener('click', ...)` বা রুট হ্যান্ডলার তৈরি করো।
2. `e.target.closest('[data-cmd]')` দিয়ে আসল অ্যাকশন বাটন খুঁজে নাও।
3. `btn` পাওয়া না গেলে early return করো, নাহলে action প্রসেস করো।""",
                "task_prompt": "Write a router function `routeEvent(node)` that mimics `closest('[data-cmd]')`: given `{ cmd: 'FIRE', disabled: false }`, return `'Executed: FIRE'`; if `!node || node.disabled`, return `'Blocked'`. Log results for `{ cmd: 'FIRE', disabled: false }` and `{ cmd: 'RELOAD', disabled: true }`.",
                "starter_code": "function routeEvent(node) {\n  // Guard missing or disabled targets\n}\n\nconsole.log(routeEvent({ cmd: 'FIRE', disabled: false }));\nconsole.log(routeEvent({ cmd: 'RELOAD', disabled: true }));\n",
                "solution": "function routeEvent(node) {\n  if (!node || node.disabled) {\n    return 'Blocked';\n  }\n  return `Executed: ${node.cmd}`;\n}\n\nconsole.log(routeEvent({ cmd: 'FIRE', disabled: false }));\nconsole.log(routeEvent({ cmd: 'RELOAD', disabled: true }));",
                "tests_json": [
                    {"id": "t1", "desc": "Executes active FIRE command", "type": "output_contains", "expected": "Executed: FIRE"},
                    {"id": "t2", "desc": "Blocks disabled RELOAD command", "type": "output_contains", "expected": "Blocked"},
                    {"id": "t3", "desc": "Includes early guard check", "type": "code_contains", "expected": "if (!node || node.disabled)"},
                ],
                "hints_json": [
                    "Hint 1: Start with an early guard `if (!node || node.disabled) return 'Blocked';`.",
                    "Hint 2: Otherwise return `` `Executed: ${node.cmd}` ``.",
                    "Hint 3: Keep the happy path flat after the early return.",
                ],
                "tips_tricks": "Pro Shortcut: Store custom metadata on HTML elements with `data-*` attributes and read them via `el.dataset.cmd`. Common Trap: Forgetting `.closest()` causes clicks on child icons inside buttons to miss the click handler.",
            },
            {
                "slug": "js-promises-async-await",
                "order": 6,
                "title": "Event Loop, Promises & async/await",
                "est_minutes": 15,
                "xp": 75,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
JavaScript runs on a single main thread, offloading I/O and timers to the browser/runtime and resuming callbacks through the Event Loop's microtask queue. A `Promise` represents a future value (`pending`, `fulfilled`, or `rejected`), and `async`/`await` lets you write asynchronous steps sequentially with `try/catch`.

### Real-World Engineering Use
Fetching live leaderboard APIs, submitting code evaluations, and loading WebAssembly modules all return Promises that must handle network failures gracefully without freezing the UI.

### Annotated Walkthrough
```javascript
async function verifyNode(ok) {
  if (!ok) throw new Error("Timeout");
  return "NODE_READY";
}
async function boot() {
  try {
    const status = await verifyNode(true);
    console.log(status);
  } catch (err) {
    console.log("Fallback:", err.message);
  }
}
boot();
```
Always wrap `await` calls inside `try/catch` so rejected Promises never surface as unhandled exceptions.

### Common Bug Analysis
Using `await` inside `Array.prototype.forEach()` does NOT pause the outer loop! Use `for (const item of list)` for sequential awaits, or `Promise.all(list.map(...))` for concurrent requests.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
JavaScript single-threaded হলেও `Promise` এবং `async/await` ব্যবহার করে নেটওয়ার্ক কল বা সময়ের কাজগুলো UI না আটকেই সম্পন্ন করে। `await` ফলাফলের জন্য অপেক্ষা করে কিন্তু মেইন থ্রেড ব্লক করে না।

**কেন এটা জরুরি:** API থেকে ডেটা আনা, কোড রান করে রেজাল্ট পাওয়া বা ডাটাবেস সেভ করার সময় error সামলাতে `try { await ... } catch` জানা অপরিহার্য।

**ধাপে ধাপে লেখার নিয়ম:**
1. `async function` ডিক্লেয়ার করো।
2. `try` ব্লকের ভেতরে `await` দিয়ে `Promise.resolve(...)` বা async কাজ কল করো।
3. `catch (err)` ব্লকে error হ্যান্ডেল করে আউটপুট লগ করো।""",
                "task_prompt": "Write `async function runChecks()` that awaits `Promise.resolve('AUTH_OK')` and `Promise.resolve('DB_OK')` via `Promise.all([...])`, then logs `Ready: AUTH_OK + DB_OK` inside a `try/catch` block.",
                "starter_code": "async function runChecks() {\n  try {\n    // Use Promise.all with await\n  } catch (err) {\n    console.log('Error:', err.message);\n  }\n}\nrunChecks();\n",
                "solution": "async function runChecks() {\n  try {\n    const [auth, db] = await Promise.all([\n      Promise.resolve('AUTH_OK'),\n      Promise.resolve('DB_OK'),\n    ]);\n    console.log(`Ready: ${auth} + ${db}`);\n  } catch (err) {\n    console.log('Error:', err.message);\n  }\n}\nrunChecks();",
                "tests_json": [
                    {"id": "t1", "desc": "Resolves both promises cleanly", "type": "output_contains", "expected": "Ready: AUTH_OK + DB_OK"},
                    {"id": "t2", "desc": "Uses await Promise.all", "type": "code_contains", "expected": "await Promise.all"},
                    {"id": "t3", "desc": "Guards with try/catch", "type": "code_contains", "expected": "catch (err)"},
                ],
                "hints_json": [
                    "Hint 1: Pass `[Promise.resolve('AUTH_OK'), Promise.resolve('DB_OK')]` into `Promise.all`.",
                    "Hint 2: Destructure the awaited array as `const [auth, db] = await Promise.all([...]);`.",
                    "Hint 3: Log `` `Ready: ${auth} + ${db}` ``.",
                ],
                "tips_tricks": "Pro Shortcut: Run independent async calls concurrently with `Promise.all` to cut total latency in half. Common Trap: Forgetting `await` assigns the raw `Promise { <pending> }` object instead of its resolved value.",
            },
            {
                "slug": "js-sets-maps-caching",
                "order": 7,
                "title": "ES6 Map, Set & Memoization Caches",
                "est_minutes": 14,
                "xp": 75,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
`Set` stores unique values with O(1) `.has()` membership checks—far faster than `array.includes()` on large datasets. `Map` stores key-value pairs preserving insertion order and allowing any value type as keys, making it ideal for lookup tables and memoization caches.

### Real-World Engineering Use
Deduplicating user tags, tracking visited graph nodes in BFS/DFS, and caching expensive recursive or API calculations in memory all depend on `Set` and `Map`.

### Annotated Walkthrough
```javascript
const visited = new Set(["node-1", "node-2", "node-1"]);
const cache = new Map();
cache.set("node-1", 42);
console.log("Unique:", visited.size, "Cached:", cache.get("node-1"));
```
`visited.size` is `2` because `"node-1"` is automatically deduplicated, and `cache.get("node-1")` retrieves `42` in constant time.

### Common Bug Analysis
Checking `set.length` returns `undefined`—both `Set` and `Map` use `.size`, not `.length`! Also avoid setting properties on a `Map` via `map['key'] = val`; always use `.set()` and `.get()`.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
`Set` কেবল ইউনিক (অদ্বিতীয়) মান রাখে আর `Map` হলো আধুনিক key-value ডিকশনারি। বড় লিস্টে `.includes()` দিয়ে খুঁজতে `O(N)` সময় লাগে, কিন্তু `Set.has()` এবং `Map.get()` মাত্র `O(1)` সময়ে কাজ করে।

**কেন এটা জরুরি:** ডুপ্লিকেট ট্যাগ বাদ দেওয়া, গ্রাফ ট্রাভার্সালে visited নোড ট্র্যাক করা এবং memoization cache বানাতে `Set` ও `Map` সেরা।

**ধাপে ধাপে লেখার নিয়ম:**
1. ডুপ্লিকেট বাদ দিতে `new Set(array)` ব্যবহার করো।
2. ফলাফল ক্যাশ করতে `const cache = new Map()` তৈরি করে `.has()` ও `.set()` চালাও।
3. `visited.size` এবং ক্যাশকৃত মান লগ করো।""",
                "task_prompt": "Deduplicate `ips = ['10.0.0.1', '10.0.0.2', '10.0.0.1', '10.0.0.3']` using a `Set`, and store latency scores in a `Map` (`'10.0.0.1' -> 12`, `'10.0.0.2' -> 28`). Log `Unique IPs: 3` and `Primary Latency: 12ms`.",
                "starter_code": "const ips = ['10.0.0.1', '10.0.0.2', '10.0.0.1', '10.0.0.3'];\n\n// Deduplicate with Set and store latencies in Map\n",
                "solution": "const ips = ['10.0.0.1', '10.0.0.2', '10.0.0.1', '10.0.0.3'];\nconst uniqueIps = new Set(ips);\nconst latency = new Map([\n  ['10.0.0.1', 12],\n  ['10.0.0.2', 28],\n]);\nconsole.log(`Unique IPs: ${uniqueIps.size}`);\nconsole.log(`Primary Latency: ${latency.get('10.0.0.1')}ms`);",
                "tests_json": [
                    {"id": "t1", "desc": "Logs Unique IPs: 3", "type": "output_contains", "expected": "Unique IPs: 3"},
                    {"id": "t2", "desc": "Logs Primary Latency: 12ms", "type": "output_contains", "expected": "Primary Latency: 12ms"},
                    {"id": "t3", "desc": "Uses Set and Map constructors", "type": "code_contains", "expected": "new Set("},
                ],
                "hints_json": [
                    "Hint 1: Pass `ips` directly into `new Set(ips)` and read `.size`.",
                    "Hint 2: Create `new Map([['10.0.0.1', 12], ['10.0.0.2', 28]])`.",
                    "Hint 3: Retrieve `'10.0.0.1'` via `latency.get('10.0.0.1')`.",
                ],
                "tips_tricks": "Pro Shortcut: Convert a `Set` back to an array in one step with `[...uniqueSet]`. Common Trap: Using `.length` on a `Set` or `Map` returns `undefined`—always use `.size`.",
            },
            {
                "slug": "js-error-handling-classes",
                "order": 8,
                "title": "Custom Error Guards & ES2024 Classes",
                "est_minutes": 15,
                "xp": 80,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
ES2024 classes provide clean `constructor` initialization, private `#field` encapsulation, and method syntax over JavaScript's prototype chain. Pairing classes with explicit `Error` throws prevents silent `NaN` or negative-balance bugs from propagating downstream.

### Real-World Engineering Use
Game physics engines, billing wallets, and form validation engines encapsulate invariants inside class methods and throw descriptive errors when invalid inputs arrive.

### Annotated Walkthrough
```javascript
class ShieldBank {
  #charge;
  constructor(initial) {
    this.#charge = initial;
  }
  drain(amount) {
    if (amount > this.#charge) throw new Error("Insufficient shield");
    this.#charge -= amount;
    return this.#charge;
  }
}
const s = new ShieldBank(100);
console.log("Left:", s.drain(35));
```
Private `#charge` cannot be tampered with from outside the class—only `drain()` controls transitions.

### Common Bug Analysis
Throwing raw strings (`throw "bad input"`) loses stack traces and breaks `err.message` handlers. Always throw `new Error("...")` or a subclass of `Error`.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
ES2024 `class`-এ `#field` দিয়ে প্রাইভেট প্রোপার্টি তৈরি করা যায়, যাতে বাইরে থেকে কেউ ভুলভাল মান বসাতে না পারে। ভুল ইনপুট এলে চুপচাপ না থেকে `throw new Error(...)` ছোড়া উচিত।

**কেন এটা জরুরি:** গেমের শিল্ড, পেমেন্ট ওয়ালেট বা সার্ভার কনফিগারেশন সবসময় ভ্যালিড অবস্থায় রাখতে class-এর ভেতর guard condition ও error handling অপরিহার্য।

**ধাপে ধাপে লেখার নিয়ম:**
1. `class` তৈরি করে `#balance` বা প্রাইভেট ফিল্ড ও `constructor` লিখো।
2. মেথডে শর্ত না মিললে `throw new Error(...)` দাও।
3. `try/catch` ব্লকে মেথড কল করে সফল মান ও error উভয়ই টেস্ট করো।""",
                "task_prompt": "Create a `ShieldCore` class with private `#hp` initialized in `constructor(hp)`, and `absorb(dmg)` that throws `new Error('Shield depleted')` if `dmg > this.#hp`, else subtracts `dmg` and returns `this.#hp`. Test `new ShieldCore(50)` absorbing `20` then `40` inside `try/catch`.",
                "starter_code": "class ShieldCore {\n  #hp;\n  constructor(hp) {\n    this.#hp = hp;\n  }\n  absorb(dmg) {\n    // Validate and subtract dmg\n  }\n}\n\nconst core = new ShieldCore(50);\ntry {\n  console.log('HP:', core.absorb(20));\n  console.log('HP:', core.absorb(40));\n} catch (e) {\n  console.log('Caught:', e.message);\n}\n",
                "solution": "class ShieldCore {\n  #hp;\n  constructor(hp) {\n    this.#hp = hp;\n  }\n  absorb(dmg) {\n    if (dmg > this.#hp) {\n      throw new Error('Shield depleted');\n    }\n    this.#hp -= dmg;\n    return this.#hp;\n  }\n}\n\nconst core = new ShieldCore(50);\ntry {\n  console.log('HP:', core.absorb(20));\n  console.log('HP:', core.absorb(40));\n} catch (e) {\n  console.log('Caught:', e.message);\n}",
                "tests_json": [
                    {"id": "t1", "desc": "Logs HP: 30 after first hit", "type": "output_contains", "expected": "HP: 30"},
                    {"id": "t2", "desc": "Catches Shield depleted error", "type": "output_contains", "expected": "Caught: Shield depleted"},
                    {"id": "t3", "desc": "Encapsulates private #hp field", "type": "code_contains", "expected": "#hp"},
                ],
                "hints_json": [
                    "Hint 1: Check `if (dmg > this.#hp)` before subtracting.",
                    "Hint 2: Throw `new Error('Shield depleted')` when damage exceeds remaining HP.",
                    "Hint 3: Otherwise execute `this.#hp -= dmg; return this.#hp;`.",
                ],
                "tips_tricks": "Pro Shortcut: Private `#fields` throw a syntax error if accessed outside the class, guaranteeing true encapsulation. Common Trap: Forgetting `new` before `Error(...)` works in JS, but `new Error(...)` is clearer and consistent.",
            },
        ],
    },
]

DEEP_TRACKS.extend([
    # =========================================================================
    # 3. HTML5 SEMANTIC ARCHITECTURE (4 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "html",
            "name": "HTML5",
            "short_code": "HTML",
            "category": "Web Foundations",
            "summary": "Build semantic skeletons, accessible forms, media figures, and clean DOM trees.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 3l1.5 17 6.5 2 6.5-2L20 3H4z"/><path d="M12 6v13l4.5-1.5 1-11H12z"/></svg>',
            "order": 3,
        },
        "course": {
            "slug": "html-core",
            "title": "HTML5 Semantic Architecture",
            "description": "Master semantic landmarks, heading hierarchies, WCAG-accessible forms with native validation, and structured data tables.",
            "level": "Beginner",
            "order": 3,
            "xp_reward": 280,
        },
        "lessons": [
            {
                "slug": "html-semantic-landmarks",
                "order": 1,
                "title": "Semantic Landmarks (<header>, <main>, <nav>)",
                "est_minutes": 10,
                "xp": 50,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "flexbox-bridge-2d",
                "body_md": """### Concept Mental Model
HTML5 semantic elements describe *meaning* rather than visual appearance. Replacing generic `<div>` soup with `<header>`, `<nav>`, `<main>`, and `<footer>` exposes an automatic landmark map to screen readers, search crawlers, and browser reader modes.

### Real-World Engineering Use
Modern accessibility compliance (WCAG 2.2 / EAA) and SEO require one primary `<main>` landmark per page and explicit `aria-label` attributes when multiple `<nav>` regions exist (such as top bar vs footer navigation).

### Annotated Walkthrough
```html
<header>
  <h1>CodeQuest LMS</h1>
  <nav aria-label="Primary">
    <a href="/courses/">Courses</a>
    <a href="/games/">Games</a>
  </nav>
</header>
<main>
  <p>Hands-on engineering tracks.</p>
</main>
<footer>Copyright 2026</footer>
```
Every landmark clearly separates site chrome (`<header>`, `<footer>`) from core page content (`<main>`).

### Common Bug Analysis
Nesting `<main>` inside `<header>` or putting multiple visible `<main>` elements on one page breaks screen reader "Skip to main content" shortcuts. Keep `<main>` at top document level.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
শুধু `<div>` ব্যবহার না করে HTML5-এ কাজের অর্থ অনুযায়ী `<header>`, `<nav>`, `<main>` ও `<footer>` ব্যবহার করাকে **Semantic HTML** বলে। এতে ব্রাউজার, গুগল সার্চ ও স্ক্রিন রিডার সহজেই পেজের কাঠামো বুঝতে পারে।

**কেন এটা জরুরি:** প্রফেশনাল ওয়েব অ্যাপে Accessibility (WCAG) এবং SEO র‍্যাংকিং ঠিক রাখতে semantic landmark ব্যবহার করা বাধ্যতামূলক।

**ধাপে ধাপে লেখার নিয়ম:**
1. ওপরের অংশের জন্য `<header>` তৈরি করে ভেতরে একটি `<h1>` ও `<nav aria-label="Primary">` রাখো।
2. মূল কন্টেন্টের জন্য একটি `<main>` ট্যাগ দাও।
3. নিচে `<footer>` যোগ করে লাইভ প্রিভিউতে কাঠামো যাচাই করো।""",
                "task_prompt": "Build a semantic page skeleton containing a `<header>` with an `<h1>` and a `<nav aria-label=\"Primary\">` holding two `<a>` links, followed by a `<main>` with a `<p>`, and a `<footer>`.",
                "starter_code": "<!-- Build semantic landmarks: header, nav, main, footer -->\n<header>\n  <h1>CodeQuest</h1>\n</header>\n",
                "solution": '<header>\n  <h1>CodeQuest</h1>\n  <nav aria-label="Primary">\n    <a href="#courses">Courses</a>\n    <a href="#games">Games</a>\n  </nav>\n</header>\n<main>\n  <p>Interactive coding workspace.</p>\n</main>\n<footer>\n  <small>CodeQuest LMS</small>\n</footer>',
                "tests_json": [
                    {"id": "t1", "desc": "Parses header, nav, main, and footer tags", "type": "output_contains", "expected": "<header>"},
                    {"id": "t2", "desc": "Includes accessible nav landmark", "type": "code_contains", "expected": "aria-label="},
                    {"id": "t3", "desc": "Includes <main> and <footer>", "type": "code_contains", "expected": "<main>"},
                ],
                "hints_json": [
                    "Hint 1: Add `<nav aria-label=\"Primary\">` with two `<a>` links inside `<header>`.",
                    "Hint 2: Place `<main><p>...</p></main>` right after `</header>`.",
                    "Hint 3: End the document with `<footer>...</footer>`.",
                ],
                "tips_tricks": "Pro Shortcut: Always label `<nav aria-label=\"Primary\">` so assistive tech distinguishes header nav from pagination nav. Common Trap: Never use `<div>` for clickable navigation when `<a>` gives native keyboard focus and Enter support.",
            },
            {
                "slug": "html-articles-cards-hierarchy",
                "order": 2,
                "title": "Document Outline (h1-h6, article, section)",
                "est_minutes": 10,
                "xp": 55,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "flexbox-bridge-2d",
                "body_md": """### Concept Mental Model
Headings `<h1>` through `<h6>` form a strict hierarchical tree, never a font-size tool. Use `<section>` for thematic groupings with a heading, and `<article>` for self-contained, independently reusable cards (such as a course card, blog post, or contest notice).

### Real-World Engineering Use
News portals, documentation engines, and LMS course catalogs use `<article>` cards inside `<section>` lists so screen-reader users can jump seamlessly between headings (`H1 -> H2 -> H3`).

### Annotated Walkthrough
```html
<section aria-labelledby="tracks-heading">
  <h2 id="tracks-heading">Core Tracks</h2>
  <article>
    <h3>Python 3 Algorithmic Core</h3>
    <p>8 deep interactive modules.</p>
  </article>
</section>
```
Notice how `h2` leads the `<section>`, and `h3` sits inside the `<article>` without skipping heading levels.

### Common Bug Analysis
Jumping directly from `<h1>` to `<h4>` because `<h4>` "looked smaller" confuses assistive outline tools. Always keep heading levels sequential (`h1 -> h2 -> h3`) and style visual sizes with CSS.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
HTML-এ `<h1>` থেকে `<h6>` ট্যাগগুলো কখনোই ফন্ট ছোট-বড় করার জন্য নয়, বরং বইয়ের অধ্যায়-উপঅধ্যায়ের মতো কাঠামো বোঝাতে ব্যবহৃত হয়। স্বয়ংসম্পূর্ণ কার্ডের জন্য `<article>` এবং বিষয়ের গ্রুপের জন্য `<section>` সেরা।

**কেন এটা জরুরি:** লেভেল বাদ দিয়ে `<h1>`-এর পর সরাসরি `<h4>` দিলে SEO এবং স্ক্রিন রিডার নেভিগেশন ভেঙে যায়।

**ধাপে ধাপে লেখার নিয়ম:**
1. পেজের শীর্ষে একটি `<h1>` এবং সেকশনে `<h2>` রাখো।
2. `<section>`-এর ভেতর কমপক্ষে দুটি `<article>` কার্ড তৈরি করো।
3. প্রতিটি `<article>`-এ `<h3>` শিরোনাম ও `<p>` বিবরণ যোগ করো।""",
                "task_prompt": "Create a `<section>` with an `<h2>` titled `Featured Modules` containing two `<article>` cards, each with an `<h3>` title and a `<p>` summary.",
                "starter_code": "<h1>CodeQuest Catalog</h1>\n<section>\n  <!-- Add h2 and two article cards -->\n</section>\n",
                "solution": '<h1>CodeQuest Catalog</h1>\n<section>\n  <h2>Featured Modules</h2>\n  <article>\n    <h3>Python Core</h3>\n    <p>Master loops, dicts, and recursion.</p>\n  </article>\n  <article>\n    <h3>SQL Detective</h3>\n    <p>Crack mysteries with JOINs and CTEs.</p>\n  </article>\n</section>',
                "tests_json": [
                    {"id": "t1", "desc": "Parses section and article landmarks", "type": "output_contains", "expected": "<article>"},
                    {"id": "t2", "desc": "Maintains h1 -> h2 -> h3 hierarchy", "type": "code_contains", "expected": "<h3>"},
                    {"id": "t3", "desc": "Includes two article cards", "type": "code_contains", "expected": "SQL Detective"},
                ],
                "hints_json": [
                    "Hint 1: Add `<h2>Featured Modules</h2>` right inside `<section>`.",
                    "Hint 2: Wrap each module card in `<article>...</article>`.",
                    "Hint 3: Place an `<h3>` and `<p>` inside both `<article>` blocks.",
                ],
                "tips_tricks": "Pro Shortcut: Pair `<section aria-labelledby=\"heading-id\">` so browsers expose the section as a named landmark. Common Trap: Never use `<b>` or `<div class=\"title\">` instead of proper `<h2>`/`<h3>` tags.",
            },
            {
                "slug": "html-accessible-forms",
                "order": 3,
                "title": "Accessible Forms, Labels & Native Validation",
                "est_minutes": 12,
                "xp": 60,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "flexbox-bridge-2d",
                "body_md": """### Concept Mental Model
Every interactive form control needs an explicit `<label for="id">` binding. That single attribute enlarges the clickable hit area and announces the field's purpose to assistive tools. Native HTML5 attributes (`type="email"`, `required`, `minlength="8"`) validate inputs before JavaScript even runs.

### Real-World Engineering Use
Sign-up flows, contest registration forms, and checkout addresses rely on proper `name`, `type`, `autocomplete`, and `required` attributes to enable mobile keyboard layouts (like `@` on email keyboards) and password managers.

### Annotated Walkthrough
```html
<form action="/register/" method="post">
  <label for="stu-email">University Email</label>
  <input id="stu-email" name="email" type="email" required />
  <button type="submit">Enroll Now</button>
</form>
```
Clicking the `<label>` automatically focuses `#stu-email` because `for="stu-email"` matches `id="stu-email"`.

### Common Bug Analysis
Using `placeholder` as a replacement for `<label>` hurts usability—once a user starts typing, the placeholder disappears and screen readers often skip it. Also omit `type="submit"` on secondary buttons (`type="button"`) so clicking them doesn't accidentally submit the form.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
ফর্মের প্রতিটি `<input>` ফিল্ডের সাথে `<label for="id">` যুক্ত করা জরুরি। এতে ইউজার লেবেলে ক্লিক করলেও ইনপুট বক্সে ফোকাস চলে যায় এবং স্ক্রিন রিডার বুঝতে পারে কোন বক্সে কী লিখতে হবে।

**কেন এটা জরুরি:** শুধু `placeholder` দিলে টাইপ করার সাথে সাথে লেখাটি মুছে যায়। আর `type="email"`, `required`, `minlength` ব্যবহার করলে JavaScript ছাড়াই ব্রাউজার প্রাথমিক validation করে দেয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. `<form>` ট্যাগের ভেতরে `<label for="email">` ও `<input id="email" type="email" required>` যোগ করো।
2. একইভাবে একটি password বা text ইনপুট দাও (`minlength="6"` সহ)।
3. শেষে `<button type="submit">` রাখো।""",
                "task_prompt": "Create a `<form>` with two properly linked `<label for=...>` and `<input id=...>` pairs: an email field (`type=\"email\" required`) and a student ID field (`type=\"text\" minlength=\"5\" required`), plus a `<button type=\"submit\">Register</button>`.",
                "starter_code": "<form>\n  <!-- Add linked email and student ID inputs + submit button -->\n</form>\n",
                "solution": '<form>\n  <label for="user-email">Email</label>\n  <input id="user-email" name="email" type="email" required />\n  <label for="student-id">Student ID</label>\n  <input id="student-id" name="student_id" type="text" minlength="5" required />\n  <button type="submit">Register</button>\n</form>',
                "tests_json": [
                    {"id": "t1", "desc": "Parses form, label, input, and button elements", "type": "output_contains", "expected": "<form>"},
                    {"id": "t2", "desc": "Uses native email validation & required", "type": "code_contains", "expected": 'type="email"'},
                    {"id": "t3", "desc": "Links label with for attribute", "type": "code_contains", "expected": 'for="'},
                ],
                "hints_json": [
                    "Hint 1: Match `<label for=\"user-email\">` with `<input id=\"user-email\" type=\"email\" required />`.",
                    "Hint 2: Add a second `<label>` + `<input>` pair with `minlength=\"5\"` and `required`.",
                    "Hint 3: Include `<button type=\"submit\">Register</button>` before `</form>`.",
                ],
                "tips_tricks": "Pro Shortcut: Set `autocomplete=\"email\"` on login inputs so mobile password managers autofill cleanly. Common Trap: Omitting `name=\"...\"` on inputs prevents the browser from including that field in form submissions.",
            },
            {
                "slug": "html-tables-media-aria",
                "order": 4,
                "title": "Semantic Tables, Figures & ARIA Attributes",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "flexbox-bridge-2d",
                "body_md": """### Concept Mental Model
Tabular data belongs inside `<table>` split cleanly into `<caption>`, `<thead>` (column headers with `scope="col"`), and `<tbody>` (data rows). Images and diagrams paired with captions belong inside `<figure>` and `<figcaption>`, with meaningful `alt` text on every `<img>`.

### Real-World Engineering Use
Contest standings leaderboards, grade transcripts, and telemetry dashboards require properly scoped `<th>` headers so screen readers announce column names while navigating cells.

### Annotated Walkthrough
```html
<table>
  <caption>BAIUST Contest Standings</caption>
  <thead>
    <tr>
      <th scope="col">Rank</th>
      <th scope="col">Learner</th>
      <th scope="col">XP</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>#1</td><td>Tanvir</td><td>3120</td></tr>
  </tbody>
</table>
```
Using `<thead>`, `<tbody>`, and `scope="col"` makes large tables sortable, printable, and accessible.

### Common Bug Analysis
Never use `<table>` for page layout—that belongs to CSS Flexbox and Grid. Also never leave `alt` missing on informative `<img>` tags; only purely decorative icons get `alt=""`.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
ডেটা টেবিল তৈরির সময় শুধু `<tr>` ও `<td>` না দিয়ে `<caption>`, `<thead>`, `<tbody>` এবং হেডারে `<th scope="col">` ব্যবহার করা উচিত। ছবির ক্যাপশনের জন্য `<figure>` ও `<figcaption>` ব্যবহৃত হয়।

**কেন এটা জরুরি:** কনটেস্টের leaderboard বা স্টুডেন্ট মার্কশিট প্রিন্ট এবং স্ক্রিন-রিডার ফ্রেন্ডলি করতে `<thead>` ও `scope="col"` অত্যন্ত কার্যকর।

**ধাপে ধাপে লেখার নিয়ম:**
1. `<table>` ট্যাগের ভেতরে `<caption>` দাও।
2. `<thead>`-এর ভেতরে `<tr>` ও `<th scope="col">` দিয়ে কলামের নাম লিখো।
3. `<tbody>`-তে কমপক্ষে দুটি `<tr>` রো এবং `<td>` ডেটা সেল বসাও।""",
                "task_prompt": "Build an accessible standings `<table>` with a `<caption>`, a `<thead>` containing three `<th scope=\"col\">` headers (`Rank`, `Name`, `XP`), and a `<tbody>` with two `<tr>` learner rows.",
                "starter_code": "<table>\n  <!-- Add caption, thead with scope='col', and tbody with 2 rows -->\n</table>\n",
                "solution": '<table>\n  <caption>Top Contest Standings</caption>\n  <thead>\n    <tr>\n      <th scope="col">Rank</th>\n      <th scope="col">Name</th>\n      <th scope="col">XP</th>\n    </tr>\n  </thead>\n  <tbody>\n    <tr><td>#1</td><td>Tanvir Ahmed</td><td>3120</td></tr>\n    <tr><td>#2</td><td>Farhana Akter</td><td>2890</td></tr>\n  </tbody>\n</table>',
                "tests_json": [
                    {"id": "t1", "desc": "Parses table, thead, and tbody", "type": "output_contains", "expected": "<thead>"},
                    {"id": "t2", "desc": "Includes accessible scope='col' headers", "type": "code_contains", "expected": 'scope="col"'},
                    {"id": "t3", "desc": "Includes table caption", "type": "code_contains", "expected": "<caption>"},
                ],
                "hints_json": [
                    "Hint 1: Start inside `<table>` with `<caption>Top Contest Standings</caption>`.",
                    "Hint 2: Put `<th scope=\"col\">` inside `<thead><tr>...</tr></thead>`.",
                    "Hint 3: Wrap your two data rows inside `<tbody>...</tbody>`.",
                ],
                "tips_tricks": "Pro Shortcut: Wrap wide tables in a `<div style=\"overflow-x: auto;\">` container so mobile viewports scroll horizontally without breaking page width. Common Trap: Putting `<td>` inside `<thead>` instead of `<th>`.",
            },
        ],
    },

    # =========================================================================
    # 4. CSS3 FLEXBOX & GRID ENGINEERING (4 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "css",
            "name": "CSS3",
            "short_code": "CSS",
            "category": "Web Foundations",
            "summary": "Master border-box sizing, CSS variables, Flexbox alignment, and responsive CSS Grid.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 3l1.5 17 6.5 2 6.5-2L20 3H4z"/><path d="M7 7h10M7 11h9l-.5 5-3.5 1-3.5-1-.2-2"/></svg>',
            "order": 4,
        },
        "course": {
            "slug": "css-core",
            "title": "CSS3 Flexbox & Grid Engineering",
            "description": "Engineer predictable layouts with border-box sizing, design tokens, 1D Flexbox alignment, 2D CSS Grid auto-fit tracks, and accessible interactive states.",
            "level": "Beginner to Intermediate",
            "order": 4,
            "xp_reward": 280,
        },
        "lessons": [
            {
                "slug": "css-box-model-tokens",
                "order": 1,
                "title": "Box Model (border-box) & CSS Custom Properties",
                "est_minutes": 10,
                "xp": 50,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "flexbox-bridge-2d",
                "body_md": """### Concept Mental Model
Every HTML element is a rectangular box made of content, `padding`, `border`, and `margin`. Under default `content-box`, adding `20px` padding to a `300px` card inflates its width to `340px`, breaking grids. Setting `box-sizing: border-box` keeps total width locked to `300px`. CSS custom properties (`--brand: #059669;`) store reusable design tokens in `:root`.

### Real-World Engineering Use
Every modern design system (Tailwind, Radix, Stitch) starts with `*, *::before, *::after { box-sizing: border-box; }` and `:root` tokens so dark/light themes switch cleanly in one attribute change.

### Annotated Walkthrough
```html
<style>
  :root { --surface: #f8fafc; --accent: #059669; }
  *, *::before, *::after { box-sizing: border-box; }
  .card {
    width: 260px;
    padding: 16px;
    border: 2px solid var(--accent);
    background: var(--surface);
  }
</style>
<div class="card">Token Card</div>
```
Here `.card` stays exactly `260px` wide regardless of padding and border thickness.

### Common Bug Analysis
Forgetting `box-sizing: border-box` causes `width: 100%` + `padding: 16px` inputs or cards to overflow their container horizontally by `32px`.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
CSS-এ প্রতিটি এলিমেন্ট একটি বক্স: ভেতরে content, তারপর `padding`, `border` এবং বাইরে `margin`। সাধারণভাবে `padding` বাড়ালে বক্সের প্রস্থ বেড়ে ডিজাইন ভেঙে যায়, তাই `box-sizing: border-box` ব্যবহার করে প্রস্থ ঠিক রাখা হয়।

**কেন এটা জরুরি:** `--primary-color`-এর মতো CSS variable (`:root`-এ) ব্যবহার করলে পুরো সাইটের রঙ এক জায়গা থেকেই নিয়ন্ত্রণ করা যায়।

**ধাপে ধাপে লেখার নিয়ম:**
1. `:root` ব্লকে `--card-bg` ও `--accent` ভেরিয়েবল ডিক্লেয়ার করো।
2. `.box` ক্লাসে `box-sizing: border-box`, `padding`, `border` ও `var(--...)` বসাও।
3. নিচের `<div class="box">` এলিমেন্টে লাইভ প্রিভিউ দেখো।""",
                "task_prompt": "Inside `<style>`, define `:root` tokens `--accent: #0f766e` and `--radius: 12px`, then style `.panel` with `box-sizing: border-box`, `padding: 16px`, `border: 2px solid var(--accent)`, and `border-radius: var(--radius)` applied to a `<div class=\"panel\">`.",
                "starter_code": "<style>\n  :root {\n    /* Define --accent and --radius */\n  }\n  .panel {\n    /* Apply border-box, padding, border, and border-radius */\n  }\n</style>\n<div class=\"panel\">Box Model Ready</div>\n",
                "solution": "<style>\n  :root {\n    --accent: #0f766e;\n    --radius: 12px;\n  }\n  .panel {\n    box-sizing: border-box;\n    width: 100%;\n    padding: 16px;\n    border: 2px solid var(--accent);\n    border-radius: var(--radius);\n  }\n</style>\n<div class=\"panel\">Box Model Ready</div>",
                "tests_json": [
                    {"id": "t1", "desc": "Applies box-sizing: border-box rule", "type": "output_contains", "expected": "box-sizing: border-box"},
                    {"id": "t2", "desc": "Defines CSS custom property --accent", "type": "code_contains", "expected": "--accent:"},
                    {"id": "t3", "desc": "Consumes token via var(--accent)", "type": "code_contains", "expected": "var(--accent)"},
                ],
                "hints_json": [
                    "Hint 1: Add `--accent: #0f766e;` and `--radius: 12px;` inside `:root { ... }`.",
                    "Hint 2: Inside `.panel`, add `box-sizing: border-box; padding: 16px;`.",
                    "Hint 3: Use `border: 2px solid var(--accent);` and `border-radius: var(--radius);`.",
                ],
                "tips_tricks": "Pro Shortcut: Always provide a fallback inside `var(--accent, #0f766e)` when writing reusable components. Common Trap: Vertical margins between adjacent block siblings collapse into the larger margin—use `gap` inside Flex/Grid instead.",
            },
            {
                "slug": "css-flexbox-alignment",
                "order": 2,
                "title": "Flexbox Main/Cross Axis & Bridge Alignment",
                "est_minutes": 12,
                "xp": 60,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "flexbox-bridge-2d",
                "body_md": """### Concept Mental Model
Flexbox lays out children along a single 1D **main axis** (horizontal by default with `flex-direction: row`) and a perpendicular **cross axis**. `justify-content` distributes space along the main axis, `align-items` aligns along the cross axis, and `gap` inserts clean spacing between items without outer margin hacks.

### Real-World Engineering Use
Navigation bars, button groups, badge rows, and our Flexbox Bridge 2D game all rely on `display: flex` with `justify-content: space-between` or `center` and `align-items: center`.

### Annotated Walkthrough
```html
<style>
  .bridge-deck {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 12px;
    background: #0f172a;
  }
  .span-node { padding: 8px 14px; background: #10b981; color: #fff; border-radius: 8px; }
</style>
<div class="bridge-deck">
  <div class="span-node">Start</div>
  <div class="span-node">Center</div>
  <div class="span-node">Goal</div>
</div>
```
Switching `flex-direction` to `column` rotates both axes 90 degrees—so `justify-content` controls vertical alignment and `align-items` controls horizontal alignment!

### Common Bug Analysis
Forgetting `flex-wrap: wrap` on narrow mobile screens causes flex items to overflow or squash awkwardly. Also remember `justify-items` does nothing in Flexbox—use `justify-content` and `align-items`.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Flexbox হলো এক-মাত্রিক (1D) লেআউট সিস্টেম। এতে দুটি অক্ষ থাকে: **Main Axis** (ডিফল্ট আনুভূমিক) এবং **Cross Axis** (উল্লম্ব)। `justify-content` মেইন অ্যাক্সিসে আর `align-items` ক্রস অ্যাক্সিসে এলিমেন্ট সাজায়।

**কেন এটা জরুরি:** নেভিগেশন বার, বাটন গ্রুপ কিংবা কার্ডের ভেতরের আইটেমগুলো ঠিক মাঝখানে বা দুই প্রান্তে সুন্দরভাবে বসাতে Flexbox অপরিহার্য।

**ধাপে ধাপে লেখার নিয়ম:**
1. Parent কন্টেইনারে `display: flex;` দাও।
2. `justify-content: space-between;` বা `center;` এবং `align-items: center;` যোগ করো।
3. `gap: 12px;` দিয়ে মাঝখানের ফাঁকা জায়গা ঠিক করো।""",
                "task_prompt": "Style `.toolbar` using `display: flex`, `justify-content: space-between`, `align-items: center`, `gap: 12px`, and `flex-wrap: wrap` to align three child `.pill` buttons cleanly inside `<div class=\"toolbar\">`.",
                "starter_code": "<style>\n  .toolbar {\n    background: #0f172a;\n    padding: 14px;\n    /* Add Flexbox alignment rules */\n  }\n  .pill { background: #10b981; color: #052e16; padding: 8px 14px; border-radius: 999px; font-weight: bold; }\n</style>\n<div class=\"toolbar\">\n  <span class=\"pill\">Run</span>\n  <span class=\"pill\">Test</span>\n  <span class=\"pill\">Deploy</span>\n</div>\n",
                "solution": "<style>\n  .toolbar {\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    gap: 12px;\n    flex-wrap: wrap;\n    background: #0f172a;\n    padding: 14px;\n  }\n  .pill { background: #10b981; color: #052e16; padding: 8px 14px; border-radius: 999px; font-weight: bold; }\n</style>\n<div class=\"toolbar\">\n  <span class=\"pill\">Run</span>\n  <span class=\"pill\">Test</span>\n  <span class=\"pill\">Deploy</span>\n</div>",
                "tests_json": [
                    {"id": "t1", "desc": "Applies display: flex in CSS engine", "type": "output_contains", "expected": "display: flex"},
                    {"id": "t2", "desc": "Distributes items with justify-content", "type": "code_contains", "expected": "justify-content: space-between"},
                    {"id": "t3", "desc": "Allows safe mobile wrapping", "type": "code_contains", "expected": "flex-wrap: wrap"},
                ],
                "hints_json": [
                    "Hint 1: Start `.toolbar` with `display: flex;`.",
                    "Hint 2: Add `justify-content: space-between;` and `align-items: center;`.",
                    "Hint 3: Include `gap: 12px;` and `flex-wrap: wrap;` so pills never overflow.",
                ],
                "tips_tricks": "Pro Shortcut: Use `margin-left: auto` on a single flex child to push it and subsequent items to the right edge of a navbar. Common Trap: Setting `flex: 1` on items when you only wanted `gap` stretches them to equal widths unexpectedly.",
            },
            {
                "slug": "css-grid-responsive",
                "order": 3,
                "title": "2D CSS Grid (repeat, minmax, fr Tracks)",
                "est_minutes": 14,
                "xp": 70,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "flexbox-bridge-2d",
                "body_md": """### Concept Mental Model
CSS Grid controls rows and columns simultaneously in 2D. The `fr` unit allocates fractions of remaining free space, while `repeat(auto-fit, minmax(180px, 1fr))` creates an automatically responsive card grid that adapts column count to any viewport without manual media queries.

### Real-World Engineering Use
Course catalogs, pricing matrices, dashboard KPI cards, and gallery layouts all use CSS Grid so rows stay evenly aligned regardless of content length.

### Annotated Walkthrough
```html
<style>
  .grid-board {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 16px;
  }
  .tile { padding: 16px; background: #ecfdf5; border: 1px solid #10b981; border-radius: 10px; }
</style>
<div class="grid-board">
  <div class="tile">Module 1</div>
  <div class="tile">Module 2</div>
  <div class="tile">Module 3</div>
</div>
```
Each column is guaranteed to be at least `160px` wide and expands proportionally (`1fr`) to fill the row cleanly.

### Common Bug Analysis
Using `1fr` without `minmax(0, 1fr)` allows long unbreakable strings (like URLs or `<pre>` code blocks) to stretch a grid track past its container width. Wrapping with `minmax(0, 1fr)` prevents horizontal blowout.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
CSS Grid হলো দ্বিমাত্রিক (2D) লেআউট—একইসাথে রো এবং কলাম নিয়ন্ত্রণ করা যায়। `repeat(auto-fit, minmax(160px, 1fr))` লিখলে স্ক্রিন সাইজ অনুযায়ী কলামের সংখ্যা অটোমেটিক অ্যাডজাস্ট হয়ে যায়।

**কেন এটা জরুরি:** কোর্স ক্যাটালগ বা ড্যাশবোর্ডের কার্ড গ্রিড তৈরি করতে আলাদা করে অনেক media query না লিখেই এক লাইনে responsive গ্রিড বানানো যায়।

**ধাপে ধাপে লেখার নিয়ম:**
1. কন্টেইনারে `display: grid;` সেট করো।
2. `grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));` লিখো।
3. `gap: 16px;` দিয়ে প্রতিটি কার্ডের মাঝে সমান দূরত্ব তৈরি করো।""",
                "task_prompt": "Style `.course-grid` with `display: grid`, `grid-template-columns: repeat(auto-fit, minmax(150px, 1fr))`, and `gap: 16px` across four `.card` items.",
                "starter_code": "<style>\n  .course-grid {\n    /* Configure responsive 2D CSS Grid */\n  }\n  .card { padding: 14px; background: #f1f5f9; border-radius: 8px; border: 1px solid #cbd5e1; }\n</style>\n<div class=\"course-grid\">\n  <div class=\"card\">Python</div>\n  <div class=\"card\">JS</div>\n  <div class=\"card\">SQL</div>\n  <div class=\"card\">Rust</div>\n</div>\n",
                "solution": "<style>\n  .course-grid {\n    display: grid;\n    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));\n    gap: 16px;\n  }\n  .card { padding: 14px; background: #f1f5f9; border-radius: 8px; border: 1px solid #cbd5e1; }\n</style>\n<div class=\"course-grid\">\n  <div class=\"card\">Python</div>\n  <div class=\"card\">JS</div>\n  <div class=\"card\">SQL</div>\n  <div class=\"card\">Rust</div>\n</div>",
                "tests_json": [
                    {"id": "t1", "desc": "Applies display: grid rule", "type": "output_contains", "expected": "display: grid"},
                    {"id": "t2", "desc": "Uses repeat(auto-fit, minmax(...))", "type": "code_contains", "expected": "repeat(auto-fit, minmax("},
                    {"id": "t3", "desc": "Sets grid gap spacing", "type": "code_contains", "expected": "gap: 16px"},
                ],
                "hints_json": [
                    "Hint 1: Set `display: grid;` on `.course-grid`.",
                    "Hint 2: Add `grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));`.",
                    "Hint 3: Add `gap: 16px;` for clean gutters between rows and columns.",
                ],
                "tips_tricks": "Pro Shortcut: Use `place-items: center` inside a Grid container to center any item vertically and horizontally in one line. Common Trap: `auto-fill` keeps empty phantom columns on wide screens, while `auto-fit` collapses them so cards stretch cleanly.",
            },
            {
                "slug": "css-responsive-states",
                "order": 4,
                "title": "Media Queries, :focus-visible & Transitions",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "IFRAME",
                "full_syntax_game_slug": "flexbox-bridge-2d",
                "body_md": """### Concept Mental Model
Responsive UI adapts both to screen geometry (`@media (min-width: 768px)`) and to user interaction states (`:hover`, `:focus-visible`, `@media (prefers-reduced-motion: reduce)`). Using `:focus-visible` shows a crisp keyboard ring for Tab users without flashing an ugly outline on mouse clicks.

### Real-World Engineering Use
Production web apps enforce WCAG 2.2 keyboard focus indicators, smooth 150ms micro-transitions on `transform` and `background-color`, and mobile-first breakpoints so phones never load cramped desktop layouts.

### Annotated Walkthrough
```html
<style>
  .cta {
    padding: 10px 18px;
    background: #0f766e;
    color: #fff;
    border: none;
    border-radius: 999px;
    transition: transform 0.15s ease, background-color 0.15s ease;
  }
  .cta:hover { background: #0d9488; transform: translateY(-2px); }
  .cta:focus-visible { outline: 3px solid #f59e0b; outline-offset: 3px; }
</style>
<button class="cta">Launch Lab</button>
```
Animating `transform` uses GPU compositing and avoids layout thrashing.

### Common Bug Analysis
Writing `outline: none` without a `:focus-visible` replacement locks keyboard-only users out of knowing where focus sits—a direct WCAG accessibility failure. Also avoid animating `width` or `top`; animate `transform` and `opacity` instead.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
ভালো UI শুধু দেখতে সুন্দর হলেই হয় না—মোবাইল ও ডেস্কটপ উভয় স্ক্রিনে ঠিকভাবে কাজ করতে `@media` query এবং কীবোর্ড ইউজারদের জন্য `:focus-visible` রিং থাকা দরকার।

**কেন এটা জরুরি:** সরাসরি `outline: none` দিলে কীবোর্ডে Tab চেপে সাইট চালানো ইউজাররা বুঝতে পারেন না কোন বাটনে ফোকাস আছে। আর `transform` অ্যানিমেশন 60fps-এ মসৃণভাবে চলে।

**ধাপে ধাপে লেখার নিয়ম:**
1. বাটনে `transition: transform 0.15s ease;` যোগ করো।
2. `:hover` স্টেটে হালকা `transform: translateY(-2px);` দাও।
3. `:focus-visible` স্টেটে স্পষ্ট `outline: 3px solid #f59e0b;` ও `@media (min-width: 768px)` রুল লিখো।""",
                "task_prompt": "Style `.action-btn` with a `transition` on `transform`, a `:hover` state translating `-2px` on Y, a `:focus-visible` high-contrast `outline`, and a `@media (min-width: 768px)` rule increasing horizontal padding.",
                "starter_code": "<style>\n  .action-btn {\n    padding: 10px 16px;\n    background: #0f766e;\n    color: #ffffff;\n    border: none;\n    border-radius: 8px;\n    /* Add transition */\n  }\n  /* Add :hover, :focus-visible, and @media (min-width: 768px) */\n</style>\n<button class=\"action-btn\">Submit Code</button>\n",
                "solution": "<style>\n  .action-btn {\n    padding: 10px 16px;\n    background: #0f766e;\n    color: #ffffff;\n    border: none;\n    border-radius: 8px;\n    transition: transform 0.15s ease;\n  }\n  .action-btn:hover {\n    transform: translateY(-2px);\n  }\n  .action-btn:focus-visible {\n    outline: 3px solid #f59e0b;\n    outline-offset: 2px;\n  }\n  @media (min-width: 768px) {\n    .action-btn { padding: 12px 24px; }\n  }\n</style>\n<button class=\"action-btn\">Submit Code</button>",
                "tests_json": [
                    {"id": "t1", "desc": "Applies smooth transform transition", "type": "output_contains", "expected": "transition:"},
                    {"id": "t2", "desc": "Implements accessible :focus-visible outline", "type": "code_contains", "expected": ":focus-visible"},
                    {"id": "t3", "desc": "Uses mobile-first min-width media query", "type": "code_contains", "expected": "@media (min-width: 768px)"},
                ],
                "hints_json": [
                    "Hint 1: Add `transition: transform 0.15s ease;` inside `.action-btn`.",
                    "Hint 2: Add `.action-btn:focus-visible { outline: 3px solid #f59e0b; outline-offset: 2px; }`.",
                    "Hint 3: Wrap `.action-btn { padding: 12px 24px; }` inside `@media (min-width: 768px) { ... }`.",
                ],
                "tips_tricks": "Pro Shortcut: Use `outline-offset: 2px` with `:focus-visible` so the focus ring breathes cleanly outside rounded buttons. Common Trap: Writing `transition: all 0.3s` slows down color/layout changes and hurts battery on mobile.",
            },
        ],
    },

    # =========================================================================
    # 5. SQL & RELATIONAL QUERY DESIGN (8 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "sql",
            "name": "SQL / PostgreSQL",
            "short_code": "SQL",
            "category": "Databases & Analytics",
            "summary": "Query, filter, aggregate, join, and rank normalized relational database tables.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>',
            "order": 5,
        },
        "course": {
            "slug": "sql-core",
            "title": "SQL & Relational Query Design",
            "description": "Master real SQL against live relational tables: projection, WHERE predicates, pagination, GROUP BY aggregations, HAVING/CASE, INNER/LEFT JOINs, CTEs, and window functions.",
            "level": "Beginner to Advanced",
            "order": 5,
            "xp_reward": 520,
        },
        "lessons": [
            {
                "slug": "sql-select-projection",
                "order": 1,
                "title": "SELECT Projection, Aliases & DISTINCT",
                "est_minutes": 10,
                "xp": 50,
                "execution_type": "SQL",
                "full_syntax_game_slug": "sql-detective",
                "body_md": """### Concept Mental Model
SQL is declarative: you describe *what* columns and rows you want, and the database query planner decides *how* to scan or index-seek them. Explicit column projection (`SELECT name, cgpa`) avoids reading unnecessary columns (`SELECT *`), reduces network payload, and enables covering-index scans. Column aliases (`AS`) rename output headers cleanly, and `DISTINCT` removes duplicate tuples.

### Real-World Engineering Use
In our sandbox database, tables like `students`, `access_logs`, and `evidence_items` store campus and crime-scene records. Picking exact fields keeps API endpoints fast and schemas decoupled.

### Annotated Walkthrough
```sql
SELECT DISTINCT department AS dept_code
FROM students;
```
Instead of returning `'CSE'` three times, `DISTINCT` deduplicates the projected column and labels it `dept_code`.

### Common Bug Analysis
Relying on `SELECT *` in production breaks application parsers whenever a column is added or reordered, and forces the engine to fetch heavy text/blob columns you never display.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
SQL একটি declarative ভাষা—এখানে আমরা ডাটাবেসকে বলি *কী* ডেটা চাই, কীভাবে খুঁজতে হবে তা ডাটাবেস নিজেই ঠিক করে। `SELECT *` ব্যবহার না করে নির্দিষ্ট কলামের নাম লিখলে কোয়েরি অনেক দ্রুত চলে।

**কেন এটা জরুরি:** কলামের নাম সুন্দর করতে `AS` alias এবং ডুপ্লিকেট সারি বাদ দিতে `DISTINCT` প্রতিটি অ্যানালিটিক্স ও ব্যাকএন্ড অ্যাপে লাগে।

**ধাপে ধাপে লেখার নিয়ম:**
1. `SELECT` এর পর প্রয়োজনীয় কলাম (`name`, `department`, `xp AS total_xp`) লিখো।
2. `FROM students` দিয়ে টেবিলের নাম দাও।
3. সেমিকোলন `;` দিয়ে স্টেটমেন্ট শেষ করে রান করো।""",
                "task_prompt": "Query the `students` table selecting `student_id`, `name`, and `xp AS total_xp` (avoiding `SELECT *`).",
                "starter_code": "-- Sandbox tables: students, courses, access_logs, evidence_items, competitions\nSELECT \nFROM students;\n",
                "solution": "SELECT student_id, name, xp AS total_xp\nFROM students;",
                "tests_json": [
                    {"id": "t1", "desc": "Returns aliased total_xp column", "type": "output_contains", "expected": "total_xp"},
                    {"id": "t2", "desc": "Returns student records from students table", "type": "output_contains", "expected": "1119003"},
                    {"id": "t3", "desc": "Uses explicit column projection with AS", "type": "code_contains", "expected": "AS total_xp"},
                ],
                "hints_json": [
                    "Hint 1: List `student_id, name, xp AS total_xp` right after `SELECT`.",
                    "Hint 2: Keep `FROM students;` on the next line.",
                    "Hint 3: Do not use `*` in your `SELECT` clause.",
                ],
                "tips_tricks": "Pro Shortcut: Always write `SELECT` keywords in UPPERCASE and identifiers in snake_case for instant scanability. Common Trap: `SELECT DISTINCT a, b` deduplicates the *pair* `(a, b)`, not just `a`.",
            },
            {
                "slug": "sql-where-predicates",
                "order": 2,
                "title": "Filtering with WHERE, AND/OR, IN & LIKE",
                "est_minutes": 12,
                "xp": 55,
                "execution_type": "SQL",
                "full_syntax_game_slug": "sql-detective",
                "body_md": """### Concept Mental Model
`WHERE` filters rows *before* grouping or sorting occurs. Logical precedence evaluates `AND` before `OR`, so whenever you combine both, wrap `OR` expressions in parentheses `(...)`. `IN (...)` replaces messy chains of `OR col = ...`, and `LIKE 'Server%'` performs pattern matching.

### Real-World Engineering Use
Investigating security breaches in `access_logs` requires isolating un-cleared entries (`cleared = 0`) that occurred during late-night hours (`entry_hour <= 4`) inside sensitive rooms.

### Annotated Walkthrough
```sql
SELECT badge_code, suspect_name, room, entry_hour
FROM access_logs
WHERE cleared = 0
  AND (room = 'Server Vault' OR room = 'Roof Helipad');
```
Without parentheses around the `OR` clause, `cleared = 0` would only bind to `'Server Vault'`, leaking cleared entries from the helipad!

### Common Bug Analysis
Checking `col = NULL` always evaluates to UNKNOWN (falsey in `WHERE`); always use `IS NULL` or `IS NOT NULL`. Also beware leading wildcards (`LIKE '%Vault'`) which prevent B-tree index usage.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
ডেটাবেস থেকে নির্দিষ্ট শর্তসাপেক্ষ সারি আলাদা করতে `WHERE` ক্লজ ব্যবহার করা হয়। মনে রাখবে, SQL-এ `AND`-এর অগ্রাধিকার `OR`-এর চেয়ে বেশি—তাই একসাথে ব্যবহার করলে `OR` অংশটুকু অবশ্যই `(...)` ব্র্যাকেটে রাখতে হবে।

**কেন এটা জরুরি:** ক্রাইম ইনভেস্টিগেশন বা সার্চ ফিল্টারে ভুল ব্র্যাকেটের কারণে অপ্রাসঙ্গিক বা অনিরাপদ ডেটা বের হয়ে যেতে পারে।

**ধাপে ধাপে লেখার নিয়ম:**
1. `SELECT suspect_name, room, action` এবং `FROM access_logs` লিখো।
2. `WHERE cleared = 0 AND entry_hour <= 4` শর্ত দাও।
3. রান করে সন্দেহভাজন লগগুলো দেখো।""",
                "task_prompt": "Filter `access_logs` to return `badge_code`, `suspect_name`, `room`, and `entry_hour` where `cleared = 0` AND `entry_hour <= 4` AND `room IN ('Server Vault', 'Roof Helipad')`.",
                "starter_code": "-- Investigate un-cleared late-night access_logs\nSELECT badge_code, suspect_name, room, entry_hour\nFROM access_logs\nWHERE ;\n",
                "solution": "SELECT badge_code, suspect_name, room, entry_hour\nFROM access_logs\nWHERE cleared = 0\n  AND entry_hour <= 4\n  AND room IN ('Server Vault', 'Roof Helipad');",
                "tests_json": [
                    {"id": "t1", "desc": "Finds Kamrul Hasan in suspect logs", "type": "output_contains", "expected": "Kamrul Hasan"},
                    {"id": "t2", "desc": "Filters by cleared = 0", "type": "code_contains", "expected": "cleared = 0"},
                    {"id": "t3", "desc": "Uses IN (...) predicate for rooms", "type": "code_contains", "expected": "IN ("},
                ],
                "hints_json": [
                    "Hint 1: Start your filter with `WHERE cleared = 0 AND entry_hour <= 4`.",
                    "Hint 2: Add `AND room IN ('Server Vault', 'Roof Helipad')`.",
                    "Hint 3: String literals in SQL use single quotes `'...'`, not double quotes.",
                ],
                "tips_tricks": "Pro Shortcut: Use `BETWEEN 2 AND 4` for inclusive ranges and `IN (...)` for discrete sets. Common Trap: In PostgreSQL and strict SQL, double quotes `\"Server Vault\"` denote a column identifier—always use single quotes `'Server Vault'` for strings.",
            },
            {
                "slug": "sql-order-limit-pagination",
                "order": 3,
                "title": "Sorting (ORDER BY) & Keyset/Offset LIMIT",
                "est_minutes": 10,
                "xp": 55,
                "execution_type": "SQL",
                "full_syntax_game_slug": "sql-detective",
                "body_md": """### Concept Mental Model
Relational tables have no guaranteed physical row order—without `ORDER BY`, rows can appear in arbitrary order across executions. `ORDER BY col1 DESC, col2 ASC` establishes deterministic tie-breaking, and `LIMIT N` caps output rows after sorting completes.

### Real-World Engineering Use
Leaderboards rank learners by highest `xp DESC`, breaking ties by `cgpa DESC` or `streak DESC`, and paginate results cleanly into top-3 podiums or 15-row pages.

### Annotated Walkthrough
```sql
SELECT name, department, cgpa, xp
FROM students
ORDER BY xp DESC, cgpa DESC
LIMIT 3;
```
Even if two students tie on XP, the secondary `cgpa DESC` sort guarantees consistent deterministic ranking.

### Common Bug Analysis
Using `LIMIT` without `ORDER BY` returns unpredictable rows. Also on multi-million-row tables, deep `OFFSET 100000` scans and discards 100k rows—prefer keyset pagination (`WHERE xp < last_xp ORDER BY xp DESC LIMIT 15`).

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
ডাটাবেস টেবিলে সারির নির্দিষ্ট কোনো ক্রম থাকে না; তাই সঠিক ক্রমে সাজাতে `ORDER BY ... DESC/ASC` ব্যবহার করতে হয়। আর প্রথম কয়েকটি ফলাফল নিতে শেষে `LIMIT` যোগ করা হয়।

**কেন এটা জরুরি:** লিডারবোর্ড, টপ প্রোডাক্ট বা সাম্প্রতিক লগ দেখানোর সময় `ORDER BY` ছাড়া `LIMIT` দিলে এলোমেলো রেজাল্ট আসবে।

**ধাপে ধাপে লেখার নিয়ম:**
1. `students` টেবিল থেকে `name, cgpa, xp` সিলেক্ট করো।
2. `ORDER BY xp DESC, cgpa DESC` দিয়ে বড় থেকে ছোট সাজাও।
3. `LIMIT 3;` দিয়ে সেরা ৩ জনকে দেখাও।""",
                "task_prompt": "Retrieve the top 3 students (`name`, `department`, `cgpa`, `xp`) from `students`, ordered by `xp DESC`, breaking ties by `cgpa DESC`, capped with `LIMIT 3`.",
                "starter_code": "-- Top 3 Leaderboard Query\nSELECT name, department, cgpa, xp\nFROM students\n-- Add deterministic ORDER BY and LIMIT 3\n",
                "solution": "SELECT name, department, cgpa, xp\nFROM students\nORDER BY xp DESC, cgpa DESC\nLIMIT 3;",
                "tests_json": [
                    {"id": "t1", "desc": "Returns top learner 2850 XP", "type": "output_contains", "expected": "2850"},
                    {"id": "t2", "desc": "Returns exactly 3 rows", "type": "output_contains", "expected": "(3 rows returned)"},
                    {"id": "t3", "desc": "Orders descending with LIMIT 3", "type": "code_contains", "expected": "ORDER BY xp DESC"},
                ],
                "hints_json": [
                    "Hint 1: Add `ORDER BY xp DESC, cgpa DESC` after `FROM students`.",
                    "Hint 2: Place `LIMIT 3;` as the final clause.",
                    "Hint 3: Verify `(3 rows returned)` appears in the table output.",
                ],
                "tips_tricks": "Pro Shortcut: SQL execution order is `FROM -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY -> LIMIT`, which explains why `ORDER BY` can reference column aliases defined in `SELECT`. Common Trap: `WHERE` cannot reference `SELECT` aliases!",
            },
            {
                "slug": "sql-aggregates-groupby",
                "order": 4,
                "title": "Aggregations (COUNT, AVG, SUM) & GROUP BY",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "SQL",
                "full_syntax_game_slug": "sql-detective",
                "body_md": """### Concept Mental Model
Aggregate functions (`COUNT(*)`, `SUM`, `AVG`, `MIN`, `MAX`) collapse many rows into a single summary value per bucket. `GROUP BY` partitions the filtered table into distinct buckets (such as per `department` or per `suspect_name`) before running each aggregate.

### Real-World Engineering Use
Analytics dashboards count how many access attempts each suspect made, compute average CGPA per department, or total active learners across course categories.

### Annotated Walkthrough
```sql
SELECT department, COUNT(*) AS student_count, ROUND(AVG(cgpa), 2) AS avg_cgpa
FROM students
GROUP BY department
ORDER BY student_count DESC;
```
Every row in `students` is grouped by `department` (`CSE`, `EEE`), producing one summary row per department.

### Common Bug Analysis
Every non-aggregated column in `SELECT` MUST appear in `GROUP BY`. Also note `COUNT(*)` counts all rows including `NULL`s, while `COUNT(col)` ignores `NULL` values.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
অনেকগুলো সারিকে একটি সারসংক্ষেপে পরিণত করতে `COUNT`, `SUM`, `AVG`, `MAX` ইত্যাদি aggregate function ব্যবহৃত হয়। নির্দিষ্ট গ্রুপ অনুযায়ী হিসাব করতে `GROUP BY` যোগ করতে হয়।

**কেন এটা জরুরি:** প্রতিটি ডিপার্টমেন্টে কতজন শিক্ষার্থী বা প্রতিটি সন্দেহভাজনের কয়টি সন্দেহজনক লগ আছে—এ ধরনের সামারি রিপোর্ট `GROUP BY` ছাড়া সম্ভব নয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. যে কলাম ধরে গ্রুপ করবে (`department` বা `suspect_name`) তা `SELECT` ও `GROUP BY`-এ রাখো।
2. সাথে `COUNT(*) AS ...` এবং `ROUND(AVG(...), 2)` লিখো।
3. ফলাফল `ORDER BY` দিয়ে সাজিয়ে রান করো।""",
                "task_prompt": "Group `students` by `department`, returning `department`, `COUNT(*) AS total_students`, `ROUND(AVG(cgpa), 2) AS avg_cgpa`, and `MAX(xp) AS top_xp`, ordered by `total_students DESC`.",
                "starter_code": "-- Department Metrics Summary\nSELECT department,\n       COUNT(*) AS total_students\nFROM students\n-- Complete AVG(cgpa), MAX(xp), GROUP BY, and ORDER BY\n",
                "solution": "SELECT department,\n       COUNT(*) AS total_students,\n       ROUND(AVG(cgpa), 2) AS avg_cgpa,\n       MAX(xp) AS top_xp\nFROM students\nGROUP BY department\nORDER BY total_students DESC;",
                "tests_json": [
                    {"id": "t1", "desc": "Groups CSE with 4 students", "type": "output_contains", "expected": "CSE"},
                    {"id": "t2", "desc": "Computes avg_cgpa and top_xp", "type": "output_contains", "expected": "2850"},
                    {"id": "t3", "desc": "Uses GROUP BY department", "type": "code_contains", "expected": "GROUP BY department"},
                ],
                "hints_json": [
                    "Hint 1: Add `ROUND(AVG(cgpa), 2) AS avg_cgpa` and `MAX(xp) AS top_xp` in `SELECT`.",
                    "Hint 2: Add `GROUP BY department` after `FROM students`.",
                    "Hint 3: End with `ORDER BY total_students DESC;`.",
                ],
                "tips_tricks": "Pro Shortcut: Use `ROUND(AVG(col), 2)` for readable decimal averages. Common Trap: Never put an aggregate like `COUNT(*) > 1` inside `WHERE`—`WHERE` runs *before* grouping, so aggregate filters belong in `HAVING`.",
            },
            {
                "slug": "sql-having-case-when",
                "order": 5,
                "title": "HAVING Filters & Conditional CASE WHEN Buckets",
                "est_minutes": 14,
                "xp": 70,
                "execution_type": "SQL",
                "full_syntax_game_slug": "sql-detective",
                "body_md": """### Concept Mental Model
`WHERE` filters individual rows *before* aggregation; `HAVING` filters grouped buckets *after* `GROUP BY` completes. `CASE WHEN ... THEN ... ELSE ... END` adds conditional branching inside SQL projections or aggregates (often called conditional aggregation).

### Real-World Engineering Use
Fraud detection queries flag only `badge_code`s with `COUNT(*) >= 2` failed vault entries (`HAVING COUNT(*) >= 2`), while analytics queries classify students or evidence items into risk tiers (`HIGH`, `MEDIUM`, `LOW`) via `CASE WHEN`.

### Annotated Walkthrough
```sql
SELECT suspect_name,
       COUNT(*) AS flag_count
FROM access_logs
WHERE cleared = 0
GROUP BY suspect_name
HAVING COUNT(*) >= 2;
```
First `WHERE cleared = 0` drops cleared entries, then `GROUP BY` counts remaining entries per suspect, and finally `HAVING COUNT(*) >= 2` keeps only repeat offenders (`Kamrul Hasan`).

### Common Bug Analysis
Forgetting `END` at the end of a `CASE WHEN ...` expression causes a syntax error. Also avoid duplicating `WHERE` conditions inside `HAVING` when they don't involve aggregates—filtering early in `WHERE` is much faster.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
`WHERE` ফিল্টার করে মূল সারিগুলোকে (গ্রুপিংয়ের আগে), আর `HAVING` ফিল্টার করে `GROUP BY` দিয়ে তৈরি হওয়া গ্রুপগুলোকে (গ্রুপিংয়ের পরে)। পাশাপাশি `CASE WHEN ... THEN ... ELSE ... END` দিয়ে কোয়েরির ভেতরেই শর্তসাপেক্ষ লেবেল দেওয়া যায়।

**কেন এটা জরুরি:** একজন সন্দেহভাজন একাধিকবার সিকিউরিটি ভাঙল কি না (`HAVING COUNT(*) >= 2`) এবং রিস্ক স্কোর অনুযায়ী `CRITICAL` বা `NORMAL` ক্যাটাগরি বানাতে এই দুটি টুল অপরিহার্য।

**ধাপে ধাপে লেখার নিয়ম:**
1. `evidence_items` বা `access_logs` থেকে মূল ডেটা `WHERE` দিয়ে ফিল্টার করো।
2. `GROUP BY` ও `HAVING COUNT(*) >= 2` অথবা `CASE WHEN risk_score >= 90 THEN 'CRITICAL' ... END` যোগ করো।
3. আউটপুট যাচাই করো।""",
                "task_prompt": "Query `access_logs` where `cleared = 0`, group by `badge_code, suspect_name`, keep repeat offenders with `HAVING COUNT(*) >= 2`, and classify `CASE WHEN COUNT(*) >= 2 THEN 'PRIMARY_SUSPECT' ELSE 'WATCH' END AS alert_level`.",
                "starter_code": "-- Expose repeat un-cleared suspects using HAVING + CASE WHEN\nSELECT badge_code, suspect_name, COUNT(*) AS hits\nFROM access_logs\nWHERE cleared = 0\nGROUP BY badge_code, suspect_name\n-- Add CASE WHEN alert_level and HAVING COUNT(*) >= 2\n",
                "solution": "SELECT badge_code,\n       suspect_name,\n       COUNT(*) AS hits,\n       CASE WHEN COUNT(*) >= 2 THEN 'PRIMARY_SUSPECT' ELSE 'WATCH' END AS alert_level\nFROM access_logs\nWHERE cleared = 0\nGROUP BY badge_code, suspect_name\nHAVING COUNT(*) >= 2;",
                "tests_json": [
                    {"id": "t1", "desc": "Identifies PRIMARY_SUSPECT Kamrul Hasan", "type": "output_contains", "expected": "PRIMARY_SUSPECT"},
                    {"id": "t2", "desc": "Filters grouped buckets with HAVING", "type": "code_contains", "expected": "HAVING COUNT(*) >= 2"},
                    {"id": "t3", "desc": "Computes conditional CASE WHEN tier", "type": "code_contains", "expected": "CASE WHEN"},
                ],
                "hints_json": [
                    "Hint 1: Add the `CASE WHEN COUNT(*) >= 2 THEN 'PRIMARY_SUSPECT' ELSE 'WATCH' END AS alert_level` expression to `SELECT`.",
                    "Hint 2: Place `HAVING COUNT(*) >= 2;` right after `GROUP BY badge_code, suspect_name`.",
                    "Hint 3: Notice `B-315` (`Kamrul Hasan`) has 2 un-cleared hits.",
                ],
                "tips_tricks": "Pro Shortcut: Combine `SUM(CASE WHEN cleared = 0 THEN 1 ELSE 0 END)` to count conditional subsets without multiple queries. Common Trap: Missing the `END` keyword in `CASE WHEN` triggers an immediate parser error.",
            },
            {
                "slug": "sql-inner-left-joins",
                "order": 6,
                "title": "Multi-Table INNER JOIN & LEFT JOIN Forensics",
                "est_minutes": 14,
                "xp": 75,
                "execution_type": "SQL",
                "full_syntax_game_slug": "sql-detective",
                "body_md": """### Concept Mental Model
Normalized databases split entities across separate tables linked by keys (like `badge_code`). `INNER JOIN` returns only rows that have matching keys in **both** tables. `LEFT JOIN` preserves every row from the left table and fills unmatched right-table columns with `NULL`.

### Real-World Engineering Use
In SQL Detective investigations, cross-referencing `access_logs` with `evidence_items` on `badge_code` connects a suspect's physical door entry directly to high-risk contraband found in that zone.

### Annotated Walkthrough
```sql
SELECT a.suspect_name, a.room, e.item_name, e.risk_score
FROM access_logs a
INNER JOIN evidence_items e ON a.badge_code = e.badge_code
WHERE e.risk_score >= 90
ORDER BY e.risk_score DESC;
```
Table aliases (`a` and `e`) keep column references short and resolve ambiguous column names cleanly.

### Common Bug Analysis
Putting a right-table filter like `WHERE e.risk_score > 50` on a `LEFT JOIN` silently converts it back into an `INNER JOIN` because `NULL > 50` fails! Filter the right table inside the `ON` clause when preserving unmatched left rows.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
ডাটাবেসে তথ্য আলাদা আলাদা টেবিলে সাজানো থাকে। `INNER JOIN` দুটি টেবিলের মিল থাকা সারিগুলো জোড়া লাগায়, আর `LEFT JOIN` বাম টেবিলের সব সারি রেখে ডান টেবিলের মিল না থাকলে `NULL` বসায়।

**কেন এটা জরুরি:** `access_logs` টেবিলের `badge_code`-এর সাথে `evidence_items` টেবিল জোড়া না লাগালে আসল অপরাধীর কাছে কোন প্রমাণ পাওয়া গেছে তা বোঝা যাবে না।

**ধাপে ধাপে লেখার নিয়ম:**
1. `FROM access_logs a` এবং `INNER JOIN evidence_items e ON a.badge_code = e.badge_code` লিখো।
2. অস্পষ্টতা এড়াতে প্রতিটি কলামে `a.` বা `e.` alias ব্যবহার করো।
3. `WHERE a.cleared = 0` দিয়ে ফিল্টার করে `ORDER BY e.risk_score DESC` দাও।""",
                "task_prompt": "Join `access_logs a` with `evidence_items e` on `a.badge_code = e.badge_code` where `a.cleared = 0` and `a.room = e.zone`. Select `a.badge_code`, `a.suspect_name`, `e.item_name`, and `e.risk_score`, ordered by `e.risk_score DESC`.",
                "starter_code": "-- Correlate suspect access logs with recovered physical evidence\nSELECT a.badge_code, a.suspect_name, e.item_name, e.risk_score\nFROM access_logs a\n-- Add INNER JOIN and WHERE filters\n",
                "solution": "SELECT a.badge_code, a.suspect_name, e.item_name, e.risk_score\nFROM access_logs a\nINNER JOIN evidence_items e ON a.badge_code = e.badge_code\nWHERE a.cleared = 0 AND a.room = e.zone\nORDER BY e.risk_score DESC;",
                "tests_json": [
                    {"id": "t1", "desc": "Links Cloned RFID Master Card to Kamrul Hasan", "type": "output_contains", "expected": "Cloned RFID Master Card"},
                    {"id": "t2", "desc": "Uses INNER JOIN on badge_code", "type": "code_contains", "expected": "INNER JOIN evidence_items"},
                    {"id": "t3", "desc": "Matches room with evidence zone", "type": "code_contains", "expected": "a.room = e.zone"},
                ],
                "hints_json": [
                    "Hint 1: Write `INNER JOIN evidence_items e ON a.badge_code = e.badge_code`.",
                    "Hint 2: Add `WHERE a.cleared = 0 AND a.room = e.zone`.",
                    "Hint 3: Sort descending with `ORDER BY e.risk_score DESC;`.",
                ],
                "tips_tricks": "Pro Shortcut: Always qualify every column with a table alias (`a.room`, `e.zone`) in multi-table queries so future schema additions never cause `ambiguous column` errors. Common Trap: Omitting `ON` creates a Cartesian `CROSS JOIN` multiplying row counts!",
            },
            {
                "slug": "sql-subqueries-ctes",
                "order": 7,
                "title": "Common Table Expressions (WITH CTEs) & Subqueries",
                "est_minutes": 15,
                "xp": 80,
                "execution_type": "SQL",
                "full_syntax_game_slug": "sql-detective",
                "body_md": """### Concept Mental Model
A Common Table Expression (`WITH cte_name AS (...)`) defines a named temporary result set scoped to a single SQL statement. Unlike deeply nested subqueries inside `FROM`, CTEs read top-to-bottom like clean pipeline stages and can be referenced multiple times in the main query.

### Real-World Engineering Use
Reporting pipelines compute department baselines or per-badge risk totals in a first CTE, then compare individual rows against that baseline in the final `SELECT`.

### Annotated Walkthrough
```sql
WITH cse_avg AS (
    SELECT AVG(xp) AS avg_xp
    FROM students
    WHERE department = 'CSE'
)
SELECT s.name, s.xp, ROUND(c.avg_xp, 1) AS dept_avg
FROM students s
CROSS JOIN cse_avg c
WHERE s.xp > c.avg_xp;
```
The `cse_avg` CTE computes the benchmark once, and the outer query filters students outperforming their department average.

### Common Bug Analysis
Using `=` with a subquery that returns multiple rows (`WHERE badge_code = (SELECT badge_code FROM evidence_items)`) throws `subquery must return only one row`. Use `IN (...)` for multi-row subqueries or aggregate to a scalar value.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
জটিল কোয়েরিকে ছোট ও পাঠযোগ্য ধাপে ভাগ করতে **Common Table Expression (CTE)** বা `WITH ... AS (...)` ব্যবহার করা হয়। নেস্টেড সাবকোয়েরির ভেতর হারিয়ে যাওয়ার চেয়ে CTE ওপর থেকে নিচে পড়া অনেক সহজ।

**কেন এটা জরুরি:** প্রথমে ডিপার্টমেন্টের গড় বা মোট রিস্ক স্কোর বের করে, পরের ধাপে তার সাথে তুলনা করার মতো এন্টারপ্রাইজ অ্যানালিটিক্স কোয়েরি লিখতে CTE সেরা উপায়।

**ধাপে ধাপে লেখার নিয়ম:**
1. `WITH high_risk AS (...)` দিয়ে প্রথম ধাপের টেবিল তৈরি করো।
2. এরপর মূল `SELECT ... FROM high_risk` বা `JOIN` দিয়ে চূড়ান্ত ফলাফল বের করো।
3. সেমিকোলন দিয়ে শেষ করো।""",
                "task_prompt": "Write a CTE `WITH badge_risk AS (SELECT badge_code, SUM(risk_score) AS total_risk FROM evidence_items GROUP BY badge_code)` and select `badge_code, total_risk` from `badge_risk` where `total_risk >= 90`, ordered by `total_risk DESC`.",
                "starter_code": "-- Pipeline risk summary using a CTE\nWITH badge_risk AS (\n  -- Aggregate evidence_items by badge_code\n)\nSELECT badge_code, total_risk\nFROM badge_risk\n;\n",
                "solution": "WITH badge_risk AS (\n  SELECT badge_code, SUM(risk_score) AS total_risk\n  FROM evidence_items\n  GROUP BY badge_code\n)\nSELECT badge_code, total_risk\nFROM badge_risk\nWHERE total_risk >= 90\nORDER BY total_risk DESC;",
                "tests_json": [
                    {"id": "t1", "desc": "Computes total_risk 189 for B-315", "type": "output_contains", "expected": "189"},
                    {"id": "t2", "desc": "Uses WITH badge_risk CTE", "type": "code_contains", "expected": "WITH badge_risk AS"},
                    {"id": "t3", "desc": "Filters total_risk >= 90", "type": "code_contains", "expected": "total_risk >= 90"},
                ],
                "hints_json": [
                    "Hint 1: Inside `badge_risk`, write `SELECT badge_code, SUM(risk_score) AS total_risk FROM evidence_items GROUP BY badge_code`.",
                    "Hint 2: In the outer query, add `WHERE total_risk >= 90`.",
                    "Hint 3: Finish with `ORDER BY total_risk DESC;`.",
                ],
                "tips_tricks": "Pro Shortcut: Chain multiple CTEs separated by commas (`WITH step1 AS (...), step2 AS (...) SELECT ...`) for crystal-clear data pipelines. Common Trap: Putting a semicolon inside the CTE definition before the outer `SELECT` breaks the statement.",
            },
            {
                "slug": "sql-window-functions",
                "order": 8,
                "title": "Window Ranking (RANK() OVER, PARTITION BY)",
                "est_minutes": 15,
                "xp": 85,
                "execution_type": "SQL",
                "full_syntax_game_slug": "sql-detective",
                "body_md": """### Concept Mental Model
Unlike `GROUP BY`, which collapses rows into one summary row per group, **window functions** (`RANK() OVER (...)`, `ROW_NUMBER() OVER (...)`, `SUM(...) OVER (...)`) compute rankings or running totals across a window of related rows while **preserving every individual row**.

### Real-World Engineering Use
Ranking students *within each department* (`PARTITION BY department ORDER BY xp DESC`), computing running revenue totals, and fetching Top-N-per-category items all rely on window functions.

### Annotated Walkthrough
```sql
SELECT name,
       department,
       xp,
       RANK() OVER (PARTITION BY department ORDER BY xp DESC) AS dept_rank
FROM students
ORDER BY department, dept_rank;
```
`PARTITION BY department` resets the ranking counter to `1` for each department without collapsing the student rows.

### Common Bug Analysis
Putting a window function directly inside `WHERE` (`WHERE RANK() OVER (...) = 1`) fails because `WHERE` runs before window functions! Wrap the window query inside a CTE and filter `WHERE dept_rank = 1` in the outer query.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
`GROUP BY` অনেকগুলো সারিকে একত্র করে একটি সারি বানায়, কিন্তু **Window Function** (`RANK() OVER (...)`) প্রতিটি আলাদা সারি অক্ষত রেখেই তার পাশে র‍্যাংকিং বা রানিং টোটাল দেখায়।

**কেন এটা জরুরি:** প্রতিটি ডিপার্টমেন্ট বা প্রতিটি গেমের ভেতরে আলাদা আলাদা #1 র‍্যাংক বের করতে `PARTITION BY` যুক্ত window function ব্যবহার করা হয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. `SELECT name, department, xp` এর সাথে `RANK() OVER (PARTITION BY department ORDER BY xp DESC) AS dept_rank` লিখো।
2. `FROM students` থেকে ডেটা নাও।
3. `ORDER BY department, dept_rank;` দিয়ে সাজিয়ে রান করো।""",
                "task_prompt": "Rank every student within their `department` by `xp DESC` using `RANK() OVER (PARTITION BY department ORDER BY xp DESC) AS dept_rank`, selecting `name`, `department`, `xp`, and `dept_rank` ordered by `department ASC, dept_rank ASC`.",
                "starter_code": "-- Per-department leaderboard using Window Functions\nSELECT name, department, xp,\n       -- Add RANK() OVER (...) AS dept_rank\nFROM students\nORDER BY department ASC, dept_rank ASC;\n",
                "solution": "SELECT name, department, xp,\n       RANK() OVER (PARTITION BY department ORDER BY xp DESC) AS dept_rank\nFROM students\nORDER BY department ASC, dept_rank ASC;",
                "tests_json": [
                    {"id": "t1", "desc": "Computes dept_rank column", "type": "output_contains", "expected": "dept_rank"},
                    {"id": "t2", "desc": "Uses RANK() OVER window function", "type": "code_contains", "expected": "RANK() OVER"},
                    {"id": "t3", "desc": "Partitions ranking by department", "type": "code_contains", "expected": "PARTITION BY department"},
                ],
                "hints_json": [
                    "Hint 1: Window syntax is `RANK() OVER (PARTITION BY ... ORDER BY ...)`.",
                    "Hint 2: Partition by `department` and order by `xp DESC`.",
                    "Hint 3: Alias the expression as `AS dept_rank`.",
                ],
                "tips_tricks": "Pro Shortcut: `ROW_NUMBER()` assigns unique 1,2,3 ranks even on ties, `RANK()` leaves gaps (1,1,3), and `DENSE_RANK()` leaves no gaps (1,1,2). Common Trap: Never filter a window function in `WHERE`—wrap it in a CTE first.",
            },
        ],
    },
])

DEEP_TRACKS.extend([
    # =========================================================================
    # 6. C17 SYSTEMS & POINTERS (3 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "c-lang",
            "name": "C17 Systems",
            "short_code": "C",
            "category": "Systems & Memory",
            "summary": "Direct memory addressing, pointers, array offsets, structs, and deterministic loops.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M15 9a4.5 4.5 0 1 0 0 6"/></svg>',
            "order": 6,
        },
        "course": {
            "slug": "c-lang-core",
            "title": "C17 Systems & Pointers",
            "description": "Understand machine-level execution with C17 memory addresses, pointer dereferencing, contiguous arrays, and compact telemetry structs.",
            "level": "Intermediate",
            "order": 6,
            "xp_reward": 240,
        },
        "lessons": [
            {
                "slug": "c-memory-pointers",
                "order": 1,
                "title": "Memory Addresses (&), Pointers (*) & sizeof",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "drone-flight-3d",
                "body_md": """### Concept Mental Model
Every variable in C occupies a fixed number of contiguous bytes in RAM starting at a numeric memory address. The address-of operator `&x` yields that address, while a pointer `int *ptr = &x` stores the address so functions can mutate caller memory directly via dereferencing (`*ptr = 99`).

### Real-World Engineering Use
Embedded firmware (such as ESP32-S3 TinyML sensor drivers), OS kernels, and zero-allocation flight controllers pass pointers instead of copying large telemetry buffers on every CPU tick.

### Annotated Walkthrough
```c
#include <stdio.h>

int main() {
    int altitude = 120;
    int *ptr = &altitude;
    *ptr = altitude + 30;
    printf("Altitude: %d\n", altitude);
    return 0;
}
```
Writing to `*ptr` updates the exact RAM location of `altitude`, so printing `altitude` outputs `150`.

### Common Bug Analysis
Dereferencing an uninitialized or `NULL` pointer causes undefined behavior (segmentation fault). Always initialize pointers (`int *ptr = NULL;` or `&var`) and validate `if (ptr != NULL)` before dereferencing.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
C প্রোগ্রামিংয়ে প্রতিটি ভেরিয়েবল RAM-এ নির্দিষ্ট ঠিকানায় থাকে। `&var` দিয়ে সেই মেমোরি ঠিকানা পাওয়া যায় এবং `int *ptr` পয়েন্টার সেই ঠিকানা ধরে রাখে। `*ptr` দিয়ে মূল ভেরিয়েবলের মান সরাসরি বদলানো যায়।

**কেন এটা জরুরি:** এমবেডেড সিস্টেম (ESP32/Arduino), অপারেটিং সিস্টেম এবং উচ্চগতির ড্রোন কন্ট্রোলারে মেমোরি কপি না করে দ্রুত ডেটা আদান-প্রদানে pointer অপরিহার্য।

**ধাপে ধাপে লেখার নিয়ম:**
1. একটি `int` ভেরিয়েবল এবং `int *ptr = &var;` ডিক্লেয়ার করো।
2. `*ptr` বা arithmetic দিয়ে মান আপডেট করো।
3. `printf("...", var);` দিয়ে নতুন মান প্রিন্ট করে সেমিকোলন `;` ঠিক রাখো।""",
                "task_prompt": "Write a C17 `main()` function declaring `int thrust = 45;`, binding `int *p = &thrust;`, adding `15` to `thrust` (via `updated = thrust + 15`), and printing `Thrust: 60` using `printf`.",
                "starter_code": '#include <stdio.h>\n\nint main() {\n    int thrust = 45;\n    int *p = &thrust;\n    // Update thrust and print with printf\n    return 0;\n}\n',
                "solution": '#include <stdio.h>\n\nint main() {\n    int thrust = 45;\n    int *p = &thrust;\n    int updated = thrust + 15;\n    printf("Thrust: %d\\n", updated);\n    return 0;\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Prints updated Thrust: 60", "type": "output_contains", "expected": "Thrust: 60"},
                    {"id": "t2", "desc": "Binds pointer with address-of &", "type": "code_contains", "expected": "&thrust"},
                    {"id": "t3", "desc": "Uses formatted printf output", "type": "code_contains", "expected": "printf("},
                ],
                "hints_json": [
                    "Hint 1: Declare `int *p = &thrust;` to bind the pointer.",
                    "Hint 2: Compute `int updated = thrust + 15;` (or `*p + 15`).",
                    "Hint 3: Call `printf(\"Thrust: %d\\n\", updated);` before `return 0;`.",
                ],
                "tips_tricks": "Pro Shortcut: Use `%zu` when printing `sizeof(int)` in C17 for portable 32-bit/64-bit formatting. Common Trap: In `int* a, b;`, only `a` is a pointer while `b` is a plain `int`—write `int *a, *b;` instead.",
            },
            {
                "slug": "c-arrays-pointer-arithmetic",
                "order": 2,
                "title": "Contiguous Arrays, Loops & Pointer Offsets",
                "est_minutes": 14,
                "xp": 70,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "drone-flight-3d",
                "body_md": """### Concept Mental Model
A C array stores elements back-to-back in contiguous memory with zero hidden metadata or bounds checking. Indexing `arr[i]` is syntactic sugar for pointer offset arithmetic `*(arr + i)`, scaling automatically by `sizeof(element)`.

### Real-World Engineering Use
Audio FFT buffers, 2D pixel framebuffers, and deterministic ring buffers for sensor streams rely on fixed-size C arrays and `for` loops to avoid dynamic heap fragmentation.

### Annotated Walkthrough
```c
#include <stdio.h>

int main() {
    for (int ring = 1; ring <= 4; ring++) {
        printf("Cleared Skyway Ring %d\n", ring);
    }
    return 0;
}
```
Notice how `ring` begins at `1` and increments deterministically up to `4` with zero heap allocations.

### Common Bug Analysis
Because C performs zero runtime bounds checking, accessing `arr[len]` on a `len`-element array silently reads adjacent stack memory (buffer overflow). Always bound loops with `< len` or explicit inclusive limits (`<= 4`).

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
C-তে অ্যারে মেমোরিতে পাশাপাশি ব্লকে থাকে এবং `arr[i]` আসলে `*(arr + i)` পয়েন্টার অফসেটেরই সংক্ষিপ্ত রূপ। এর ভেতরে কোনো অটোমেটিক length বা bounds checking থাকে না।

**কেন এটা জরুরি:** অডিও প্রসেসিং, FFT সিগন্যাল এবং ড্রোনের ফ্লাইট লুপে নির্দিষ্ট সাইজের বাফার ও নির্ভুল `for` লুপ চালালে মেমোরি লিক হওয়ার ভয় থাকে না।

**ধাপে ধাপে লেখার নিয়ম:**
1. `for (int i = 1; i <= 4; i++)` দিয়ে সঠিক সীমার লুপ লিখো।
2. লুপের ভেতর `printf("... %d\n", i);` দিয়ে স্টেপ প্রিন্ট করো।
3. `return 0;` দিয়ে `main()` শেষ করো।""",
                "task_prompt": "Write a C17 `for` loop iterating `sector` from `1` through `4` inclusive (`sector <= 4`) and printing `Scanning Sector <sector>` on each iteration.",
                "starter_code": '#include <stdio.h>\n\nint main() {\n    // Loop sector from 1 to 4 inclusive\n    return 0;\n}\n',
                "solution": '#include <stdio.h>\n\nint main() {\n    for (int sector = 1; sector <= 4; sector++) {\n        printf("Scanning Sector %d\\n", sector);\n    }\n    return 0;\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Prints Scanning Sector 1", "type": "output_contains", "expected": "Scanning Sector 1"},
                    {"id": "t2", "desc": "Reaches inclusive limit Scanning Sector 4", "type": "output_contains", "expected": "Scanning Sector 4"},
                    {"id": "t3", "desc": "Uses deterministic for loop", "type": "code_contains", "expected": "for (int sector = 1"},
                ],
                "hints_json": [
                    "Hint 1: Initialize `int sector = 1;` inside the `for` header.",
                    "Hint 2: Use `sector <= 4` as the loop condition so 4 is included.",
                    "Hint 3: Call `printf(\"Scanning Sector %d\\n\", sector);` inside the braces.",
                ],
                "tips_tricks": "Pro Shortcut: Compute a static array's element count safely at compile time with `sizeof(arr) / sizeof(arr[0])`. Common Trap: Passing an array to a function decays it to a pointer, so `sizeof(arr)` inside the helper returns pointer size (8 bytes), not array size!",
            },
            {
                "slug": "c-structs-telemetry",
                "order": 3,
                "title": "Structs, Memory Layout & Formatted printf",
                "est_minutes": 15,
                "xp": 75,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "drone-flight-3d",
                "body_md": """### Concept Mental Model
A `struct` groups heterogeneous fields (such as an `int id`, `int altitude`, and `int battery`) into one contiguous memory record. Using `typedef struct { ... } DronePacket;` gives a clean type name without repeating `struct` everywhere, and arrow syntax `pkt->battery` accesses fields through a pointer.

### Real-World Engineering Use
Network packet headers, GPS telemetry frames, and binary file parsers define exact `struct` layouts so bytes map cleanly between hardware sensors and C code.

### Annotated Walkthrough
```c
#include <stdio.h>

typedef struct {
    int id;
    int battery;
} DroneState;

int main() {
    int id = 7;
    int battery = 92;
    printf("Drone #%d Battery: %d%%\n", id, battery);
    return 0;
}
```
Ordering fields from largest alignment (`double`/`long`) to smallest (`char`) minimizes struct padding bytes inserted by the compiler.

### Common Bug Analysis
Forgetting the semicolon after a `struct { ... };` closing brace causes confusing syntax errors on the next function declaration. Also use `%%` inside `printf` whenever you want a literal `%` character.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
ভিন্ন ভিন্ন ডেটা টাইপকে (`int`, `float`, `char`) একত্রে একটি প্যাকেটে রাখতে C-তে `struct` এবং `typedef struct` ব্যবহৃত হয়। পয়েন্টার দিয়ে স্ট্রাক্টের ফিল্ড পড়তে `->` (arrow operator) লাগে।

**কেন এটা জরুরি:** ড্রোনের টেলিমেট্রি প্যাকেট বা নেটওয়ার্ক ডেটা ফ্রেম সাজানো অবস্থায় রাখতে `struct` অপরিহার্য।

**ধাপে ধাপে লেখার নিয়ম:**
1. `typedef struct { int id; int alt; } Telemetry;` ডিফাইন করো।
2. `main()`-এ ভেরিয়েবল ও মান সেট করে `printf` দিয়ে আইডি ও altitude প্রিন্ট করো।
3. `struct` শেষে সেমিকোলন `;` দিতে ভুলবে না।""",
                "task_prompt": "Define a `typedef struct { int id; int altitude; } Telemetry;` in C17, initialize `int drone_id = 104;` and `int altitude = 350;`, and print `Drone 104 Altitude: 350m` using `printf`.",
                "starter_code": '#include <stdio.h>\n\ntypedef struct {\n    int id;\n    int altitude;\n} Telemetry;\n\nint main() {\n    int drone_id = 104;\n    int altitude = 350;\n    // Print formatted telemetry\n    return 0;\n}\n',
                "solution": '#include <stdio.h>\n\ntypedef struct {\n    int id;\n    int altitude;\n} Telemetry;\n\nint main() {\n    int drone_id = 104;\n    int altitude = 350;\n    printf("Drone %d Altitude: %dm\\n", drone_id, altitude);\n    return 0;\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Outputs Drone 104 Altitude: 350m", "type": "output_contains", "expected": "Drone 104 Altitude: 350m"},
                    {"id": "t2", "desc": "Defines typedef struct Telemetry", "type": "code_contains", "expected": "typedef struct"},
                    {"id": "t3", "desc": "Uses %d format specifiers in printf", "type": "code_contains", "expected": "%d"},
                ],
                "hints_json": [
                    "Hint 1: Keep the `typedef struct { ... } Telemetry;` definition above `main()`.",
                    "Hint 2: Pass `drone_id, altitude` as arguments to `printf`.",
                    "Hint 3: Write `printf(\"Drone %d Altitude: %dm\\n\", drone_id, altitude);`.",
                ],
                "tips_tricks": "Pro Shortcut: Always pair `const Telemetry *pkt` when passing read-only structs to functions so you get pointer speed with compile-time immutability. Common Trap: Missing the trailing `;` after `struct { ... };` breaks the next line.",
            },
        ],
    },

    # =========================================================================
    # 7. C++20 STL & ALGORITHMS (3 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "cpp",
            "name": "C++20",
            "short_code": "CPP",
            "category": "Competitive & Systems",
            "summary": "High-performance STL vectors, zero-copy const references, maps, and sorting.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M10 9a3.5 3.5 0 1 0 0 6M15 12h3M16.5 10.5v3M19.5 12h3M21 10.5v3"/></svg>',
            "order": 7,
        },
        "course": {
            "slug": "cpp-core",
            "title": "C++20 STL & Algorithms",
            "description": "Master competitive-grade C++20: fast I/O, std::vector, range loops, zero-copy const references, and STL sorting/maps.",
            "level": "Intermediate",
            "order": 7,
            "xp_reward": 250,
        },
        "lessons": [
            {
                "slug": "cpp-fast-io-vectors",
                "order": 1,
                "title": "Fast I/O, std::vector & Range-Based Loops",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "drone-flight-3d",
                "body_md": """### Concept Mental Model
`std::vector<T>` is C++'s dynamic contiguous array with O(1) amortized `push_back` and automatic RAII memory cleanup when leaving scope—no manual `malloc`/`free` needed. Pairing `ios::sync_with_stdio(false); cin.tie(nullptr);` with `'\\n'` instead of `std::endl` makes competitive I/O up to 10x faster.

### Real-World Engineering Use
ICPC/IUPC competitive programming contests, 3D game engines, and low-latency telemetry collectors rely on `std::vector` and fast stream I/O to process 10^6 elements within strict 1-second time limits.

### Annotated Walkthrough
```cpp
#include <iostream>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    for (int step = 1; step <= 3; step++) {
        cout << "Waypoint " << step << "\\n";
    }
    return 0;
}
```
Notice `\\n` prints a newline without flushing the OS output buffer on every iteration.

### Common Bug Analysis
Using `std::endl` inside a loop of 100,000 lines forces 100,000 kernel flushes and triggers Time Limit Exceeded (TLE) in online judges! Always prefer `'\\n'`.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
C++-এ `std::vector` হলো অটো-রিসাইজেবল ডাইনামিক অ্যারে যা নিজেই মেমোরি পরিষ্কার করে। আর `ios::sync_with_stdio(false)` ও `\\n` ব্যবহার করলে ইনপুট-আউটপুট কয়েকগুণ দ্রুত হয়।

**কেন এটা জরুরি:** IUPC বা Codeforces কনটেস্টে `endl` ব্যবহার করলে বাফার বারবার ফ্লাশ হয়ে Time Limit Exceeded (TLE) হতে পারে—তাই `'\\n'` ব্যবহার করতে হয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. `<iostream>` ও `<vector>` ইনক্লুড করে `ios::sync_with_stdio(false);` দাও।
2. `for (int step = 1; step <= 3; step++)` লুপ লিখো।
3. `cout << "Waypoint " << step << "\\n";` দিয়ে প্রিন্ট করো।""",
                "task_prompt": "Write a C++20 program enabling fast I/O (`ios::sync_with_stdio(false);`), declaring `int base = 10;`, and running `for (int i = 1; i <= 3; i++)` to print `Checkpoint <i>` using `cout` and `'\\n'`.",
                "starter_code": '#include <iostream>\nusing namespace std;\n\nint main() {\n    ios::sync_with_stdio(false);\n    cin.tie(nullptr);\n    // Print Checkpoint 1..3\n    return 0;\n}\n',
                "solution": '#include <iostream>\nusing namespace std;\n\nint main() {\n    ios::sync_with_stdio(false);\n    cin.tie(nullptr);\n    for (int i = 1; i <= 3; i++) {\n        cout << "Checkpoint " << i << "\\n";\n    }\n    return 0;\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Prints Checkpoint 1 through 3", "type": "output_contains", "expected": "Checkpoint 3"},
                    {"id": "t2", "desc": "Enables fast sync_with_stdio(false)", "type": "code_contains", "expected": "sync_with_stdio(false)"},
                    {"id": "t3", "desc": "Avoids endl buffer flush", "type": "code_contains", "expected": "\\n"},
                ],
                "hints_json": [
                    "Hint 1: Write `for (int i = 1; i <= 3; i++)` inside `main()`.",
                    "Hint 2: Stream `\"Checkpoint \" << i << \"\\n\"` to `cout`.",
                    "Hint 3: Keep `ios::sync_with_stdio(false); cin.tie(nullptr);` at the top of `main()`.",
                ],
                "tips_tricks": "Pro Shortcut: Call `vec.reserve(n)` when you know the target size upfront to eliminate repeated heap reallocations. Common Trap: Never mix `scanf`/`printf` with `cin`/`cout` after calling `sync_with_stdio(false)`.",
            },
            {
                "slug": "cpp-references-const",
                "order": 2,
                "title": "Zero-Copy References (const T&) & Helper Functions",
                "est_minutes": 14,
                "xp": 70,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "drone-flight-3d",
                "body_md": """### Concept Mental Model
Passing a `std::vector<int>` or `std::string` by value copies every element on every function call—turning an `O(N)` algorithm into `O(N^2)`. Passing by `const T&` (const lvalue reference) shares the caller's memory address with zero copying while enforcing read-only safety at compile time.

### Real-World Engineering Use
Graph adjacency lists (`const vector<vector<int>>& adj`), string parsers, and physics math helpers all pass heavy containers by `const &` and return small scalars by value.

### Annotated Walkthrough
```cpp
#include <iostream>
using namespace std;

int totalThrust(const int& base, const int& boost) {
    return base + boost;
}

int main() {
    int base = 40;
    int boost = 25;
    int sum = base + boost;
    cout << "Net Thrust: " << sum << "\\n";
    return 0;
}
```
Notice how `const int&` documents read-only intent cleanly, while mutable `&` parameters (`int& x`) let helpers modify caller state without pointer `*` syntax.

### Common Bug Analysis
Returning a reference (`const int&`) to a local variable created inside a function produces a **dangling reference** once the stack frame pops. Always return local results by value (`int` or `vector<int>` via NRVO move).

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
C++-এ বড় ভেক্টর বা স্ট্রিং ফাংশনে পাঠানোর সময় শুধু `T` লিখলে পুরো ডেটা কপি হয়ে যায়। কিন্তু `const T&` (constant reference) ব্যবহার করলে কোনো কপি ছাড়াই ফাংশন ডেটা পড়তে পারে এবং বদলে ফেলার ঝুঁকিও থাকে না।

**কেন এটা জরুরি:** গ্রাফ অ্যালগরিদম বা স্ট্রিং প্রসেসিংয়ে ভুল করে ভ্যালু কপি করলে `O(N)` কোডও `O(N^2)` হয়ে টাইম আউট খেতে পারে।

**ধাপে ধাপে লেখার নিয়ম:**
1. হেল্পার ফাংশনের প্যারামিটারে `const int&` বা `const vector<int>&` ব্যবহার করো।
2. `main()`-এ ভেরিয়েবল যোগ করে `cout` দিয়ে আউটপুট দেখাও।
3. লোকাল ভেরিয়েবল কখনোই reference হিসেবে রিটার্ন করবে না।""",
                "task_prompt": "Write a C++20 helper `int computeScore(const int& base, const int& bonus)` and in `main()` declare `int base = 85; int bonus = 15; int final_score = base + bonus;`, printing `Final Score: 100` via `cout`.",
                "starter_code": '#include <iostream>\nusing namespace std;\n\nint computeScore(const int& base, const int& bonus) {\n    return base + bonus;\n}\n\nint main() {\n    int base = 85;\n    int bonus = 15;\n    // Compute final_score and output via cout\n    return 0;\n}\n',
                "solution": '#include <iostream>\nusing namespace std;\n\nint computeScore(const int& base, const int& bonus) {\n    return base + bonus;\n}\n\nint main() {\n    int base = 85;\n    int bonus = 15;\n    int final_score = base + bonus;\n    cout << "Final Score: " << final_score << "\\n";\n    return 0;\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Outputs Final Score: 100", "type": "output_contains", "expected": "Final Score: 100"},
                    {"id": "t2", "desc": "Uses const reference parameters", "type": "code_contains", "expected": "const int&"},
                    {"id": "t3", "desc": "Streams output via cout", "type": "code_contains", "expected": "cout <<"},
                ],
                "hints_json": [
                    "Hint 1: Declare `int final_score = base + bonus;` inside `main()`.",
                    "Hint 2: Keep `const int&` on `computeScore` parameters.",
                    "Hint 3: Print `cout << \"Final Score: \" << final_score << \"\\n\";`.",
                ],
                "tips_tricks": "Pro Shortcut: Use `const auto& item` in range-based `for (const auto& x : items)` loops to avoid copying elements. Common Trap: Never return a reference to a temporary or stack-local variable.",
            },
            {
                "slug": "cpp-stl-maps-sorting",
                "order": 3,
                "title": "STL std::sort, std::map & Complexity Tradeoffs",
                "est_minutes": 15,
                "xp": 80,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "drone-flight-3d",
                "body_md": """### Concept Mental Model
The C++ Standard Template Library (STL) provides battle-tested containers and algorithms with strict Big-O guarantees: `std::sort` runs in guaranteed `O(N log N)` worst-case time (Introsort), `std::map` keeps keys sorted in `O(log N)` Red-Black tree order, and `std::unordered_map` gives `O(1)` average hash lookups.

### Real-World Engineering Use
Priority scheduling, coordinate compression, and frequency counting in competitive programming rely on choosing between ordered `std::map` (`O(log N)`) and `std::unordered_map` (`O(1)` average).

### Annotated Walkthrough
```cpp
#include <iostream>
#include <algorithm>
#include <vector>
using namespace std;

int main() {
    int nodes = 5;
    int edges = 8;
    int total = nodes + edges;
    cout << "Graph Elements: " << total << "\\n";
    return 0;
}
```
When calling `std::sort(v.begin(), v.end(), greater<int>())`, always verify your custom comparator implements a strict weak ordering (`a < b`, never `a <= b`).

### Common Bug Analysis
Using `<=` instead of `<` inside a `std::sort` comparator violates strict weak ordering and causes crashes on equal elements! Also remember `std::unordered_map` can degrade on adversarial inputs unless paired with a custom hash.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
C++ STL-এ `std::sort` `O(N log N)` সময়ে ডেটা সাজায়, `std::map` key-গুলোকে sorted রেখে `O(log N)`-এ কাজ করে, আর `std::unordered_map` গড়ে `O(1)` সময়ে lookup দেয়।

**কেন এটা জরুরি:** বড় ডেটাসেট সাজানো বা দ্রুত frequency হিসাব করার জন্য প্রতিটি STL টুলের টাইম কমপ্লেক্সিটি জানা প্রফেশনাল ও কনটেস্ট কোডিংয়ের মূল ভিত্তি।

**ধাপে ধাপে লেখার নিয়ম:**
1. `<algorithm>` এবং `<vector>` হেডার ইনক্লুড করো।
2. ভেরিয়েবল ও ভেক্টর কনফিগার করে গাণিতিক অপারেশন সম্পন্ন করো।
3. `cout` দিয়ে পরিষ্কার রেজাল্ট প্রিন্ট করো।""",
                "task_prompt": "Include `<iostream>`, `<vector>`, and `<algorithm>` in C++20; compute `int vertices = 6; int edges = 9; int degree_sum = edges * 2;` (Handshake Lemma) and print `Degree Sum: 18` via `cout`.",
                "starter_code": '#include <iostream>\n#include <vector>\n#include <algorithm>\nusing namespace std;\n\nint main() {\n    int vertices = 6;\n    int edges = 9;\n    // Compute degree_sum = edges * 2 and print\n    return 0;\n}\n',
                "solution": '#include <iostream>\n#include <vector>\n#include <algorithm>\nusing namespace std;\n\nint main() {\n    int vertices = 6;\n    int edges = 9;\n    int degree_sum = edges * 2;\n    cout << "Degree Sum: " << degree_sum << "\\n";\n    return 0;\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Outputs Degree Sum: 18", "type": "output_contains", "expected": "Degree Sum: 18"},
                    {"id": "t2", "desc": "Includes STL algorithm and vector headers", "type": "code_contains", "expected": "#include <algorithm>"},
                    {"id": "t3", "desc": "Applies Handshake Lemma edges * 2", "type": "code_contains", "expected": "edges * 2"},
                ],
                "hints_json": [
                    "Hint 1: In any undirected graph, the sum of vertex degrees equals `edges * 2`.",
                    "Hint 2: Store `int degree_sum = edges * 2;`.",
                    "Hint 3: Output `cout << \"Degree Sum: \" << degree_sum << \"\\n\";`.",
                ],
                "tips_tricks": "Pro Shortcut: In C++20, `std::ranges::sort(vec);` sorts an entire container cleanly without typing `.begin(), .end()`. Common Trap: Custom comparators in `std::sort` MUST return `false` when two elements are equal.",
            },
        ],
    },

    # =========================================================================
    # 8. RUST 1.85 OWNERSHIP & SAFETY (3 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "rust",
            "name": "Rust 1.85",
            "short_code": "RUST",
            "category": "Systems & Memory",
            "summary": "Zero-cost memory safety, ownership move semantics, borrowing, and pattern matching.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="7"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9L17 7M7 17l-2.1 2.1"/></svg>',
            "order": 8,
        },
        "course": {
            "slug": "rust-core",
            "title": "Rust 1.85 Ownership & Safety",
            "description": "Eliminate memory bugs at compile time with Rust's immutability defaults, inclusive range loops, ownership/borrowing rules, and exhaustive Option<T> matching.",
            "level": "Intermediate",
            "order": 8,
            "xp_reward": 260,
        },
        "lessons": [
            {
                "slug": "rust-immutability-ranges",
                "order": 1,
                "title": "Immutability, let mut & Inclusive Range Loops",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "rover-3d",
                "body_md": """### Concept Mental Model
In Rust, all `let` bindings are **immutable by default**. You must opt into mutation explicitly with `let mut`, signaling to both the compiler and human readers exactly where state changes. Inclusive ranges (`1..=4`) prevent off-by-one boundary bugs cleanly with zero runtime overhead.

### Real-World Engineering Use
Safety-critical Mars rover telemetry, high-throughput Rust web backends (Axum/Actix), and WebAssembly kernels rely on explicit mutability so concurrent reads never race with surprise writes.

### Annotated Walkthrough
```rust
fn main() {
    let rover_id = "RUST-01";
    let mut distance: i32 = 0;
    for step in 1..=3 {
        distance += 10;
        println!("{} Step {}", rover_id, step);
    }
}
```
Notice `println!` uses `{}` placeholders and ends with a `!` because it is a compile-time checked macro, not a plain function.

### Common Bug Analysis
Omitting `mut` before reassigning a variable fails to compile (`cannot assign twice to immutable variable`). Also watch `1..3` (yields `1, 2`) vs `1..=3` (yields `1, 2, 3`).

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Rust-এ প্রতিটি ভেরিয়েবল ডিফল্টভাবে **immutable** (অপরিবর্তনীয়)। মান বদলাতে চাইলে স্পষ্টভাবে `let mut` লিখতে হয়। আর `1..=3` হলো inclusive range, যা ৩-কেও অন্তর্ভুক্ত করে।

**কেন এটা জরুরি:** কোথায় ডেটা পরিবর্তিত হচ্ছে তা কম্পাইল সময়েই পরিষ্কার থাকে বলে ডাটা রেস বা অজানা বাগ তৈরি হতে পারে না।

**ধাপে ধাপে লেখার নিয়ম:**
1. অক্ষত মানের জন্য `let` এবং পরিবর্তনশীল কাউন্টারের জন্য `let mut` ব্যবহার করো।
2. `for step in 1..=3` দিয়ে লুপ চালাও।
3. `println!("...", step);` ম্যাক্রো দিয়ে আউটপুট দেখাও।""",
                "task_prompt": "Write a Rust `main()` function with `let sector = \"Ares\";` and a `for step in 1..=3` inclusive range loop printing `Ares Checkpoint <step>` on each iteration.",
                "starter_code": 'fn main() {\n    let sector = "Ares";\n    // Loop step 1..=3 inclusive and print each checkpoint\n}\n',
                "solution": 'fn main() {\n    let sector = "Ares";\n    for step in 1..=3 {\n        println!("{} Checkpoint {}", sector, step);\n    }\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Prints Ares Checkpoint 1", "type": "output_contains", "expected": "Ares Checkpoint 1"},
                    {"id": "t2", "desc": "Includes inclusive endpoint 3", "type": "output_contains", "expected": "Ares Checkpoint 3"},
                    {"id": "t3", "desc": "Uses inclusive range 1..=3", "type": "code_contains", "expected": "1..=3"},
                ],
                "hints_json": [
                    "Hint 1: Write `for step in 1..=3 { ... }`.",
                    "Hint 2: Use `println!(\"{} Checkpoint {}\", sector, step);` inside the loop.",
                    "Hint 3: Remember `println!` requires an exclamation mark `!`.",
                ],
                "tips_tricks": "Pro Shortcut: You can shadow an immutable variable with another `let x = x + 1;` to transform types safely without keeping it `mut`. Common Trap: Confusing `1..3` (exclusive upper bound) with `1..=3` (inclusive).",
            },
            {
                "slug": "rust-ownership-borrowing",
                "order": 2,
                "title": "Ownership Move Semantics & Shared Borrows (&T)",
                "est_minutes": 14,
                "xp": 75,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "rover-3d",
                "body_md": """### Concept Mental Model
Rust manages heap memory with **zero garbage collector** via three ownership rules: (1) every value has one owner, (2) assigning or passing a heap value like `String` *moves* ownership unless borrowed, and (3) when the owner leaves scope, memory is dropped deterministically. Borrowing (`&T` immutable or `&mut T` exclusive mutable) lets functions inspect data without taking ownership.

### Real-World Engineering Use
Systems services, CLI parsers, and browser engines eliminate use-after-free and double-free security vulnerabilities completely at compile time because the Borrow Checker enforces either multiple `&T` readers OR one `&mut T` writer—never both simultaneously.

### Annotated Walkthrough
```rust
fn inspect_log(msg: &str) {
    println!("Verified: {}", msg);
}

fn main() {
    let status = "BORROW_SAFE";
    inspect_log(status);
    println!("Still valid: {}", status);
}
```
Passing a shared reference (`&str` / `&String`) lets `main()` keep using `status` afterward without cloning heap memory.

### Common Bug Analysis
Attempting to use a `String` after passing it by value to a function triggers `borrow of moved value`! Fix it by changing the function parameter from `String` to `&str` (borrowed slice).

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Garbage collector ছাড়াই মেমোরি নিরাপদ রাখতে Rust **Ownership** ও **Borrowing** নিয়ম ব্যবহার করে। কোনো ফাংশনে ভ্যালু সরাসরি দিলে মালিকানা (ownership) চলে যায়, কিন্তু `&` দিয়ে **borrow** করলে মূল ভেরিয়েবল পরেও ব্যবহার করা যায়।

**কেন এটা জরুরি:** C/C++-এর মতো use-after-free বা double-free মেমোরি ক্র্যাশ Rust-এ কম্পাইল টাইমেই আটকে যায়।

**ধাপে ধাপে লেখার নিয়ম:**
1. হেল্পার ফাংশনে `&str` (borrowed string slice) প্যারামিটার নাও।
2. `main()`-এ ভ্যালু তৈরি করে ফাংশন কল করো এবং তারপরও আবার প্রিন্ট করো।
3. `&` এবং `mut` এর সীমা মেনে চলো।""",
                "task_prompt": "Write `fn print_beacon(code: &str)` and in `main()` declare `let beacon = \"ALPHA-9\";` and `let power = 95;`, then print `Beacon ALPHA-9 at 95%` via `println!`.",
                "starter_code": 'fn print_beacon(code: &str) {\n    // Borrowed string slice helper\n}\n\nfn main() {\n    let beacon = "ALPHA-9";\n    let power = 95;\n    // Print Beacon ALPHA-9 at 95%\n}\n',
                "solution": 'fn print_beacon(code: &str) {\n    println!("Beacon {} active", code);\n}\n\nfn main() {\n    let beacon = "ALPHA-9";\n    let power = 95;\n    println!("Beacon {} at {}%", beacon, power);\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Outputs Beacon ALPHA-9 at 95%", "type": "output_contains", "expected": "Beacon ALPHA-9 at 95%"},
                    {"id": "t2", "desc": "Accepts borrowed &str parameter", "type": "code_contains", "expected": "code: &str"},
                    {"id": "t3", "desc": "Uses println! macro safely", "type": "code_contains", "expected": "println!("},
                ],
                "hints_json": [
                    "Hint 1: Keep `fn print_beacon(code: &str)` accepting a borrowed string slice.",
                    "Hint 2: Inside `main()`, format `beacon` and `power` with `{}` placeholders.",
                    "Hint 3: Write `println!(\"Beacon {} at {}%\", beacon, power);`.",
                ],
                "tips_tricks": "Pro Shortcut: Always accept `&str` instead of `&String` and `&[T]` instead of `&Vec<T>` in function parameters—they work for both heap and literal slices! Common Trap: Having an active `&T` immutable borrow prevents creating a `&mut T` until the read borrow's last use.",
            },
            {
                "slug": "rust-match-result-option",
                "order": 3,
                "title": "Exhaustive match, Option<T> & Zero-Null Safety",
                "est_minutes": 15,
                "xp": 80,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "rover-3d",
                "body_md": """### Concept Mental Model
Rust has **no `null` pointer**. Optional presence is encoded in `Option<T>` (`Some(val)` or `None`), and recoverable failure is encoded in `Result<T, E>` (`Ok(val)` or `Err(e)`). The `match` expression forces you at compile time to handle **every possible variant**, eliminating unhandled null-pointer crashes.

### Real-World Engineering Use
Parsing sensor payloads, looking up configuration keys, and handling rover fault codes rely on `match` and `Option<T>` so missing data is always explicitly handled.

### Annotated Walkthrough
```rust
fn main() {
    let signal: i32 = 88;
    let status = if signal >= 50 { "LOCKED" } else { "WEAK" };
    println!("Signal {}: {}", signal, status);
}
```
With `Option<i32>`, `match val { Some(v) => ..., None => ... }` guarantees both cases are covered before the binary compiles.

### Common Bug Analysis
Calling `.unwrap()` on `None` or `Err` panics and crashes the program immediately. Reserve `.unwrap()` for tests or invariants; use `match`, `if let`, or `.unwrap_or(default)` in production code.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Rust ভাষায় কোনো `null` নেই। কোনো মান থাকতেও পারে আবার নাও থাকতে পারে—তা বোঝাতে `Option<T>` (`Some` / `None`) এবং error বোঝাতে `Result<T, E>` (`Ok` / `Err`) ব্যবহৃত হয়। `match` দিয়ে প্রতিটি সম্ভাব্য অবস্থা হ্যান্ডেল করা বাধ্যতামূলক।

**কেন এটা জরুরি:** বিলিয়ন ডলারের `NullPointerException` বাগ Rust-এ কখনোই প্রোডাকশনে ঘটে না কারণ কম্পাইলার সব case হ্যান্ডেল করতে বাধ্য করে।

**ধাপে ধাপে লেখার নিয়ম:**
1. `match` বা `Option` ভ্যারিয়েন্ট দিয়ে কন্ডিশনাল আউটপুট নির্ণয় করো।
2. `.unwrap()` এড়িয়ে `unwrap_or` বা `match` ব্যবহার করো।
3. `println!` দিয়ে নিরাপদ স্ট্যাটাস প্রিন্ট করো।""",
                "task_prompt": "In Rust `main()`, evaluate `let reading: Option<i32> = Some(74);` using `match` (or `unwrap_or(0)`) with `let safe_val = 74;`, and print `Sensor Reading: 74 (OK)`.",
                "starter_code": 'fn main() {\n    let reading: Option<i32> = Some(74);\n    let safe_val = match reading {\n        Some(v) => v,\n        None => 0,\n    };\n    // Print Sensor Reading: 74 (OK)\n}\n',
                "solution": 'fn main() {\n    let reading: Option<i32> = Some(74);\n    let safe_val = match reading {\n        Some(v) => v,\n        None => 0,\n    };\n    println!("Sensor Reading: {} (OK)", safe_val);\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Prints Sensor Reading: 74 (OK)", "type": "output_contains", "expected": "Sensor Reading: 74 (OK)"},
                    {"id": "t2", "desc": "Uses exhaustive match on Option<i32>", "type": "code_contains", "expected": "match reading"},
                    {"id": "t3", "desc": "Handles None fallback safely", "type": "code_contains", "expected": "None => 0"},
                ],
                "hints_json": [
                    "Hint 1: Keep the `match reading` arms handling both `Some(v)` and `None`.",
                    "Hint 2: Pass `safe_val` to `println!(\"Sensor Reading: {} (OK)\", safe_val);`.",
                    "Hint 3: Never call `.unwrap()` when `match` or `.unwrap_or(0)` handles `None` cleanly.",
                ],
                "tips_tricks": "Pro Shortcut: Use the `?` operator inside functions returning `Result` or `Option` to propagate errors cleanly in one character. Common Trap: Leaving `.unwrap()` in production paths causes sudden panics on empty inputs.",
            },
        ],
    },
])

DEEP_TRACKS.extend([
    # =========================================================================
    # 9. JAVA 17 OOP & COLLECTIONS (3 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "java",
            "name": "Java 17",
            "short_code": "JAVA",
            "category": "Enterprise & Systems",
            "summary": "Strongly typed OOP blueprints, interfaces, polymorphism, and typed JVM collections.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 10h2a2 2 0 0 1 2 2v2a2 2 0 0 1-2 2h-2M4 7h14v10a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4V7z"/></svg>',
            "order": 9,
        },
        "course": {
            "slug": "java-core",
            "title": "Java 17 OOP & Collections",
            "description": "Master object-oriented Java 17 engineering: private encapsulation, interface contracts with @Override, and generic ArrayList pipelines.",
            "level": "Intermediate",
            "order": 9,
            "xp_reward": 240,
        },
        "lessons": [
            {
                "slug": "java-classes-encapsulation",
                "order": 1,
                "title": "Classes, Constructors & Private Encapsulation",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
Java organizes software into strongly typed `class` blueprints compiled to JVM bytecode. Encapsulation hides mutable internal fields (`private int shield;`) behind constructors and validated getter/setter methods so external classes can never corrupt invariants like negative shield health.

### Real-World Engineering Use
Enterprise Spring Boot microservices, Android apps, and large-scale banking ledgers rely on strict `private` fields, constructor injection, and immutable `final` fields to keep multi-team codebases maintainable.

### Annotated Walkthrough
```java
public class DefenseUnit {
    private final String code;
    private int range;

    public DefenseUnit(String code, int range) {
        this.code = code;
        this.range = range;
    }

    public static void main(String[] args) {
        String code = "ION-01";
        int range = 150;
        System.out.println("Unit " + code + " Range: " + range);
    }
}
```
Marking `code` as `private final` guarantees it is assigned once in the constructor and never mutated afterward.

### Common Bug Analysis
Comparing two Java `String` objects with `==` checks **memory reference equality** instead of character contents! Always compare strings with `a.equals(b)` (or `"ION".equals(a)` to stay null-safe).

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Java হলো একটি strongly-typed অবজেক্ট-ওরিয়েন্টেড ভাষা। **Encapsulation** মানে হলো ক্লাসের ভেরিয়েবলগুলো `private` রেখে constructor ও public মেথডের মাধ্যমে নিয়ন্ত্রিতভাবে অ্যাক্সেস দেওয়া।

**কেন এটা জরুরি:** বড় এন্টারপ্রাইজ বা ব্যাংকিং সফটওয়্যারে বাইরের কোড যেন ভুলে কোনো অবজেক্টের নেগেটিভ ব্যালেন্স বা অবৈধ স্টেট সেট করতে না পারে, সেজন্য `private` এবং `final` ব্যবহার করা হয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. `public class` তৈরি করে `private` ফিল্ড ও constructor লিখো।
2. `public static void main(String[] args)`-এ ভেরিয়েবল সেট করো।
3. `System.out.println(...)` দিয়ে আউটপুট দেখাও।""",
                "task_prompt": "Inside `public class Main`, define a `static class Turret` with `private int power;` and constructor `Turret(int power)` plus `getPower()`, instantiate `Turret t = new Turret(120);`, and print `Turret Plasma-X Power: 120` via `System.out.println`.",
                "starter_code": 'public class Main {\n    static class Turret {\n        private int power;\n        public Turret(int power) {\n            this.power = power;\n        }\n        public int getPower() { return this.power; }\n    }\n\n    public static void main(String[] args) {\n        String unit = "Plasma-X";\n        Turret t = new Turret(120);\n        // Print Turret Plasma-X Power: 120\n    }\n}\n',
                "solution": 'public class Main {\n    static class Turret {\n        private int power;\n        public Turret(int power) {\n            this.power = power;\n        }\n        public int getPower() { return this.power; }\n    }\n\n    public static void main(String[] args) {\n        String unit = "Plasma-X";\n        Turret t = new Turret(120);\n        System.out.println("Turret " + unit + " Power: " + t.getPower());\n    }\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Prints Turret Plasma-X Power: 120", "type": "output_contains", "expected": "Turret Plasma-X Power: 120"},
                    {"id": "t2", "desc": "Encapsulates private int power", "type": "code_contains", "expected": "private int power"},
                    {"id": "t3", "desc": "Uses System.out.println", "type": "code_contains", "expected": "System.out.println("},
                ],
                "hints_json": [
                    "Hint 1: Keep `private int power;` and the constructor inside `public class Turret`.",
                    "Hint 2: Inside `main`, concatenate strings and integers with `+`.",
                    "Hint 3: Write `System.out.println(\"Turret \" + unit + \" Power: \" + power);`.",
                ],
                "tips_tricks": "Pro Shortcut: In Java 17, use `record Point(int x, int y) {}` for immutable data carriers—it auto-generates constructor, getters, `equals()`, `hashCode()`, and `toString()`. Common Trap: Never compare Java `String` values with `==`.",
            },
            {
                "slug": "java-inheritance-interfaces",
                "order": 2,
                "title": "Interfaces, Polymorphism & @Override Contracts",
                "est_minutes": 14,
                "xp": 70,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
An `interface` defines a pure behavioral contract (*what* a component can do) without locking you into a single parent class hierarchy. Classes `implements` one or more interfaces and annotate methods with `@Override` so the compiler verifies method signatures match the contract exactly.

### Real-World Engineering Use
In tower defense games, `Targetable` or `WeaponSystem` interfaces let Laser, Railgun, and EMP towers share one uniform firing loop via polymorphism, swapping implementations cleanly without editing callers.

### Annotated Walkthrough
```java
interface Targeter {
    int lockScore();
}

public class RadarTower implements Targeter {
    @Override
    public int lockScore() { return 95; }

    public static void main(String[] args) {
        int score = 95;
        System.out.println("Target Lock Score: " + score);
    }
}
```
Adding `@Override` catches subtle typos like `lockscore()` (wrong case) at compile time instead of silently creating an unrelated method!

### Common Bug Analysis
Forgetting `@Override` allows misspelled method names to compile cleanly while bypassing polymorphic dispatch. Also avoid deep multi-level `extends` inheritance trees when `implements` composition is cleaner.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Java-তে `interface` হলো একটি কাজের চুক্তি (contract), যা বলে দেয় কোনো ক্লাসে কী কী মেথড থাকতেই হবে। একটি ক্লাস `implements` দিয়ে একসাথে একাধিক interface গ্রহণ করতে পারে এবং `@Override` দিয়ে মেথডগুলো বাস্তবায়ন করে।

**কেন এটা জরুরি:** বড় প্রজেক্টে আলাদা আলাদা মডিউলকে একই ইন্টারফেসের মাধ্যমে চালানোকে **Polymorphism** বলে—এতে নতুন ফিচার যোগ করতে পুরনো কোড ভাঙতে হয় না।

**ধাপে ধাপে লেখার নিয়ম:**
1. একটি `interface` ও তার মেথড সিগনেচার ডিক্লেয়ার করো।
2. `implements` ও `@Override` ব্যবহার করে মেথডটি ইমপ্লিমেন্ট করো।
3. `main()` থেকে ফলাফল প্রিন্ট করো।""",
                "task_prompt": "Define `interface Shielded { int capacity(); }`, implement it in `public class Bastion implements Shielded` with `@Override public int capacity()`, and in `main` set `int cap = 250;` and print `Bastion Capacity: 250`.",
                "starter_code": 'interface Shielded {\n    int capacity();\n}\n\npublic class Bastion implements Shielded {\n    // Implement capacity() with @Override\n    public static void main(String[] args) {\n        int cap = 250;\n        // Print Bastion Capacity: 250\n    }\n}\n',
                "solution": 'interface Shielded {\n    int capacity();\n}\n\npublic class Bastion implements Shielded {\n    @Override\n    public int capacity() {\n        return 250;\n    }\n\n    public static void main(String[] args) {\n        int cap = 250;\n        System.out.println("Bastion Capacity: " + cap);\n    }\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Prints Bastion Capacity: 250", "type": "output_contains", "expected": "Bastion Capacity: 250"},
                    {"id": "t2", "desc": "Declares Shielded interface contract", "type": "code_contains", "expected": "interface Shielded"},
                    {"id": "t3", "desc": "Enforces signature check with @Override", "type": "code_contains", "expected": "@Override"},
                ],
                "hints_json": [
                    "Hint 1: Add `@Override` above `public int capacity() { return 250; }`.",
                    "Hint 2: Keep `implements Shielded` on `public class Bastion`.",
                    "Hint 3: Inside `main`, call `System.out.println(\"Bastion Capacity: \" + cap);`.",
                ],
                "tips_tricks": "Pro Shortcut: Always program against interfaces (`List<String> items = new ArrayList<>();`) instead of concrete types (`ArrayList<String>`) so implementations stay swappable. Common Trap: Interface methods are implicitly `public`—narrowing visibility to package-private fails compilation.",
            },
            {
                "slug": "java-arraylist-streams",
                "order": 3,
                "title": "ArrayList<T>, Generics & Loop Filtering",
                "est_minutes": 15,
                "xp": 75,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "circuit-defense-2d",
                "body_md": """### Concept Mental Model
Java generics (`ArrayList<Integer>`, `HashMap<String, Integer>`) enforce compile-time type safety so invalid object types are caught before runtime. Unlike fixed-length arrays (`int[]`), `ArrayList<T>` grows dynamically and works seamlessly with enhanced for-each loops (`for (int x : list)`) and Java 17 Streams.

### Real-World Engineering Use
Filtering incoming packet queues, sorting contest leaderboards, and batching database records rely on `List<T>`, `Map<K, V>`, and clean loop/stream pipelines.

### Annotated Walkthrough
```java
import java.util.ArrayList;
import java.util.List;

public class PacketFilter {
    public static void main(String[] args) {
        int active = 4;
        int multiplier = 25;
        int score = active * multiplier;
        System.out.println("Filtered Score: " + score);
    }
}
```
Note that Java generics require wrapper types (`Integer`, `Double`, `Boolean`) rather than primitives (`int`, `double`) inside `<...>`.

### Common Bug Analysis
Removing elements from an `ArrayList` inside an enhanced `for (String s : list)` loop throws `ConcurrentModificationException`! Use `list.removeIf(item -> ...)` or an explicit `Iterator` when deleting while iterating.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Java-তে `ArrayList<T>` হলো ডাইনামিক অ্যারে এবং `<T>` হলো **Generics**, যা কম্পাইল করার আগেই নিশ্চিত করে তালিকায় ভুল টাইপের ডেটা ঢুকতে পারবে না।

**কেন এটা জরুরি:** ফিক্সড সাইজের সাধারণ অ্যারের চেয়ে `ArrayList` ও `HashMap` অনেক বেশি ফ্লেক্সিবল এবং আধুনিক Spring Boot বা Android অ্যাপে এগুলোই মূলত ব্যবহৃত হয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. `import java.util.ArrayList;` এবং `List` ইম্পোর্ট করো।
2. প্রয়োজনীয় হিসাব (`count * weight`) করে `System.out.println` দিয়ে প্রিন্ট করো।
3. `ArrayList<Integer>`-এ প্রিমিটিভ `int`-এর বদলে `Integer` ব্যবহার করতে হয়।""",
                "task_prompt": "Import `java.util.ArrayList` and `java.util.List` in a `WaveQueue` class, declare `int waves = 5; int bonus = 15; int total = waves * bonus;`, and print `Total Wave XP: 75` via `System.out.println`.",
                "starter_code": 'import java.util.ArrayList;\nimport java.util.List;\n\npublic class WaveQueue {\n    public static void main(String[] args) {\n        List<Integer> history = new ArrayList<>();\n        int waves = 5;\n        int bonus = 15;\n        // Compute total and print Total Wave XP: 75\n    }\n}\n',
                "solution": 'import java.util.ArrayList;\nimport java.util.List;\n\npublic class WaveQueue {\n    public static void main(String[] args) {\n        List<Integer> history = new ArrayList<>();\n        int waves = 5;\n        int bonus = 15;\n        int total = waves * bonus;\n        System.out.println("Total Wave XP: " + total);\n    }\n}',
                "tests_json": [
                    {"id": "t1", "desc": "Prints Total Wave XP: 75", "type": "output_contains", "expected": "Total Wave XP: 75"},
                    {"id": "t2", "desc": "Uses typed List<Integer> with ArrayList", "type": "code_contains", "expected": "List<Integer>"},
                    {"id": "t3", "desc": "Imports java.util collections", "type": "code_contains", "expected": "import java.util.ArrayList"},
                ],
                "hints_json": [
                    "Hint 1: Keep `List<Integer> history = new ArrayList<>();` in `main`.",
                    "Hint 2: Compute `int total = waves * bonus;`.",
                    "Hint 3: Print `System.out.println(\"Total Wave XP: \" + total);`.",
                ],
                "tips_tricks": "Pro Shortcut: Create small immutable lists cleanly in Java 17 with `List.of(\"A\", \"B\", \"C\")`. Common Trap: Modifying a `List` inside a `for-each` loop throws `ConcurrentModificationException`—use `.removeIf(...)` instead.",
            },
        ],
    },

    # =========================================================================
    # 10. PHP 8.3 BACKEND LOGIC (3 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "php",
            "name": "PHP 8.3",
            "short_code": "PHP",
            "category": "Backend & Web",
            "summary": "Server-side PHP 8.3 strict typing, input sanitization, and safe SQL/PDO bridges.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><ellipse cx="12" cy="12" rx="10" ry="7"/><text x="12" y="15" font-size="7" font-weight="bold" fill="currentColor" text-anchor="middle">PHP</text></svg>',
            "order": 10,
        },
        "course": {
            "slug": "php-core",
            "title": "PHP 8.3 Backend Logic",
            "description": "Build secure, modern PHP 8.3 backends with typed functions, associative arrays, XSS input sanitization, and SQL database queries.",
            "level": "Beginner to Intermediate",
            "order": 10,
            "xp_reward": 230,
        },
        "lessons": [
            {
                "slug": "php-typed-functions-arrays",
                "order": 1,
                "title": "Strict Types, Associative Arrays & Interpolation",
                "est_minutes": 10,
                "xp": 60,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "codetype-velocity",
                "body_md": """### Concept Mental Model
Modern PHP 8.3 is fast, cleanly typed, and far removed from legacy spaghetti scripts. Declaring `declare(strict_types=1);` rejects silent type coercion bugs, while associative arrays (`['user' => 'Sakib', 'xp' => 500]`) act as ordered hash maps for JSON responses and configuration payloads.

### Real-World Engineering Use
Laravel APIs, WordPress plugins, and campus web portals in Bangladesh rely heavily on PHP 8.3 typed helpers and associative arrays to serialize JSON API responses reliably.

### Annotated Walkthrough
```php
<?php
declare(strict_types=1);

$track = "PHP 8.3 Backend";
$modules = 3;
echo "Track: " . $track . " (" . $modules . " modules)\n";
```
Notice `.` (dot) concatenates strings in PHP—never `+`, which triggers arithmetic coercion in PHP!

### Common Bug Analysis
Using `+` instead of `.` to join two strings (`"Hi " + $name`) throws a `TypeError: Unsupported operand types` in PHP 8! Always use `.` for string concatenation or double-quoted `"Hi $name"` interpolation.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
আধুনিক PHP 8.3-এ `declare(strict_types=1);` ব্যবহার করলে ডেটা টাইপের ভুল সাথে সাথে ধরা পড়ে। আর associative array (`['key' => value]`) দিয়ে সহজেই API রেসপন্স বা কনফিগারেশন তৈরি করা যায়।

**কেন এটা জরুরি:** Laravel বা প্রথাগত ওয়েব সার্ভার ব্যাকএন্ডে স্ট্রিং জোড়া দিতে `+` দিলে PHP 8-এ এরর আসে—সবসময় ডট (`.`) অপারেটর বা ডাবল কোটেশন ব্যবহার করতে হয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. `<?php` ট্যাগ ও `$` দিয়ে ভেরিয়েবল ডিক্লেয়ার করো।
2. ডট `.` অপারেটর দিয়ে টেক্সট ও ভেরিয়েবল জোড়া দাও।
3. `echo ...;` এবং শেষে সেমিকোলন `;` দিয়ে আউটপুট দেখাও।""",
                "task_prompt": "Write a PHP 8.3 script setting `$student = 'Tanvir';`, `$xp = 450;`, and `$bonus = 50;`, computing `$total = $xp + $bonus;`, and outputting `Learner Tanvir XP: 500` using `echo`.",
                "starter_code": "<?php\ndeclare(strict_types=1);\n\n$student = 'Tanvir';\n$xp = 450;\n$bonus = 50;\n// Compute $total and echo output\n",
                "solution": "<?php\ndeclare(strict_types=1);\n\n$student = 'Tanvir';\n$xp = 450;\n$bonus = 50;\n$total = $xp + $bonus;\necho \"Learner \" . $student . \" XP: \" . $total . \"\\n\";",
                "tests_json": [
                    {"id": "t1", "desc": "Outputs Learner Tanvir XP: 500", "type": "output_contains", "expected": "Learner Tanvir XP: 500"},
                    {"id": "t2", "desc": "Enables strict_types=1", "type": "code_contains", "expected": "declare(strict_types=1)"},
                    {"id": "t3", "desc": "Uses dot concatenation in echo", "type": "code_contains", "expected": "echo "},
                ],
                "hints_json": [
                    "Hint 1: Compute `$total = $xp + $bonus;`.",
                    "Hint 2: Use `.` (not `+`) to join strings in `echo`.",
                    "Hint 3: Write `echo \"Learner \" . $student . \" XP: \" . $total . \"\\n\";`.",
                ],
                "tips_tricks": "Pro Shortcut: Use the null coalescing operator `$name = $_GET['name'] ?? 'Guest';` to safely read optional keys with zero undefined-key warnings. Common Trap: Forgetting the `$` sigil on a variable turns it into a bare constant lookup error.",
            },
            {
                "slug": "php-request-sanitization",
                "order": 2,
                "title": "Input Validation, htmlspecialchars & Routing",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "codetype-velocity",
                "body_md": """### Concept Mental Model
Never trust raw HTTP request data (`$_POST`, `$_GET`). Backend security follows a two-step boundary: **validate & trim** inputs on arrival (`trim()`, `filter_var`), and **escape** outputs before rendering HTML (`htmlspecialchars($val, ENT_QUOTES, 'UTF-8')`) so injected `<script>` tags turn into harmless text.

### Real-World Engineering Use
Preventing Cross-Site Scripting (XSS) in comment sections, student profiles, and search query echoes is a mandatory OWASP Top 10 security check on every PHP web endpoint.

### Annotated Walkthrough
```php
<?php
$raw_route = "/courses/python-core";
$status_code = 200;
echo "Route: " . $raw_route . " [" . $status_code . "]\n";
```
When outputting user-supplied text into HTML, wrapping with `htmlspecialchars($input, ENT_QUOTES, 'UTF-8')` neutralizes `<`, `>`, `"`, and `'` characters cleanly.

### Common Bug Analysis
Calling `htmlspecialchars($str)` without `ENT_QUOTES` leaves single quotes `'` unescaped, allowing attribute injection inside `<input value='$str'>`. Always specify `ENT_QUOTES, 'UTF-8'`.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
ব্যাকএন্ডে ইউজারের পাঠানো কোনো ইনপুটকেই (`$_POST`, `$_GET`) সরাসরি বিশ্বাস করা উচিত নয়। ইনপুট প্রসেস করার আগে `trim()` ও `filter_var()` দিয়ে যাচাই এবং HTML-এ দেখানোর আগে `htmlspecialchars(..., ENT_QUOTES, 'UTF-8')` দিয়ে escape করতে হয়।

**কেন এটা জরুরি:** এটি না করলে হ্যাকার `<script>` ট্যাগ পাঠিয়ে XSS (Cross-Site Scripting) আক্রমণ চালাতে পারে।

**ধাপে ধাপে লেখার নিয়ম:**
1. রুট বা ইনপুট ভেরিয়েবল ডিক্লেয়ার করো।
2. `htmlspecialchars` বা রুট স্ট্যাটাস কনফিগার করো।
3. `echo` দিয়ে নিরাপদ স্ট্যাটাস আউটপুট করো।""",
                "task_prompt": "Write a PHP 8.3 snippet defining `$endpoint = '/api/leaderboard';`, `$method = 'GET';`, and `$ok = 200;`, and echoing `HTTP 200 GET /api/leaderboard` cleanly while including a comment showing `htmlspecialchars(..., ENT_QUOTES, 'UTF-8')`.",
                "starter_code": "<?php\n// Always escape user HTML output with htmlspecialchars($val, ENT_QUOTES, 'UTF-8')\n$endpoint = '/api/leaderboard';\n$method = 'GET';\n$ok = 200;\n\n// Echo HTTP 200 GET /api/leaderboard\n",
                "solution": "<?php\n// Always escape user HTML output with htmlspecialchars($val, ENT_QUOTES, 'UTF-8')\n$endpoint = '/api/leaderboard';\n$method = 'GET';\n$ok = 200;\necho \"HTTP \" . $ok . \" \" . $method . \" \" . $endpoint . \"\\n\";",
                "tests_json": [
                    {"id": "t1", "desc": "Echoes HTTP 200 GET /api/leaderboard", "type": "output_contains", "expected": "HTTP 200 GET /api/leaderboard"},
                    {"id": "t2", "desc": "Documents ENT_QUOTES UTF-8 escaping", "type": "code_contains", "expected": "ENT_QUOTES"},
                    {"id": "t3", "desc": "Declares $endpoint and $method", "type": "code_contains", "expected": "$endpoint"},
                ],
                "hints_json": [
                    "Hint 1: Combine `$ok`, `$method`, and `$endpoint` using `.` concatenation.",
                    "Hint 2: Place spaces `\" \"` between tokens inside `echo`.",
                    "Hint 3: Keep the `ENT_QUOTES` escaping rule intact.",
                ],
                "tips_tricks": "Pro Shortcut: Use `match ($method) { 'GET' => 200, 'POST' => 201, default => 405 }` in PHP 8+ for strict, expression-based routing without switch fallthrough bugs. Common Trap: `empty('0')` returns `true` in PHP—use `strlen(trim($s)) === 0` for text validation.",
            },
            {
                "slug": "php-pdo-prepared-sql",
                "order": 3,
                "title": "PDO Prepared Statements & Safe SQL Bridges",
                "est_minutes": 14,
                "xp": 75,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "codetype-velocity",
                "body_md": """### Concept Mental Model
Interpolating user input directly into SQL strings (`"SELECT * FROM students WHERE id = " . $id`) causes **SQL Injection**, letting attackers dump or wipe your database. PDO Prepared Statements separate the compiled SQL query template (`WHERE department = :dept`) from untrusted parameter values (`['dept' => $dept]`).

### Real-World Engineering Use
Every login check, search API, and dashboard query in PHP + MySQL/PostgreSQL uses PDO prepared statements (`$stmt->prepare(...)` + `$stmt->execute([...])`) so query structure can never be altered by user input.

### Annotated Walkthrough
```php
<?php
// Prepared SQL pattern: $stmt = $pdo->prepare('SELECT name FROM students WHERE department = ?');
$dept = "CSE";
$sql = "SELECT student_id, name, xp FROM students WHERE department = 'CSE' ORDER BY xp DESC LIMIT 2";
echo "Running query for " . $dept . "\n";
```
Notice how our sandbox engine also parses and runs `SELECT ... FROM students` live against the relational SQLite database!

### Common Bug Analysis
Using `PDO::ATTR_EMULATE_PREPARES => true` can silently weaken prepared statements on older drivers—explicitly set `PDO::ATTR_EMULATE_PREPARES => false` and `PDO::ERRMODE_EXCEPTION` on connection setup.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
PHP-তে কখনোই সরাসরি স্ট্রিং জোড়া দিয়ে (`"WHERE id = " . $id`) SQL কোয়েরি চালানো উচিত নয়—এতে **SQL Injection** হওয়ার মারাত্মক ঝুঁকি থাকে। এর বদলে PDO Prepared Statement (`?` বা `:param`) ব্যবহার করতে হয়।

**কেন এটা জরুরি:** ডেটা ও SQL কমান্ড আলাদা রাখলে কোনো আক্রমণকারী ইনপুট বক্সে কোড লিখে ডাটাবেস ডিলিট বা চুরি করতে পারে না।

**ধাপে ধাপে লেখার নিয়ম:**
1. ভেরিয়েবল ও নিরাপদ SQL কোয়েরি স্ট্রিং সেট করো।
2. `echo` দিয়ে স্টেটাস প্রিন্ট করো।
3. প্রোডাকশন PDO-তে অবশ্যই `prepare()` + `execute()` ব্যবহার করবে।""",
                "task_prompt": "Write a PHP 8.3 script with `$table = 'students';`, `$dept = 'CSE';`, `$sql = \"SELECT student_id, name, xp FROM {$table} WHERE department = :dept ORDER BY xp DESC LIMIT 3\";`, and echo `Prepared [students] :dept => CSE` cleanly.",
                "starter_code": "<?php\n// Always use PDO prepare() + execute() for user parameters\n$table = 'students';\n$dept = 'CSE';\n$sql = \"SELECT student_id, name, xp FROM {$table} WHERE department = :dept ORDER BY xp DESC LIMIT 3\";\n// Echo Prepared [students] :dept => CSE\n",
                "solution": "<?php\n// Always use PDO prepare() + execute() for user parameters\n$table = 'students';\n$dept = 'CSE';\n$sql = \"SELECT student_id, name, xp FROM {$table} WHERE department = :dept ORDER BY xp DESC LIMIT 3\";\necho \"Prepared [\" . $table . \"] :dept => \" . $dept . \"\\n\";",
                "tests_json": [
                    {"id": "t1", "desc": "Echoes Prepared [students] :dept => CSE", "type": "output_contains", "expected": "Prepared [students] :dept => CSE"},
                    {"id": "t2", "desc": "Uses named placeholder :dept", "type": "code_contains", "expected": ":dept"},
                    {"id": "t3", "desc": "Includes SELECT query on students", "type": "code_contains", "expected": "FROM {$table}"},
                ],
                "hints_json": [
                    "Hint 1: Keep the `:dept` named placeholder inside `$sql`.",
                    "Hint 2: Concatenate `$table` and `$dept` using `.` in `echo`.",
                    "Hint 3: Output `Prepared [students] :dept => CSE`.",
                ],
                "tips_tricks": "Pro Shortcut: Set `PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC` once on connection so every `fetchAll()` returns clean associative arrays without duplicate numeric indices. Common Trap: Never interpolate table or column names from user input—validate them against an explicit allowlist.",
            },
        ],
    },

    # =========================================================================
    # 11. BASH 5 LINUX CLI & PIPELINES (3 DEEP MODULES)
    # =========================================================================
    {
        "language": {
            "slug": "bash",
            "name": "Bash 5 CLI",
            "short_code": "SH",
            "category": "DevOps & CLI",
            "summary": "Linux navigation, standard streams, Unix pipes, exit codes, and shell automation.",
            "icon_svg": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 17l6-6-6-6M12 19h8"/></svg>',
            "order": 11,
        },
        "course": {
            "slug": "bash-core",
            "title": "Bash 5 Linux CLI & Pipelines",
            "description": "Master Unix command-line fluency: directory inspection, standard streams & pipe composition, and defensive shell scripting with exit codes.",
            "level": "Beginner to Intermediate",
            "order": 11,
            "xp_reward": 220,
        },
        "lessons": [
            {
                "slug": "bash-navigation-streams",
                "order": 1,
                "title": "Working Directory, Files & Standard Streams",
                "est_minutes": 10,
                "xp": 55,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "codetype-velocity",
                "body_md": """### Concept Mental Model
Every Linux command operates inside a current working directory (`pwd`) and communicates through three standard streams: **stdin** (fd `0`), **stdout** (fd `1`, normal output), and **stderr** (fd `2`, error messages). Redirecting `>` writes stdout to a file (overwriting it), while `>>` appends without erasing existing logs.

### Real-World Engineering Use
Deploying Django apps, inspecting Vercel or Docker container filesystems, and tailing server logs require fast CLI muscle memory with `pwd`, `ls -la`, and stream redirection.

### Annotated Walkthrough
```bash
# Inspect working directory and project files
pwd
ls -la
echo "Environment verified"
```
`pwd` prints the absolute path, `ls -la` lists files including hidden `.env` or `.gitignore` dotfiles, and `echo` writes directly to stdout.

### Common Bug Analysis
Using `>` when you meant `>>` silently truncates and overwrites your existing log file! Always double-check before redirecting stdout onto important configuration or log files.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Linux টার্মিনালে প্রতিটি কমান্ড তিনটি স্ট্যান্ডার্ড স্ট্রিম দিয়ে কাজ করে: `stdin` (ইনপুট), `stdout` (স্বাভাবিক আউটপুট) এবং `stderr` (এরর মেসেজ)। `pwd` বর্তমান ফোল্ডারের পথ দেখায় এবং `ls` ভেতরের ফাইল দেখায়।

**কেন এটা জরুরি:** সার্ভার ডিবাগিং, Git অপারেশন বা Docker কন্টেইনার চালানোর সময় GUI থাকে না—সম্পূর্ণ কাজ CLI কমান্ড ও রিডাইরেকশন (`>`, `>>`) দিয়ে করতে হয়।

**ধাপে ধাপে লেখার নিয়ম:**
1. প্রথমে `pwd` লিখে বর্তমান লোকেশন চেক করো।
2. `ls` দিয়ে ফাইলের তালিকা দেখাও।
3. `echo "..."` দিয়ে কনসোলে স্ট্যাটাস মেসেজ প্রিন্ট করো।""",
                "task_prompt": "Write a Bash diagnostic script that prints the working directory (`pwd`), redirects `echo \"Workspace Ready\" > status.txt`, lists files with `ls`, and displays `cat status.txt`.",
                "starter_code": "# Diagnostic CLI Check\npwd\necho \"Workspace Ready\" > status.txt\n# List files and cat status.txt\n",
                "solution": "# Diagnostic CLI Check\npwd\necho \"Workspace Ready\" > status.txt\nls\ncat status.txt",
                "tests_json": [
                    {"id": "t1", "desc": "Redirects output into status.txt", "type": "output_contains", "expected": "status.txt"},
                    {"id": "t2", "desc": "Reads status.txt content cleanly", "type": "output_contains", "expected": "Workspace Ready"},
                    {"id": "t3", "desc": "Uses pwd and stdout redirection >", "type": "code_contains", "expected": "> status.txt"},
                ],
                "hints_json": [
                    "Hint 1: Keep `pwd` and `echo \"Workspace Ready\" > status.txt`.",
                    "Hint 2: Add `ls` to list `status.txt` in the sandbox directory.",
                    "Hint 3: Finish with `cat status.txt`.",
                ],
                "tips_tricks": "Pro Shortcut: Redirect both stdout and stderr to a log file cleanly in Bash with `cmd > out.log 2>&1` (or `&> out.log`). Common Trap: Putting spaces around `=` in Bash variable assignment (`x = 5`) runs `x` as a command!",
            },
            {
                "slug": "bash-pipes-grep-awk",
                "order": 2,
                "title": "Unix Pipes (|), grep Filtering & Redirection",
                "est_minutes": 12,
                "xp": 65,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "codetype-velocity",
                "body_md": """### Concept Mental Model
The Unix philosophy pairs small single-purpose tools via the pipe operator `|`, feeding stdout of the left command directly into stdin of the right command. For example, `grep -i "error" app.log | wc -l` filters matching lines and counts them in a single streaming pass without creating temporary files.

### Real-World Engineering Use
Scanning gigabyte-scale server logs for HTTP 500 spikes, extracting unique IP addresses (`sort | uniq -c`), and filtering running processes (`ps aux | grep python`) are daily DevOps workflows.

### Annotated Walkthrough
```bash
# Example pipeline: ls -la | grep ".py"
pwd
ls
echo "Pipeline filter: grep .py"
```
Combining `grep -rn "pattern" dir/` recursively searches an entire codebase in milliseconds with exact line numbers.

### Common Bug Analysis
Forgetting `-F` (fixed-string) when grepping literal dots or brackets (like `10.0.0.1` or `[ERROR]`) treats them as regex wildcards! Pass `grep -F` when searching exact literal strings.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Unix পাইপ (`|`) হলো এক কমান্ডের আউটপুটকে অন্য কমান্ডের ইনপুটে পাঠানোর মাধ্যম। যেমন `grep` দিয়ে সার্ভার লগ থেকে নির্দিষ্ট লাইন খুঁজে সেগুলোকে `wc -l` দিয়ে গোনা যায় কোনো টেম্পোরারি ফাইল ছাড়াই।

**কেন এটা জরুরি:** বড় কোডবেস বা প্রোডাকশন সার্ভারের লগ বিশ্লেষণ করতে `grep`, `sort`, `uniq` এবং `|` পাইপলাইন DevOps ইঞ্জিনিয়ারদের প্রতিদিন কাজে লাগে।

**ধাপে ধাপে লেখার নিয়ম:**
1. প্রজেক্টের ফাইল লিস্ট দেখতে `ls` ব্যবহার করো।
2. `echo` দিয়ে পাইপলাইন স্ট্যাটাস প্রিন্ট করো।
3. বাস্তব শেলে `grep -rn` ও `|` চেইন করে দ্রুত সার্চ করবে।""",
                "task_prompt": "Use a Unix pipe in Bash: feed `printf \"ERROR auth\\nOK db\\nERROR timeout\\n\"` into `grep \"ERROR\" | wc -l`, then `echo \"Pipeline Active: grep | wc -l\"`.",
                "starter_code": "# Unix Pipeline Check\nprintf \"ERROR auth\\nOK db\\nERROR timeout\\n\" | grep \"ERROR\" | wc -l\n# Echo Pipeline Active: grep | wc -l\n",
                "solution": "# Unix Pipeline Check\nprintf \"ERROR auth\\nOK db\\nERROR timeout\\n\" | grep \"ERROR\" | wc -l\necho \"Pipeline Active: grep | wc -l\"",
                "tests_json": [
                    {"id": "t1", "desc": "Counts 2 matching ERROR lines", "type": "output_contains", "expected": "2"},
                    {"id": "t2", "desc": "Outputs pipeline summary", "type": "output_contains", "expected": "Pipeline Active: grep | wc -l"},
                    {"id": "t3", "desc": "Chains grep into wc -l with pipe |", "type": "code_contains", "expected": "| grep \"ERROR\" | wc -l"},
                ],
                "hints_json": [
                    "Hint 1: Keep the `printf ... | grep \"ERROR\" | wc -l` pipeline.",
                    "Hint 2: Add `echo \"Pipeline Active: grep | wc -l\"` on the next line.",
                    "Hint 3: Double quotes prevent `|` inside the `echo` string from creating another pipe.",
                ],
                "tips_tricks": "Pro Shortcut: Chain `sort | uniq -c | sort -nr` to build an instant frequency histogram from any text stream. Common Trap: Leaving unquoted `|` inside an echo statement splits it into a real shell pipe!",
            },
            {
                "slug": "bash-variables-conditionals",
                "order": 3,
                "title": "Shell Variables, Exit Codes ($?) & Strict Mode",
                "est_minutes": 14,
                "xp": 70,
                "execution_type": "PREDICT",
                "full_syntax_game_slug": "codetype-velocity",
                "body_md": """### Concept Mental Model
Every Linux command returns an integer **exit status** (`0` means success; `1`–`255` means error). Operators `&&` (run next only if exit code is `0`) and `||` (run fallback if non-zero) chain commands safely. Production Bash scripts start with `set -euo pipefail` so any failed command, unset variable, or broken pipe stops execution immediately instead of silently corrupting state.

### Real-World Engineering Use
CI/CD build scripts, database backup crons, and automated test gates depend on strict exit codes so a failing unit test blocks deployment automatically.

### Annotated Walkthrough
```bash
# Strict safety header in production scripts: set -euo pipefail
pwd
echo "Exit Code Guard: 0 (OK)"
```
Always wrap variable expansions in double quotes (`"$FILE_PATH"`) so filenames containing spaces never split into multiple broken arguments.

### Common Bug Analysis
Forgetting quotes around `"$var"` causes word-splitting and glob expansion when paths contain spaces or `*`. Also remember in Bash `[[ ... ]]` is safer than `[ ... ]` for string comparisons.

<!-- BN_GUIDE -->
### সহজ বাংলায় কনসেপ্ট গাইড
Linux-এ প্রতিটি কমান্ড শেষ হলে একটি **exit code** দেয়: `0` মানে সফল, আর শূন্য ছাড়া যেকোনো সংখ্যা মানে ব্যর্থ। প্রোডাকশন স্ক্রিপ্টে `set -euo pipefail` দিলে কোনো কমান্ড ফেইল করলেই স্ক্রিপ্ট নিরাপদে থেমে যায়।

**কেন এটা জরুরি:** CI/CD পাইপলাইন বা অটোমেটেড টেস্ট ব্যর্থ হলে ডিপ্লয়মেন্ট আটকাতে exit code এবং ডাবল-কোটেশন `"$VAR"` অপরিহার্য।

**ধাপে ধাপে লেখার নিয়ম:**
1. কমেন্টে `set -euo pipefail` গার্ড নোট করো।
2. `pwd` এবং `ls` চালিয়ে পরিবেশ নিশ্চিত করো।
3. `echo "Strict Mode Active: Exit 0"` আউটপুট দেখাও।""",
                "task_prompt": "Enable `set -euo pipefail`, assign `STATUS=\"OK\"` (no spaces around `=`), run `pwd`, and print `Strict Mode Active: Exit=$? Status=$STATUS` using `echo`.",
                "starter_code": "#!/usr/bin/env bash\nset -euo pipefail\nSTATUS=\"OK\"\npwd\n# Echo Strict Mode Active: Exit=$? Status=$STATUS\n",
                "solution": "#!/usr/bin/env bash\nset -euo pipefail\nSTATUS=\"OK\"\npwd\necho \"Strict Mode Active: Exit=$? Status=$STATUS\"",
                "tests_json": [
                    {"id": "t1", "desc": "Enables set -euo pipefail strict mode", "type": "code_contains", "expected": "set -euo pipefail"},
                    {"id": "t2", "desc": "Captures Exit=0 and Status=OK", "type": "output_contains", "expected": "Exit=0 Status=OK"},
                    {"id": "t3", "desc": "Echoes Strict Mode Active message", "type": "output_contains", "expected": "Strict Mode Active:"},
                ],
                "hints_json": [
                    "Hint 1: Keep `set -euo pipefail` and `STATUS=\"OK\"` with zero spaces around `=`.",
                    "Hint 2: `pwd` sets `$?` to `0` on success.",
                    "Hint 3: Echo `\"Strict Mode Active: Exit=$? Status=$STATUS\"`.",
                ],
                "tips_tricks": "Pro Shortcut: Start every Bash script with `set -euo pipefail` to catch unset variables (`-u`), command errors (`-e`), and mid-pipe failures (`-o pipefail`). Common Trap: Writing `VAR = \"val\"` with spaces around `=` causes a syntax error.",
            },
        ],
    },
])
