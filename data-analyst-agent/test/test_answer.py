from src.agent import ask

CSV = "etc/data/batting_stats.csv"

questions = [
    "Total runs by team, sorted from highest to lowest",
    "Who has the highest strike rate?",
    "Which team has the most batsmen in this list?",
    "Top 5 batsmen by sixes",
]

for q in questions:
    out = ask(q, CSV)
    print(f"\n=== {q}")
    print(f"ok={out['ok']}  attempts={len(out['attempts'])}  chart={out['chart']}")
    print("Code:  ", out["code"])
    print("Result:", out["result"] if out["ok"] else out["error"])
    print("Answer:", out["answer"])