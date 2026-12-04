# Repository Instructions

## Build, test, and lint

Run commands from the `data-analyst-agent` directory. The repository requires Python 3.10.

```powershell
# Create and activate the local environment (Windows)
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies from the repository root
python -m pip install -r ..\requirements.txt

# Compile all source and test modules
python -m compileall -q src test

# Run one test script
python test/test_profiler.py
python test/test_llm.py
python test/test_codegen.py

# Start Ollama and pull qwen3:8b before running LLM tests directly
ollama serve
ollama pull qwen3:8b

# Run tests in Docker Desktop with Ollama on a shared network
docker network create data-analyst-agent
docker run -d --name ollama --network data-analyst-agent -v ollama-models:/root/.ollama ollama/ollama
docker exec ollama ollama pull qwen3:8b
docker build -t data-analyst-agent .
docker run --rm --network data-analyst-agent -e OLLAMA_HOST=http://ollama:11434 data-analyst-agent
```

The container runs the profiler, LLM connectivity, and code-generation scripts in sequence. The LLM scripts require Ollama with `qwen3:8b`. GitHub Actions starts Ollama on the runner and runs the test image with host networking; use a shared Ollama container network for local Docker Desktop runs.

```powershell
ollama serve
ollama pull qwen3:8b
```

There is no package build, pytest suite, formatter, or linter configured. CI builds the image and runs all three scripts inside the container; a single script can also be run directly for focused validation.

## Architecture

- `src/profiler.py` is the dataset ingestion and summarization layer.
  - `load_csv(path)` reads UTF-8 CSV files, falls back to latin-1 for encoding errors, trims column names, and heuristically converts date/time-named columns to pandas datetimes.
  - `profile_dataframe(df, max_categories=8)` creates the compact text schema passed to the LLM. It reports row/column counts, dtype, ranges or means, category counts/examples, and null counts.
- `src/codegen.py` is the LLM integration and code-generation boundary.
  - `MODEL` is `qwen3:8b`, and Ollama chat is called with `temperature=0` and `num_ctx=8192`.
  - `generate_code(question, schema)` combines the profile text and question, then returns Python extracted from an optional markdown code block.
- `test/test_*.py` are executable smoke examples rather than pytest test classes. They load data relative to the `data-analyst-agent` working directory, print summaries or generated code, and require the local Ollama service for LLM/codegen tests.
- `etc/data/` contains the IPL CSV datasets used by the examples, including `batting_stats.csv`, `bowling_stats.csv`, `matches.csv`, `deliveries.csv`, and related tables.

The end-to-end flow is: load a CSV with `src.profiler.load_csv`, convert it to a text profile with `profile_dataframe`, pass that profile and a natural-language question to `src.codegen.generate_code`, then execute or inspect the returned pandas expression.

## Repository conventions

- Run scripts and imports with `data-analyst-agent` as the working directory, so paths such as `etc/data/batting_stats.csv` and imports such as `from src.profiler import ...` resolve consistently.
- When changing the generated-code contract, keep `src/codegen.SYSTEM_PROMPT` aligned with `extract_code` and the calling pattern:
  - `df` and `pd` already exist; generated code must not read files or import modules.
  - Use only the exact column names supplied in the profile.
  - Store the final answer in `result`.
  - Do not use `print()` or plotting.
  - Return a single Python code block.
- Preserve the heuristic behavior in `load_csv`/`profile_dataframe` unless a data format change is intentional: column-name trimming, UTF-8/latin-1 fallback, date conversion only when more than 90% of values parse, and compact category summaries are part of the LLM input format.
- Prefer `ollama.pull("qwen3:8b")` or the Ollama CLI for local setup; do not add a remote API or substitute model configuration into tests without updating CI and the shared `MODEL` constant.
- Keep the repository root-level `requirements.txt` as the dependency source used by both local setup and CI.
