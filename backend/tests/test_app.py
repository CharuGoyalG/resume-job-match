import io

import pytest
from docx import Document
from fastapi.testclient import TestClient

from app import ai, main
from app.matcher import find_skills, job_skills, match

client = TestClient(main.app)

RESUME = "Technical lead. Built React and TypeScript apps with Redux. Mentored engineers."
JOB = """Requirements
React, TypeScript and Node.js
Nice to have
Docker
"""


@pytest.fixture(autouse=True)
def no_server_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)


def test_whole_words_only():
    assert "Java" not in find_skills("JavaScript developer")
    assert "SQL" not in find_skills("NoSQL only")
    assert find_skills("I express interest in the next role") == set()


def test_required_and_optional_are_separated():
    assert job_skills(JOB) == ({"React", "TypeScript", "Node.js"}, {"Docker"})


def test_score_weights_required_skills():
    result = match(RESUME, JOB)
    assert result["score"] == 57
    assert result["missing_required"] == ["Node.js"]
    assert result["missing_optional"] == ["Docker"]


def test_no_known_skills_gives_no_score():
    assert match(RESUME, "We want a kind person who enjoys gardening.")["score"] is None


def test_extracts_docx():
    document = Document()
    document.add_paragraph("React developer")
    buffer = io.BytesIO()
    document.save(buffer)
    response = client.post("/api/extract", files={"file": ("cv.docx", buffer.getvalue())})
    assert response.json() == {"text": "React developer"}


@pytest.mark.parametrize(
    ("name", "data", "status"),
    [("a.exe", b"x", 422), ("a.pdf", b"not a pdf", 422), ("a.txt", b"", 422), ("a.txt", b"x" * (3 << 20), 413)],
)
def test_rejects_bad_uploads(name, data, status):
    assert client.post("/api/extract", files={"file": (name, data)}).status_code == status


def test_works_without_a_key():
    body = client.post("/api/analyze", json={"resume": RESUME, "job": JOB}).json()
    assert body["ai"] is None and body["keywords"]["score"] == 57


def test_uses_the_model_when_a_key_is_given(monkeypatch):
    fake = ai.Analysis(score=70, summary="ok", strengths=[], gaps=[], rewrites=[], questions=[], study_plan=[])
    monkeypatch.setattr(ai, "analyse", lambda resume, job, key: fake)
    body = client.post("/api/analyze", json={"resume": RESUME, "job": JOB}, headers={"x-api-key": "k"}).json()
    assert body["ai"]["score"] == 70


def test_model_failure_keeps_the_keyword_match(monkeypatch):
    def boom(*_):
        raise RuntimeError("down")

    monkeypatch.setattr(ai, "analyse", boom)
    body = client.post("/api/analyze", json={"resume": RESUME, "job": JOB}, headers={"x-api-key": "k"}).json()
    assert body["ai_error"] and body["keywords"]["matched"]
