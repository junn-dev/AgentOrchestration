FROM python:3.11-slim AS builder

ARG AO_BUILD_REF=unknown
ARG AO_DEPENDENCY_INDEX=https://pypi.org/simple

WORKDIR /build
COPY pyproject.toml README.md ./
COPY src ./src
RUN python -m pip wheel --no-cache-dir --index-url "${AO_DEPENDENCY_INDEX}" \
    --wheel-dir /wheels .

FROM python:3.11-slim AS runtime

LABEL org.opencontainers.image.title="Agent Orchestrator" \
    org.opencontainers.image.description="Enterprise Agent Orchestration Platform"

WORKDIR /app
COPY --from=builder /wheels /wheels
RUN python -m pip install --no-cache-dir --no-index --find-links=/wheels \
    agent-orchestrator && rm -rf /wheels

EXPOSE 8000
CMD ["uvicorn", "src.api.server:create_app", "--host", "0.0.0.0", "--port", "8000"]
