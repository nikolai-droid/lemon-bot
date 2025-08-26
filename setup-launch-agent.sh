#!/bin/bash

echo "🍋 Setting up Lemon Bot as a launch agent..."

# Copy plist file to user's LaunchAgents directory
cp lemon-bot.plist ~/Library/LaunchAgents/

# Load the launch agent
launchctl load ~/Library/LaunchAgents/lemon-bot.plist

echo "✅ Lemon Bot launch agent installed!"
echo "The bot will now start automatically when you log in."
echo ""
echo "To manage the bot:"
echo "  Start:   launchctl start com.nigelei.lemon-bot"
echo "  Stop:    launchctl stop com.nigelei.lemon-bot"
echo "  Status:  launchctl list | grep lemon"
echo "  Uninstall: launchctl unload ~/Library/LaunchAgents/lemon-bot.plist"
echo ""
echo "Logs will be saved to: /Users/nigelei/discord-bot/lemon.log" 