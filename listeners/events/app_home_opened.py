"""
Handles the app_home_opened event to display the App Home tab.

The App Home provides an overview of the Slack Lists demo app
and instructions for using the /add-attendee command.
"""
from logging import Logger

from slack_sdk import WebClient


def app_home_opened_callback(client: WebClient, event: dict, logger: Logger):
    """
    Publishes the App Home view when a user opens the app's Home tab.
    
    Args:
        client: Slack WebClient instance
        event: The app_home_opened event payload
        logger: Logger instance
    """
    # Only handle the Home tab (not Messages tab)
    if event["tab"] != "home":
        return
    
    try:
        client.views_publish(
            user_id=event["user"],
            view={
                "type": "home",
                "blocks": [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": "🎫 Team Offsite Planner",
                            "emoji": True
                        }
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "Welcome to the *Slack Lists Demo*! This app showcases the Slack Lists API by managing attendee registration for team events."
                        }
                    },
                    {
                        "type": "divider"
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "*How to Register*\n\nUse the `/add-attendee` command in any channel to open the registration form. You'll be asked for:\n\n• Your name\n• T-shirt size preference\n• Any dietary restrictions"
                        }
                    },
                    {
                        "type": "divider"
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "*What This Demo Shows*"
                        }
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "• 📋 *Creating Lists* - Programmatically create structured lists with custom schemas\n• ➕ *Adding Items* - Insert new records with various field types (text, select dropdowns)\n• 📊 *Querying Lists* - Retrieve and count items in a list\n• 📥 *Exporting Data* - Download list contents for reporting\n• ✏️ *Updating Lists* - Modify list properties and descriptions"
                        }
                    },
                    {
                        "type": "divider"
                    },
                    {
                        "type": "context",
                        "elements": [
                            {
                                "type": "mrkdwn",
                                "text": "📚 *Learn more:* <https://api.slack.com/lists|Slack Lists API Documentation>"
                            }
                        ]
                    },
                    {
                        "type": "context",
                        "elements": [
                            {
                                "type": "mrkdwn",
                                "text": "💻 *Demo:* Slack Lists API Showcase"
                            }
                        ]
                    }
                ]
            }
        )
    except Exception as e:
        logger.error(f"Error publishing home tab: {e}")
