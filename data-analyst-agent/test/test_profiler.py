from src.profiler import load_csv, profile_dataframe

df = load_csv("etc/data/batting_stats.csv")   
summary = profile_dataframe(df)

print(summary)
print(f"\nApprox tokens: {len(summary) // 4}")