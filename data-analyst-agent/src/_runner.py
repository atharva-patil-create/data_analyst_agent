import builtins
import contextlib
import io
import json
import sys

import numpy as np
import pandas as pd

from src.profiler import load_csv

SAFE_BUILTINS = [
    "abs", "all", "any", "bool", "dict", "enumerate", "filter", "float",
    "int", "isinstance", "len", "list", "map", "max", "min", "print",
    "range", "reversed", "round", "set", "sorted", "str", "sum", "tuple", "zip",
]

def max_all(s):
    """All entries tied for the maximum."""
    return s[s == s.max()]


def min_all(s):
    """All entries tied for the minimum."""
    return s[s == s.min()]

def main():
    csv_path = sys.argv[1]
    code = sys.stdin.read()

    df = load_csv(csv_path)
    env = {
        "__builtins__": {n: getattr(builtins, n) for n in SAFE_BUILTINS},
        "df": df,
        "pd": pd,
        "np": np,
        "max_all": max_all,
        "min_all": min_all,
    }

    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(code, env)
    except Exception as e:
        out = {"ok": False, "result": None, "error": f"{type(e).__name__}: {e}"}
    else:
        if "result" not in env:
            out = {"ok": False, "result": None, "table": None,
                   "error": "Code did not assign a variable named `result`."}
        else:
            r = env["result"]
            is_table = isinstance(r, (pd.DataFrame, pd.Series))
            text = r.to_string() if is_table else str(r)

            table = None
            if is_table:
                if isinstance(r, pd.Series) or not isinstance(r.index, pd.RangeIndex):
                    tdf = r.reset_index()
                else:
                    tdf = r
                table = tdf.head(50).to_json(orient="split", date_format="iso")

            out = {"ok": True, "result": text, "error": None, "table": table}
    print(json.dumps(out))


main()