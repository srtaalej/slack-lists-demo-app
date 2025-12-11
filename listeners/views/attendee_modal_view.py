"""
Handles the attendee registration modal submission.

When a user submits the registration form, this handler:
1. Extracts the form values
2. Creates a new item in the Slack List
3. Checks if capacity has been reached
4. Sends a confirmation message to the user
"""
import time
from logging import Logger

from slack_bolt import Ack
from slack_sdk import WebClient


def attendee_modal_view_callback(view, ack: Ack, body: dict, client: WebClient, logger: Logger, app):
    """
    Process the attendee registration form submission.
    
    Args:
        view: The modal view submission data
        ack: Acknowledge function
        body: The full request body
        client: Slack WebClient instance
        logger: Logger instance
        app: The Bolt app instance (contains list_id and column_map)
    """
    try:
        ack()

        # Extract values from the modal submission
        provided_values = view["state"]["values"]
        
        attendee_name = provided_values["name_block"]["name_input"]["value"]
        tshirt_size = provided_values["tshirt_block"]["tshirt_select"]["selected_option"]["value"]
        dietary_restrictions = provided_values["dietary_block"]["dietary_input"].get("value") or "None"

        # Get the list configuration from the app object
        list_id = app.list_id
        column_map = app.column_map
        max_attendees = getattr(app, 'max_attendees', 8)

        logger.info(f"Processing registration for: {attendee_name}")

        # Create the item in the Slack List
        item_response = client.slackLists_items_create(
            list_id=list_id,
            initial_fields=[
                {
                    "column_id": column_map["attendee_name"],
                    "rich_text": [
                        {
                            "type": "rich_text",
                            "elements": [
                                {
                                    "type": "rich_text_section",
                                    "elements": [
                                        {
                                            "type": "text",
                                            "text": attendee_name
                                        }
                                    ]
                                }
                            ]
                        }
                    ]
                },
                {
                    "column_id": column_map["tshirt_size"],
                    "select": {
                        "value": tshirt_size
                    }
                },
                {
                    "column_id": column_map["dietary_restrictions"],
                    "rich_text": [
                        {
                            "type": "rich_text",
                            "elements": [
                                {
                                    "type": "rich_text_section",
                                    "elements": [
                                        {
                                            "type": "text",
                                            "text": dietary_restrictions
                                        }
                                    ]
                                }
                            ]
                        }
                    ]
                }
            ]
        )

        logger.info(f"✅ Added attendee: {attendee_name}")

        # Check the current number of items in the list
        items_list_response = client.slackLists_items_list(
            list_id=list_id,
            limit=100,
            archived=False
        )

        total_items = len(items_list_response.get('items', []))
        logger.info(f"📊 Total attendees: {total_items}/{max_attendees}")

        # Build confirmation message
        user_id = body["user"]["id"]
        confirmation_blocks = [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"✅ *You're registered!*\n\nSuccessfully added *{attendee_name}* to the Team Offsite Attendees list."
                }
            },
            {
                "type": "section",
                "fields": [
                    {"type": "mrkdwn", "text": f"*T-Shirt Size:*\n{tshirt_size.upper()}"},
                    {"type": "mrkdwn", "text": f"*Dietary Restrictions:*\n{dietary_restrictions}"}
                ]
            },
            {
                "type": "context",
                "elements": [
                    {"type": "mrkdwn", "text": f"📊 Attendees registered: {total_items}/{max_attendees}"}
                ]
            }
        ]

        # If we've reached capacity, handle the RSVP closure
        if total_items >= max_attendees:
            logger.info(f"🎉 List has reached capacity ({max_attendees} attendees)")

            # Download the list for records
            download_start_response = client.slackLists_download_start(
                list_id=list_id,
                include_archived=False
            )
            job_id = download_start_response['job_id']
            logger.info(f"📥 Download initiated: job_id={job_id}")

            # Poll for the download URL (the export job is async)
            download_url = None
            max_attempts = 10
            for attempt in range(max_attempts):
                download_get_response = client.slackLists_download_get(
                    list_id=list_id,
                    job_id=job_id
                )
                logger.info(f"📥 Download poll attempt {attempt + 1}: {download_get_response}")
                
                download_url = download_get_response.get('download_url')
                if download_url:
                    logger.info(f"📥 Download ready: {download_url}")
                    break
                
                # Wait before next poll attempt
                time.sleep(1)

            # Update the list to indicate RSVP is closed
            client.slackLists_update(
                list_id=list_id,
                name="Team Offsite Attendees - RSVP CLOSED",
                description_blocks=[
                    {
                        "type": "rich_text",
                        "elements": [
                            {
                                "type": "rich_text_section",
                                "elements": [
                                    {
                                        "type": "text",
                                        "text": f"🎉 RSVP is now closed! We've reached our capacity of {max_attendees} attendees for the team offsite event."
                                    }
                                ]
                            }
                        ]
                    }
                ],
                todo_mode=False
            )
            logger.info("📝 Updated list to show RSVP CLOSED")

            # Send the download URL to the list owner (if configured)
            list_owner_id = getattr(app, 'list_owner_id', None)
            if download_url and list_owner_id:
                client.chat_postMessage(
                    channel=list_owner_id,
                    text=f"📥 The Team Offsite Attendees list is now full! Download the attendee list here: {download_url}",
                    blocks=[
                        {
                            "type": "header",
                            "text": {
                                "type": "plain_text",
                                "text": "📥 Attendee List Ready for Download",
                                "emoji": True
                            }
                        },
                        {
                            "type": "section",
                            "text": {
                                "type": "mrkdwn",
                                "text": f"The *Team Offsite Attendees* list has reached capacity ({max_attendees} attendees).\n\nYour attendee list export is ready!"
                            }
                        },
                        {
                            "type": "actions",
                            "elements": [
                                {
                                    "type": "button",
                                    "text": {
                                        "type": "plain_text",
                                        "text": "📥 Download Attendee List",
                                        "emoji": True
                                    },
                                    "url": download_url,
                                    "style": "primary"
                                }
                            ]
                        },
                        {
                            "type": "context",
                            "elements": [
                                {
                                    "type": "mrkdwn",
                                    "text": f"List ID: `{list_id}` • {max_attendees} attendees registered"
                                }
                            ]
                        }
                    ]
                )
                logger.info(f"📨 Sent download URL to list owner: {list_owner_id}")
            else:
                logger.warning("⚠️ No download URL received from API")

            # Add capacity reached message
            confirmation_blocks.append({
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": f"🎉 *You got the last spot!* The event has reached its capacity of {max_attendees} attendees. RSVP is now closed."
                }
            })

        # Send confirmation message to the user
        client.chat_postMessage(
            channel=user_id,
            text=f"You have succesfully been added to the Team Offsite Attendees list!",
            blocks=confirmation_blocks
        )

    except Exception as e:
        logger.error(f"Error processing attendee submission: {e}")
        
        # Try to notify the user of the error
        try:
            user_id = body["user"]["id"]
            client.chat_postMessage(
                channel=user_id,
                text=f"❌ Sorry, there was an error processing your registration. Please try again or contact an administrator."
            )
        except:
            pass
