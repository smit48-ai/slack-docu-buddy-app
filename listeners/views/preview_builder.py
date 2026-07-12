from slack_sdk.models.blocks import Block


def build_preview_blocks(preview_title: str, preview_content: str, summary: str, source_channels: list[str]) -> list[Block]:
    """Build Slack blocks for a Confluence preview with approval actions."""
    return [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*{preview_title}*\n\n{preview_content}\n\n*Summary:* {summary}\n\n*Sources:* {', '.join(source_channels)}",
            },
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Approve"},
                    "style": "primary",
                    "action_id": "approve_doc_update",
                    "value": "approve",
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Reject"},
                    "style": "danger",
                    "action_id": "reject_doc_update",
                    "value": "reject",
                },
            ],
        },
    ]
