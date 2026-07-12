def extract_event_text(event: dict | None) -> str:
    """Extract a user-facing message text from a Slack event payload."""
    if not isinstance(event, dict):
        return ""

    text = event.get("text")
    if isinstance(text, str) and text.strip():
        return text

    nested_message = event.get("message")
    if isinstance(nested_message, dict):
        nested_text = nested_message.get("text")
        if isinstance(nested_text, str) and nested_text.strip():
            return nested_text

    return ""
