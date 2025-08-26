# Lemon Discord Bot

## Location
`/Users/nigelei/discord-bot/`

## Main File
`main.py`

## Features
- Welcome system with interactive buttons
- Custom commands
- Moderation tools
- Fun commands (8ball, roll, etc.)

## Launch Agent
- Service: `com.nigelei.lemon-bot`
- Auto-starts on login
- Logs: `lemon.log`

## Commands
- `!testwelcome` - Test welcome system
- `!newtestwelcome` - Test new welcome version
- `!welcomeinfo` - Show welcome system info
- `!clearwelcomebuttons` - Clear old buttons
- `!restartwelcome` - Restart welcome system
- `!player <search>` - Look up player information from Google Sheets
- `!playersheet` - Test Google Sheets connection (Admin only)

## Management
```bash
# Check status
launchctl list | grep lemon

# Start/Stop
launchctl start com.nigelei.lemon-bot
launchctl stop com.nigelei.lemon-bot

# View logs
tail -f lemon.log
```

## Recent Features Added
- Welcome system with permanent buttons
- User-like welcome messages
- DM links to welcome posts
- Auto-restart capability
- **NEW: Google Sheets Player Lookup** - Search player database without leaving Discord 