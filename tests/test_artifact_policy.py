from src.orchestrator.artifact_policy import ArtifactRetentionPolicy
from src.orchestrator.workflow import StepStatus, WorkflowManager, WorkflowStep


def test_workflow_rejects_duplicate_artifact_retention_policy_before_run():
    manager = WorkflowManager()
    workflow = manager.create_workflow("cleanup")
    workflow.add_step(WorkflowStep("should-not-run", lambda: "ran"))
    workflow.add_artifact_retention_policy(
        ArtifactRetentionPolicy("trace-log", 7, "daily")
    )
    workflow.add_artifact_retention_policy(
        ArtifactRetentionPolicy("trace-log", 14, "weekly")
    )

    assert not manager.execute_workflow(workflow.id)
    assert workflow.status == StepStatus.FAILED
    assert workflow.steps[0].status == StepStatus.PENDING
    assert manager.artifact_policy_validator.audit_records() == [
        {
            "decision": "rejected",
            "artifact_name": "trace-log",
            "reason": "duplicate artifact retention policy",
        }
    ]


def test_workflow_rejects_policy_violating_retention_days():
    manager = WorkflowManager()
    workflow = manager.create_workflow("cleanup")
    workflow.add_step(WorkflowStep("should-not-run", lambda: "ran"))
    workflow.add_artifact_retention_policy(
        ArtifactRetentionPolicy("trace-log", 365, "daily")
    )

    assert not manager.execute_workflow(workflow.id)
    assert workflow.status == StepStatus.FAILED
    assert workflow.steps[0].status == StepStatus.PENDING


def test_workflow_accepts_valid_artifact_retention_policy():
    manager = WorkflowManager()
    workflow = manager.create_workflow("cleanup")
    workflow.add_step(WorkflowStep("cleanup", lambda: "ok"))
    workflow.add_artifact_retention_policy(
        ArtifactRetentionPolicy("trace-log", 7, "daily")
    )

    assert manager.execute_workflow(workflow.id)
    assert workflow.status == StepStatus.COMPLETED
    assert workflow.steps[0].status == StepStatus.COMPLETED
