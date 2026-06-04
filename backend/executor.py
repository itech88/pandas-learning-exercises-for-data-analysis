"""
executor.py
Sandboxed Python/pandas code execution for student lesson code.

Each call runs student-supplied code in an isolated namespace that has
pd, np, and all pre-loaded DataFrames already injected. No file I/O
happens per request — data is shared from the module-level SHARED_DATA
dict populated at startup.
"""

import contextlib
import io
import traceback

import numpy as np
import pandas as pd

# Populated by main.py at startup: {"coffee": df, "bios": df, ...}
SHARED_DATA: dict = {}

_BLOCKED_IMPORTS = {
    "os", "subprocess", "socket", "shutil", "pathlib",
    "sys", "importlib", "builtins", "pty", "signal",
    "ctypes", "multiprocessing", "threading",
}


def _check_blocked(code: str) -> str | None:
    for mod in _BLOCKED_IMPORTS:
        if f"import {mod}" in code or f"from {mod} " in code:
            return f"Import '{mod}' is not allowed in this environment."
    return None


def _eval_last_line(namespace: dict, last_line: str):
    """
    Evaluate the last line of student code and return (result, evaled).
    Returns (None, False) if the line shouldn't be auto-displayed
    (assignments, print calls, blank lines, comments).
    """
    line = last_line.strip()
    if not line or line.startswith(("#", "print", "display", "=")):
        return None, False
    try:
        result = eval(line, namespace)  # noqa: S307
        return result, True
    except Exception:
        return None, False


def execute_code(code: str, prelude: str = "") -> dict:
    """
    Run student code in a sandboxed namespace.

    The last expression is auto-displayed like a Jupyter cell:
      - DataFrame / Series  → rendered as a table
      - Any other value     → repr() written to stdout
      - None / assignment   → no output added

    Returns:
        {
            "stdout": str,
            "table":  {"columns": [...], "data": [[...]]} | None,
            "error":  str | None,
        }
    """
    blocked = _check_blocked(code)
    if blocked:
        return {"stdout": "", "table": None, "error": blocked}

    namespace = {
        "pd": pd,
        "np": np,
        **{k: v.copy() for k, v in SHARED_DATA.items()},  # fresh copy per call
    }

    stdout_buf = io.StringIO()
    table = None
    error = None

    full_code = f"{prelude}\n{code}".strip() if prelude else code.strip()

    try:
        with contextlib.redirect_stdout(stdout_buf):
            exec(compile(full_code, "<student>", "exec"), namespace)  # noqa: S102

        last_line = code.strip().split("\n")[-1]
        result, evaled = _eval_last_line(namespace, last_line)

        if evaled:
            if isinstance(result, pd.DataFrame):
                table = result.head(20).to_dict(orient="split")
            elif isinstance(result, pd.Series):
                table = result.head(20).reset_index().to_dict(orient="split")
            elif result is not None:
                # Scalar (int, float, str, tuple, numpy scalar, etc.)
                # Mirror Jupyter: write repr to stdout so it appears as output
                stdout_buf.write(repr(result) + "\n")

    except Exception:
        error = traceback.format_exc()

    return {
        "stdout": stdout_buf.getvalue(),
        "table": table,
        "error": error,
    }


def validate_exercise(student_code: str, test_fn_str: str, prelude: str = "") -> dict:
    """
    Run student_code then evaluate test_fn_str against the result.

    test_fn_str is a lambda string like:
        "lambda result: isinstance(result, pd.DataFrame) and len(result) > 0"

    Returns {"passed": bool, "message": str}
    """
    blocked = _check_blocked(student_code)
    if blocked:
        return {"passed": False, "message": blocked}

    namespace = {
        "pd": pd,
        "np": np,
        **{k: v.copy() for k, v in SHARED_DATA.items()},
    }

    full_code = f"{prelude}\n{student_code}".strip() if prelude else student_code.strip()

    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(full_code, "<student>", "exec"), namespace)  # noqa: S102

        last_line = student_code.strip().split("\n")[-1].strip()
        try:
            result = eval(last_line, namespace)  # noqa: S307
        except Exception:
            result = None

        test_fn = eval(  # noqa: S307
            test_fn_str,
            {"pd": pd, "np": np, **{k: v.copy() for k, v in SHARED_DATA.items()}},
        )
        passed = bool(test_fn(result))
        message = "Correct! Well done." if passed else "Not quite — check the column names or filter conditions."

    except Exception:
        return {"passed": False, "message": traceback.format_exc()}

    return {"passed": passed, "message": message}
