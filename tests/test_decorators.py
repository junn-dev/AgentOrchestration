import asyncio

import pytest

from src.sdk.decorators import task


TIMEOUT_ERROR = "task timeout must be a positive finite number"


def test_task_decorator_accepts_positive_timeout():
    @task(timeout=2)
    async def sample_task():
        return "ok"

    assert sample_task.__task_config__["timeout"] == 2
    assert asyncio.run(sample_task()) == "ok"


@pytest.mark.parametrize(
    "timeout",
    [0, -1, -0.5, float("inf"), float("-inf"), float("nan")],
)
def test_task_decorator_rejects_non_positive_or_non_finite_timeout(timeout):
    with pytest.raises(ValueError, match=TIMEOUT_ERROR):
        task(timeout=timeout)


@pytest.mark.parametrize("timeout", [True, False, "5", None, object()])
def test_task_decorator_rejects_non_numeric_timeout(timeout):
    with pytest.raises(TypeError, match=TIMEOUT_ERROR):
        task(timeout=timeout)
