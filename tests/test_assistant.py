from pathlib import Path

from fastapi.testclient import TestClient

from app.answer import extractive_answer
from app.chunk import build_chunks, chunk_text
from app.main import app
from app.retrieve import Retriever

ROOT = Path(__file__).resolve().parents[1]
RUNBOOKS = ROOT / "data" / "runbooks"


def test_chunk_text_keeps_short_paragraphs_together():
    text = "Alpha paragraph.\n\nBeta paragraph."
    assert chunk_text(text, size=200) == ["Alpha paragraph.\n\nBeta paragraph."]


def test_retriever_finds_duplicate_charge_runbook():
    retriever = Retriever(build_chunks(RUNBOOKS))
    hits = retriever.search("reason code for a duplicate charge", k=1)
    assert hits[0].chunk.doc_id == "duplicate-charge"
    assert hits[0].score > 0


def test_unknown_question_abstains():
    retriever = Retriever(build_chunks(RUNBOOKS))
    hits = retriever.search("what is the weather in pune tomorrow", k=3)
    answer = extractive_answer("what is the weather in pune tomorrow", hits)
    assert answer.mode == "abstain"
    assert answer.sources == []


def test_ask_endpoint_cites_a_runbook():
    client = TestClient(app)
    response = client.post("/ask", json={"question": "Why skip collections accounts?"})
    assert response.status_code == 200
    body = response.json()
    assert body["mode"] in {"extractive", "ollama"}
    assert body["sources"][0]["doc_id"] == "collections-skip"
    assert "collections" in body["answer"].lower()
