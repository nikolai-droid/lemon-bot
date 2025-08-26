#!/bin/bash

echo "🍋 Setting up Lemon Bot as a system service..."

# Copy service file to system directory
sudo cp lemon-bot.service /Library/LaunchDaemons/

# Set proper permissions
sudo chown root:wheel /Library/LaunchDaemons/lemon-bot.service
sudo chmod 644 /Library/LaunchDaemons/lemon-bot.service

# Load and enable the service
sudo launchctl load /Library/LaunchDaemons/lemon-bot.service

echo "✅ Lemon Bot service installed!"
echo "The bot will now start automatically when your computer boots."
echo ""
echo "To manage the service:"
echo "  Start:   sudo launchctl start lemon-bot"
echo "  Stop:    sudo launchctl stop lemon-bot"
echo "  Status:  sudo launchctl list | grep lemon"
echo "  Uninstall: sudo launchctl unload /Library/LaunchDaemons/lemon-bot.service" 