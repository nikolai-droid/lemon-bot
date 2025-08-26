#!/usr/bin/env python3
"""
Discord Bot Startup Script
Choose between basic and advanced bot versions
"""

import os
import sys
import subprocess
from pathlib import Path

def print_banner():
    """Print a nice banner"""
    print("=" * 50)
    print("🤖 Discord Bot Launcher")
    print("=" * 50)
    print()

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import discord
        import dotenv
        print("✅ Dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_config():
    """Check if configuration file exists"""
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ Configuration file not found!")
        print("Please copy config.env.example to .env and configure your bot token.")
        return False
    
    # Check if token is set
    with open(".env", "r") as f:
        content = f.read()
        if "your_discord_bot_token_here" in content:
            print("❌ Please set your Discord bot token in .env file")
            return False
    
    print("✅ Configuration looks good")
    return True

def main():
    """Main function"""
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Check configuration
    if not check_config():
        return
    
    print("Choose your bot version:")
    print("1. Basic Bot (main.py) - Simple features")
    print("2. Advanced Bot (advanced_bot.py) - Full features with logging")
    print("3. Exit")
    print()
    
    while True:
        try:
            choice = input("Enter your choice (1-3): ").strip()
            
            if choice == "1":
                print("\n🚀 Starting Basic Bot...")
                subprocess.run([sys.executable, "main.py"])
                break
            elif choice == "2":
                print("\n🚀 Starting Advanced Bot...")
                subprocess.run([sys.executable, "advanced_bot.py"])
                break
            elif choice == "3":
                print("\n👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please enter 1, 2, or 3.")
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main() 