# Solution Architecture — Pandas Learning Platform

**Audience:** Developer, Technical Stakeholders  
**Perspective:** Senior Solution Architect  
**Purpose:** Understand the system's design, execution model, data flow, and safety boundaries.

---

## 1. Executive Overview

The Pandas Learning Platform is an **interactive, browser-based data analysis training tool** that teaches intermediate-to-advanced Python pandas skills through hands-on coding exercises. It replaces a static Jupyter notebook (`tutorial.ipynb`) with a structured, progressive curriculum backed by real Olympic Games datasets.

Students read lesson explanations, edit live Python/pandas code in the browser, see the output rendered as a table or text, complete exercises, and advance through 24 lessons organized into three tracks.

### Key Design Principle
**Real pandas running real data, in memory.**  
Unlike platforms that use pre-computed outputs or toy data, this system executes genuine pandas code against 308,000+ Olympic competition records and 145,000 athlete biographies on every run. The student's code is exactly what a working data analyst would type — no sanitized toy examples.

---

## 2. System Architecture (4-Tier)

```
┌─────────────────────────────────────────────────────────────────────┐
│ PRESENTATION TIER (React SPA)                                       │
├─────────────────────────────────────────────────────────────────────┤
│  Sidebar     — track/lesson navigation, progress dots (localStorage)│
│  LessonView  — explanation (Markdown), starter code, hints, solution│
│  CodeEditor  — CodeMirror with Python syntax + Cmd+Enter shortcut   │
│  OutputPanel — renders DataFrame as table / stdout / error trace    │
│  ExercisePanel — second editor + auto-grader + "Next Lesson" button │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ HTTP/REST  (Vite proxy → :8002)
┌──────────────────────────────▼──────────────────────────────────────┐
│ API TIER (FastAPI)                                                  │
├─────────────────────────────────────────────────────────────────────┤
│ 4 Endpoints across 2 routers:                                       │
│  • GET  /api/lessons               list (id, track, order, title)   │
│  • GET  /api/lessons/{id}          full lesson with explanation,    │
│                                    starter_code, hints, exercise     │
│  • POST /api/execute               run student code, return output  │
│  • POST /api/validate              grade exercise, return pass/fail │
│                                                                      │
│ Responsibilities:                                                    │
│  - Route HTTP requests and serialize JSON responses                 │
│  - Block dangerous imports before dispatching to executor           │
│  - Delegate execution to executor.py                                │
│  - Health check at GET /                                            │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ Python function call
┌──────────────────────────────▼──────────────────────────────────────┐
│ EXECUTION TIER (executor.py)                                        │
├─────────────────────────────────────────────────────────────────────┤
│ Sandboxed code runner:                                              │
│  1. Pre-scan for blocked imports (os, subprocess, socket, etc.)     │
│  2. Build isolated namespace: {pd, np, coffee, bios,               │
│                                noc_regions, results}                │
│     ↳ Each call gets a FRESH COPY — mutations don't persist        │
│  3. exec() student code in that namespace                           │
│  4. Capture stdout via redirect_stdout                              │
│  5. If last line evaluates to a DataFrame → serialize as table dict │
│  6. Return {stdout, table, error}                                   │
│                                                                      │
│ Validation mode (POST /api/validate):                               │
│  1. Run student code (same sandbox)                                 │
│  2. eval() last line → result object                                │
│  3. eval() lesson's test_fn string → callable                       │
│  4. Call test_fn(result) → bool                                     │
│  5. Return {passed, message}                                        │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ dict lookup (SHARED_DATA)
┌──────────────────────────────▼──────────────────────────────────────┐
│ DATA TIER (In-Memory DataFrames)                                    │
├─────────────────────────────────────────────────────────────────────┤
│ Loaded ONCE at startup, shared across all requests:                 │
│                                                                      │
│  coffee       (14 rows × 3 cols)   — CSV, warmup data              │
│               Day, Coffee Type, Units Sold                          │
│                                                                      │
│  bios         (145,500 × 10 cols)  — CSV, athlete biographical data │
│               athlete_id, name, born_date, born_city, born_region, │
│               born_country, NOC, height_cm, weight_kg, died_date   │
│                                                                      │
│  noc_regions  (230 × 3 cols)       — CSV, NOC → country mapping    │
│               NOC, region, notes                                    │
│                                                                      │
│  results      (308,408 × 11 cols)  — Parquet (4.7 MB), competition │
│               year, type, discipline, event, as, athlete_id,       │
│               noc, team, place, tied, medal                         │
│                                                                      │
│ Executor injects COPIES per call → students cannot corrupt the      │
│ shared DataFrames between requests.                                  │
│                                                                      │
│ Source files: symlinked from pandas_practice/complete-pandas-tutorial│
└─────────────────────────────────────────────────────────────────────┘
```

---

## 3. Lesson Content Architecture

Each of the 24 lessons is a Python dict in `backend/content/lessons.py`:

```
┌──────────────────────────────────────────────────────────────────┐
│ LESSON RECORD                                                    │
├──────────────────────────────────────────────────────────────────┤
│ id             Unique slug (e.g. "boolean-filtering")            │
│ track          "foundations" | "intermediate" | "advanced"       │
│ order          Integer 1–24 (global ordering)                    │
│ title          Display name shown in sidebar + lesson header     │
│ dataset        Which dataset this lesson teaches on              │
│ explanation    Markdown string — rendered above the editor       │
│ starter_code   Pre-filled editor content (derived from notebook) │
│ solution_code  Shown when student clicks "Show Solution"         │
│ hints[]        Array — revealed one at a time on "Hint" click    │
│ prelude        Hidden code injected before student code in       │
│                the sandbox (e.g. "bios = bios.copy()")          │
│ exercise.prompt      Instruction shown above the exercise editor │
│ exercise.solution    Reference answer (server-side only)         │
│ exercise.test_fn     Lambda string — auto-grades student code    │
└──────────────────────────────────────────────────────────────────┘
```

### Track Structure

```
Foundations (6)          Intermediate (7)          Advanced (11)
─────────────────────    ──────────────────────    ──────────────────────────
Dataset: coffee          Datasets: bios,           Datasets: bios + noc +
(14 rows)                noc_regions               results (308K rows)

1. DataFrame Anatomy     7.  Boolean Filtering     14. Merge (Join)
2. Loading Data          8.  String Filtering      15. Concat
3. Accessing w/ .loc     9.  Query API             16. Multi-table Merge
4. Accessing w/ .iloc    10. Adding/Removing Cols  17. Null Handling
5. Setting Values        11. String Operations     18. Value Counts
6. Sorting               12. Datetime Operations   19. GroupBy
                         13. Apply & Lambda        20. Pivot Tables
                                                   21. Datetime + GroupBy
                                                   22. Window Functions
                                                   23. PyArrow Backend
                                                   24. Advanced Pivot Tables
```

---

## 4. Frontend Component Architecture

```
App.jsx
│ state: currentLessonId, progress (from useProgress hook)
│
├── Sidebar.jsx
│   │ reads: TRACKS from lessonManifest.js (static, no API)
│   │ reads: isComplete(lessonId) from useProgress()
│   │ renders: 3 track sections, each with lesson buttons
│   │          colored completion dot per lesson
│   │          progress bar (done/total) at top
│   └── emits: onSelect(lessonId) → App sets currentLessonId
│
└── LessonView.jsx
    │ effect: fetchLesson(lessonId) on every lessonId change
    │ state: lesson, code, hintIndex, showSolution, exerciseDone
    │ uses: useExecute() hook
    │
    ├── explanation div
    │   └── dangerouslySetInnerHTML(marked.parse(lesson.explanation))
    │
    ├── CodeEditor.jsx
    │   └── wraps @uiw/react-codemirror
    │       Cmd+Enter → calls onRun
    │
    ├── action buttons: [▶ Run] [Hint] [Show Solution]
    │
    ├── OutputPanel.jsx
    │   ├── loading state: spinner
    │   ├── error: red <pre> with traceback
    │   ├── stdout: monospace <pre>
    │   └── table: <table> from result.table dict
    │              columns → <th>, rows → <td>
    │              NaN rendered as dimmed "NaN" cell
    │
    └── ExercisePanel.jsx
        │ state: code, validation
        │ uses: useValidate() hook
        │
        ├── prompt text
        ├── second CodeEditor instance
        └── [Submit] → POST /api/validate
            validation.passed → show ✓ message + [Next Lesson →]
```

---

## 5. Progress & State Management

```
┌───────────────────────────────────────────────────────────┐
│ PERSISTENCE MODEL (no backend, no auth)                   │
├───────────────────────────────────────────────────────────┤
│                                                           │
│  localStorage["pandas-platform-progress"]                 │
│    → JSON array of completed lesson IDs                   │
│    → Persists across page refresh and browser restart     │
│    → Isolated to this origin (localhost:5174)             │
│                                                           │
│  React state (in-memory only, lost on refresh):           │
│    → currentLessonId                                      │
│    → lesson content (fetched from API)                    │
│    → editor code                                          │
│    → execution result                                     │
│    → hint index                                           │
│    → validation result                                    │
└───────────────────────────────────────────────────────────┘
```

---

## 6. Security Model

```
Threat                       Mitigation
────────────────────────     ────────────────────────────────────────────────
OS access from student code  Block import of: os, subprocess, socket, shutil,
                             pathlib, sys, importlib, builtins, pty, signal,
                             ctypes, multiprocessing, threading

Data corruption              Executor injects df.copy() per call — shared
                             DataFrames are never mutated by student code

Persistent side effects      Isolated namespace per exec() — no state leaks
                             between students (currently single-user local app)

Infinite loops               Addressed by: single-user local context only.
                             Production hardening would add a thread timeout.

Arbitrary file reads         pathlib and os blocked; no filesystem access

CORS abuse                   Only localhost:5173/5174 origins are whitelisted
```

---

## 7. Key Design Decisions

### Decision 1: FastAPI backend over Pyodide (in-browser Python)
**Why:** The datasets are 42 MB combined (bios + results). Pyodide would require bundling them into the browser download, adding another 60–80 MB for the WebAssembly Python runtime. Cold start time: 15–30 seconds. The FastAPI approach loads everything once at server startup and returns results in under 100 ms per query. The user already runs this stack (family-budget-app uses the same pattern).

### Decision 2: Module-level data loading (startup, not per-request)
**Why:** `pd.read_parquet("results.parquet")` takes ~300 ms for a 4.7 MB file. With 24 lessons and potentially dozens of code runs per lesson, per-request loading would add 300 ms to every execution. Loading once at startup means every request hits in-memory objects — query latency is 5–50 ms.

### Decision 3: Fresh copy per execution (`df.copy()`)
**Why:** Students frequently mutate DataFrames (add columns, drop rows, reassign). Without copies, a `bios['bmi'] = ...` in lesson 10 would corrupt the `bios` variable for all subsequent executions. Copies ensure each run sees a clean, canonical version of the data.

### Decision 4: Results stored as Parquet, not CSV
**Why:** `results.csv` is 31.5 MB and takes ~2 seconds to load. `results.parquet` is 4.7 MB (7× smaller) and loads in ~300 ms (3× faster). Same data, same API — just a better format. This is itself a teaching point in Lesson 2 ("Loading Data").

### Decision 5: test_fn as an eval'd lambda string
**Why:** Exercise grading must flex around multiple correct answers. A student who writes `bios[bios['weight_kg'] > 130][bios['born_country']=='USA']` and another who writes `bios.loc[(bios['weight_kg']>130)&(bios['born_country']=='USA')]` should both pass. A lambda that checks shape, column presence, and non-empty result catches correctness without mandating exact syntax.

### Decision 6: localStorage for progress (no database)
**Why:** A local learning tool has one user. Adding a database for progress tracking would require user authentication, session management, and a schema migration for every new lesson. `localStorage` stores a JSON array of completed lesson IDs — zero setup, zero maintenance, persists across restarts.

---

## 8. Deployment & Startup

```
Development (local):
  Terminal 1:  source venv/bin/activate
               uvicorn backend.main:app --port 8002 --reload

  Terminal 2:  cd frontend && npm run dev
               → opens on :5174 (or :5173 if available)
               → /api/* requests proxied to :8002

  Or combined: ./start.sh
               → auto-detects free backend port
               → patches vite.config.js proxy
               → starts both servers

Startup sequence:
  uvicorn starts
    → startup event fires
    → load coffee.csv  (14 rows,   instant)
    → load bios.csv    (145K rows, ~0.5 s)
    → load noc.csv     (230 rows,  instant)
    → load results.parquet (308K rows, ~0.3 s)
    → SHARED_DATA populated
    → server ready to accept requests (~1 s total)
```

---

## 9. Glossary

| Term | Definition |
|---|---|
| **Track** | Grouped set of lessons by difficulty: Foundations, Intermediate, Advanced |
| **Prelude** | Hidden Python code injected before student code — used to reset mutations |
| **Sandbox** | Isolated exec() namespace per call with pre-loaded DataFrames and blocked dangerous imports |
| **test_fn** | A lambda string stored with each exercise, eval'd on the server to grade the student's result |
| **SHARED_DATA** | Module-level dict in executor.py holding the four pre-loaded DataFrames |
| **starter_code** | Code pre-filled in the editor when a lesson loads — derived from tutorial.ipynb |
| **solution_code** | Correct answer code revealed on "Show Solution" click |
| **NOC** | National Olympic Committee code — 3-letter country identifier used as join key |

---

**Next:** See `docs/DATAFLOW.md` for step-by-step data transformation, `docs/BUSINESS_REQUIREMENTS.md` for behavioral specs, and `docs/TESTING.md` for the BDD test plan.
