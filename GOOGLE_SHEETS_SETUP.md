# Google Sheets Integration Setup Guide

## Overview
This feature allows you to search for player information directly from your Google Spreadsheet without leaving Discord. Perfect for quickly checking player IDs when receiving bug reports or feedback.

## New Commands Added

### `!player <search_term>`
- Search for a player by Discord name, Discord ID, or game ID
- Shows all matching player information in a nice embed
- Works for everyone (no special permissions required)

### `!playersheet`
- Test the Google Sheets connection
- Shows connection status and data count
- Admin only command

## Setup Instructions

### 1. Create Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Google Sheets API:
   - Go to "APIs & Services" > "Library"
   - Search for "Google Sheets API"
   - Click "Enable"

### 2. Create Service Account
1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "Service Account"
3. Fill in the details:
   - Name: "Lemon Bot Sheets"
   - Description: "Discord bot for player lookup"
4. Click "Create and Continue"
5. Skip the optional steps and click "Done"

### 3. Generate Credentials
1. Click on your new service account
2. Go to the "Keys" tab
3. Click "Add Key" > "Create New Key"
4. Choose "JSON" format
5. Download the JSON file and rename it to `credentials.json`
6. Place it in your bot directory (`/Users/nigelei/discord-bot/`)

### 4. Share Your Spreadsheet
1. Open your Google Spreadsheet
2. Click "Share" in the top right
3. Add your service account email (found in the JSON file) with "Editor" access
4. Copy the Spreadsheet ID from the URL:
   - URL format: `https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit`
   - Copy the part between `/d/` and `/edit`

### 5. Configure Environment Variables
Add these to your `.env` file:

```env
# Google Sheets Integration
GOOGLE_SHEETS_CREDENTIALS_FILE=credentials.json
GOOGLE_SHEETS_SPREADSHEET_ID=your_spreadsheet_id_here
GOOGLE_SHEETS_RANGE=Sheet1!A:Z
```

### 6. Install Dependencies
Run this command in your bot directory:
```bash
pip install -r requirements.txt
```

### 7. Test the Setup
1. Start your bot
2. Use the command `!playersheet` to test the connection
3. If successful, try searching for a player with `!player <name>`

## Spreadsheet Format

Your spreadsheet should have headers in the first row. The bot will search in these common field names:

- `discord_name` or `discord name`
- `discord_id` or `discord id`
- `game_id` or `game id`
- `player_id` or `player id`
- `username`
- `name`
- `id`

### Example Spreadsheet Structure:
| discord_name | discord_id | game_id | notes |
|-------------|------------|---------|-------|
| Player1     | 123456789  | GAME001 | Active |
| Player2     | 987654321  | GAME002 | Inactive |

## Usage Examples

```
!player Player1          # Search by Discord name
!player 123456789       # Search by Discord ID
!player GAME001         # Search by game ID
!player player          # Partial search (case insensitive)
```

## Troubleshooting

### "Google Sheets integration is not configured"
- Check that `credentials.json` is in the bot directory
- Verify your `.env` file has the correct variables
- Make sure you've installed the new dependencies

### "No data found"
- Check your spreadsheet ID is correct
- Verify the range (default: `Sheet1!A:Z`)
- Make sure the service account has access to the spreadsheet

### "Authentication error"
- Delete `token.pickle` if it exists
- Re-run the bot to re-authenticate
- Check your credentials.json file is valid

### "No players found"
- Check your spreadsheet has data
- Verify the search term matches your data
- Try a partial search (e.g., `!player john` instead of `!player johnsmith`)

## Security Notes

- The `credentials.json` file contains sensitive information
- Keep it secure and don't share it
- The bot only has read access to your spreadsheet
- Consider using environment variables for the credentials in production

## File Structure
```
discord-bot/
├── main.py                    # Main bot file with new commands
├── sheets_integration.py      # Google Sheets integration module
├── credentials.json           # Google API credentials (you create this)
├── requirements.txt           # Updated with Google API dependencies
├── .env                      # Your environment variables
└── GOOGLE_SHEETS_SETUP.md   # This setup guide
``` 