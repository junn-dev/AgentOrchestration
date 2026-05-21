"""Artifact ingestion service with fail-closed upload guards."""

import hashlib
import os
from dataclasses import dataclass
from typing import Dict, Optional


class ArtifactUploadError(ValueError):
    status_code = 400


class ArtifactBodyTooLarge(ArtifactUploadError):
    status_code = 413


class MalformedArtifactUpload(ArtifactUploadError):
    status_code = 400


@dataclass(frozen=True)
class ArtifactRecord:
    artifact_id: str
    content_type: str
    size: int


class ArtifactIngestionService:
    def __init__(self, max_body_bytes: Optional[int] = None):
        self.max_body_bytes = max_body_bytes or int(
            os.getenv("AO_MAX_ARTIFACT_BODY_BYTES", str(10 * 1024 * 1024))
        )
        self._records: Dict[str, ArtifactRecord] = {}

    def validate_content_length(self, content_length: Optional[str]) -> None:
        if content_length is None:
            raise MalformedArtifactUpload("content-length header is required")

        try:
            body_size = int(content_length)
        except ValueError as exc:
            raise MalformedArtifactUpload("content-length must be an integer") from exc

        if body_size < 1:
            raise MalformedArtifactUpload("artifact body is required")
        if body_size > self.max_body_bytes:
            raise ArtifactBodyTooLarge("artifact body exceeds maximum size")

    def ingest(self, body: bytes, content_type: str) -> ArtifactRecord:
        if not body:
            raise MalformedArtifactUpload("artifact body is required")
        if len(body) > self.max_body_bytes:
            raise ArtifactBodyTooLarge("artifact body exceeds maximum size")

        artifact_id = hashlib.sha256(body).hexdigest()
        record = ArtifactRecord(
            artifact_id=artifact_id,
            content_type=content_type or "application/octet-stream",
            size=len(body),
        )
        self._records[artifact_id] = record
        return record

    def count(self) -> int:
        return len(self._records)

