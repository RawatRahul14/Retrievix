from unittest.mock import AsyncMock, Mock
from uuid import UUID

from fastapi import FastAPI
from fastapi.testclient import TestClient

from retrievix.agent.schemas import UserMemory
from retrievix.api.routes.v1.user import router
from retrievix.api.services.user import UserService


def test_create_user_generates_id_and_preserves_nickname():
    repository = Mock()
    repository.create_user = AsyncMock(
        side_effect=lambda user_id, nickname: UserMemory(user_id=user_id, nickname=nickname)
    )
    app = FastAPI()
    app.state.user_service = UserService(repository)
    app.include_router(router, prefix="/api/v1")
    with TestClient(app) as client:
        first = client.post("/api/v1/users", json={"nickname": "  Rahul  "})
        second = client.post("/api/v1/users", json={"nickname": "Rahul"})
        assert first.status_code == second.status_code == 201
        assert first.json()["nickname"] == "Rahul"
        assert UUID(first.json()["user_id"]).version == 4
        assert first.json()["user_id"] != second.json()["user_id"]
        assert client.post("/api/v1/users", json={"nickname": "   "}).status_code == 422
        assert client.post("/api/v1/users", json={"user_id": "rahul"}).status_code == 422
