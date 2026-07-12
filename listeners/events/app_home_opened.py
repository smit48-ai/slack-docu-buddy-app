import os
from logging import Logger
from urllib.parse import urljoin

from slack_bolt import BoltContext
from slack_sdk import WebClient

from listeners.views.app_home_builder import build_app_home_view


def handle_app_home_opened(client: WebClient, context: BoltContext, logger: Logger):
    """Publish the App Home view when a user opens the app's Home tab."""
    try:
        logger.info("App opened client: %s", client)
        
        user_id = context.user_id
        install_url = None
        is_connected = False
        is_atlassian_connected = bool(
            os.environ.get("ATLASSIAN_MCP_TOKEN")
        )
        logger.info("User is not connected to Slack MCP; providing install link")
        logger.info(f"SLACK_REDIRECT_URI: {os.environ.get('SLACK_REDIRECT_URI')}")
        logger.info(f"SLACK_CLIENT_ID: {os.environ.get('SLACK_CLIENT_ID')}")
        if os.environ.get("SLACK_CLIENT_ID"):
            if context.user_token:
                is_connected = True
            else:
                redirect_uri = os.environ.get("SLACK_REDIRECT_URI", "")
                install_url = urljoin(redirect_uri, "/slack/install")

        view = build_app_home_view(
            install_url=install_url,
            is_connected=is_connected,
            is_atlassian_connected=is_atlassian_connected,
        )
        client.views_publish(user_id=user_id, view=view)
    except Exception as e:
        logger.exception(f"Failed to publish App Home: {e}")
