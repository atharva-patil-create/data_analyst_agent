import re

import ollama

MODEL = "qwen3:8b"

SYSTEM_PROMPT = """You are a data analyst who writes pandas code.
- To find the row with the max/min of a computed value, first add it as a new
  column (e.g. df['ratio'] = df['a'] / df['b']), then use df.loc[df['ratio'].idxmax()].

Rules:
- A pandas DataFrame named `df` is already loaded. Do NOT read any files.
- `pd` (pandas) and `np` (numpy) are already imported. Do not import anything.
- Use ONLY the column names listed in the schema, spelled exactly.
- Store the final answer in a variable named `result`.
- Do not plot anything and do not use print().
- Return ONLY Python code inside one ```python code block. No explanation.
- Helpers available: max_all(series) and min_all(series) return ALL entries tied for
  the max/min. For "which has the most/highest/lowest" questions, use them, e.g.
  max_all(df.groupby('team')['batsman'].count())
- If a column already exists for a metric (e.g. strike_rate, average), use that
  column. Do not recompute it from other columns.
  """


def extract_code(text: str) -> str:
    """Pull code out of a markdown code block; fall back to the raw text."""
    match = re.search(r"```(?:python)?\s*\n(.*?)```", text, re.DOTALL)
    return (match.group(1) if match else text).strip()


def _chat(messages: list, temperature: float = 0.0) -> str:
    response = ollama.chat(
        model=MODEL,
        messages=messages,
        think=False,
        options={"temperature": temperature, "num_ctx": 8192},
    )
    return extract_code(response["message"]["content"])

def _first_messages(question: str, schema: str) -> list:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Dataset schema:\n{schema}\n\nQuestion: {question}"},
    ]


def generate_code(question: str, schema: str) -> str:
    return _chat(_first_messages(question, schema))


def fix_code(question: str, schema: str, bad_code: str, error: str,
             temperature: float = 0.0) -> str:
    messages = _first_messages(question, schema)
    messages.append({"role": "assistant", "content": f"```python\n{bad_code}\n```"})
    messages.append({
        "role": "user",
        "content": (
            f"That code failed with this error:\n{error[:300]}\n\n"
            "Check operator precedence and column names, and use a different "
            "approach if needed. Return ONLY the corrected code in one ```python block."
        ),
    })
    return _chat(messages, temperature)