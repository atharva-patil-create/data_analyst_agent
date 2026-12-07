from src.codegen import fix_code, generate_code
from src.executor import run_code
from src.profiler import load_csv, profile_dataframe
from src.answer import explain, numbers_ok
from src.chart import make_chart

def _check_result(run: dict) -> dict:
    """Treat empty / NaN results as failures so the LLM gets a chance to fix them."""
    if run["ok"]:
        text = run["result"].strip()
        if text.lower() in ("", "nan", "none") or text.startswith("Empty"):
            return {
                "ok": False,
                "result": text,
                "error": "Result is empty or NaN. Check filters, column names and data types.",
            }
    return run


def ask(question: str, csv_path: str, max_retries: int = 3) -> dict:
    schema = profile_dataframe(load_csv(csv_path))
    code = generate_code(question, schema)
    attempts = []

    for attempt in range(1, max_retries + 2):   # first try + retries
        run = _check_result(run_code(code, csv_path))
        attempts.append({"attempt": attempt, "code": code, **run})

        if run["ok"] or attempt > max_retries:
            break

        # each retry gets a little more randomness so the model can escape repeats
        code = fix_code(question, schema, code, run["error"],
                        temperature=min(0.3 * attempt, 0.9))

    last = attempts[-1]
    answer, chart = None, None
    if last["ok"]:
        answer = explain(question, last["result"])
        if not numbers_ok(question, answer, last["result"]):
            answer = f"Result: {last['result']}"   # fall back to the raw result
        chart = make_chart(last.get("table"), question)
    return {
        "question": question,
        "ok": last["ok"],
        "answer": answer,
        "chart": chart,
        "result": last["result"],
        "code": last["code"],
        "error": last["error"],
        "attempts": attempts,
    }