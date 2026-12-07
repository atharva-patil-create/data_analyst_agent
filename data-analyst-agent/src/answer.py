import re

import ollama

from src.codegen import MODEL

EXPLAIN_PROMPT = """You are a data analyst. Using ONLY the result provided, answer the
user's question in 1-2 plain sentences.
- Do not invent numbers, names or columns, and copy numbers exactly as given.
- If the result has several rows, summarize the key point. The full table is shown
  to the user separately, so do not list every row.
- If several items are tied, say so.
Do not mention code or pandas."""


def _numbers(text: str) -> set:
    return set(re.findall(r"\d+(?:\.\d+)?", text.replace(",", "")))


def numbers_ok(question: str, answer: str, result_text: str) -> bool:
    """True if every number in the answer comes from the result or the question."""
    allowed = _numbers(result_text) | _numbers(question)
    return _numbers(answer) <= allowed


def explain(question: str, result_text: str) -> str:
    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": EXPLAIN_PROMPT},
            {"role": "user",
             "content": f"Question: {question}\n\nResult:\n{result_text[:3000]}"},
        ],
        think=False,
        options={"temperature": 0, "num_ctx": 8192},
    )
    return response["message"]["content"].strip()