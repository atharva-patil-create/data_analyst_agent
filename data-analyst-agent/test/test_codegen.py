from src.profiler import load_csv, profile_dataframe
from src.codegen import generate_code

df = load_csv("etc/data/batting_stats.csv")   # use your IPL filename here
schema = profile_dataframe(df)

questions = [
    "Who has the highest strike rate?",
    "Total runs by team, sorted from highest to lowest",
    "Which team has hit the most sixes in total?",
    "Average strike rate of batsmen with more than 300 runs",
    "Top 3 batsmen by total boundaries (fours + sixes)",
]

for q in questions:
    print(f"\n=== {q}")
    print(generate_code(q, schema))