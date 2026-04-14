#!/usr/bin/env python3
"""Test invocation script for Claude Agent on AgentCore.

Usage:
    python scripts/invoke.py "What is 2 + 2?"
    python scripts/invoke.py --runtime-arn <ARN> "Hello!"
"""

from __future__ import annotations

import argparse
import json
import sys
from uuid import uuid4

import boto3


def main() -> None:
    parser = argparse.ArgumentParser(description="Invoke Claude Agent on AgentCore")
    parser.add_argument("prompt", help="Prompt to send to the agent")
    parser.add_argument(
        "--runtime-arn",
        default="",
        help="AgentCore runtime ARN (reads from cdk.json if omitted)",
    )
    parser.add_argument("--region", default="us-west-2", help="AWS region")
    parser.add_argument("--qualifier", default="DEFAULT", help="Runtime qualifier")
    args = parser.parse_args()

    runtime_arn = args.runtime_arn
    if not runtime_arn:
        try:
            with open("cdk.json") as f:
                ctx = json.load(f).get("context", {})
                runtime_arn = ctx.get("agentcore_runtime_arn", "")
        except FileNotFoundError:
            pass

    if not runtime_arn:
        print("ERROR: No runtime ARN provided. Pass --runtime-arn or set it in cdk.json.")
        sys.exit(1)

    client = boto3.client("bedrock-agentcore", region_name=args.region)

    session_id = f"test-{uuid4().hex}"
    payload = {
        "action": "chat",
        "userId": "test-user",
        "channel": "cli",
        "message": args.prompt,
    }

    print(f"Runtime ARN: {runtime_arn}")
    print(f"Session ID:  {session_id}")
    print(f"Prompt:      {args.prompt}")
    print("-" * 60)

    response = client.invoke_agent_runtime(
        agentRuntimeArn=runtime_arn,
        runtimeSessionId=session_id,
        payload=json.dumps(payload).encode("utf-8"),
        qualifier=args.qualifier,
    )

    result = response.get("response", "")
    if hasattr(result, "read"):
        result = result.read()
    if isinstance(result, bytes):
        result = result.decode("utf-8")

    # Parse response.
    result = result.strip()
    if result.startswith("data: "):
        result = result[6:]

    try:
        parsed = json.loads(result)
        if isinstance(parsed, dict) and "response" in parsed:
            print(parsed["response"])
        elif isinstance(parsed, str):
            print(parsed)
        else:
            print(json.dumps(parsed, indent=2, ensure_ascii=False))
    except (json.JSONDecodeError, ValueError):
        print(result)


if __name__ == "__main__":
    main()
