"""
Handles the /add-attendee slash command.

Opens a modal form for users to register as an attendee
for the team offsite event.
"""
from slack_bolt import Ack, Respond
from slack_sdk import WebClient
from logging import Logger


def lists_command_callback(body: dict, ack: Ack, client: WebClient, command, respond: Respond, logger: Logger):
    """
    Opens the attendee registration modal when /add-attendee is invoked.
    
    Args:
        body: The command request body (contains trigger_id)
        ack: Acknowledge function
        client: Slack WebClient instance
        command: The command data
        respond: Respond function for ephemeral messages
        logger: Logger instance
    """
    try:
        ack()

        client.views_open(
            trigger_id=body["trigger_id"],
            view={
                "type": "modal",
                "callback_id": "attendee_modal_view",
                "title": {"type": "plain_text", "text": "Event Registration"},
                "blocks": [
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "Register for the *Team Offsite Event*! Fill out the form below to add yourself to the attendee list."
                        }
                    },
                    {
                        "type": "divider"
                    },
                    {
                        "type": "input",
                        "block_id": "name_block",
                        "label": {
                            "type": "plain_text",
                            "text": "Your Name",
                        },
                        "element": {
                            "type": "plain_text_input",
                            "action_id": "name_input",
                            "placeholder": {
                                "type": "plain_text",
                                "text": "Enter your full name"
                            }
                        },
                    },
                    {
                        "type": "input",
                        "block_id": "tshirt_block",
                        "label": {
                            "type": "plain_text",
                            "text": "T-Shirt Size",
                        },
                        "element": {
                            "type": "static_select",
                            "action_id": "tshirt_select",
                            "placeholder": {
                                "type": "plain_text",
                                "text": "Select your size"
                            },
                            "options": [
                                {"text": {"type": "plain_text", "text": "XS - Extra Small"}, "value": "xs"},
                                {"text": {"type": "plain_text", "text": "S - Small"}, "value": "s"},
                                {"text": {"type": "plain_text", "text": "M - Medium"}, "value": "m"},
                                {"text": {"type": "plain_text", "text": "L - Large"}, "value": "l"},
                                {"text": {"type": "plain_text", "text": "XL - Extra Large"}, "value": "xl"},
                                {"text": {"type": "plain_text", "text": "XXL - Double Extra Large"}, "value": "xxl"},
                            ]
                        },
                    },
                    {
                        "type": "input",
                        "block_id": "dietary_block",
                        "label": {
                            "type": "plain_text",
                            "text": "Dietary Restrictions",
                        },
                        "element": {
                            "type": "plain_text_input",
                            "action_id": "dietary_input",
                            "placeholder": {
                                "type": "plain_text",
                                "text": "e.g., Vegetarian, Vegan, Gluten-free, Nut allergy, None"
                            },
                            "multiline": False,
                        },
                        "optional": True
                    },
                ],
                "submit": {"type": "plain_text", "text": "Register"},
            }
        )
        
        logger.info(f"Opened registration modal for user {body['user_id']}")
        
    except Exception as e:
        logger.error(f"Error opening registration modal: {e}")
        respond(
            text="❌ Sorry, there was an error opening the registration form. Please try again.",
            response_type="ephemeral"
        )
