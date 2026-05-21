"""Trace runtime guards for bounded aggregation work."""

import json
from dataclasses import dataclass, field
from enum import Enum
from threading import Lock
from typing import Any, Dict, Iterable, List


class TraceOutcome(str, Enum):
    COMPLETED = "completed"
    REJECTED = "rejected"


class TraceAggregationRejected(RuntimeError):
    """Raised before trace aggregation starts when limits would be exceeded."""


@dataclass(frozen=True)
class TraceAggregationLimits:
    max_events: int = 1000
    max_bytes: int = 1024 * 1024


@dataclass
class TraceAggregationRecord:
    run_id: str
    outcome: TraceOutcome
    reason: str = ""
    event_count: int = 0
    estimated_bytes: int = 0
    events: List[Dict[str, Any]] = field(default_factory=list)


class TraceAggregationRuntime:
    def __init__(self, limits: TraceAggregationLimits = None):
        self.limits = limits or TraceAggregationLimits()
        self._records: Dict[str, TraceAggregationRecord] = {}
        self._lock = Lock()

    def aggregate(
        self,
        run_id: str,
        events: Iterable[Dict[str, Any]],
    ) -> TraceAggregationRecord:
        event_list = list(events)
        estimated_bytes = self._estimate_bytes(event_list)

        rejection_reason = self._limit_violation(event_list, estimated_bytes)
        if rejection_reason:
            record = TraceAggregationRecord(
                run_id=run_id,
                outcome=TraceOutcome.REJECTED,
                reason=rejection_reason,
                event_count=len(event_list),
                estimated_bytes=estimated_bytes,
            )
            self._persist_terminal_once(record)
            raise TraceAggregationRejected(rejection_reason)

        record = TraceAggregationRecord(
            run_id=run_id,
            outcome=TraceOutcome.COMPLETED,
            event_count=len(event_list),
            estimated_bytes=estimated_bytes,
            events=event_list,
        )
        return self._persist_terminal_once(record)

    def get_record(self, run_id: str) -> TraceAggregationRecord:
        return self._records.get(run_id)

    def _persist_terminal_once(
        self,
        record: TraceAggregationRecord,
    ) -> TraceAggregationRecord:
        with self._lock:
            existing = self._records.get(record.run_id)
            if existing:
                return existing
            self._records[record.run_id] = record
            return record

    def _limit_violation(
        self,
        events: List[Dict[str, Any]],
        estimated_bytes: int,
    ) -> str:
        if len(events) > self.limits.max_events:
            return "trace event count exceeds limit"
        if estimated_bytes > self.limits.max_bytes:
            return "trace payload size exceeds memory limit"
        return ""

    @staticmethod
    def _estimate_bytes(events: List[Dict[str, Any]]) -> int:
        return len(
            json.dumps(events, separators=(",", ":"), sort_keys=True).encode("utf-8")
        )

