from src.executor import run_code
from src.profiler import load_csv, profile_dataframe
from src.codegen import generate_code

CSV = "etc/data/batting_stats.csv"   # your IPL file

cases = {
    "good code": "result = df['runs'].sum()",
    "wrong column": "result = df['runz'].sum()",
    "import blocked": "import os\nresult = os.listdir('.')",
    "open blocked": "result = open('data/x.csv').read()",
    "no result var": "x = df['runs'].sum()",
    "infinite loop": "while True:\n    pass",
}

for name, code in cases.items():
    timeout = 5 if name == "infinite loop" else 30
    print(f"\n--- {name}")
    print(run_code(code, CSV, timeout=timeout))

# End-to-end: question -> LLM code -> execution
print("\n=== End to end")
question = "Which team has the highest average strike rate?"
schema = profile_dataframe(load_csv(CSV))
code = generate_code(question, schema)
print(code)
print(run_code(code, CSV))