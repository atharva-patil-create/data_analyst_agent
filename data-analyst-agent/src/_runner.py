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


def main():
    csv_path = sys.argv[1]
    code = sys.stdin.read()

    df = load_csv(csv_path)
    env = {
        "__builtins__": {n: getattr(builtins, n) for n in SAFE_BUILTINS},
        "df": df,
        "pd": pd,
        "np": np,
    }

    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(code, env)
    except Exception as e:
        out = {"ok": False, "result": None, "error": f"{type(e).__name__}: {e}"}
    else:
        if "result" not in env:
            out = {"ok": False, "result": None,
                   "error": "Code did not assign a variable named `result`."}
        else:
            r = env["result"]
            text = r.to_string() if isinstance(r, (pd.DataFrame, pd.Series)) else str(r)
            out = {"ok": True, "result": text, "error": None}

    print(json.dumps(out))


main()