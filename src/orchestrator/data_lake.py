"""Governed data lake ingestion primitives."""

import time
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Set


class DataLakePolicyError(ValueError):
    pass


@dataclass(frozen=True)
class DataLakeManifest:
    purpose: str
    data_class: str
    owner: str
    destination: str


@dataclass(frozen=True)
class DataLakeWriteRecord:
    manifest: DataLakeManifest
    payload: Dict[str, Any]
    written_at: float


class DataClassificationRegistry:
    def __init__(self, destination_policies: Dict[str, Iterable[str]]):
        self._destination_policies: Dict[str, Set[str]] = {
            destination: set(data_classes)
            for destination, data_classes in destination_policies.items()
        }

    def is_allowed(self, destination: str, data_class: str) -> bool:
        return data_class in self._destination_policies.get(destination, set())


class DataLakeIngestionPipeline:
    def __init__(self, registry: DataClassificationRegistry):
        self.registry = registry
        self._records: List[DataLakeWriteRecord] = []

    def write(
        self,
        payload: Dict[str, Any],
        manifest: DataLakeManifest,
    ) -> DataLakeWriteRecord:
        self._validate_manifest(manifest)
        if not self.registry.is_allowed(manifest.destination, manifest.data_class):
            raise DataLakePolicyError(
                "destination policy does not allow data class "
                f"{manifest.data_class!r} for {manifest.destination!r}"
            )

        record = DataLakeWriteRecord(
            manifest=manifest,
            payload=payload,
            written_at=time.time(),
        )
        self._records.append(record)
        return record

    def audit_report(self) -> List[Dict[str, Any]]:
        return [
            {
                "purpose": record.manifest.purpose,
                "owner": record.manifest.owner,
                "data_class": record.manifest.data_class,
                "destination": record.manifest.destination,
                "written_at": record.written_at,
            }
            for record in self._records
        ]

    def count(self) -> int:
        return len(self._records)

    def _validate_manifest(self, manifest: DataLakeManifest) -> None:
        required_fields = {
            "purpose": manifest.purpose,
            "data_class": manifest.data_class,
            "owner": manifest.owner,
            "destination": manifest.destination,
        }
        missing_fields = [
            field for field, value in required_fields.items() if not value
        ]
        if missing_fields:
            raise DataLakePolicyError(
                "data lake writes require "
                + ", ".join(sorted(missing_fields))
            )
