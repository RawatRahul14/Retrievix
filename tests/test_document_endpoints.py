from datetime import datetime, timezone
from io import BytesIO
from unittest.mock import AsyncMock, MagicMock, Mock
from uuid import uuid4

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from retrievix.api.routes.v1.document import router
from retrievix.api.services import document as service_module
from retrievix.api.services.document import DocumentService


@pytest.fixture
def document_app(tmp_path):
    user_id = uuid4()
    memory = Mock()
    memory.user_exists = AsyncMock(return_value=True)
    memory.get_user_document_ids = AsyncMock(return_value=[12])
    memory.link_document = AsyncMock()
    app = FastAPI()
    app.state.document_service = DocumentService(memory, tmp_path)
    app.include_router(router, prefix="/api/v1")
    return app, memory, user_id


def test_upload_and_list(document_app, monkeypatch):
    app, memory, user_id = document_app
    row = dict(document_id=12, filename="report.pdf", file_type="pdf",
               chunk_count=3, created_at=datetime.now(timezone.utc))
    monkeypatch.setattr(service_module, "ingest_document", Mock(return_value=[object()]))
    monkeypatch.setattr(service_module.documents, "store_document", AsyncMock(return_value=12))
    monkeypatch.setattr(service_module.documents, "get_documents_by_ids", AsyncMock(return_value=[row]))
    with TestClient(app) as client:
        url = f"/api/v1/users/{user_id}/documents"
        response = client.post(url, files={"file": ("report.pdf", BytesIO(b"%PDF-1.7\nexample"), "application/pdf")})
        assert response.status_code == 201
        assert response.json()["document"]["document_id"] == 12
        assert response.json()["document"]["user_id"] == str(user_id)
        memory.link_document.assert_awaited_once_with(user_id, 12)
        response = client.get(url)
        assert response.status_code == 200
        assert response.json()["documents"][0]["chunk_count"] == 3


def test_unknown_user_and_invalid_pdf(document_app):
    app, memory, user_id = document_app
    url = f"/api/v1/users/{user_id}/documents"
    with TestClient(app) as client:
        assert client.post(url, files={"file": ("bad.pdf", b"not a pdf")}).status_code == 422
        assert client.post(url, files={"file": ("bad.txt", b"text")}).status_code == 422
        memory.user_exists.return_value = False
        assert client.get(url).status_code == 404
        assert client.post(url, files={"file": ("report.pdf", b"%PDF-1.7")}).status_code == 404


def test_pdf_size_limit(document_app, monkeypatch):
    app, _, user_id = document_app
    monkeypatch.setattr(service_module, "MAX_PDF_BYTES", 10)
    with TestClient(app) as client:
        response = client.post(f"/api/v1/users/{user_id}/documents",
                               files={"file": ("report.pdf", b"%PDF-1.7\nmore data")})
    assert response.status_code == 422


def test_mapping_failure_removes_stored_document(document_app, monkeypatch, tmp_path):
    app, memory, user_id = document_app
    memory.link_document.side_effect = RuntimeError("mapping unavailable")
    memory.get_user_document_ids.return_value = []
    delete = AsyncMock()
    monkeypatch.setattr(service_module, "ingest_document", Mock(return_value=[object()]))
    monkeypatch.setattr(service_module.documents, "store_document", AsyncMock(return_value=12))
    monkeypatch.setattr(service_module.documents, "delete_document", delete)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post(f"/api/v1/users/{user_id}/documents",
                               files={"file": ("report.pdf", b"%PDF-1.7\nexample")})
    assert response.status_code == 500
    delete.assert_awaited_once_with(12)
    assert not list(tmp_path.glob("*.pdf"))


@pytest.mark.asyncio
async def test_empty_document_scope_returns_no_chunks():
    from retrievix.retrieval.retriever import retrieve_chunks

    assert await retrieve_chunks("question", document_ids=[]) == []


@pytest.mark.asyncio
async def test_retrieval_passes_document_ids_to_database(monkeypatch):
    from retrievix.retrieval import retriever

    result = Mock(fetchall=AsyncMock(return_value=[]))
    connection = Mock(execute=AsyncMock(return_value=result))
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=connection)
    context.__aexit__ = AsyncMock(return_value=False)
    monkeypatch.setattr(retriever, "pool", Mock(connection=Mock(return_value=context)))
    monkeypatch.setattr(retriever, "embed_query", Mock(return_value=[0.1]))
    assert await retriever.retrieve_chunks("question", document_ids=[12, 19]) == []
    sql, params = connection.execute.await_args.args
    assert "c.document_id = ANY" in sql
    assert params[3:5] == ([12, 19], [12, 19])
