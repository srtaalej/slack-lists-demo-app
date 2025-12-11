"""
Slack Lists Demo: Team Offsite Planner

This demo app showcases the Slack Lists API by creating an event
attendee registration system. When started, it creates a new list
and allows users to register via the /add-attendee slash command.

Required environment variables:
    SLACK_BOT_TOKEN - Bot User OAuth Token (xoxb-...)
    SLACK_APP_TOKEN - App-Level Token (xapp-...)

Optional environment variables:
    LIST_OWNER_ID - Slack User ID to grant list write access (e.g., U09G4FG3TRN)
"""
import os
import logging

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from listeners import register_listeners

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize the Bolt app
app = App(token=os.environ.get("SLACK_BOT_TOKEN"))

# Register all event listeners
register_listeners(app)


def create_attendee_list(client):
    """
    Creates the Team Offsite Attendees list with a predefined schema.
    
    The list includes columns for:
    - Attendee Name (primary column, text)
    - T-Shirt Size (dropdown with size options)
    - Dietary Restrictions (text field)
    
    Returns:
        tuple: (list_id, column_map) where column_map maps column keys to IDs
    """
    logger.info("Creating Team Offsite Attendees list...")
    
    response = client.slackLists_create(
        name="Team Offsite Attendees",
        description_blocks=[{
            "type": "rich_text",
            "elements": [{
                "type": "rich_text_section",
                "elements": [{
                    "type": "text",
                    "text": "Track team members attending the offsite event. Use /add-attendee to register!"
                }]
            }]
        }],
        schema=[
            {
                "key": "attendee_name",
                "name": "Name",
                "type": "text",
                "is_primary_column": True
            },
            {
                "key": "tshirt_size",
                "name": "T-Shirt Size",
                "type": "select",
                "options": {
                    "choices": [
                        {"value": "xs", "label": "XS", "color": "blue"},
                        {"value": "s", "label": "S", "color": "blue"},
                        {"value": "m", "label": "M", "color": "green"},
                        {"value": "l", "label": "L", "color": "green"},
                        {"value": "xl", "label": "XL", "color": "orange"},
                        {"value": "xxl", "label": "XXL", "color": "orange"}
                    ]
                }
            },
            {
                "key": "dietary_restrictions",
                "name": "Dietary Restrictions",
                "type": "text"
            }
        ]
    )
    
    list_id = response['list_id']
    column_map = {
        col['key']: col['id']
        for col in response['list_metadata']['schema']
    }
    
    logger.info(f"✅ Created list with ID: {list_id}")
    logger.info(f"📋 Column mappings: {column_map}")
    
    return list_id, column_map


if __name__ == "__main__":
    # Create the attendee list when the app starts
    list_id, column_map = create_attendee_list(app.client)
    
    # Store list_id and column mappings for use by listeners
    app.list_id = list_id
    app.column_map = column_map
    
    # Grant write access to the user who starts the app (if LIST_OWNER_ID is set)
    list_owner_id = os.environ.get("LIST_OWNER_ID")
    if list_owner_id:
        list_access = app.client.slackLists_access_set(
            list_id=app.list_id,
            access_level="write",
            user_ids=[list_owner_id],
        )
        logger.info(f"👥 Granted list write access to user: {list_owner_id}")
        app.list_owner_id = list_owner_id
    else:
        logger.warning("⚠️  No LIST_OWNER_ID set - skipping list access grant")
        app.list_owner_id = None
    
    # Configuration
    MAX_ATTENDEES = 8  # Maximum capacity for the event
    app.max_attendees = MAX_ATTENDEES
    
    logger.info(f"🚀 Starting Slack Lists Demo (max attendees: {MAX_ATTENDEES})")
    logger.info("💡 Use /add-attendee in Slack to register for the event")
    
    # Start the Socket Mode handler
    SocketModeHandler(app, os.environ.get("SLACK_APP_TOKEN")).start()
