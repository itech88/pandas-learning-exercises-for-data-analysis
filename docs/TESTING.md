# Unit Test Plan — Pandas Learning Platform (BDD / Gherkin)

**Audience:** Developer  
**Purpose:** Define a behavior-driven test suite that verifies the platform's core contracts — the execution sandbox, exercise grader, lesson API, and data loading. Every scenario below maps to a `pytest` test case.  
**Format:** Gherkin Feature/Scenario blocks organized by layer

This plan demonstrates **Behavior-Driven Development (BDD)**: requirements from
`BUSINESS_REQUIREMENTS.md` are translated directly into executable test specifications.
If every scenario passes, every business requirement is satisfied.

---

## How to run (once tests are written)

```bash
source venv/bin/activate
pytest                         # all tests
pytest tests/unit/             # sandbox + grader only (no HTTP)
pytest tests/e2e/              # full request → executor → response
pytest -k "blocked"            # run only blocked-import tests
pytest -v                      # verbose output with scenario names
```

---

## Layer 1 — Unit Tests: Execution Sandbox (`executor.py`)

These tests call `executor.execute_code()` directly — no HTTP, no FastAPI, just the Python function. They run fast (~ms) and cover every branching path in the sandbox.

---

### Feature: Standard code execution

```gherkin
Feature: Execute student code and return structured output

  Background:
    Given executor.SHARED_DATA is populated with all four datasets

  Scenario: Execute a DataFrame expression and return a table
    Given the code is "bios.head(3)"
    When execute_code() is called with that code
    Then the result.error is null
    And result.table is not null
    And result.table["columns"] contains "name", "height_cm", "born_country"
    And result.table["data"] has exactly 3 rows
    And result.stdout is empty

  Scenario: Execute a print statement and return stdout
    Given the code is "print(bios.shape)"
    When execute_code() is called with that code
    Then result.stdout equals "(145500, 10)\n"
    And result.table is null
    And result.error is null

  Scenario: Execute code that returns a Series — rendered as a table
    Given the code is "coffee['Units Sold'].head(5)"
    When execute_code() is called with that code
    Then result.table is not null
    And result.table["columns"] includes "Units Sold"
    And result.table["data"] has 5 rows

  Scenario: Output table is capped at 20 rows
    Given the code is "bios"
    When execute_code() is called
    Then result.table["data"] has exactly 20 rows
    And the full bios DataFrame has 145500 rows (not all returned)

  Scenario: Code with no return value produces empty output
    Given the code is "x = 5 + 3"
    When execute_code() is called
    Then result.stdout is empty
    And result.table is null
    And result.error is null
```

---

### Feature: Blocked import enforcement

```gherkin
Feature: Prevent dangerous imports from executing

  Scenario Outline: Blocked module imports are rejected before exec()
    Given the code is "import <module>"
    When execute_code() is called
    Then result.error contains "Import '<module>' is not allowed"
    And result.stdout is empty
    And result.table is null
    And the exec() function is NEVER called

    Examples:
      | module       |
      | os           |
      | subprocess   |
      | socket       |
      | shutil       |
      | pathlib      |
      | sys          |
      | importlib    |
      | ctypes       |
      | threading    |
      | multiprocessing |

  Scenario: "from X import Y" syntax is also blocked
    Given the code is "from os import getcwd"
    When execute_code() is called
    Then result.error contains "Import 'os' is not allowed"

  Scenario: Safe library imports are not blocked
    Given the code is "import re; print(re.sub('a','b','apple'))"
    When execute_code() is called
    Then result.stdout equals "bpple\n"
    And result.error is null
```

---

### Feature: DataFrame mutation isolation

```gherkin
Feature: Mutations in one execution do not affect subsequent executions

  Scenario: Adding a column in one call does not persist to the next
    Given the first call code is "bios['test_col'] = 999"
    And the second call code is "print('test_col' in bios.columns)"
    When execute_code() is called with the first code
    And execute_code() is called with the second code
    Then the second result.stdout equals "False\n"

  Scenario: Deleting a column in one call does not persist
    Given the first call code is "bios.drop(columns=['name'], inplace=True)"
    And the second call code is "print('name' in bios.columns)"
    When execute_code() is called with the first code
    And execute_code() is called with the second code
    Then the second result.stdout equals "True\n"

  Scenario: Prelude resets DataFrame state before each execution
    Given the prelude is "bios = bios.copy()"
    And the code is "bios['extra'] = 1"
    When execute_code() is called twice with the same code and prelude
    Then both calls succeed without error
    And neither call sees a pre-existing 'extra' column on entry
```

---

### Feature: Runtime error handling

```gherkin
Feature: Student code errors are caught and returned safely

  Scenario: Syntax error is returned as a traceback
    Given the code is "bios[bios["
    When execute_code() is called
    Then result.error contains "SyntaxError"
    And result.table is null
    And the server process does not crash

  Scenario: KeyError from wrong column name is returned as a traceback
    Given the code is "bios['nonexistent_column']"
    When execute_code() is called
    Then result.error contains "KeyError"
    And result.error contains "nonexistent_column"

  Scenario: ZeroDivisionError is caught and returned
    Given the code is "x = 1 / 0"
    When execute_code() is called
    Then result.error contains "ZeroDivisionError"

  Scenario: NameError for undefined variable is caught
    Given the code is "undefined_variable.head()"
    When execute_code() is called
    Then result.error contains "NameError"
    And result.error contains "undefined_variable"
```

---

## Layer 2 — Unit Tests: Exercise Grader (`executor.validate_exercise`)

```gherkin
Feature: Grade student exercise answers against a test function

  Scenario: Correct answer with the expected DataFrame structure passes
    Given the test_fn is "lambda result: isinstance(result, pd.DataFrame) and 'weight_kg' in result.columns and len(result) > 0"
    And the student code returns a DataFrame with 'weight_kg' column and 12 rows
    When validate_exercise() is called
    Then validation.passed is True
    And validation.message is "Correct! Well done."

  Scenario: Empty result fails a non-empty check
    Given the test_fn is "lambda result: isinstance(result, pd.DataFrame) and len(result) > 0"
    And the student code returns an empty DataFrame
    When validate_exercise() is called
    Then validation.passed is False
    And validation.message is "Not quite — check the column names or filter conditions."

  Scenario: Wrong column name fails a column presence check
    Given the test_fn is "lambda result: 'born_country' in result.columns"
    And the student code returns a DataFrame without a 'born_country' column
    When validate_exercise() is called
    Then validation.passed is False

  Scenario: Two different correct expressions both pass the same test_fn
    Given the test_fn checks that result is a DataFrame with 'weight_kg' and len > 0
    When Expression A: "bios[(bios['weight_kg']>130) & (bios['born_country']=='USA')]" is submitted
    Then validation.passed is True
    When Expression B: "bios.query(\"weight_kg > 130 and born_country == 'USA'\")" is submitted
    Then validation.passed is True

  Scenario: Blocked import in exercise answer is rejected before grading
    Given the student code is "import os; result = os.listdir('.')"
    When validate_exercise() is called
    Then validation.passed is False
    And validation.message contains "not allowed"

  Scenario: test_fn that always passes ("lambda result: True") passes any code
    Given the test_fn is "lambda result: True"
    And the student code is "print('anything')"
    When validate_exercise() is called
    Then validation.passed is True
```

---

## Layer 3 — Unit Tests: Lesson Content (`backend/content/lessons.py`)

```gherkin
Feature: Lesson content structure is complete and valid

  Scenario: All 24 lessons are defined
    Given the LESSONS list is loaded
    Then len(LESSONS) equals 24

  Scenario: Lessons are distributed across three tracks
    Given the LESSONS list is loaded
    Then exactly 6 lessons have track "foundations"
    And exactly 7 lessons have track "intermediate"
    And exactly 11 lessons have track "advanced"

  Scenario: Every lesson has all required fields
    Given each lesson in LESSONS
    Then each lesson has: id, track, order, title, dataset, explanation,
         starter_code, solution_code, hints, prelude, exercise
    And each lesson.exercise has: prompt, solution, test_fn

  Scenario: No two lessons share the same ID
    Given all lesson IDs from LESSONS
    Then the IDs form a set with no duplicates
    And the count of unique IDs equals 24

  Scenario: No two lessons share the same order number
    Given all lesson order values from LESSONS
    Then the values form a set with no duplicates
    And order values are consecutive integers from 1 to 24

  Scenario: Every test_fn string is a valid callable lambda
    Given each lesson.exercise.test_fn string in LESSONS
    When eval(test_fn_str, {"pd": pd, "np": np}) is called
    Then the result is callable without raising SyntaxError or ValueError
```

---

## Layer 4 — End-to-End Tests: FastAPI Endpoints

These tests send HTTP requests through the full FastAPI stack (no mock dependencies). They require the server to be running with datasets loaded.

```gherkin
Feature: Health check

  Scenario: Server is alive
    Given the FastAPI server is running on port 8002
    When a GET / request is sent
    Then the response status is 200
    And the body contains {"status": "ok", "service": "Pandas Learning Platform"}


Feature: Lessons API

  Scenario: List endpoint returns all 24 lesson stubs
    Given the server is running
    When a GET /api/lessons request is sent
    Then the response status is 200
    And the response is a JSON array of length 24
    And each item has: id, track, order, title
    And each item does NOT have: explanation, starter_code, exercise

  Scenario: Detail endpoint returns full lesson content
    Given the server is running
    When a GET /api/lessons/boolean-filtering request is sent
    Then the response status is 200
    And response.id equals "boolean-filtering"
    And response.track equals "intermediate"
    And response.explanation is a non-empty string
    And response.starter_code is a non-empty string
    And response.exercise.test_fn is a non-empty string

  Scenario: Unknown lesson ID returns 404
    Given the server is running
    When a GET /api/lessons/does-not-exist request is sent
    Then the response status is 404
    And the body contains "not found"


Feature: Execute endpoint

  Scenario: Valid pandas code returns a table
    Given the server is running
    When a POST /api/execute request is sent with body {"code": "bios.head(5)"}
    Then the response status is 200
    And response.error is null
    And response.table is not null
    And response.table["data"] has 5 rows

  Scenario: Print statement returns stdout
    Given the server is running
    When a POST /api/execute request is sent with body {"code": "print(coffee.shape)"}
    Then response.stdout equals "(14, 3)\n"
    And response.table is null

  Scenario: Blocked import returns error without 500
    Given the server is running
    When a POST /api/execute request is sent with body {"code": "import os"}
    Then the response status is 200
    And response.error contains "not allowed"
    And the server does not return a 500 status

  Scenario: Syntax error in code returns error without 500
    Given the server is running
    When a POST /api/execute request is sent with body {"code": "bios[bios["}
    Then the response status is 200
    And response.error contains "SyntaxError"

  Scenario: Prelude is injected before student code
    Given a prelude of "x = 42"
    And student code of "print(x)"
    When a POST /api/execute request is sent with both
    Then response.stdout equals "42\n"

  Scenario: Large dataset query completes successfully
    Given the server is running
    When a POST /api/execute request is sent with:
      {"code": "results.groupby('year')['medal'].count()"}
    Then the response status is 200
    And response.table is not null
    And response.error is null


Feature: Validate endpoint

  Scenario: Passing exercise code returns passed=True
    Given the server is running
    When a POST /api/validate request is sent with:
      code:    "bios[bios['height_cm'] > 215]"
      test_fn: "lambda result: isinstance(result, pd.DataFrame) and len(result) > 0"
    Then response.passed is True
    And response.message is "Correct! Well done."

  Scenario: Failing exercise code returns passed=False
    Given the server is running
    When a POST /api/validate request is sent with code that returns an empty DataFrame
    And test_fn checks len(result) > 0
    Then response.passed is False
    And response.message is "Not quite — check the column names or filter conditions."

  Scenario: Blocked import in exercise answer returns passed=False
    Given the server is running
    When a POST /api/validate request is sent with code "import os"
    Then response.passed is False
    And response.message contains "not allowed"
```

---

## Layer 5 — Startup / Data Loading Smoke Test

```gherkin
Feature: All datasets load correctly at startup

  Scenario: SHARED_DATA contains all four datasets after startup
    Given the FastAPI startup event has fired
    Then executor.SHARED_DATA["coffee"].shape equals (14, 3)
    And executor.SHARED_DATA["bios"].shape equals (145500, 10)
    And executor.SHARED_DATA["noc_regions"].shape equals (230, 3)
    And executor.SHARED_DATA["results"].shape equals (308408, 11)

  Scenario: Coffee dataset has expected columns
    Given executor.SHARED_DATA["coffee"] is loaded
    Then the columns are: ["Day", "Coffee Type", "Units Sold"]

  Scenario: Bios dataset has expected columns
    Given executor.SHARED_DATA["bios"] is loaded
    Then the columns include: "athlete_id", "name", "NOC", "height_cm", "weight_kg"

  Scenario: Results dataset has the medal column with expected values
    Given executor.SHARED_DATA["results"] is loaded
    Then results["medal"].unique() contains: "Gold", "Silver", "Bronze"
    And results["type"].unique() contains: "Summer", "Winter"

  Scenario: NOC column in bios and noc_regions enables a valid join
    Given executor.SHARED_DATA["bios"] and executor.SHARED_DATA["noc_regions"] are loaded
    Then pd.merge(bios, noc_regions, on="NOC") produces a non-empty DataFrame
    And the merged DataFrame contains both "name" (from bios) and "region" (from noc_regions)
```

---

## Traceability Matrix

| Business Requirement | Test Feature | Test Scenario |
|---|---|---|
| Run code → DataFrame table | Execute: Standard code execution | Execute a DataFrame expression |
| Run code → stdout | Execute: Standard code execution | Execute a print statement |
| Run code → error display | Execute: Runtime error handling | Syntax error is returned as traceback |
| Cmd+Enter runs code | (Frontend — manual UI test) | — |
| Blocked imports rejected | Execute: Blocked import enforcement | Blocked module imports are rejected |
| Mutations don't persist | Execute: DataFrame mutation isolation | Adding a column does not persist |
| Exercise pass/fail grading | Grader: Grade student answers | Correct answer passes; wrong answer fails |
| Flexible grading | Grader: Grade student answers | Two correct expressions both pass |
| 24 lessons defined | Lesson content: Structure is valid | All 24 lessons are defined |
| 3 tracks with correct counts | Lesson content: Structure is valid | Distributed across three tracks |
| List endpoint | E2E: Lessons API | List endpoint returns all 24 lesson stubs |
| Detail endpoint | E2E: Lessons API | Detail endpoint returns full lesson content |
| 404 for unknown lesson | E2E: Lessons API | Unknown lesson ID returns 404 |
| Execute endpoint | E2E: Execute endpoint | Valid pandas code returns a table |
| Validate endpoint | E2E: Validate endpoint | Passing/failing exercise grading |
| Datasets loaded at startup | Startup: Data loading | SHARED_DATA has all four datasets |

---

**Next:** Implement tests in `tests/unit/test_executor.py`, `tests/unit/test_lessons.py`, and `tests/e2e/test_api.py`.
