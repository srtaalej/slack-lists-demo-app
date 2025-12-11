"""
Slack event listeners for the Lists Demo app.

This module registers all event handlers with the Bolt app:
- commands: Handles the /add-attendee slash command
- events: Handles app_home_opened events
- views: Handles modal view submissions
"""
from listeners import commands
from listeners import events
from listeners import views


def register_listeners(app):
    """Register all event listeners with the Bolt app."""
    commands.register(app)
    events.register(app)
    views.register(app)
