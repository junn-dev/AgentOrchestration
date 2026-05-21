# syntax=docker/dockerfile:1.7

FROM python:3.11-slim AS wheels

WORKDIR /build
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

COPY pyproject.toml README.md ./
COPY src ./src

# This is the only stage allowed to resolve packages from external indexes.
RUN python -m pip wheel --wheel-dir /wheels .

FROM python:3.11-slim AS runtime

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

COPY --from=wheels /wheels /wheels

# The final packaging stage installs only local artifacts with networking disabled.
RUN --network=none python -m pip install --no-index --find-links=/wheels agent-orchestrator \
    && rm -rf /wheels

RUN useradd --create-home --shell /usr/sbin/nologin ao
USER ao

EXPOSE 8000
CMD ["uvicorn", "src.api.server:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]

