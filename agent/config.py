"""Environment-based configuration for the Claude Agent on AgentCore."""

from __future__ import annotations

import os


class Config:
    """Centralised configuration read from environment variables."""

    # AWS / Bedrock
    AWS_REGION: str = os.environ.get("AWS_REGION", "us-west-2")
    BEDROCK_MODEL_ID: str = os.environ.get(
        "BEDROCK_MODEL_ID", "us.anthropic.claude-sonnet-4-6-v1",
    )
    WARMUP_MODEL_ID: str = os.environ.get(
        "WARMUP_MODEL_ID", "us.anthropic.claude-haiku-4-5-20251001-v1:0",
    )

    # Claude Agent SDK
    AGENT_MAX_TURNS: int = int(os.environ.get("AGENT_MAX_TURNS", "15"))
    AGENT_ALLOWED_TOOLS: list[str] = os.environ.get(
        "AGENT_ALLOWED_TOOLS",
        "Read,Write,Edit,Bash,Grep,Glob,WebSearch,WebFetch",
    ).split(",")
    AGENT_SYSTEM_PROMPT: str = os.environ.get(
        "AGENT_SYSTEM_PROMPT",
        "You are a helpful AI assistant deployed on Amazon Bedrock AgentCore. "
        "You have access to tools for reading/writing files, running commands, "
        "searching the web, and more. Use them to help the user accomplish "
        "their tasks effectively.",
    )

    # Container
    WORKSPACE_DIR: str = os.environ.get("WORKSPACE_DIR", "/mnt/workspace")
    PORT: int = int(os.environ.get("PORT", "8080"))
