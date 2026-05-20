import importlib.util
from pathlib import Path

from starlette.applications import Starlette
from starlette.responses import Response
from starlette.routing import Route
from starlette.testclient import TestClient


MODULE_PATH = Path(__file__).resolve().parents[1] / "src" / "api" / "middleware.py"
spec = importlib.util.spec_from_file_location("api_middleware_under_test", MODULE_PATH)
middleware_module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(middleware_module)
AuthMiddleware = middleware_module.AuthMiddleware


async def ok_endpoint(request):
    return Response("ok")


def make_client():
    app = Starlette(routes=[Route("/api/v2/workflows", ok_endpoint, methods=["GET", "POST", "OPTIONS"])])
    app.add_middleware(AuthMiddleware)
    return TestClient(app)


def test_cors_preflight_reaches_handler_without_bearer_token():
    client = make_client()

    response = client.options(
        "/api/v2/workflows",
        headers={
            "Origin": "https://app.example",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert response.text == "ok"


def test_plain_options_does_not_bypass_auth():
    response = make_client().options("/api/v2/workflows")

    assert response.status_code == 401
    assert response.text == "Unauthorized"


def test_real_api_call_still_requires_bearer_token():
    response = make_client().post("/api/v2/workflows")

    assert response.status_code == 401
    assert response.text == "Unauthorized"


def test_real_api_call_accepts_bearer_token():
    response = make_client().post(
        "/api/v2/workflows",
        headers={"Authorization": "Bearer token"},
    )

    assert response.status_code == 200
