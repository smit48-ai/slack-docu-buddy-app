from slack_bolt import App

from .doc_approval import handle_doc_approval


def register(app: App):
    app.action("approve_doc_update")(handle_doc_approval)
    app.action("reject_doc_update")(handle_doc_approval)
