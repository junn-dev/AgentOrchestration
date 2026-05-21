import pytest

from src.orchestrator.data_lake import (
    DataClassificationRegistry,
    DataLakeIngestionPipeline,
    DataLakeManifest,
    DataLakePolicyError,
)


def test_data_lake_write_requires_purpose_owner_class_and_destination():
    pipeline = DataLakeIngestionPipeline(
        DataClassificationRegistry({"analytics.tasks": {"operational_task"}})
    )

    with pytest.raises(DataLakePolicyError, match="purpose"):
        pipeline.write(
            {"task_id": "task-1"},
            DataLakeManifest(
                purpose="",
                data_class="operational_task",
                owner="ops",
                destination="analytics.tasks",
            ),
        )

    assert pipeline.count() == 0


def test_data_lake_write_blocks_unapproved_destination_policy():
    pipeline = DataLakeIngestionPipeline(
        DataClassificationRegistry({"analytics.metrics": {"aggregate_metric"}})
    )

    with pytest.raises(DataLakePolicyError, match="does not allow data class"):
        pipeline.write(
            {"task_id": "task-1", "assignee": "agent-1"},
            DataLakeManifest(
                purpose="runtime reporting",
                data_class="operational_task",
                owner="ops",
                destination="analytics.metrics",
            ),
        )

    assert pipeline.count() == 0


def test_audit_report_lists_writes_by_purpose_and_owner():
    pipeline = DataLakeIngestionPipeline(
        DataClassificationRegistry({"analytics.tasks": {"operational_task"}})
    )

    pipeline.write(
        {"task_id": "task-1"},
        DataLakeManifest(
            purpose="runtime reporting",
            data_class="operational_task",
            owner="ops",
            destination="analytics.tasks",
        ),
    )

    report = pipeline.audit_report()
    assert report == [
        {
            "purpose": "runtime reporting",
            "owner": "ops",
            "data_class": "operational_task",
            "destination": "analytics.tasks",
            "written_at": report[0]["written_at"],
        }
    ]
