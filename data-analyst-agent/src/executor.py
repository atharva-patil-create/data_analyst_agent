import ast
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

BANNED_NAMES = {
    "open", "exec", "eval", "compile", "__import__", "input", "globals",
    "locals", "getattr", "setattr", "delattr", "vars", "breakpoint",
}
BANNED_ATTRS = {
    "to_csv", "to_excel", "to_pickle", "to_parquet", "to_sql",
    "to_clipboard", "to_hdf", "to_feather",
}


def check_code(code: str):
    """Return an error message if the code is not allowed, else None."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"SyntaxError: {e}"

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            return "Imports are not allowed. `pd` and `np` are already available."
        if isinstance(node, ast.Name) and node.id in BANNED_NAMES:
            return f"Use of `{node.id}` is not allowed."
        if isinstance(node, ast.Attribute):
            if node.attr.startswith("__"):
                return "Dunder attribute access is not allowed."
            if node.attr.startswith("read_") or node.attr in BANNED_ATTRS:
                return f"File access via `{node.attr}` is not allowed."
    return None


def run_code(code: str, csv_path: str, timeout: int = 30) -> dict:
    """Run code against the CSV. Returns {"ok", "result", "error"}."""
    problem = check_code(code)
    if problem:
        return {"ok": False, "result": None, "error": problem}

    try:
        proc = subprocess.run(
            [sys.executable, "-m", "src._runner", str(Path(csv_path).resolve())],
            input=code,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=PROJECT_ROOT,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "result": None, "error": f"Timed out after {timeout}s"}

    if proc.returncode != 0:
        return {"ok": False, "result": None, "error": proc.stderr[-500:]}

    try:
        return json.loads(proc.stdout.strip().splitlines()[-1])
    except (json.JSONDecodeError, IndexError):
        return {"ok": False, "result": None, "error": "Could not read executor output."}