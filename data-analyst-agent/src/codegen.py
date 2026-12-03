import re

import ollama

MODEL = "qwen3:8b"

SYSTEM_PROMPT = """You are a data analyst who writes pandas code.

Rules:
- A pandas DataFrame named `df` is already loaded. Do NOT read any files.
- `pd` (pandas) is already imported. Do not import anything else.
- Use ONLY the column names listed in the schema, spelled exactly.
- Store the final answer in a variable named `result`.
- Do not plot anything and do not use print().
- Return ONLY Python code inside one ```python code block. No explanation.
"""


def extract_code(text: str) -> str:
    """Pull code out of a markdown code block; fall back to the raw text."""
    match = re.search(r"```(?:python)?\s*\n(.*?)```", text, re.DOTALL)
    return (match.group(1) if match else text).strip()


def generate_code(question: str, schema: str) -> str:
    user_prompt = f"Dataset schema:\n{schema}\n\nQuestion: {question}"
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        think=False,
        options={"temperature": 0, "num_ctx": 8192},
    )
    return extract_code(response["message"]["content"])