import string
import pytest
from app.chunk import chunk_text

VARIED_250 = (string.ascii_lowercase * 10)[:250]


def test_single_short_word() -> None:
    assert chunk_text("hello", size=100, overlap=20) == ["hello"]


@pytest.mark.parametrize("text", ["", " \n\n "])
def test_empty_and_whitespace_inputs(text: str) -> None:
    assert chunk_text(text, size=100, overlap=20) == []


def test_exact_size_paragraph() -> None:
    text = (string.ascii_lowercase * 4)[:100]
    chunks = chunk_text(text, size=100, overlap=20)

    assert len(chunks) == 1
    assert chunks == [text]


def test_oversized_paragraph_chunk_lengths() -> None:
    chunks = chunk_text(VARIED_250, size=100, overlap=20)

    assert [len(c) for c in chunks] == [100, 100, 90]


def test_oversized_paragraph_overlap_matches() -> None:
    chunks = chunk_text(VARIED_250, size=100, overlap=20)

    for prev, curr in zip(chunks, chunks[1:]):
        assert prev[-20:] == curr[:20]


def test_oversized_paragraph_zero_overlap() -> None:
    chunks = chunk_text(VARIED_250, size=100, overlap=0)

    assert [len(c) for c in chunks] == [100, 100, 50]
    assert "".join(chunks) == VARIED_250


def test_two_paragraphs_exceeding_combined_size_have_no_overlap() -> None:
    para_a = "A" * 60
    para_b = "B" * 60
    text = f"{para_a}\n\n{para_b}"

    chunks = chunk_text(text, size=100, overlap=20)

    assert chunks == [para_a, para_b]
