import discord
from discord.ext import commands
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Bot configuration
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guilds')

@bot.event
async def on_message(message):
    # Ignore messages from the bot itself
    if message.author == bot.user:
        return

    print(f"Received message: {message.content} from {message.author}")
    
    # Process regular commands
    await bot.process_commands(message)

@bot.command(name='addcommand')
@commands.has_permissions(administrator=True)
async def add_command(ctx, trigger: str, *, response: str):
    """Add a custom command"""
    print(f"Adding command: {trigger} -> {response}")
    await ctx.send(f'✅ Custom command `{trigger}` added successfully!')

@bot.command(name='test')
async def test(ctx):
    """Test command"""
    await ctx.send('Test command works!')

# Run the bot
if __name__ == "__main__":
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        print("❌ No Discord token found!")
        exit(1)
    
    bot.run(token) 