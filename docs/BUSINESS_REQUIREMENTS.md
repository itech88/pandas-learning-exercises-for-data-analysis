# Business Requirements — Pandas Learning Platform (Gherkin)

**Audience:** Developer, Product Owner  
**Purpose:** Define what the system must do from a learner's and operator's perspective, independent of implementation.  
**Format:** Gherkin Feature/Scenario blocks (BDD style)

Requirements describe *behavior*, not code. Each scenario is a contract: if the
system satisfies every Given/When/Then clause, the requirement is met.

---

## Feature: Interactive pandas lesson delivery

As a learner working through the curriculum  
I want each lesson to present an explanation, pre-filled code, and a place to run it  
So that I can read the concept, try the code, and immediately see the result.

```gherkin
Scenario: Learner loads the first lesson on page open
  Given the learner opens the platform for the first time
  When the page finishes loading
  Then the sidebar shows three tracks: Foundations, Intermediate, and Advanced
  And the first lesson "DataFrame Anatomy" is automatically selected
  And the explanation panel shows rendered Markdown content
  And the code editor contains the starter code "coffee.head()"
  And no output panel is visible yet

Scenario: Learner navigates to a different lesson
  Given the learner is on lesson "DataFrame Anatomy"
  When the learner clicks "Boolean Filtering" in the sidebar
  Then the explanation updates to the Boolean Filtering content
  And the code editor resets to the Boolean Filtering starter code
  And any previous output is cleared
  And the hint index resets to zero

Scenario: Learner reads a hint one step at a time
  Given the learner is on a lesson with 3 hints
  When the learner clicks "Hint" once
  Then hint 1 of 3 appears below the editor
  When the learner clicks "Hint" again
  Then hint 2 of 3 replaces hint 1
  When the learner clicks "Hint" a third time
  Then hint 3 of 3 is shown
  And the "Hint" button becomes disabled (no more hints to reveal)

Scenario: Learner views the solution
  Given the learner is on lesson "Boolean Filtering"
  When the learner clicks "Show Solution"
  Then the code editor is populated with the solution code
  And a message "Solution loaded into editor" appears in orange
  And the output panel is cleared so the learner can run the solution themselves
```

---

## Feature: Sandboxed Python/pandas code execution

As a learner running pandas code in the editor  
I want the code to execute against real Olympic datasets  
So that I can see actual results, learn from real data, and experiment freely.

```gherkin
Scenario: Learner runs code that returns a DataFrame
  Given the learner has typed "bios[bios['height_cm'] > 215]"
  When the learner clicks "▶ Run Code"
  Then a loading spinner appears while the code runs
  And the output panel shows a table with columns matching the bios DataFrame
  And each row represents an athlete taller than 215 cm
  And at most 20 rows are shown
  And a footer indicates the row count and "(max 20)" if capped

Scenario: Learner runs code with a print statement
  Given the learner has typed "print(bios.shape)"
  When the learner clicks "▶ Run Code"
  Then the output panel shows the text "(145500, 10)" in a monospace block
  And no table is rendered

Scenario: Learner runs code with a syntax error
  Given the learner has typed "bios[bios["
  When the learner clicks "▶ Run Code"
  Then the output panel shows a red error block
  And the error contains a Python traceback
  And the platform does not crash

Scenario: Learner presses Cmd+Enter as a keyboard shortcut to run
  Given the learner has typed valid code in the editor
  When the learner presses Cmd+Enter (Mac) or Ctrl+Enter (Windows)
  Then the code executes identically to clicking "▶ Run Code"

Scenario: Learner attempts to run code that imports a blocked module
  Given the learner has typed "import os"
  When the learner clicks "▶ Run Code"
  Then the output shows a red error: "Import 'os' is not allowed in this environment."
  And the system does NOT execute any code after the import statement
  And blocked modules include: os, subprocess, socket, shutil, pathlib, sys

Scenario: Learner's code mutates a DataFrame
  Given the learner is on lesson "String Operations" with prelude "bios = bios.copy()"
  And the learner runs code that adds a 'first_name' column to bios
  When the learner runs a second, independent execution
  Then the second execution starts with the original bios DataFrame
  And the 'first_name' column from the first run is NOT present
```

---

## Feature: Dataset availability during code execution

As a learner writing pandas code  
I want the Olympic and coffee datasets available as named variables  
So that I can use them directly without any file paths or read_csv() calls.

```gherkin
Scenario: All four datasets are available in every execution
  Given the platform backend has started
  When any code execution request is received
  Then the following variables are available in the execution namespace:
    | Variable    | Rows    | Columns |
    | coffee      | 14      | 3       |
    | bios        | 145500  | 10      |
    | noc_regions | 230     | 3       |
    | results     | 308408  | 11      |

Scenario: Learner uses results dataset without loading it
  Given the learner types "results.head()"
  When the learner runs the code
  Then a table showing the first 5 rows of the results DataFrame is displayed
  And no FileNotFoundError or NameError appears

Scenario: Large dataset operations complete in a reasonable time
  Given the learner runs "pd.merge(results, bios, on='athlete_id', how='left')"
  When the merge executes
  Then the output appears within 5 seconds
  And the result is a table with more than 300,000 rows
```

---

## Feature: Exercise grading and progression

As a learner completing a pandas exercise  
I want the platform to automatically check my answer  
So that I know whether I solved it correctly without needing to look up the answer.

```gherkin
Scenario: Learner submits a correct exercise answer
  Given the learner is on the "Boolean Filtering" lesson
  And the exercise asks to filter athletes heavier than 130 kg from the USA
  And the learner types a correct filter expression
  When the learner clicks "Submit"
  Then a green "✓ Correct! Well done." message appears
  And the lesson is marked complete in the sidebar (colored dot)
  And a "Next Lesson →" button appears

Scenario: Learner submits an incorrect exercise answer
  Given the learner is on the "Boolean Filtering" lesson
  And the learner types an expression that returns an empty DataFrame
  When the learner clicks "Submit"
  Then a red "✗ Not quite — check the column names or filter conditions." message appears
  And the lesson is NOT marked complete
  And the learner can edit the code and try again

Scenario: Grading is flexible — multiple correct expressions pass
  Given the exercise requires filtering bios for athletes over 130 kg from the USA
  When Learner A submits "bios[(bios['weight_kg']>130) & (bios['born_country']=='USA')]"
  Then the exercise is marked correct
  When Learner B submits "bios.query(\"weight_kg > 130 and born_country == 'USA'\")"
  Then the exercise is also marked correct

Scenario: Learner submits code that imports a blocked module as an exercise answer
  Given the learner types "import os; print(os.getcwd())" in the exercise editor
  When the learner clicks "Submit"
  Then the blocked import error is shown
  And the exercise is NOT marked correct

Scenario: "Next Lesson" navigates to the correct following lesson
  Given the learner has just passed the exercise for lesson 7 "Boolean Filtering"
  When the learner clicks "Next Lesson →"
  Then the platform navigates to lesson 8 "String Filtering"
  And the explanation, starter code, and exercise for lesson 8 are displayed

Scenario: Last lesson has no "Next Lesson" button
  Given the learner has passed the exercise for lesson 24 "Advanced Pivot Tables"
  When the validation result is shown
  Then no "Next Lesson →" button is displayed
```

---

## Feature: Progress tracking across sessions

As a learner who returns to the platform after closing the browser  
I want my completed lessons to still be marked as done  
So that I can resume where I left off without re-doing work I already finished.

```gherkin
Scenario: Completed lessons persist after page refresh
  Given the learner has completed lessons 1 through 6
  When the learner refreshes the browser
  Then the sidebar still shows colored dots for lessons 1 through 6
  And the progress bar shows "6/24"

Scenario: Completed lessons persist after closing and reopening the browser
  Given the learner has completed 10 lessons
  When the learner closes the browser tab completely and reopens the platform
  Then all 10 previously completed lessons remain marked in the sidebar

Scenario: Progress is stored locally with no login required
  Given the learner has never created an account
  When the learner completes a lesson
  Then the completion is saved automatically with no authentication required
  And no data is sent to any external server

Scenario: Progress bar reflects completion fraction accurately
  Given the learner has completed exactly 12 of 24 lessons
  When the learner views the sidebar header
  Then the progress bar is filled to exactly 50%
  And the label reads "12/24"
```

---

## Feature: Lesson content API

As the platform backend serving the frontend  
I want to expose lesson metadata and full lesson content via a REST API  
So that the frontend can dynamically load any lesson without a full page reload.

```gherkin
Scenario: List all lessons
  Given the backend is running and lessons are loaded
  When a GET /api/lessons request is received
  Then the response is a JSON array of 24 items
  And each item contains: id, track, order, title
  And the items are in order from lesson 1 to lesson 24
  And no explanation, starter_code, or exercise data is included in the list

Scenario: Fetch a specific lesson by ID
  Given the backend is running
  When a GET /api/lessons/boolean-filtering request is received
  Then the response contains: id, track, order, title, explanation, starter_code,
       solution_code, hints, prelude, and exercise
  And the exercise field contains: prompt, solution, and test_fn

Scenario: Request a lesson that does not exist
  Given the backend is running
  When a GET /api/lessons/nonexistent-lesson request is received
  Then the response status is 404
  And the body contains {"detail": "Lesson 'nonexistent-lesson' not found."}

Scenario: Health check confirms the service is running
  Given the backend is running
  When a GET / request is received
  Then the response contains {"status": "ok", "service": "Pandas Learning Platform"}
```

---

## Feature: Curriculum structure and progression

As an educator or platform operator  
I want the 24 lessons organized into three tracks with increasing complexity  
So that learners progress naturally from coffee-shop data to Olympic analytics.

```gherkin
Scenario: Foundations track teaches basic operations on small data
  Given the learner is working through the Foundations track
  Then all 6 lessons use only the coffee dataset (14 rows)
  And topics cover: DataFrame anatomy, file loading, .loc, .iloc, setting values, sorting
  And no merge, groupby, or pivot operations are taught

Scenario: Intermediate track introduces filtering and transformation on large data
  Given the learner is working through the Intermediate track
  Then lessons use the bios dataset (145,500 rows) and noc_regions (230 rows)
  And topics include boolean filtering, string operations, datetime, apply/lambda
  And no multi-table joins or window functions are taught

Scenario: Advanced track covers analytics patterns on the full Olympic dataset
  Given the learner is working through the Advanced track
  Then lessons use bios, noc_regions, and results (308,408 rows)
  And topics include merge, concat, null handling, groupby, pivot, window functions,
      and the PyArrow backend
  And at least one lesson requires joining three DataFrames simultaneously

Scenario: Lesson order is globally consistent across tracks
  Given all lessons in the manifest
  Then Foundations lessons are numbered 1–6
  And Intermediate lessons are numbered 7–13
  And Advanced lessons are numbered 14–24
  And no two lessons share the same order number
```

---

**Next:** See `docs/TESTING.md` for the BDD unit test plan that validates each of these behaviors.
