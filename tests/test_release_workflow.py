from pathlib import Path


WORKFLOW_PATH = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release.yml"


def workflow_text():
    return WORKFLOW_PATH.read_text(encoding="utf-8")


def test_release_signing_concurrency_is_tag_scoped_and_non_canceling():
    workflow = workflow_text()

    assert "group: release-signing-${{ github.ref_type == 'tag'" in workflow
    assert "github.ref_name || inputs.release_tag }}" in workflow
    assert "cancel-in-progress: false" in workflow


def test_release_workflow_runs_for_tags_and_manual_dispatch():
    workflow = workflow_text()

    assert '      - "v*"' in workflow
    assert '      - "release-*"' in workflow
    assert "  workflow_dispatch:" in workflow
    assert "      release_tag:" in workflow
    assert "        required: true" in workflow


def test_release_workflow_verifies_signatures_after_signing():
    workflow = workflow_text()

    assert workflow.index("- name: Sign artifacts") < workflow.index(
        "- name: Verify signatures",
    )
    assert 'test -s "$artifact.sig"' in workflow
