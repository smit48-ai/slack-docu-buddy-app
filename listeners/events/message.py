from logging import Logger

from slack_bolt import BoltContext, Say, SetStatus
from slack_sdk import WebClient

from agent import AgentDeps, run_agent
from thread_context import conversation_store, doc_preview_store
from listeners.helpers.preview_payload import extract_preview_payload
from listeners.helpers.slack_event import extract_event_text
from listeners.views.preview_builder import build_preview_blocks


def handle_message(
    client: WebClient,
    context: BoltContext,
    event: dict,
    logger: Logger,
    say: Say,
    set_status: SetStatus,
):
    """Handle messages sent to the agent via DM or in threads the bot is part of."""
    # Skip message subtypes (edits, deletes, etc.) and bot messages.
    if event.get("subtype"):
        return
    if event.get("bot_id"):
        return

    is_dm = event.get("channel_type") == "im"
    is_thread_reply = event.get("thread_ts") is not None

    if not is_dm and is_thread_reply:
        # Channel thread replies are handled only if the bot is already engaged
        history = conversation_store.get_history(context.channel_id, event["thread_ts"])
        if history is None:
            return
    else:
        # Top-level channel messages are handled by app_mentioned
        return

    try:
        channel_id = context.channel_id
        text = extract_event_text(event)
        thread_ts = event.get("thread_ts") or event["ts"]

        user_id = context.user_id

        # Get conversation history
        history = conversation_store.get_history(channel_id, thread_ts)

        # Set assistant thread status with loading messages
        set_status(
            status="Thinking...",
            loading_messages=[
                "Teaching the hamsters to type faster…",
                "Untangling the internet cables…",
                "Consulting the office goldfish…",
                "Polishing up the response just for you…",
                "Convincing the AI to stop overthinking…",
            ],
        )

        if not text.strip():
            logger.info("Ignoring message event with no usable text")
            return

        # Build input for the agent
        if history:
            input_items = history + [{"role": "user", "content": text}]
        else:
            input_items = text

        # Run the agent
        deps = AgentDeps(
            client=client,
            user_id=user_id,
            channel_id=channel_id,
            thread_ts=thread_ts,
            message_ts=event["ts"],
            user_token=context.bot_token,
        )
        result = run_agent(input_items, deps)

        preview_payload = extract_preview_payload(result.final_output)

        if preview_payload:
            preview_title = preview_payload.get("preview_title", "Confluence Draft")
            preview_content = preview_payload.get("preview_content", result.final_output)
            summary = preview_payload.get("summary", "Pending review")
            source_channels = preview_payload.get("source_channels", [channel_id])

            blocks = build_preview_blocks(
                preview_title=preview_title,
                preview_content=preview_content,
                summary=summary,
                source_channels=source_channels,
            )

            response = client.chat_postMessage(
                channel=channel_id,
                thread_ts=thread_ts,
                text=f"Draft preview ready for {preview_title}",
                blocks=blocks,
            )
            preview_message_ts = response["ts"]
            doc_preview_store.set_pending_preview(
                channel_id,
                preview_message_ts,
                {
                    "preview_title": preview_title,
                    "preview_content": preview_content,
                    "summary": summary,
                    "source_channels": source_channels,
                    "thread_ts": thread_ts,
                    "request_text": text,
                },
            )
            say(
                text="A draft preview is ready for review in this thread.",
                thread_ts=thread_ts,
            )
        else:
            say(
                text="Oops! I couldn't generate a preview from that request. Please try again with a bit more context.",
                thread_ts=thread_ts,
            )

        # Store conversation history
        conversation_store.set_history(channel_id, thread_ts, result.to_input_list())

    except Exception as e:
        logger.exception(f"Failed to handle message: {e}")
        say(
            text=f":warning: Something went wrong! ({e})",
            thread_ts=event.get("thread_ts") or event.get("ts"),
        )
