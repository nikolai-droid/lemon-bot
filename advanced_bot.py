import discord
from discord.ext import commands
import os
import json
import asyncio
import logging
from datetime import datetime, timedelta
from dotenv import load_dotenv
import random
import aiohttp
from discord import ui  # <-- Add this import for discord.ui

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Bot configuration
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True
intents.presences = True

bot = commands.Bot(command_prefix=os.getenv('BOT_PREFIX', '!'), intents=intents)

# Data storage
custom_commands = {}
welcome_messages = {}
user_stats = {}
server_settings = {}

# Load data from files
def load_data():
    global custom_commands, welcome_messages, user_stats, server_settings
    
    try:
        with open('custom_commands.json', 'r') as f:
            custom_commands = json.load(f)
    except FileNotFoundError:
        custom_commands = {}
    
    try:
        with open('welcome_messages.json', 'r') as f:
            welcome_messages = json.load(f)
    except FileNotFoundError:
        welcome_messages = {}
    
    try:
        with open('user_stats.json', 'r') as f:
            user_stats = json.load(f)
    except FileNotFoundError:
        user_stats = {}
    
    try:
        with open('server_settings.json', 'r') as f:
            server_settings = json.load(f)
    except FileNotFoundError:
        server_settings = {}

# Save data to files
def save_data():
    with open('custom_commands.json', 'w') as f:
        json.dump(custom_commands, f, indent=2)
    
    with open('welcome_messages.json', 'w') as f:
        json.dump(welcome_messages, f, indent=2)
    
    with open('user_stats.json', 'w') as f:
        json.dump(user_stats, f, indent=2)
    
    with open('server_settings.json', 'w') as f:
        json.dump(server_settings, f, indent=2)

# Load data on startup
load_data()

# --- Say Hi Button Feature ---
SAY_HI_CHANNEL_ID = 1283318089508978733  # Channel to post the hi message
say_hi_used = set()  # Track users who have used the button

class SayHiView(ui.View):
    def __init__(self, member, timeout=600):
        super().__init__(timeout=timeout)
        self.member = member
        self.button_clicked = False

    @ui.button(label="Say Hi", style=discord.ButtonStyle.success, custom_id="say_hi_button")
    async def say_hi(self, interaction: discord.Interaction, button: ui.Button):
        if self.button_clicked:
            await interaction.response.send_message("You have already said hi!", ephemeral=True)
            return
        if self.member.id in say_hi_used:
            await interaction.response.send_message("You can only say hi once!", ephemeral=True)
            return
        # Mark as used
        say_hi_used.add(self.member.id)
        self.button_clicked = True
        self.disable_all_items()
        await interaction.response.edit_message(view=self)
        # Send message in the specified channel
        channel = interaction.client.get_channel(SAY_HI_CHANNEL_ID)
        if channel:
            hi_message = await channel.send(f"👋 Everyone, please welcome {self.member.mention} to the server!")
            # DM the user with a link to the message
            try:
                jump_url = hi_message.jump_url
                await self.member.send(f"You just said hi in <#{SAY_HI_CHANNEL_ID}>! Check it out: {jump_url}")
            except Exception:
                pass

    async def on_timeout(self):
        self.disable_all_items()
        try:
            await self.message.edit(view=self)
        except Exception:
            pass

@bot.event
async def on_ready():
    logger.info(f'{bot.user} has connected to Discord!')
    logger.info(f'Bot is in {len(bot.guilds)} guilds')
    
    # Set bot status
    await bot.change_presence(activity=discord.Game(name=f"{os.getenv('BOT_PREFIX', '!')}help"))
    
    # Start background tasks
    bot.loop.create_task(update_presence())
    bot.loop.create_task(save_data_periodically())

@bot.event
async def on_member_join(member):
    """Welcome new members"""
    guild_id = str(member.guild.id)
    if guild_id in welcome_messages:
        welcome_channel_id = welcome_messages[guild_id].get('channel_id')
        message = welcome_messages[guild_id].get('message', f'Welcome {member.mention} to the server!')
        
        if welcome_channel_id:
            channel = member.guild.get_channel(int(welcome_channel_id))
            if channel:
                embed = discord.Embed(
                    title="🎉 Welcome!",
                    description=message.replace('{user}', member.mention).replace('{server}', member.guild.name),
                    color=0x00ff00,
                    timestamp=datetime.utcnow()
                )
                embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
                embed.add_field(name="Member Count", value=member.guild.member_count, inline=True)
                embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d"), inline=True)
                
                await channel.send(embed=embed)
    # --- Send DM with Say Hi button ---
    try:
        dm_embed = discord.Embed(
            title="👋 Welcome to the server!",
            description=(
                f"Hi {member.mention}, welcome to **{member.guild.name}**!\n"
                "You can introduce yourself to everyone by clicking the button below to say hi in the introductions channel.\n"
                "*This button will expire in 10 minutes and can only be used once.*"
            ),
            color=0x00ff00
        )
        view = SayHiView(member)
        dm_message = await member.send(embed=dm_embed, view=view)
        view.message = dm_message  # For timeout editing
    except Exception as e:
        logger.warning(f"Could not send DM to {member}: {e}")

@bot.event
async def on_message(message):
    # Ignore messages from the bot itself
    if message.author == bot.user:
        return

    # Update user stats
    user_id = str(message.author.id)
    if user_id not in user_stats:
        user_stats[user_id] = {'messages': 0, 'commands_used': 0, 'last_message': None}
    
    user_stats[user_id]['messages'] += 1
    user_stats[user_id]['last_message'] = datetime.utcnow().isoformat()

    # Check for custom commands first
    content = message.content.lower()
    if content in custom_commands:
        response = custom_commands[content]
        # Support for variables in custom commands
        response = response.replace('{user}', message.author.mention)
        response = response.replace('{username}', message.author.name)
        response = response.replace('{server}', message.guild.name)
        await message.channel.send(response)
        user_stats[user_id]['commands_used'] += 1
        return

    # Process regular commands
    await bot.process_commands(message)

# Background tasks
async def update_presence():
    """Update bot presence periodically"""
    activities = [
        discord.Game(name=f"{os.getenv('BOT_PREFIX', '!')}help"),
        discord.Activity(type=discord.ActivityType.watching, name="your messages"),
        discord.Activity(type=discord.ActivityType.listening, name="your commands")
    ]
    
    while True:
        for activity in activities:
            await bot.change_presence(activity=activity)
            await asyncio.sleep(30)

async def save_data_periodically():
    """Save data every 5 minutes"""
    while True:
        await asyncio.sleep(300)  # 5 minutes
        save_data()
        logger.info("Data saved periodically")

# Welcome message management
@bot.command(name='setwelcome')
@commands.has_permissions(administrator=True)
async def set_welcome(ctx, channel: discord.TextChannel, *, message: str = None):
    """Set welcome message and channel"""
    guild_id = str(ctx.guild.id)
    welcome_messages[guild_id] = {
        'channel_id': str(channel.id),
        'message': message or f'Welcome {{user}} to {{server}}!'
    }
    save_data()
    await ctx.send(f'✅ Welcome message set for {channel.mention}')

@bot.command(name='removewelcome')
@commands.has_permissions(administrator=True)
async def remove_welcome(ctx):
    """Remove welcome message"""
    guild_id = str(ctx.guild.id)
    if guild_id in welcome_messages:
        del welcome_messages[guild_id]
        save_data()
        await ctx.send('✅ Welcome message removed')
    else:
        await ctx.send('❌ No welcome message set for this server')

# Enhanced custom commands with variables
@bot.command(name='addcommand')
@commands.has_permissions(administrator=True)
async def add_command(ctx, trigger: str, *, response: str):
    """Add a custom command with variable support"""
    trigger = trigger.lower()
    custom_commands[trigger] = response
    save_data()
    await ctx.send(f'✅ Custom command `{trigger}` added successfully!')

@bot.command(name='removecommand')
@commands.has_permissions(administrator=True)
async def remove_command(ctx, trigger: str):
    """Remove a custom command"""
    trigger = trigger.lower()
    if trigger in custom_commands:
        del custom_commands[trigger]
        save_data()
        await ctx.send(f'✅ Custom command `{trigger}` removed successfully!')
    else:
        await ctx.send(f'❌ Custom command `{trigger}` not found!')

@bot.command(name='listcommands')
async def list_commands(ctx):
    """List all custom commands"""
    if not custom_commands:
        await ctx.send('No custom commands found.')
        return
    
    embed = discord.Embed(title="Custom Commands", color=0x00ff00)
    for trigger, response in custom_commands.items():
        embed.add_field(name=f"`{trigger}`", value=response[:100] + "..." if len(response) > 100 else response, inline=False)
    
    await ctx.send(embed=embed)

# User statistics
@bot.command(name='stats')
async def user_statistics(ctx, member: discord.Member = None):
    """Show user statistics"""
    member = member or ctx.author
    user_id = str(member.id)
    
    if user_id in user_stats:
        stats = user_stats[user_id]
        embed = discord.Embed(title=f"Statistics for {member.name}", color=0x00ff00)
        embed.add_field(name="Messages Sent", value=stats['messages'], inline=True)
        embed.add_field(name="Commands Used", value=stats['commands_used'], inline=True)
        
        if stats['last_message']:
            last_msg = datetime.fromisoformat(stats['last_message'])
            embed.add_field(name="Last Message", value=last_msg.strftime("%Y-%m-%d %H:%M"), inline=True)
        
        if member.avatar:
            embed.set_thumbnail(url=member.avatar.url)
        
        await ctx.send(embed=embed)
    else:
        await ctx.send("No statistics found for this user.")

# Server settings
@bot.command(name='setprefix')
@commands.has_permissions(administrator=True)
async def set_prefix(ctx, new_prefix: str):
    """Change bot prefix for this server"""
    guild_id = str(ctx.guild.id)
    if guild_id not in server_settings:
        server_settings[guild_id] = {}
    
    server_settings[guild_id]['prefix'] = new_prefix
    save_data()
    
    # Update bot prefix for this guild
    bot.command_prefix = lambda message: server_settings.get(str(message.guild.id), {}).get('prefix', os.getenv('BOT_PREFIX', '!'))
    
    await ctx.send(f'✅ Bot prefix changed to `{new_prefix}`')

# Advanced utility commands
@bot.command(name='serverstats')
async def server_statistics(ctx):
    """Show detailed server statistics"""
    guild = ctx.guild
    
    # Calculate various stats
    total_members = guild.member_count
    online_members = len([m for m in guild.members if m.status != discord.Status.offline])
    bot_count = len([m for m in guild.members if m.bot])
    human_count = total_members - bot_count
    
    # Channel stats
    text_channels = len(guild.text_channels)
    voice_channels = len(guild.voice_channels)
    categories = len(guild.categories)
    
    # Role stats
    role_count = len(guild.roles)
    
    embed = discord.Embed(title=f"📊 {guild.name} Statistics", color=0x00ff00)
    embed.add_field(name="👥 Members", value=f"Total: {total_members}\nOnline: {online_members}\nHumans: {human_count}\nBots: {bot_count}", inline=True)
    embed.add_field(name="📺 Channels", value=f"Text: {text_channels}\nVoice: {voice_channels}\nCategories: {categories}", inline=True)
    embed.add_field(name="🎭 Roles", value=role_count, inline=True)
    embed.add_field(name="📅 Created", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="👑 Owner", value=guild.owner.mention, inline=True)
    embed.add_field(name="🆔 Server ID", value=guild.id, inline=True)
    
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    
    await ctx.send(embed=embed)

@bot.command(name='poll')
async def create_poll(ctx, question: str, *options):
    """Create a poll with reactions"""
    if len(options) < 2:
        await ctx.send("❌ Please provide at least 2 options for the poll!")
        return
    
    if len(options) > 10:
        await ctx.send("❌ Maximum 10 options allowed!")
        return
    
    emoji_numbers = ['1️⃣', '2️⃣', '3️⃣', '4️⃣', '5️⃣', '6️⃣', '7️⃣', '8️⃣', '9️⃣', '🔟']
    
    embed = discord.Embed(title="📊 Poll", description=question, color=0x00ff00)
    embed.set_footer(text=f"Poll created by {ctx.author.name}")
    
    for i, option in enumerate(options):
        embed.add_field(name=f"{emoji_numbers[i]} {option}", value="", inline=False)
    
    poll_message = await ctx.send(embed=embed)
    
    # Add reaction options
    for i in range(len(options)):
        await poll_message.add_reaction(emoji_numbers[i])

@bot.command(name='remind')
async def set_reminder(ctx, time: str, *, reminder: str):
    """Set a reminder (format: 5m, 1h, 1d)"""
    # Parse time
    time_units = {'s': 1, 'm': 60, 'h': 3600, 'd': 86400}
    
    try:
        unit = time[-1].lower()
        amount = int(time[:-1])
        if unit not in time_units:
            raise ValueError
        seconds = amount * time_units[unit]
    except (ValueError, IndexError):
        await ctx.send("❌ Invalid time format! Use: 30s, 5m, 2h, 1d")
        return
    
    await ctx.send(f"⏰ Reminder set for {time} from now!")
    
    # Wait for the specified time
    await asyncio.sleep(seconds)
    
    embed = discord.Embed(title="⏰ Reminder!", description=reminder, color=0x00ff00)
    embed.add_field(name="Set by", value=ctx.author.mention, inline=True)
    embed.add_field(name="Set at", value=ctx.message.created_at.strftime("%Y-%m-%d %H:%M"), inline=True)
    
    await ctx.send(content=ctx.author.mention, embed=embed)

# Fun commands
@bot.command(name='joke')
async def tell_joke(ctx):
    """Tell a random joke"""
    jokes = [
        "Why don't scientists trust atoms? Because they make up everything!",
        "Why did the scarecrow win an award? Because he was outstanding in his field!",
        "Why don't eggs tell jokes? They'd crack each other up!",
        "What do you call a fake noodle? An impasta!",
        "Why did the math book look so sad? Because it had too many problems!",
        "What do you call a bear with no teeth? A gummy bear!",
        "Why don't skeletons fight each other? They don't have the guts!",
        "What do you call a fish wearing a bowtie? So-fish-ticated!",
        "Why did the golfer bring two pairs of pants? In case he got a hole in one!",
        "What do you call a can opener that doesn't work? A can't opener!"
    ]
    
    embed = discord.Embed(title="😄 Random Joke", description=random.choice(jokes), color=0x00ff00)
    await ctx.send(embed=embed)

@bot.command(name='quote')
async def random_quote(ctx):
    """Get a random inspirational quote"""
    quotes = [
        "The only way to do great work is to love what you do. - Steve Jobs",
        "Life is what happens when you're busy making other plans. - John Lennon",
        "The future belongs to those who believe in the beauty of their dreams. - Eleanor Roosevelt",
        "Success is not final, failure is not fatal: it is the courage to continue that counts. - Winston Churchill",
        "The only limit to our realization of tomorrow is our doubts of today. - Franklin D. Roosevelt",
        "Believe you can and you're halfway there. - Theodore Roosevelt",
        "It does not matter how slowly you go as long as you do not stop. - Confucius",
        "The way to get started is to quit talking and begin doing. - Walt Disney",
        "Don't watch the clock; do what it does. Keep going. - Sam Levenson",
        "The only impossible journey is the one you never begin. - Tony Robbins"
    ]
    
    embed = discord.Embed(title="💭 Inspirational Quote", description=random.choice(quotes), color=0x00ff00)
    await ctx.send(embed=embed)

# Error handling
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ You don't have permission to use this command!")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❌ Missing required argument!")
    elif isinstance(error, commands.CommandNotFound):
        # Don't send error for unknown commands (custom commands are handled separately)
        pass
    else:
        logger.error(f"Command error: {error}")
        await ctx.send(f"❌ An error occurred: {str(error)}")

# Run the bot
if __name__ == "__main__":
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        logger.error("No Discord token found! Please set DISCORD_TOKEN in your environment variables.")
        exit(1)
    
    try:
        bot.run(token)
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")
        exit(1) 