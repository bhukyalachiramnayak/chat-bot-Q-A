"""
Basic tests for the Construction Q&A Bot API.
Run with: pytest tests/ -v
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from main import app

client = TestClient(app)


def test_health_check():
    """Server should respond with 200 OK."""
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_list_docs_empty():
    """Docs list should return an empty list when nothing is uploaded."""
    res = client.get("/api/docs-list")
    assert res.status_code == 200
    data = res.json()
    assert "documents" in data
    assert isinstance(data["documents"], list)


def test_ask_without_docs():
    """Asking without any documents should return a helpful message, not crash."""
    res = client.post("/api/ask", json={"question": "What are the safety rules?"})
    assert res.status_code == 200
    data = res.json()
    assert "answer" in data
    # Should tell user to upload docs, not crash
    assert len(data["answer"]) > 0


def test_ask_empty_question():
    """Empty question should return 400."""
    res = client.post("/api/ask", json={"question": ""})
    assert res.status_code == 400


def test_upload_non_pdf():
    """Uploading a non-PDF should return 400."""
    res = client.post(
        "/api/upload",
        files={"file": ("test.txt", b"hello world", "text/plain")}
    )
    assert res.status_code == 400


def test_delete_nonexistent_doc():
    """Deleting a doc that doesn't exist should return 404."""
    res = client.delete("/api/docs/nonexistent_file.pdf")
    assert res.status_code == 404
