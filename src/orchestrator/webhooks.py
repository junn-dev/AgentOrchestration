"""Webhook payload shaping and delivery guards."""

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Dict, Set


INTERNAL_FIELD_NAMES = {
    "internal_metadata",
    "worker_pid",
    "retry_secret",
    "traceback",
    "scheduler_token",
}


class WebhookDeliveryRejected(PermissionError):
    pass


@dataclass(frozen=True)
class WebhookEndpoint:
    endpoint_id: str
    workspace_id: str
    url: str
    enabled: bool = True
    secret_version: str = "v1"


@dataclass(frozen=True)
class WebhookDeliveryRecord:
    endpoint_id: str
    workspace_id: str
    idempotency_key: str
    payload: Dict[str, Any]


class WebhookPayloadShaper:
    def shape_public_event(self, event: Dict[str, Any]) -> Dict[str, Any]:
        return self._remove_internal_fields(event)

    def _remove_internal_fields(self, value: Any) -> Any:
        if isinstance(value, dict):
            return {
                key: self._remove_internal_fields(item)
                for key, item in value.items()
                if key not in INTERNAL_FIELD_NAMES and not key.startswith("_")
            }
        if isinstance(value, list):
            return [self._remove_internal_fields(item) for item in value]
        return value


class WebhookDeliveryService:
    def __init__(self):
        self.payload_shaper = WebhookPayloadShaper()
        self._delivered_keys: Set[str] = set()

    def prepare_delivery(
        self,
        endpoint: WebhookEndpoint,
        event: Dict[str, Any],
    ) -> WebhookDeliveryRecord:
        event_workspace_id = event.get("workspace_id")
        if not endpoint.enabled:
            raise WebhookDeliveryRejected("webhook endpoint is disabled")
        if endpoint.workspace_id != event_workspace_id:
            raise WebhookDeliveryRejected("webhook endpoint workspace mismatch")

        public_payload = self.payload_shaper.shape_public_event(event)
        idempotency_key = self._idempotency_key(endpoint, public_payload)
        self._delivered_keys.add(idempotency_key)
        return WebhookDeliveryRecord(
            endpoint_id=endpoint.endpoint_id,
            workspace_id=endpoint.workspace_id,
            idempotency_key=idempotency_key,
            payload=public_payload,
        )

    def has_delivered(self, idempotency_key: str) -> bool:
        return idempotency_key in self._delivered_keys

    def _idempotency_key(
        self,
        endpoint: WebhookEndpoint,
        payload: Dict[str, Any],
    ) -> str:
        fingerprint = json.dumps(
            {
                "endpoint_id": endpoint.endpoint_id,
                "workspace_id": endpoint.workspace_id,
                "secret_version": endpoint.secret_version,
                "payload": payload,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        return hashlib.sha256(fingerprint.encode("utf-8")).hexdigest()
