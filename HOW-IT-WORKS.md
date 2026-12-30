# How It Works

This service is a lightweight Retrieval-Augmented Generation (RAG) API built with FastAPI. It answers operational questions using local markdown runbooks without requiring a vector database or a mandatory LLM.

## 1. Loading, Indexing, and Caching

* **Runbook-only indexing:** Only the markdown files inside `data/runbooks/` are loaded and chunked. Incoming user questions are never chunked.
* **Single-initialization cache:** In `app/main.py`, `get_retriever()` is decorated with `@lru_cache(maxsize=1)`. File loading, chunking, and TF-IDF vectorization run once on the first request and are reused in memory across all subsequent `POST /ask` calls.

## 2. Paragraph-Aware Chunking

Runbook documents are split using `chunk_text(text, size=500, overlap=80)`:

* **Paragraph packing:** Complete paragraphs are grouped together up to a maximum of `500` characters (`size`), rather than splitting on a score or density threshold.
* **Conditional overlap:** Adjacent chunks normally have zero overlap. The `80`-character `overlap` only applies when a single paragraph exceeds `500` characters and must be sliced across multiple chunks.

## 3. Retrieval and Ranking

* **TF-IDF vectorization:** `TfidfVectorizer(stop_words="english", ngram_range=(1, 2))` converts chunks and questions into weighted unigram and bigram vectors, filtering common English stop words and weighting rare domain terms higher than frequent ones.
* **Cosine similarity:** Queries are compared against indexed chunks via `cosine_similarity`, returning the top `k=3` hits with `score > 0`.

## 4. Abstention Rule

To prevent irrelevant answers or hallucinations, the API enforces a minimum confidence threshold (`MIN_SCORE = 0.08`):

* If `hits` is empty or the highest-scoring hit has a score below `0.08`, the API abstains (`mode="abstain"`, `sources=[]`) and responds that the answer is not present in the runbooks.

## 5. Answer Generation Modes

* **Extractive mode (default):** No external model is required. `extractive_answer` returns the top-scoring chunk directly with `mode="extractive"` and a deduplicated list of `sources` (`doc_id`, `title`, `score`).
* **Ollama mode (optional):** `ollama_answer` runs only if `OLLAMA_HOST` is configured and reachable. When active, it sends the top retrieved chunks to Ollama to synthesize a direct response (`mode="ollama"`), falling back to extractive mode if unavailable.
