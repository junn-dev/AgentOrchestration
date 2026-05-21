from fastapi.testclient import TestClient

from src.api.artifacts import ArtifactIngestionService
from src.api.routes import set_artifact_service
from src.api.server import create_app


def _client(service):
    set_artifact_service(service)
    return TestClient(create_app())


def test_artifact_upload_accepts_authorized_request():
    service = ArtifactIngestionService(max_body_bytes=16)
    client = _client(service)

    response = client.post(
        "/api/v2/artifacts",
        content=b"artifact",
        headers={"Authorization": "Bearer test-token", "content-type": "text/plain"},
    )

    assert response.status_code == 201
    assert response.json()["size"] == 8
    assert service.count() == 1


def test_artifact_upload_rejects_unauthorized_request_before_mutation():
    service = ArtifactIngestionService(max_body_bytes=16)
    client = _client(service)

    response = client.post("/api/v2/artifacts", content=b"artifact")

    assert response.status_code == 401
    assert service.count() == 0


def test_artifact_upload_rejects_oversized_body_before_mutation():
    service = ArtifactIngestionService(max_body_bytes=4)
    client = _client(service)

    response = client.post(
        "/api/v2/artifacts",
        content=b"artifact",
        headers={"Authorization": "Bearer test-token"},
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "artifact body exceeds maximum size"
    assert service.count() == 0


def test_artifact_upload_rejects_malformed_empty_body_before_mutation():
    service = ArtifactIngestionService(max_body_bytes=16)
    client = _client(service)

    response = client.post(
        "/api/v2/artifacts",
        content=b"",
        headers={"Authorization": "Bearer test-token"},
    )

    assert response.status_code == 400
    assert service.count() == 0

