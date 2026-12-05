import ollama

from src.codegen import MODEL

EXPLAIN_PROMPT = """You are a data analyst. Answer the user's question in 1-3 plain sentences,
using ONLY the result provided. Do not invent numbers, names or columns.
If the result lists several tied items, mention all of them.
Do not mention code or pandas."""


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