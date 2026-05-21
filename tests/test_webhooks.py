import pytest

from src.orchestrator.webhooks import (
    WebhookDeliveryRejected,
    WebhookDeliveryService,
    WebhookEndpoint,
)


def test_valid_delivery_filters_internal_run_metadata():
    service = WebhookDeliveryService()
    endpoint = WebhookEndpoint(
        endpoint_id="endpoint-1",
        workspace_id="workspace-1",
        url="https://example.com/webhook",
    )

    record = service.prepare_delivery(
        endpoint,
        {
            "event_id": "event-1",
            "workspace_id": "workspace-1",
            "status": "completed",
            "internal_metadata": {"queue": "priority"},
            "_worker_state": "running",
            "run": {"worker_pid": 123, "public_id": "run-1"},
        },
    )

    assert record.payload == {
        "event_id": "event-1",
        "workspace_id": "workspace-1",
        "status": "completed",
        "run": {"public_id": "run-1"},
    }
    assert service.has_delivered(record.idempotency_key)


def test_rejects_disabled_endpoint_before_delivery_record():
    service = WebhookDeliveryService()
    endpoint = WebhookEndpoint(
        endpoint_id="endpoint-1",
        workspace_id="workspace-1",
        url="https://example.com/webhook",
        enabled=False,
    )

    with pytest.raises(WebhookDeliveryRejected, match="disabled"):
        service.prepare_delivery(endpoint, {"workspace_id": "workspace-1"})


def test_rejects_cross_workspace_endpoint():
    service = WebhookDeliveryService()
    endpoint = WebhookEndpoint(
        endpoint_id="endpoint-1",
        workspace_id="workspace-1",
        url="https://example.com/webhook",
    )

    with pytest.raises(WebhookDeliveryRejected, match="workspace mismatch"):
        service.prepare_delivery(endpoint, {"workspace_id": "workspace-2"})


def test_retry_idempotency_changes_after_secret_rotation():
    service = WebhookDeliveryService()
    event = {"event_id": "event-1", "workspace_id": "workspace-1"}
    endpoint_v1 = WebhookEndpoint(
        endpoint_id="endpoint-1",
        workspace_id="workspace-1",
        url="https://example.com/webhook",
        secret_version="v1",
    )
    endpoint_v2 = WebhookEndpoint(
        endpoint_id="endpoint-1",
        workspace_id="workspace-1",
        url="https://example.com/webhook",
        secret_version="v2",
    )

    first = service.prepare_delivery(endpoint_v1, event)
    retry = service.prepare_delivery(endpoint_v1, event)
    rotated = service.prepare_delivery(endpoint_v2, event)

    assert retry.idempotency_key == first.idempotency_key
    assert rotated.idempotency_key != first.idempotency_key
