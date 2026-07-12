import json
import re


def extract_preview_payload(text: str) -> dict | None:
    """Parse a JSON preview payload from the agent response if present."""
    if not text:
        return None

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    for pattern in (r"```json\s*(\{.*?\})\s*```", r"(\{.*?\})"):
        match = re.search(pattern, text, re.S)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                continue

    return None
