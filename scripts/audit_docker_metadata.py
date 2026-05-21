from pathlib import Path


BUILD_ONLY_TOKENS = ("AO_BUILD_REF", "AO_DEPENDENCY_INDEX")


def main() -> int:
    dockerfile = Path("infra/Dockerfile").read_text()
    final_stage = dockerfile.split("FROM python:3.11-slim AS runtime", 1)[1]
    leaked_tokens = [token for token in BUILD_ONLY_TOKENS if token in final_stage]
    if leaked_tokens:
        raise SystemExit(
            "build-only Docker args leaked into runtime stage: "
            + ", ".join(leaked_tokens)
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
