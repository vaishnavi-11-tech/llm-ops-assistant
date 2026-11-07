"""Measure whether the top retrieved runbook matches the expected document."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.chunk import build_chunks
from app.retrieve import Retriever


def main() -> None:
    retriever = Retriever(build_chunks(ROOT / "data" / "runbooks"))
    questions = json.loads((ROOT / "eval" / "questions.json").read_text(encoding="utf-8"))
    correct = 0
    for item in questions:
        hits = retriever.search(item["question"], k=1)
        got = hits[0].chunk.doc_id if hits else None
        ok = got == item["expected_doc"]
        correct += int(ok)
        mark = "ok" if ok else "miss"
        print(f"{mark:4} expected={item['expected_doc']:22} got={got}  {item['question']}")
    total = len(questions)
    print(f"\nrecall@1 = {correct}/{total} = {correct / total:.0%}")


if __name__ == "__main__":
    main()
