import re
from pathlib import Path


WORKFLOW_DIR = Path(__file__).resolve().parents[1] / ".github" / "workflows"
ACTION_REF = re.compile(r"uses:\s+[^@\s]+@([^\s#]+)")
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")


def test_external_workflow_actions_are_pinned_to_full_shas():
    mutable_refs = []

    for workflow in WORKFLOW_DIR.glob("*.yml"):
        for line_number, line in enumerate(workflow.read_text().splitlines(), start=1):
            match = ACTION_REF.search(line)
            if match and not FULL_SHA.match(match.group(1)):
                mutable_refs.append(f"{workflow.name}:{line_number}:{line.strip()}")

    assert mutable_refs == []
