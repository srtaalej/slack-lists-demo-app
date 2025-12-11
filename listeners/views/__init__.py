"""View submission handlers for the Lists Demo app."""
from slack_bolt import App
from .attendee_modal_view import attendee_modal_view_callback


def register(app: App):
    """Register view submission handlers."""
    # Pass the app object to the callback so it can access list_id and column_map
    app.view("attendee_modal_view")(
        lambda view, ack, body, client, logger: attendee_modal_view_callback(
            view, ack, body, client, logger, app
        )
    )
