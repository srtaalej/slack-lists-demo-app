# Slack Lists Demo: Team Offsite Planner 🎫

A sample Slack app demonstrating the **Slack Lists API** by building an event attendee registration system. Users can RSVP to a team offsite event, and the app automatically manages capacity limits.


![Slack Lists API](https://img.shields.io/badge/Slack-Lists%20API-4A154B?logo=slack)
![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![Bolt](https://img.shields.io/badge/Bolt%20for%20Python-1.26.0-green)

---

## What This App Does

This demo showcases the Slack Lists API by creating a **Team Offsite Attendees** list that:

1. **Creates a structured list** with custom columns (Name, T-Shirt Size, Dietary Restrictions)
2. **Allows users to register** via the `/add-attendee` slash command
3. **Tracks attendee information** with dropdowns for t-shirt sizes
4. **Manages capacity** - when the list reaches 8 attendees:
   - Downloads the list data (CSV export)
   - Updates the list title to show "RSVP FULL"
   - Modifies access permissions

### Lists API Methods Demonstrated

| Method | Description |
|--------|-------------|
| `slackLists_create` | Creates a new list with custom schema |
| `slackLists_items_create` | Adds items (attendees) to the list |
| `slackLists_items_list` | Retrieves all items from a list |
| `slackLists_update` | Updates list name and description |
| `slackLists_access_set` | Sets user access permissions |
| `slackLists_access_delete` | Removes user access |
| `slackLists_download_start` | Initiates list export |
| `slackLists_download_get` | Retrieves export data |

---

## Prerequisites

- Python 3.9 or higher
- A Slack workspace where you have permission to install apps
- [Slack CLI](https://api.slack.com/automation/cli/install) (optional, for easier development)

---

## Quick Start

### 1. Create Your Slack App

1. Go to [api.slack.com/apps](https://api.slack.com/apps) and click **Create New App**
2. Choose **From an app manifest**
3. Select your workspace
4. Paste the contents of [`manifest.json`](./manifest.json) and click **Create**
5. Click **Install to Workspace** and authorize the app

### 2. Get Your Tokens

From your app's configuration page:

1. **Bot Token**: Go to **OAuth & Permissions** → Copy the **Bot User OAuth Token**
2. **App Token**: Go to **Basic Information** → **App-Level Tokens** → Create a token with `connections:write` scope

### 3. Set Environment Variables

```bash
export SLACK_BOT_TOKEN=xoxb-your-bot-token
export SLACK_APP_TOKEN=xapp-your-app-token

# Optional: Set the list owner user ID to receive download notifications
export LIST_OWNER_ID=U09G4FG3TRN
```

**Note**: The `LIST_OWNER_ID` is optional. If set, this user will receive a DM with the attendee list download link when capacity is reached.

### 4. Run the App

```bash
# Clone this repository (or download the code)
cd slack-lists-demo

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the app
python3 app.py
```

When the app starts, it will:
- Create a new "Team Offsite Attendees" list
- Print the list ID and column mappings to the console
- Start listening for slash commands

### 5. Try It Out

1. In Slack, type `/add-attendee`
2. Fill out the registration form
3. Check your DMs for a confirmation message
4. View the list in Slack (it will appear in your sidebar under Lists)

---

## Project Structure

```
├── app.py                      # Main entry point - creates list on startup
├── manifest.json               # Slack app configuration
├── requirements.txt            # Python dependencies
└── listeners/
    ├── commands/
    │   └── lists_command.py    # Handles /add-attendee slash command
    ├── views/
    │   └── attendee_modal_view.py  # Processes the registration form
    └── events/
        └── app_home_opened.py  # App Home tab content
```

---

## Customization

### Changing the List Schema

Edit the `schema` array in `app.py` to add or modify columns:

```python
schema=[
    {
        "key": "attendee_name",
        "name": "Name",
        "type": "text",
        "is_primary_column": True
    },
    {
        "key": "department",      # Add new columns
        "name": "Department",
        "type": "text"
    }
]
```

### Changing the Capacity Limit

In `attendee_modal_view.py`, modify the threshold:

```python
if total_items >= 8:  # Change this number
```

---

## Resources

- [Slack Lists API Documentation](https://api.slack.com/lists)
- [Bolt for Python Documentation](https://slack.dev/bolt-python/)
- [Slack API Reference](https://api.slack.com/methods)

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
