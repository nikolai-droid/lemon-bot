# Discord Bot Command Reference

## 🎯 Basic Bot Commands (main.py)

### Custom Command Management
| Command | Usage | Description | Permission |
|---------|-------|-------------|------------|
| `!addcommand` | `!addcommand <trigger> <response>` | Add a custom command | Administrator |
| `!removecommand` | `!removecommand <trigger>` | Remove a custom command | Administrator |
| `!listcommands` | `!listcommands` | List all custom commands | Everyone |

### Utility Commands
| Command | Usage | Description | Permission |
|---------|-------|-------------|------------|
| `!ping` | `!ping` | Check bot latency | Everyone |
| `!serverinfo` | `!serverinfo` | Display server information | Everyone |
| `!userinfo` | `!userinfo [@user]` | Display user information | Everyone |
| `!clear` | `!clear <amount>` | Clear messages | Manage Messages |

### Moderation Commands
| Command | Usage | Description | Permission |
|---------|-------|-------------|------------|
| `!kick` | `!kick @user [reason]` | Kick a member | Kick Members |
| `!ban` | `!ban @user [reason]` | Ban a member | Ban Members |

### Fun Commands
| Command | Usage | Description | Permission |
|---------|-------|-------------|------------|
| `!8ball` | `!8ball <question>` | Ask the magic 8-ball | Everyone |
| `!roll` | `!roll [dice]` | Roll dice (default: 1d6) | Everyone |

---

## 🚀 Advanced Bot Commands (advanced_bot.py)

### All Basic Commands Plus:

### Welcome System
| Command | Usage | Description | Permission |
|---------|-------|-------------|------------|
| `!setwelcome` | `!setwelcome #channel [message]` | Set welcome message | Administrator |
| `!removewelcome` | `!removewelcome` | Remove welcome message | Administrator |

### User Statistics
| Command | Usage | Description | Permission |
|---------|-------|-------------|------------|
| `!stats` | `!stats [@user]` | Show user statistics | Everyone |

### Server Settings
| Command | Usage | Description | Permission |
|---------|-------|-------------|------------|
| `!setprefix` | `!setprefix <new_prefix>` | Change bot prefix | Administrator |

### Advanced Utility
| Command | Usage | Description | Permission |
|---------|-------|-------------|------------|
| `!serverstats` | `!serverstats` | Detailed server statistics | Everyone |
| `!poll` | `!poll <question> <option1> <option2> ...` | Create a poll | Everyone |
| `!remind` | `!remind <time> <reminder>` | Set a reminder | Everyone |

### Fun Commands
| Command | Usage | Description | Permission |
|---------|-------|-------------|------------|
| `!joke` | `!joke` | Tell a random joke | Everyone |
| `!quote` | `!quote` | Get inspirational quote | Everyone |

---

## 📝 Custom Command Variables

When creating custom commands, you can use these variables:

| Variable | Description |
|----------|-------------|
| `{user}` | Mentions the user who triggered the command |
| `{username}` | The username of the person who triggered the command |
| `{server}` | The name of the server |

### Examples:
- `!addcommand hello Hello {user}! Welcome to {server}!`
- `!addcommand bye Goodbye {username}! Come back soon!`

---

## 🎲 Dice Rolling Format

The `!roll` command accepts various dice formats:

| Format | Description | Example |
|--------|-------------|---------|
| `1d6` | Roll 1 six-sided die | `!roll 1d6` |
| `2d20` | Roll 2 twenty-sided dice | `!roll 2d20` |
| `3d8` | Roll 3 eight-sided dice | `!roll 3d8` |

---

## ⏰ Reminder Time Formats

The `!remind` command accepts various time formats:

| Format | Description | Example |
|--------|-------------|---------|
| `30s` | 30 seconds | `!remind 30s Take a break` |
| `5m` | 5 minutes | `!remind 5m Check your email` |
| `2h` | 2 hours | `!remind 2h Meeting reminder` |
| `1d` | 1 day | `!remind 1d Daily task` |

---

## 📊 Poll Creation

The `!poll` command creates interactive polls with reaction buttons:

```
!poll "What's your favorite color?" Red Blue Green Yellow
```

This creates a poll with 4 options and automatically adds reaction buttons (1️⃣, 2️⃣, 3️⃣, 4️⃣).

---

## 🔧 Setup Commands

### Initial Setup
1. Run `python setup.py` to configure your bot
2. Follow the prompts to set up your bot token
3. Invite the bot to your server using the provided instructions

### Starting the Bot
- Run `python start.py` to choose between basic and advanced versions
- Or run directly: `python main.py` or `python advanced_bot.py`

---

## 🛠️ Troubleshooting

### Common Issues

**Bot not responding:**
- Check that the bot has the correct permissions
- Verify the bot token is correct
- Ensure the bot is online

**Commands not working:**
- Check user permissions for each command
- Verify the command prefix is correct
- Look for error messages in the console

**Custom commands not saving:**
- Check file write permissions
- Ensure the bot has access to the directory

### Error Messages

| Error | Solution |
|-------|----------|
| `❌ No Discord token found!` | Set `DISCORD_TOKEN` in `.env` file |
| `❌ You don't have permission!` | User lacks required permissions |
| `❌ Missing required argument!` | Command used without required parameters |
| `❌ Invalid time format!` | Use correct format: 30s, 5m, 2h, 1d |

---

## 📁 File Structure

```
discord-bot/
├── main.py                 # Basic bot
├── advanced_bot.py         # Advanced bot with logging
├── start.py               # Bot launcher
├── setup.py               # Setup script
├── requirements.txt        # Dependencies
├── config.env.example     # Configuration template
├── custom_commands.json   # Custom commands (auto-generated)
├── welcome_messages.json  # Welcome settings (auto-generated)
├── user_stats.json        # User statistics (auto-generated)
├── server_settings.json   # Server settings (auto-generated)
├── bot.log               # Log file (advanced bot)
├── README.md             # Main documentation
└── COMMANDS.md           # This file
```

---

## 🔄 Data Persistence

The advanced bot automatically saves data every 5 minutes:
- Custom commands
- Welcome messages
- User statistics
- Server settings

Data is stored in JSON files and persists between bot restarts.

---

## 🎨 Embed Colors

The bot uses consistent embed colors:
- **Green (0x00ff00)**: Success messages, information
- **Red (0xff0000)**: Error messages, moderation actions
- **Blue (0x0000ff)**: Neutral information

---

## 📈 Features Comparison

| Feature | Basic Bot | Advanced Bot |
|---------|-----------|--------------|
| Custom Commands | ✅ | ✅ |
| Moderation | ✅ | ✅ |
| Utility Commands | ✅ | ✅ |
| Fun Commands | ✅ | ✅ |
| Welcome Messages | ❌ | ✅ |
| User Statistics | ❌ | ✅ |
| Server Settings | ❌ | ✅ |
| Polls | ❌ | ✅ |
| Reminders | ❌ | ✅ |
| Logging | ❌ | ✅ |
| Background Tasks | ❌ | ✅ |
| Data Persistence | Basic | Advanced | 