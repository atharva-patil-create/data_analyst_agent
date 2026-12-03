import ollama

def test_llm_response():
    response = ollama.chat(
        model="qwen3:8b",
        messages=[{"role": "user", "content": "Reply with exactly: setup works"}],
        think=False,
    )
    print(response["message"]["content"])
    
def main():
    test_llm_response()

if __name__ == "__main__":
    main()