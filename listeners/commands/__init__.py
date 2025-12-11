from slack_bolt import App
from .lists_command import lists_command_callback


def register(app: App):
    app.command("/add-attendee")(lists_command_callback)
