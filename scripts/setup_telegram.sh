#!/usr/bin/env bash
# --------------------------------------------------------------------------
# Set up Telegram webhook for Claude Agent on AgentCore.
#
# Prerequisites:
#   1. Create a Telegram bot via @BotFather and get the bot token.
#   2. Store the token in Secrets Manager: claude-agent/telegram-bot-token
#   3. Deploy Phase 3 (router stack) to get the API Gateway URL.
#
# Usage:
#   ./scripts/setup_telegram.sh <BOT_TOKEN> <WEBHOOK_URL>
#
# Example:
#   ./scripts/setup_telegram.sh "123456:ABC-DEF" "https://xxx.execute-api.us-west-2.amazonaws.com/webhook/telegram"
# --------------------------------------------------------------------------
set -euo pipefail

BOT_TOKEN="${1:-}"
WEBHOOK_URL="${2:-}"

if [ -z "$BOT_TOKEN" ] || [ -z "$WEBHOOK_URL" ]; then
    echo "Usage: $0 <BOT_TOKEN> <WEBHOOK_URL>"
    echo ""
    echo "Example:"
    echo "  $0 '123456:ABC-DEF' 'https://xxx.execute-api.us-west-2.amazonaws.com/webhook/telegram'"
    exit 1
fi

echo "Setting Telegram webhook …"
curl -s "https://api.telegram.org/bot${BOT_TOKEN}/setWebhook?url=${WEBHOOK_URL}" | python3 -m json.tool

echo ""
echo "Verifying …"
curl -s "https://api.telegram.org/bot${BOT_TOKEN}/getWebhookInfo" | python3 -m json.tool

echo ""
echo "Done! Send a message to your bot on Telegram to test."
