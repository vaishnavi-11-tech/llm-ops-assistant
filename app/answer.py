"""Ground every answer in retrieved chunks. Generation is optional."""

from dataclasses import dataclass

import httpx

from app.retrieve import Hit

MIN_SCORE = 0.08
SYSTEM_RULE = (
    "Answer only from the runbook excerpts. "
    "If the excerpts do not contain the answer, say you do not know. "
    "Cite the runbook title. Do not invent account numbers, SQL, or steps."
)


@dataclass(frozen=True)
class Answer:
    text: str
    sources: list[dict]
    mode: str


def _sources(hits: list[Hit]) -> list[dict]:
    seen = set()
    sources = []
    for hit in hits:
        if hit.chunk.doc_id in seen:
            continue
        seen.add(hit.chunk.doc_id)
        sources.append(
            {
                "doc_id": hit.chunk.doc_id,
                "title": hit.chunk.title,
                "score": round(hit.score, 3),
            }
        )
    return sources


def extractive_answer(query: str, hits: list[Hit]) -> Answer:
    if not hits or hits[0].score < MIN_SCORE:
        return Answer(
            text="I do not have this in the runbooks. Ask about cycle corrections, collections skips, reruns, or failed mass-change files.",
            sources=[],
            mode="abstain",
        )
    best = hits[0].chunk
    return Answer(
        text=f"From “{best.title}”:\n\n{best.text.strip()}",
        sources=_sources(hits),
        mode="extractive",
    )


def ollama_answer(query: str, hits: list[Hit], host: str, model: str) -> Answer | None:
    """Return None when Ollama is not running, so the API still responds."""
    if not hits or hits[0].score < MIN_SCORE:
        return extractive_answer(query, hits)
    excerpts = "\n\n".join(
        f"[{hit.chunk.title}]\n{hit.chunk.text.strip()}" for hit in hits
    )
    prompt = (
        f"{SYSTEM_RULE}\n\nQuestion: {query}\n\nExcerpts:\n{excerpts}\n\nAnswer:"
    )
    try:
        response = httpx.post(
            f"{host.rstrip('/')}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=30.0,
        )
        response.raise_for_status()
        text = response.json().get("response", "").strip()
    except (httpx.HTTPError, ValueError):
        return None
    if not text:
        return None
    return Answer(text=text, sources=_sources(hits), mode="ollama")
