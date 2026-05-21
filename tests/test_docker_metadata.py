from pathlib import Path


def test_build_only_args_are_not_declared_in_runtime_stage():
    dockerfile = Path("infra/Dockerfile").read_text()
    runtime_stage = dockerfile.split("FROM python:3.11-slim AS runtime", 1)[1]

    assert "ARG AO_BUILD_REF" not in runtime_stage
    assert "ARG AO_DEPENDENCY_INDEX" not in runtime_stage
    assert "AO_BUILD_REF" not in runtime_stage
    assert "AO_DEPENDENCY_INDEX" not in runtime_stage


def test_runtime_labels_are_approved_non_sensitive_metadata():
    dockerfile = Path("infra/Dockerfile").read_text()
    runtime_stage = dockerfile.split("FROM python:3.11-slim AS runtime", 1)[1]

    assert "org.opencontainers.image.title" in runtime_stage
    assert "org.opencontainers.image.description" in runtime_stage
    assert "org.opencontainers.image.revision" not in runtime_stage
    assert "org.opencontainers.image.source" not in runtime_stage
