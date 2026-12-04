from src.agent import ask
from src.codegen import fix_code
from src.profiler import load_csv, profile_dataframe

CSV = "etc/data/batting_stats.csv"   # your IPL file

# Test A: can the model fix a known-bad piece of code?
schema = profile_dataframe(load_csv(CSV))
print("=== Fix test")
print(fix_code(
    "What are the total runs?", schema,
    "result = df['runz'].sum()", "KeyError: 'runz'",
))

# Test B: full agent on a mix of easy, harder, and impossible questions
questions = [
    "Which team has the most batsmen in this list?",
    "Who has the best runs per ball faced?",
    "How many batsmen have a strike rate above 200 and at least one fifty?",
    "What is the average salary of the batsmen?",   # column doesn't exist
]

for q in questions:
    out = ask(q, CSV)
    print(f"\n=== {q}")
    print(f"ok={out['ok']}  attempts={len(out['attempts'])}")
    print(out["code"])
    print("->", out["result"] if out["ok"] else out["error"])