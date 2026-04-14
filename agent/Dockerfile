# --------------------------------------------------------------------------
# Claude Agent SDK on Amazon Bedrock AgentCore — Container image
# --------------------------------------------------------------------------
# Multi-stage build (ARM64 required by AgentCore):
#   Stage 1 (builder)  — install Python dependencies + Node.js
#   Stage 2 (runtime)  — minimal image with only what's needed at runtime
# --------------------------------------------------------------------------

# ---- Stage 1: builder ----------------------------------------------------
FROM --platform=linux/arm64 public.ecr.aws/docker/library/python:3.11-slim AS builder

WORKDIR /build

# System build deps.
RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc g++ make libffi-dev curl ca-certificates git \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js 20 (required for the Claude Code CLI binary).
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies into a prefix we can copy later.
COPY pyproject.toml ./
RUN pip install --no-cache-dir --prefix=/install \
        claude-code-sdk \
        anthropic \
        boto3 \
        httpx

# Pre-compile .pyc files for faster cold start.
RUN python -m compileall -q /install/lib 2>/dev/null || true


# ---- Stage 2: runtime ----------------------------------------------------
FROM --platform=linux/arm64 public.ecr.aws/docker/library/python:3.11-slim

WORKDIR /app

# Runtime system deps only.
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl ca-certificates libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

# Install Node.js 20 (runtime requirement for Claude Code CLI).
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

# Copy pre-installed Python packages from builder.
COPY --from=builder /install /usr/local

# Copy application source.
COPY config.py server.py agent_handler.py warmup_agent.py main.py /app/

# Copy entrypoint script.
COPY entrypoint.sh /app/entrypoint.sh

# Create non-root user.
RUN useradd -m -u 1000 bedrock_agentcore \
    && mkdir -p /mnt/workspace \
    && chown -R bedrock_agentcore:bedrock_agentcore /mnt/workspace /app \
    && chmod +x /app/entrypoint.sh

# Persistent volume (AgentCore session storage).
VOLUME ["/mnt/workspace"]

# AgentCore contract port.
EXPOSE 8080

# Environment defaults.
ENV CLAUDE_CODE_USE_BEDROCK=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080 \
    WORKSPACE_DIR=/mnt/workspace

USER bedrock_agentcore

ENTRYPOINT ["/app/entrypoint.sh"]
CMD ["python", "main.py"]
