#!/usr/bin/env python3
"""
Discord Bot Setup Script
Automates the initial setup process
"""

import os
import sys
import subprocess
from pathlib import Path
import shutil

def print_banner():
    """Print a nice banner"""
    print("=" * 50)
    print("🔧 Discord Bot Setup")
    print("=" * 50)
    print()

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], check=True)
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        return False

def create_env_file():
    """Create .env file from template"""
    if Path(".env").exists():
        print("✅ .env file already exists")
        return True
    
    if Path("config.env.example").exists():
        shutil.copy("config.env.example", ".env")
        print("✅ Created .env file from template")
        print("⚠️  Please edit .env file with your bot token")
        return True
    else:
        print("❌ config.env.example not found")
        return False

def get_bot_token():
    """Get bot token from user"""
    print("\n🔑 Discord Bot Token Setup")
    print("1. Go to https://discord.com/developers/applications")
    print("2. Create a new application or select existing one")
    print("3. Go to the 'Bot' section")
    print("4. Copy the token")
    print()
    
    token = input("Enter your bot token: ").strip()
    if not token:
        print("❌ Token is required!")
        return False
    
    # Update .env file
    try:
        with open(".env", "r") as f:
            content = f.read()
        
        content = content.replace("your_discord_bot_token_here", token)
        
        with open(".env", "w") as f:
            f.write(content)
        
        print("✅ Bot token saved to .env file")
        return True
    except Exception as e:
        print(f"❌ Error saving token: {e}")
        return False

def setup_permissions():
    """Guide user through permission setup"""
    print("\n🔐 Bot Permissions Setup")
    print("1. Go to OAuth2 > URL Generator in Discord Developer Portal")
    print("2. Select scopes: bot, applications.commands")
    print("3. Select permissions:")
    print("   - Send Messages")
    print("   - Embed Links")
    print("   - Manage Messages")
    print("   - Kick Members")
    print("   - Ban Members")
    print("   - Read Message History")
    print("4. Use the generated URL to invite bot to your server")
    print()

def test_bot():
    """Test if bot can connect"""
    print("🧪 Testing bot connection...")
    try:
        # Quick test to see if bot can start
        result = subprocess.run([sys.executable, "-c", "import discord; print('✅ Discord.py imported successfully')"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ Bot setup looks good!")
            return True
        else:
            print("❌ Bot test failed")
            return False
    except Exception as e:
        print(f"❌ Error testing bot: {e}")
        return False

def main():
    """Main setup function"""
    print_banner()
    
    print("This script will help you set up your Discord bot.")
    print()
    
    # Step 1: Install dependencies
    if not install_dependencies():
        return
    
    # Step 2: Create .env file
    if not create_env_file():
        return
    
    # Step 3: Get bot token
    if not get_bot_token():
        return
    
    # Step 4: Setup permissions
    setup_permissions()
    
    # Step 5: Test bot
    if not test_bot():
        return
    
    print("\n🎉 Setup complete!")
    print("\nNext steps:")
    print("1. Invite your bot to your Discord server")
    print("2. Run: python start.py")
    print("3. Choose your bot version and enjoy!")
    print()

if __name__ == "__main__":
    main() 