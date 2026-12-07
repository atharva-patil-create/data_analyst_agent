import io
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw to files, no window
import matplotlib.pyplot as plt
import pandas as pd

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "outputs"


def make_chart(table_json, title: str):
    """Bar chart from the result table. Returns the file path, or None if not chartable."""
    if not table_json:
        return None

    df = pd.read_json(io.StringIO(table_json), orient="split")
    numeric = df.select_dtypes("number").columns.tolist()
    labels = [c for c in df.columns if c not in numeric]

    if labels and numeric:
        x_col, y_col = labels[0], numeric[0]
    elif len(numeric) >= 2:
        x_col, y_col = numeric[0], numeric[1]
    else:
        return None
    if not 2 <= len(df) <= 30:
        return None

    x = df[x_col].astype(str).tolist()[::-1]   # reversed so the top row is on top
    y = df[y_col].tolist()[::-1]

    fig, ax = plt.subplots(figsize=(8, max(3, 0.4 * len(df))))
    ax.barh(x, y)
    ax.set_xlabel(str(y_col))
    ax.set_title(title[:70])
    fig.tight_layout()

    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / (re.sub(r"\W+", "_", title.lower())[:40] + ".png")
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return str(path)