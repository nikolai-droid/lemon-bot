# Discord Bot with Custom Commands

A feature-rich Discord bot built with discord.py that supports custom commands, moderation tools, utility functions, and fun features.

## Features

### 🎯 Core Features
- **Custom Commands**: Create and manage custom commands on the fly
- **Moderation Tools**: Kick, ban, and clear messages
- **Utility Commands**: Server info, user info, ping, and more
- **Fun Commands**: Magic 8-ball, dice rolling, and interactive features
- **Permission System**: Role-based command access
- **Error Handling**: Comprehensive error handling and user feedback

### 📋 Available Commands

#### Custom Command Management
- `!addcommand <trigger> <response>` - Add a custom command (Admin only)
- `!removecommand <trigger>` - Remove a custom command (Admin only)
- `!listcommands` - List all custom commands

#### Utility Commands
- `!ping` - Check bot latency
- `!serverinfo` - Display server information
- `!userinfo [@user]` - Display user information
- `!clear <amount>` - Clear messages (Manage Messages permission)

#### Moderation Commands
- `!kick @user [reason]` - Kick a member (Kick Members permission)
- `!ban @user [reason]` - Ban a member (Ban Members permission)

#### Fun Commands
- `!8ball <question>` - Ask the magic 8-ball
- `!roll [dice]` - Roll dice (default: 1d6, format: NdN)

## Setup Instructions

### 1. Prerequisites
- Python 3.8 or higher
- A Discord account
- Discord Bot Token

### 2. Create a Discord Bot

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to the "Bot" section and click "Add Bot"
4. Copy the bot token (you'll need this later)
5. Under "Privileged Gateway Intents", enable:
   - Message Content Intent
   - Server Members Intent
   - Presence Intent

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Bot

1. Copy `config.env.example` to `.env`:
```bash
cp config.env.example .env
```

2. Edit `.env` with your bot configuration:
```env
DISCORD_TOKEN=your_discord_bot_token_here
DISCORD_GUILD_ID=your_guild_id_here
BOT_PREFIX=!
OWNER_ID=your_user_id_here
```

### 5. Invite the Bot to Your Server

1. Go to OAuth2 > URL Generator in the Discord Developer Portal
2. Select the following scopes:
   - `bot`
   - `applications.commands`
3. Select the required permissions:
   - Send Messages
   - Embed Links
   - Manage Messages
   - Kick Members
   - Ban Members
   - Read Message History
4. Use the generated URL to invite the bot to your server

### 6. Run the Bot

```bash
python main.py
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DISCORD_TOKEN` | Your Discord bot token | Required |
| `DISCORD_GUILD_ID` | Your server ID (optional) | None |
| `BOT_PREFIX` | Command prefix | `!` |
| `OWNER_ID` | Bot owner user ID | None |

### Custom Commands

Custom commands are stored in `custom_commands.json` and persist between bot restarts. They can be managed using the built-in commands:

- `!addcommand hello Hello there!` - Creates a custom command that responds with "Hello there!" when someone types "hello"
- `!removecommand hello` - Removes the custom command
- `!listcommands` - Shows all custom commands

## File Structure

```
discord-bot/
├── main.py                 # Main bot file
├── requirements.txt        # Python dependencies
├── config.env.example     # Example configuration
├── custom_commands.json   # Custom commands storage (auto-generated)
└── README.md             # This file
```

## Permissions

The bot requires the following Discord permissions:

- **Send Messages**: To respond to commands
- **Embed Links**: To send rich embeds
- **Manage Messages**: For the clear command
- **Kick Members**: For the kick command
- **Ban Members**: For the ban command
- **Read Message History**: For message management

## Troubleshooting

### Common Issues

1. **Bot not responding**: Check that the bot has the correct permissions and the token is valid
2. **Commands not working**: Ensure the bot has the required permissions for each command
3. **Custom commands not saving**: Check that the bot has write permissions in the directory

### Error Messages

- `❌ No Discord token found!` - Set the `DISCORD_TOKEN` environment variable
- `❌ You don't have permission to use this command!` - User lacks required permissions
- `❌ Missing required argument!` - Command was used without required parameters

## Contributing

Feel free to add new features or improve existing ones! Some ideas:

- Add more fun commands (jokes, quotes, etc.)
- Implement a welcome system
- Add logging functionality
- Create a web dashboard for bot management
- Add music playback features
- Implement auto-moderation features

## License

This project is open source and available under the MIT License. 

## Deploy to Render (24/7 hosting)

1. Push this folder to a Git repository (GitHub/GitLab/Bitbucket).
2. In Render, create a new Blueprint and point it at the repo (it will read `render.yaml`).
3. Add environment variables in the service settings:
   - `DISCORD_TOKEN` (required)
   - `BOT_PREFIX` (optional, default `!`)
   - If you use Google Sheets: `GOOGLE_APPLICATION_CREDENTIALS_JSON`, `SHEETS_SPREADSHEET_ID`, `SHEETS_RANGE`.
4. Deploy. Render will build with `pip install -r requirements.txt` and run `python main.py` as a Worker.
5. Use the Render dashboard to view logs and restarts. 