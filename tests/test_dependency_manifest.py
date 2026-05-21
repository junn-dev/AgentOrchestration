from pathlib import Path

from tools.generate_dependency_manifest import build_manifest, render_manifest


def test_dependency_manifest_matches_pyproject():
    expected = render_manifest(build_manifest())
    actual = Path("dependency-manifest.json").read_text(encoding="utf-8")
    assert actual == expected
