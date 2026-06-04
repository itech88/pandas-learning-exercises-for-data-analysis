"""
tests/unit/test_executor.py
Regression suite for the sandboxed code execution engine.

Run:
    pytest tests/unit/test_executor.py -v

All tests call executor functions directly — no HTTP, no FastAPI.
SHARED_DATA is seeded in the module-level fixture so every test gets
a clean, realistic dataset without hitting the filesystem per-test.
"""

import pytest
import pandas as pd
import numpy as np

from backend import executor


# ---------------------------------------------------------------------------
# Fixture — seed SHARED_DATA once for the whole module
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True, scope="module")
def seed_shared_data():
    """Populate executor.SHARED_DATA with minimal but realistic DataFrames."""
    coffee = pd.DataFrame({
        "Day":         ["Monday", "Monday", "Monday", "Tuesday", "Tuesday", "Tuesday"],
        "Coffee Type": ["Espresso", "Latte", "Cappuccino", "Espresso", "Latte", "Cappuccino"],
        "Units Sold":  [25, 40, 35, 30, 45, 20],
    })
    bios = pd.DataFrame({
        "athlete_id":   [1, 2, 3, 4, 5],
        "name":         ["Alice Smith", "Bob Jones", "Carlos Ruiz", "Diana Lee", "Evan Park"],
        "born_country": ["USA", "GBR", "MEX", "CHN", "KOR"],
        "NOC":          ["USA", "GBR", "MEX", "CHN", "KOR"],
        "height_cm":    [170.0, 185.0, None, 160.0, 195.0],
        "weight_kg":    [65.0, 80.0, 75.0, None, 90.0],
        "born_date":    ["1990-01-01", "1985-06-15", "1992-03-22", "1988-11-30", "1995-07-04"],
    })
    noc_regions = pd.DataFrame({
        "NOC":    ["USA", "GBR", "MEX", "CHN", "KOR"],
        "region": ["United States", "Great Britain", "Mexico", "China", "South Korea"],
        "notes":  [None, None, None, None, None],
    })
    results = pd.DataFrame({
        "year":       [2020, 2020, 2016, 2016, 2012],
        "type":       ["Summer", "Summer", "Summer", "Summer", "Summer"],
        "discipline": ["Swimming", "Athletics", "Swimming", "Athletics", "Gymnastics"],
        "medal":      ["Gold", "Silver", None, "Bronze", "Gold"],
        "athlete_id": [1, 2, 3, 4, 5],
        "NOC":        ["USA", "GBR", "MEX", "CHN", "KOR"],
    })
    executor.SHARED_DATA.update({
        "coffee":      coffee,
        "bios":        bios,
        "noc_regions": noc_regions,
        "results":     results,
    })
    yield
    executor.SHARED_DATA.clear()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def run(code, prelude=""):
    return executor.execute_code(code, prelude)

def validate(code, test_fn, prelude=""):
    return executor.validate_exercise(code, test_fn, prelude)


# ===========================================================================
# SCALAR OUTPUT — regression for the .at / .iat silent-output bug
# ===========================================================================

class TestScalarOutput:
    """
    BDD: When student code's last line evaluates to a scalar,
    the value should appear in stdout (like a Jupyter cell).

    Bug: _maybe_table() returned None for non-DataFrame results,
    leaving stdout empty and the output panel blank.
    Fix: scalars now get repr() written to stdout.
    """

    def test_at_scalar_displays_in_stdout(self):
        """coffee.at[5, 'Coffee Type'] must produce visible output."""
        result = run("coffee.at[0, 'Coffee Type']")
        assert result["error"] is None
        assert result["stdout"].strip() != "", "scalar .at result must appear in stdout"
        assert result["table"] is None

    def test_iat_scalar_displays_in_stdout(self):
        """coffee.iat[2, 1] — the .at/.iat lesson exercise — must show output."""
        result = run("coffee.iat[2, 1]")
        assert result["error"] is None
        assert result["stdout"].strip() != "", "scalar .iat result must appear in stdout"
        assert "Cappuccino" in result["stdout"]

    def test_iat_numeric_scalar_displays(self):
        result = run("coffee.iat[0, 2]")
        assert result["error"] is None
        assert "25" in result["stdout"]

    def test_shape_tuple_displays_in_stdout(self):
        result = run("bios.shape")
        assert result["error"] is None
        assert "5" in result["stdout"], "shape should show row count in stdout"
        assert result["table"] is None

    def test_mean_float_displays_in_stdout(self):
        result = run("bios['height_cm'].mean()")
        assert result["error"] is None
        assert result["stdout"].strip() != ""
        assert result["table"] is None

    def test_string_literal_displays_in_stdout(self):
        result = run("'hello pandas'")
        assert result["error"] is None
        assert "hello pandas" in result["stdout"]

    def test_integer_literal_displays_in_stdout(self):
        result = run("42")
        assert result["error"] is None
        assert "42" in result["stdout"]


# ===========================================================================
# DATAFRAME AND SERIES — unchanged behaviour must still work
# ===========================================================================

class TestDataFrameOutput:
    """DataFrames must still render as tables, not fall through to stdout."""

    def test_dataframe_returns_table_not_stdout(self):
        result = run("coffee.head(3)")
        assert result["error"] is None
        assert result["table"] is not None
        assert result["stdout"] == ""

    def test_table_columns_match_dataframe(self):
        result = run("coffee")
        assert result["table"]["columns"] == ["Day", "Coffee Type", "Units Sold"]

    def test_table_capped_at_20_rows(self):
        # bios fixture has 5 rows — all 5 returned (under the 20-row cap)
        result = run("bios")
        assert len(result["table"]["data"]) == 5

    def test_series_returns_table_not_stdout(self):
        result = run("coffee['Coffee Type'].head(3)")
        assert result["error"] is None
        assert result["table"] is not None
        assert result["stdout"] == ""


# ===========================================================================
# PRINT STATEMENTS — explicit print must still write to stdout
# ===========================================================================

class TestPrintOutput:
    """print() always goes to stdout — scalar auto-display must not interfere."""

    def test_print_string_in_stdout(self):
        result = run("print('hello')")
        assert "hello" in result["stdout"]
        assert result["table"] is None

    def test_print_shape_in_stdout(self):
        result = run("print(bios.shape)")
        assert "(5, 7)" in result["stdout"]

    def test_print_does_not_produce_table(self):
        result = run("print(coffee.head())")
        assert result["table"] is None

    def test_print_then_dataframe_produces_both(self):
        """print on one line + DataFrame on last line → stdout + table."""
        result = run("print('preview:')\ncoffee.head(2)")
        assert "preview:" in result["stdout"]
        assert result["table"] is not None


# ===========================================================================
# ASSIGNMENT — assigned last lines must NOT produce auto-output
# ===========================================================================

class TestAssignmentNoOutput:
    """Assignments (x = ...) must produce no auto-display."""

    def test_assignment_no_stdout(self):
        result = run("x = 5 + 3")
        assert result["stdout"] == ""
        assert result["table"] is None
        assert result["error"] is None

    def test_dataframe_assignment_no_table(self):
        result = run("df = coffee.head()")
        assert result["table"] is None
        assert result["stdout"] == ""


# ===========================================================================
# BLOCKED IMPORTS
# ===========================================================================

class TestBlockedImports:
    @pytest.mark.parametrize("module", [
        "os", "subprocess", "socket", "shutil",
        "pathlib", "sys", "ctypes", "threading",
    ])
    def test_import_blocked(self, module):
        result = run(f"import {module}")
        assert result["error"] is not None
        assert "not allowed" in result["error"]
        assert result["stdout"] == ""
        assert result["table"] is None

    def test_from_import_blocked(self):
        result = run("from os import getcwd")
        assert result["error"] is not None
        assert "not allowed" in result["error"]

    def test_safe_import_allowed(self):
        result = run("import re; re.sub('a', 'b', 'apple')")
        assert result["error"] is None


# ===========================================================================
# MUTATION ISOLATION
# ===========================================================================

class TestMutationIsolation:
    """Each execute_code() call gets a fresh copy of SHARED_DATA."""

    def test_added_column_does_not_persist(self):
        run("bios['mutated'] = 999")
        result = run("print('mutated' in bios.columns)")
        assert "False" in result["stdout"]

    def test_dropped_column_does_not_persist(self):
        run("coffee.drop(columns=['Day'], inplace=True)")
        result = run("print('Day' in coffee.columns)")
        assert "True" in result["stdout"]

    def test_prelude_resets_state_each_call(self):
        prelude = "bios = bios.copy()"
        run("bios['extra'] = 1", prelude)
        result = run("print('extra' in bios.columns)", prelude)
        assert "False" in result["stdout"]


# ===========================================================================
# ERROR HANDLING
# ===========================================================================

class TestErrorHandling:
    def test_syntax_error_returned_not_raised(self):
        result = run("bios[bios[")
        assert result["error"] is not None
        assert "SyntaxError" in result["error"]
        assert result["table"] is None

    def test_key_error_returned_not_raised(self):
        result = run("bios['no_such_col']")
        assert result["error"] is not None
        assert "KeyError" in result["error"]

    def test_name_error_returned_not_raised(self):
        result = run("undefined_var.head()")
        assert result["error"] is not None
        assert "NameError" in result["error"]

    def test_server_does_not_crash_on_any_error(self):
        for bad_code in ["1/0", "[][99]", "None.attr", "bios[["]:
            result = run(bad_code)
            assert result["error"] is not None


# ===========================================================================
# EXERCISE VALIDATOR
# ===========================================================================

class TestValidateExercise:
    def test_passing_dataframe_exercise(self):
        result = validate(
            "bios[bios['born_country'] == 'USA']",
            "lambda result: isinstance(result, pd.DataFrame) and len(result) > 0",
        )
        assert result["passed"] is True
        assert "Correct" in result["message"]

    def test_failing_exercise_empty_dataframe(self):
        result = validate(
            "bios[bios['born_country'] == 'NOWHERE']",
            "lambda result: isinstance(result, pd.DataFrame) and len(result) > 0",
        )
        assert result["passed"] is False

    def test_scalar_exercise_passes(self):
        """Regression: .iat exercise test_fn checks isinstance(result, str)."""
        result = validate(
            "coffee.iat[2, 1]",
            "lambda result: isinstance(result, str) and result != ''",
        )
        assert result["passed"] is True

    def test_scalar_exercise_correct_value(self):
        result = validate(
            "coffee.iat[2, 1]",
            "lambda result: result == 'Cappuccino'",
        )
        assert result["passed"] is True

    def test_blocked_import_fails_exercise(self):
        result = validate(
            "import os",
            "lambda result: True",
        )
        assert result["passed"] is False
        assert "not allowed" in result["message"]

    def test_always_true_test_fn_passes_any_code(self):
        result = validate(
            "print('anything')",
            "lambda result: True",
        )
        assert result["passed"] is True

    def test_test_fn_can_reference_dataset_variable(self):
        """
        Regression: validate_exercise evalled test_fn with only {pd, np},
        so any test_fn referencing 'coffee', 'bios', etc. raised NameError.
        Fix: SHARED_DATA copies are now injected into the test_fn eval namespace.
        """
        result = validate(
            "coffee.sort_values('Units Sold', ascending=False)",
            "lambda result: isinstance(result, __import__('pandas').DataFrame) and len(result) == len(coffee)",
        )
        assert result["passed"] is True, (
            f"test_fn referencing 'coffee' must not raise NameError — got: {result['message']}"
        )

    def test_test_fn_references_bios(self):
        """Same regression check using bios — ensures all datasets are in test_fn scope."""
        result = validate(
            "bios[bios['born_country'] == 'USA']",
            "lambda result: len(result) < len(bios)",
        )
        assert result["passed"] is True

    def test_test_fn_name_error_reported_as_failure(self):
        """A test_fn referencing a truly undefined variable fails gracefully."""
        result = validate(
            "coffee.head()",
            "lambda result: len(result) == len(not_a_real_var)",
        )
        assert result["passed"] is False
