"""Security stack — KMS, Secrets Manager.

Provides the encryption key and secret storage for the Claude Agent
AgentCore deployment.
"""

from __future__ import annotations

from aws_cdk import (
    RemovalPolicy,
    Stack,
    aws_kms as kms,
    aws_secretsmanager as sm,
    CfnOutput,
)
from constructs import Construct


class SecurityStack(Stack):
    """KMS CMK and Secrets Manager secrets."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        project = self.node.try_get_context("project_name") or "claude-agent"

        # ---- KMS ----------------------------------------------------------

        self.kms_key = kms.Key(
            self,
            "Key",
            alias=f"alias/{project}",
            description=f"Encryption key for {project}",
            enable_key_rotation=True,
            removal_policy=RemovalPolicy.RETAIN,
        )

        # ---- Secrets Manager (placeholders — real values set by operator) -

        secret_names = [
            "telegram-bot-token",
            "slack-bot-token",
            "slack-signing-secret",
            "discord-bot-token",
            "discord-public-key",
        ]
        self.secrets: dict[str, sm.Secret] = {}
        for name in secret_names:
            self.secrets[name] = sm.Secret(
                self,
                name.replace("-", "_").title().replace("_", ""),
                secret_name=f"{project}/{name}",
                description=f"Claude Agent AgentCore — {name}",
                encryption_key=self.kms_key,
            )

        # ---- Outputs -----------------------------------------------------

        CfnOutput(self, "KmsKeyArn", value=self.kms_key.key_arn)
