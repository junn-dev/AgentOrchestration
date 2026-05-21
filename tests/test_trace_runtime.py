import pytest

from src.agent.trace_runtime import (
    TraceAggregationLimits,
    TraceAggregationRejected,
    TraceAggregationRuntime,
    TraceOutcome,
)


def test_trace_aggregation_rejects_before_large_payload_is_recorded():
    runtime = TraceAggregationRuntime(TraceAggregationLimits(max_events=10, max_bytes=32))

    with pytest.raises(TraceAggregationRejected):
        runtime.aggregate("run-1", [{"message": "x" * 128}])

    record = runtime.get_record("run-1")
    assert record.outcome == TraceOutcome.REJECTED
    assert record.events == []
    assert record.reason == "trace payload size exceeds memory limit"


def test_trace_aggregation_rejects_too_many_events():
    runtime = TraceAggregationRuntime(TraceAggregationLimits(max_events=1, max_bytes=4096))

    with pytest.raises(TraceAggregationRejected):
        runtime.aggregate("run-2", [{"step": 1}, {"step": 2}])

    assert runtime.get_record("run-2").outcome == TraceOutcome.REJECTED


def test_trace_aggregation_persists_one_terminal_outcome():
    runtime = TraceAggregationRuntime(TraceAggregationLimits(max_events=10, max_bytes=4096))

    first = runtime.aggregate("run-3", [{"step": 1}])
    second = runtime.aggregate("run-3", [{"step": 2}])

    assert first is second
    assert second.outcome == TraceOutcome.COMPLETED
    assert second.events == [{"step": 1}]

