from pathlib import Path


DOCKERFILE = Path(__file__).resolve().parents[1] / "infra" / "Dockerfile"


def _runtime_stage_lines():
    lines = DOCKERFILE.read_text(encoding="utf-8").splitlines()
    runtime_index = next(
        i
        for i, line in enumerate(lines)
        if line.strip().lower().endswith(" as runtime")
    )
    return lines[runtime_index:]


def test_runtime_stage_installs_from_local_wheels_only():
    runtime_stage = "\n".join(_runtime_stage_lines())

    assert "COPY --from=wheels /wheels /wheels" in runtime_stage
    assert "python -m pip install --no-index --find-links=/wheels" in runtime_stage


def test_runtime_stage_uses_network_disabled_packaging_run():
    runtime_stage = "\n".join(_runtime_stage_lines())

    assert "RUN --network=none python -m pip install" in runtime_stage


def test_runtime_stage_does_not_fetch_external_resources():
    forbidden_commands = ("apt-get", "curl", "wget")
    runtime_stage = "\n".join(_runtime_stage_lines()).lower()

    for command in forbidden_commands:
        assert command not in runtime_stage
