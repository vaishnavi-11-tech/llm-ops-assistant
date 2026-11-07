# Ops Knowledge Assistant

A small Python service that answers operational questions from local runbooks. Retrieval is TF-IDF. Every answer cites the runbook it came from. If the runbooks do not contain the answer, the service says so.

The documents are fictional Northline Telecom procedures. They are practice material, not Amdocs data. Do not paste internal SQL, account numbers, or customer records into `data/runbooks`.

## Why this shape

Product-company interviews ask you to draw the path of one request:

1. The question hits `POST /ask`.
2. The retriever embeds nothing. It turns the question into a TF-IDF vector and ranks chunks by cosine similarity.
3. If the best score is below 0.08, the service abstains.
4. Otherwise it returns the best chunk and the source title.
5. If `OLLAMA_HOST` is set and Ollama is running, a local model rewrites the answer and is still limited to those excerpts.

Swap the retriever later for embeddings. The API and the evaluation stay the same.

## Run

```powershell
cd "C:\Users\nagavaig\New folder\llm-ops-assistant"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest
python eval/run_eval.py
python -m uvicorn app.main:app --reload
```

Then:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask -ContentType "application/json" -Body '{"question":"What happens if I reuse a mass change request id?"}'
```

Optional local model, after [Ollama](https://ollama.com) is installed and `ollama pull llama3.2`:

```powershell
$env:OLLAMA_HOST = "http://127.0.0.1:11434"
$env:OLLAMA_MODEL = "llama3.2"
python -m uvicorn app.main:app --reload
```

## What to be able to say

- Chunks are about 500 characters with paragraph boundaries, because a full runbook is too coarse and a single sentence loses the rule that follows it.
- TF-IDF is the baseline. It is testable offline. Embeddings are the next step, not a requirement for the first demo.
- Abstaining is a feature. A wrong confident answer is worse than "I do not know" on a billing correction.
- `eval/run_eval.py` prints recall@1. That number is what you quote, not "the model is accurate."
- Request ids are not reused. You can connect that rule to the mass-change work you already do, without describing Amdocs internals.

## Add it to the resume only after

- `pytest` passes on your machine
- `eval/run_eval.py` prints a recall@1 you have seen
- the repo is public and the README link works
- you can explain the five steps above without reading this file
