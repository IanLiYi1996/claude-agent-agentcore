"""Claude Agent SDK integration for AgentCore.

Wraps the claude-agent-sdk ``query()`` function and provides a synchronous
interface for the contract server.
"""

from __future__ import annotations

import asyncio
import logging
import os
from typing import Any

from config import Config

logger = logging.getLogger("agentcore.agent")


class ClaudeAgentHandler:
    """Wraps the Claude Agent SDK for use inside an AgentCore container."""

    def __init__(self) -> None:
        self.ready = False
        self._init()

    def _init(self) -> None:
        """Pre-warm the Claude Code CLI binary by running a trivial query."""
        # Ensure Bedrock mode is enabled.
        os.environ.setdefault("CLAUDE_CODE_USE_BEDROCK", "1")
        os.environ.setdefault("AWS_REGION", Config.AWS_REGION)
        os.environ.setdefault(
            "ANTHROPIC_DEFAULT_SONNET_MODEL", Config.BEDROCK_MODEL_ID,
        )

        try:
            from claude_code_sdk import query, ClaudeCodeOptions

            # Quick warmup to trigger CLI initialisation.
            logger.info("Warming up Claude Agent SDK …")
            loop = asyncio.new_event_loop()
            loop.run_until_complete(self._run_query("Say hello in one word.", max_turns=1))
            loop.close()
            self.ready = True
            logger.info("Claude Agent SDK ready")
        except Exception as exc:
            logger.error("Claude Agent SDK init failed: %s", exc)
            raise

    async def _run_query(
        self,
        prompt: str,
        system_prompt: str = "",
        max_turns: int | None = None,
    ) -> str:
        """Run a single Claude Agent SDK query and collect the result."""
        from claude_code_sdk import query, ClaudeCodeOptions, Message

        options = ClaudeCodeOptions(
            allowed_tools=Config.AGENT_ALLOWED_TOOLS,
            permission_mode="bypassPermissions",
            system_prompt=system_prompt or Config.AGENT_SYSTEM_PROMPT,
            max_turns=max_turns or Config.AGENT_MAX_TURNS,
            cwd=Config.WORKSPACE_DIR,
        )

        result_parts: list[str] = []

        async for message in query(
            prompt=prompt,
            options=options,
        ):
            # Collect text from assistant messages.
            if hasattr(message, "content") and isinstance(message.content, list):
                for block in message.content:
                    if hasattr(block, "text"):
                        result_parts.append(block.text)
            elif hasattr(message, "result") and message.result:
                return message.result

        return "\n".join(result_parts) or "No response generated."

    def handle(
        self,
        prompt: str,
        system_prompt: str = "",
        max_turns: int | None = None,
    ) -> str:
        """Synchronous entry point — runs the async query in a new event loop."""
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(
                self._run_query(prompt, system_prompt, max_turns),
            )
        except Exception as exc:
            logger.error("Agent handler error: %s", exc)
            return f"Sorry, an error occurred: {exc}"
        finally:
            loop.close()
