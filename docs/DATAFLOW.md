# Dataflow Specification — Pandas Learning Platform

**Audience:** Developer, Data Engineer  
**Purpose:** Show exactly how data moves from a student's keypress to rendered output and back — including the execution pipeline, data injection model, and exercise grading chain.  
**Format:** ASCII diagrams + field-level mappings

---

## 1. System Startup — Dataset Loading

```
uvicorn backend.main:app --port 8002
     │
     ▼
┌────────────────────────────────────────────────────────────────────┐
│ @app.on_event("startup")   main.py                                │
│                                                                    │
│ Step 1: Locate data/                                              │
│   DATA_DIR = Path(__file__).parent.parent / "data"               │
│   = /Projects/pandas-platform/data/                              │
│   (each file is a symlink to pandas_practice/...)                │
│                                                                    │
│ Step 2: Load datasets                                             │
│   coffee    = pd.read_csv("data/coffee.csv")         14 rows     │
│   bios      = pd.read_csv("data/bios.csv")      145,500 rows     │
│   noc       = pd.read_csv("data/noc_regions.csv")   230 rows     │
│   results   = pd.read_parquet("data/results.parquet") 308,408 r  │
│                                                                    │
│ Step 3: Inject into executor namespace                            │
│   executor.SHARED_DATA = {                                        │
│     "coffee":      <DataFrame 14×3>,                             │
│     "bios":        <DataFrame 145500×10>,                        │
│     "noc_regions": <DataFrame 230×3>,                            │
│     "results":     <DataFrame 308408×11>,                        │
│   }                                                               │
│                                                                    │
│ Result: All 4 DataFrames live in memory. Total load time: ~1 s.  │
│ Every subsequent code execution reads from this dict — no disk I/O│
└────────────────────────────────────────────────────────────────────┘
     │
     ▼
Server ready → uvicorn accepts requests
```

---

## 2. Page Load — Lesson Navigation

```
Student opens http://localhost:5174
     │
     ▼
┌─────────────────────────────────────────────────────────────────┐
│ React App.jsx mounts                                            │
│                                                                  │
│ 1. Sidebar reads lessonManifest.js (static JS, no HTTP call)   │
│    → 24 lesson stubs: {id, order, title}                       │
│    → 3 tracks: foundations, intermediate, advanced              │
│                                                                  │
│ 2. useProgress() reads localStorage                             │
│    localStorage["pandas-platform-progress"] → JSON array       │
│    → Set of completed lesson IDs                               │
│    → Sidebar dots rendered: gray / colored                      │
│                                                                  │
│ 3. Initial lesson: ALL_LESSONS[0].id = "dataframe-anatomy"     │
│    → triggers LessonView effect                                 │
└────────────────────────────────────────────────────────────────┘
     │
     ▼ GET /api/lessons/dataframe-anatomy
┌────────────────────────────────────────────────────────────────┐
│ FastAPI  routers/lessons.py                                    │
│                                                                │
│ _by_id = {l["id"]: l for l in LESSONS}                        │
│ return _by_id["dataframe-anatomy"]                             │
│                                                                │
│ Response: {                                                    │
│   id: "dataframe-anatomy",                                     │
│   track: "foundations",                                        │
│   order: 1,                                                    │
│   title: "DataFrame Anatomy",                                  │
│   explanation: "## What is a DataFrame?...",    ← Markdown    │
│   starter_code: "coffee.head()",                              │
│   solution_code: "coffee.head()",                             │
│   hints: ["Just type coffee.head()..."],                      │
│   prelude: "",                                                 │
│   exercise: {                                                  │
│     prompt: "Print the shape of...",                          │
│     test_fn: "lambda result: result is not None"              │
│   }                                                            │
│ }                                                              │
└────────────────────────────────────────────────────────────────┘
     │
     ▼
┌────────────────────────────────────────────────────────────────┐
│ React LessonView renders:                                      │
│                                                                │
│ 1. explanation → marked.parse() → dangerouslySetInnerHTML      │
│    styled with .lesson-md CSS (code blocks, tables, lists)     │
│                                                                │
│ 2. CodeEditor loads with starter_code:  "coffee.head()"       │
│                                                                │
│ 3. [▶ Run] [Hint] [Show Solution] buttons appear              │
│                                                                │
│ 4. ExercisePanel shows exercise.prompt below the editor        │
└────────────────────────────────────────────────────────────────┘
```

---

## 3. Code Execution Pipeline

```
Student edits code in CodeEditor, presses Cmd+Enter (or [▶ Run])
     │
     │ student_code = "bios[bios['height_cm'] > 215]"
     │ prelude      = ""  (from lesson record)
     ▼
┌─────────────────────────────────────────────────────────────────┐
│ React  useExecute hook                                          │
│                                                                  │
│ setLoading(true)                                                │
│ OutputPanel → renders spinner                                   │
│                                                                  │
│ POST /api/execute                                               │
│ {                                                               │
│   "code":    "bios[bios['height_cm'] > 215]",                  │
│   "prelude": ""                                                 │
│ }                                                               │
└────────────────────────────────────────────────────────────────┘
     │
     ▼
┌───────────────────────────────────────────────────────────────┐
│ FastAPI  routers/execute.py                                   │
│                                                               │
│ @router.post("/execute")                                      │
│ def execute_code(req: ExecuteRequest):                        │
│   return executor.execute_code(req.code, req.prelude)         │
│                                                               │
│ (Pydantic validates req.code is a string — no schema magic)   │
└───────────────────────────────────────────────────────────────┘
     │
     ▼
┌───────────────────────────────────────────────────────────────────────┐
│ executor.py → execute_code(code, prelude)                             │
│                                                                        │
│ STEP 1: Security scan                                                 │
│   for mod in {"os","subprocess","socket","shutil","pathlib",...}:     │
│     if "import os" in code: return {error: "Import 'os' not allowed"}│
│   ← GATE: blocked imports return immediately, never reach exec()      │
│                                                                        │
│ STEP 2: Build isolated namespace                                       │
│   namespace = {                                                        │
│     "pd": pandas,                                                     │
│     "np": numpy,                                                      │
│     "coffee":      SHARED_DATA["coffee"].copy(),      14 rows        │
│     "bios":        SHARED_DATA["bios"].copy(),        145K rows      │
│     "noc_regions": SHARED_DATA["noc_regions"].copy(), 230 rows       │
│     "results":     SHARED_DATA["results"].copy(),     308K rows      │
│   }                                                                    │
│   ← Each call gets FRESH copies → mutations don't persist             │
│                                                                        │
│ STEP 3: Compile full code                                             │
│   full_code = (prelude + "\n" + code).strip()                         │
│             = "bios[bios['height_cm'] > 215]"                        │
│                                                                        │
│ STEP 4: Execute with stdout capture                                    │
│   with redirect_stdout(StringIO()):                                    │
│     exec(compile(full_code, "<student>", "exec"), namespace)          │
│                                                                        │
│ STEP 5: Capture last-line result                                       │
│   last_line = "bios[bios['height_cm'] > 215]"                        │
│   result    = eval(last_line, namespace)                              │
│   → result is a DataFrame (23 rows × 10 cols)                        │
│                                                                        │
│   result.head(20).to_dict(orient="split")                            │
│   → { "columns": ["athlete_id","name",...], "data": [[...],[...]] }  │
│                                                                        │
│ STEP 6: Return                                                        │
│   { "stdout": "", "table": {...}, "error": null }                    │
└───────────────────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────────┐
│ React  useExecute hook                                          │
│                                                                  │
│ setLoading(false)                                               │
│ setResult({stdout:"", table:{columns:[...], data:[...]},       │
│            error: null})                                        │
└─────────────────────────────────────────────────────────────────┘
     │
     ▼
┌─────────────────────────────────────────────────────────────────┐
│ React  OutputPanel renders                                      │
│                                                                  │
│ result.table is not null →                                      │
│   <table class="output-table">                                  │
│     <thead>                                                     │
│       <tr><th>athlete_id</th><th>name</th>...<th>height_cm</th>│
│     </thead>                                                    │
│     <tbody>                                                     │
│       <tr><td>5089</td><td>Ri Myong Hun</td>...<td>231.0</td>  │
│       <tr><td>5583</td><td>Shawn Bradley</td>...<td>229.0</td> │
│       ...                                                       │
│     </tbody>                                                    │
│   </table>                                                      │
│   <div>20 rows shown (max 20)</div>                             │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. Three Output States — Field Mappings

### 4.1 DataFrame Table Output

```
Input code:        bios.loc[bios['height_cm'] > 215]
Executor result:
  {
    stdout: "",
    table: {
      columns: ["athlete_id","name","born_date","born_city","born_region",
                "born_country","NOC","height_cm","weight_kg","died_date"],
      index: [5089, 5583, 5673, ...],
      data: [
        [5089, "Ri Myong Hun",  "1977-05-07", "Sinuiju", ..., 231.0, 77.0, null],
        [5583, "Shawn Bradley", "1972-03-22", "Landstuhl",..., 229.0, 114.0,null],
        ...
      ]
    },
    error: null
  }

OutputPanel renders:  table view (columns → <th>, rows → <td>)
NaN cells:            null in JSON → "<span class='text-[#6e7681]'>NaN</span>"
Row cap:              head(20) applied server-side
```

### 4.2 Stdout Output

```
Input code:        print(bios.shape)
Executor result:
  {
    stdout: "(145500, 10)\n",
    table:  null,        ← last line is print(), not a DataFrame
    error:  null
  }

OutputPanel renders:  <pre class="monospace">(145500, 10)</pre>
```

### 4.3 Error Output

```
Input code:        bios["nonexistent_col"]
Executor result:
  {
    stdout: "",
    table:  null,
    error:  "Traceback (most recent call last):\n
             File \"<student>\", line 1, in <module>\n
             File \".../pandas/core/frame.py\", line 4090, in __getitem__\n
             KeyError: 'nonexistent_col'\n"
  }

OutputPanel renders:  <pre class="text-[#f85149]">Traceback...</pre>
```

### 4.4 Blocked Import

```
Input code:        import os
Security scan:     "import os" found in _BLOCKED_IMPORTS
Executor returns BEFORE exec():
  {
    stdout: "",
    table:  null,
    error:  "Import 'os' is not allowed in this environment."
  }

OutputPanel renders:  red <pre> with the blocked message
Note:                 exec() is NEVER called — no security boundary reached
```

---

## 5. Exercise Grading Pipeline (POST /api/validate)

```
Student submits exercise answer in ExercisePanel
     │
     │ student_code = "bios.loc[(bios['weight_kg'] > 130) &
     │                          (bios['born_country'] == 'USA'),
     │                          ['name', 'weight_kg', 'born_country']]"
     │ test_fn      = "lambda result: isinstance(result, pd.DataFrame)
     │                               and 'weight_kg' in result.columns
     │                               and len(result) > 0"
     │ prelude      = ""
     ▼
┌──────────────────────────────────────────────────────────────────────┐
│ POST /api/validate                                                   │
│ executor.validate_exercise(student_code, test_fn, prelude)           │
│                                                                      │
│ STEP 1: Security scan (same as execute)                              │
│                                                                      │
│ STEP 2: Build namespace + exec student_code                          │
│                                                                      │
│ STEP 3: Eval last line → result object                               │
│   last_line = "bios.loc[(bios['weight_kg']>130) & ...]"             │
│   result    = eval(last_line, namespace)                             │
│   → DataFrame with 12 rows × 3 cols                                 │
│                                                                      │
│ STEP 4: Eval test_fn string → callable                               │
│   test_fn_callable = eval(test_fn_str, {"pd": pd, "np": np})        │
│   → <function <lambda> at 0x...>                                    │
│                                                                      │
│ STEP 5: Call test_fn(result) → bool                                  │
│   test_fn_callable(result):                                          │
│     isinstance(result, pd.DataFrame) → True                         │
│     'weight_kg' in result.columns    → True                         │
│     len(result) > 0                  → True (12 rows)               │
│   → True (all conditions passed)                                     │
│                                                                      │
│ STEP 6: Return                                                       │
│   { "passed": true, "message": "Correct! Well done." }             │
└──────────────────────────────────────────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────────────────────────────────────┐
│ React ExercisePanel                                                  │
│                                                                      │
│ validation.passed = true                                             │
│ → useEffect fires → onComplete(lessonId)                            │
│ → useProgress.markComplete("boolean-filtering")                      │
│ → localStorage["pandas-platform-progress"] updated                  │
│ → Sidebar dot for "Boolean Filtering" turns orange (#f78166)        │
│                                                                      │
│ → "✓ Correct! Well done." appears in green                          │
│ → "Next Lesson →" button appears → navigates to "string-filtering"  │
└──────────────────────────────────────────────────────────────────────┘
```

---

## 6. The Prelude Mechanism (Hidden Setup Code)

Some lessons need to reset mutations between the example editor and the exercise editor:

```
Lesson: "String Operations" (id: string-operations)
  prelude: "bios = bios.copy()"

Execution flow:

  [Example editor runs]:
    full_code = "bios = bios.copy()\nbios['first_name'] = bios['name'].str.split(' ').str[0]"
    → bios in this namespace now has a 'first_name' column
    → this namespace is DISCARDED after the call

  [Exercise editor runs]:
    full_code = "bios = bios.copy()\nbios['last_name'] = bios['name'].str.split(' ').str[-1]\nbios[['name','last_name']].head(10)"
    → bios starts fresh again (from SHARED_DATA copy)
    → student builds on a clean bios, not one already mutated by the example

Without prelude:
  If student ran the example first (which added 'first_name'),
  the exercise would start with 'first_name' already present —
  confusing and inconsistent.

Prelude guarantees a deterministic starting state for every execution.
```

---

## 7. Progress Persistence Flow

```
Lesson completes (exercise passed):
     │
     ▼
  onComplete("boolean-filtering") called
     │
     ▼
  useProgress.markComplete("boolean-filtering")
     │
     ▼
  setCompleted(prev => new Set([...prev, "boolean-filtering"]))
     │
     ▼
  useEffect fires (dependency: completed Set)
     │
     ▼
  localStorage.setItem(
    "pandas-platform-progress",
    JSON.stringify(["dataframe-anatomy", "loading-data", "boolean-filtering"])
  )
     │
     ▼
  Sidebar re-renders (isComplete derives from completed Set in memory)
  → dot for "Boolean Filtering" turns from gray to #f78166 (intermediate orange)

On next page load:
  useState initializer reads localStorage → restores completed Set
  → Sidebar shows all prior completions immediately on mount
```

---

## 8. Data Lineage — Where Does Each UI Element Come From?

| UI Element | Source |
|---|---|
| Sidebar track/lesson list | `lessonManifest.js` (static, bundled) |
| Sidebar completion dots | `localStorage["pandas-platform-progress"]` |
| Progress bar `done/total` | Computed from completed Set vs `ALL_LESSONS.length` |
| Lesson title / track badge | `GET /api/lessons/{id}` → `lesson.title`, `lesson.track` |
| Explanation prose | `lesson.explanation` → `marked.parse()` → HTML |
| Code editor content | `lesson.starter_code` (on load) → student edits |
| Hint text | `lesson.hints[hintIndex]` (cycled on click) |
| Output table | `POST /api/execute` → `result.table` → `<table>` |
| Output stdout | `POST /api/execute` → `result.stdout` → `<pre>` |
| Output error | `POST /api/execute` → `result.error` → red `<pre>` |
| Exercise prompt | `lesson.exercise.prompt` |
| Pass/Fail message | `POST /api/validate` → `validation.message` |
| "Next Lesson →" | `getNextLesson(currentId)` from `lessonManifest.js` |

---

## 9. Execution Performance Envelope

| Operation | Dataset | Typical Latency |
|---|---|---|
| Startup data load (all 4 datasets) | All | ~1.0 s |
| `bios.head()` | 145K rows | < 5 ms |
| `bios[bios['height_cm'] > 215]` | 145K rows | < 10 ms |
| `results.groupby('year')['medal'].count()` | 308K rows | < 30 ms |
| `pd.merge(results, bios, on='athlete_id')` | 308K × 145K | ~800 ms |
| `pd.pivot_table(results, ...)` | 308K rows | < 100 ms |
| `results.rolling(3).sum()` | 308K rows | < 50 ms |

All timings are for in-memory DataFrames on a modern MacBook. The merge (lesson 16) is the heaviest operation — it produces a 308K-row result with athlete bios joined in.

---

**Next:** See `BUSINESS_REQUIREMENTS.md` for behavioral specs in Gherkin, and `TESTING.md` for the BDD unit test plan.
