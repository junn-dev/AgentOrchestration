import importlib.util
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient


spec = importlib.util.spec_from_file_location(
    "api_middleware",
    Path(__file__).parents[1] / "src" / "api" / "middleware.py",
)
middleware_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(middleware_module)
MultipartBoundaryMiddleware = middleware_module.MultipartBoundaryMiddleware


def test_multipart_without_boundary_is_rejected_before_body_read():
    app = FastAPI()
    app.add_middleware(MultipartBoundaryMiddleware)
    handler_called = False

    @app.post("/upload")
    async def upload(request: Request):
        nonlocal handler_called
        handler_called = True
        await request.body()
        return {"ok": True}

    response = TestClient(app).post(
        "/upload",
        content=b"--not-read",
        headers={"content-type": "multipart/form-data"},
    )

    assert response.status_code == 400
    assert response.headers["x-upload-rejected"] == "missing-boundary"
    assert not handler_called


def test_multipart_with_boundary_reaches_handler():
    app = FastAPI()
    app.add_middleware(MultipartBoundaryMiddleware)

    @app.post("/upload")
    async def upload(request: Request):
        return {"size": len(await request.body())}

    response = TestClient(app).post(
        "/upload",
        content=b"--abc\r\n\r\n--abc--\r\n",
        headers={"content-type": "multipart/form-data; boundary=abc"},
    )

    assert response.status_code == 200
    assert response.json() == {"size": len(b"--abc\r\n\r\n--abc--\r\n")}
