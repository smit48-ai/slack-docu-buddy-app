from logging import Logger

from slack_bolt import Ack, BoltContext
from slack_sdk import WebClient

from agent import AgentDeps, run_agent
from thread_context import doc_preview_store

# TODO: Consider updating conversation history based on approval or ejection and urls reponse and all sotrng the decision in the doc store
def handle_doc_approval(
    ack: Ack,
    body: dict,
    client: WebClient,
    context: BoltContext,
    logger: Logger,
):
    """Handle approve/reject actions for a Confluence draft preview."""
    ack()

    try:
        action_value = body["actions"][0]["value"]
        channel_id = body["channel"]["id"]
        message_ts = body["message"]["ts"]
        preview = doc_preview_store.get_pending_preview(channel_id, message_ts)

        if not preview:
            client.chat_postEphemeral(
                channel=channel_id,
                user=context.user_id,
                thread_ts=message_ts,
                text="This preview is no longer available for review.",
            )
            return

        if action_value == "approve":
            deps = AgentDeps(
                client=client,
                user_id=context.user_id,
                channel_id=channel_id,
                thread_ts=message_ts,
                message_ts=message_ts,
                user_token=getattr(context, "user_token", None),
            )
            update_prompt = (
                "The user approved a Confluence draft preview. "
                "Use the Atlassian/Confluence MCP tools to update the appropriate Confluence page "
                "with the approved content. "
                f"Preview title: {preview['preview_title']}\n"
                f"Summary: {preview['summary']}\n"
                f"Content:\n{preview['preview_content']}\n"
                f"Sources: {', '.join(preview.get('source_channels', []))}"
            )
            result = run_agent(update_prompt, deps)
            client.chat_postEphemeral(
                channel=channel_id,
                user=context.user_id,
                thread_ts=message_ts,
                text=f"Approval received. Confluence update attempt: {result.final_output}",
            )
        else:
            client.chat_postEphemeral(
                channel=channel_id,
                user=context.user_id,
                thread_ts=message_ts,
                text="The preview was rejected. No Confluence update was made.",
            )

        doc_preview_store.clear_pending_preview(channel_id, message_ts)
        logger.debug("Doc approval action handled: %s", action_value)
    except Exception as e:
        logger.exception(f"Failed to handle doc approval action: {e}")
