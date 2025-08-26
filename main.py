import discord
from discord.ext import commands
import os
import json
import asyncio
from datetime import datetime, timedelta
from dotenv import load_dotenv
import random

# Load environment variables
load_dotenv()

# Bot configuration
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix=os.getenv('BOT_PREFIX', '!'), intents=intents)

# Custom commands storage
custom_commands = {}

# Message deduplication
processed_messages = set()

# Load custom commands from file
def load_custom_commands():
    try:
        with open('custom_commands.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

# Save custom commands to file
def save_custom_commands():
    with open('custom_commands.json', 'w') as f:
        json.dump(custom_commands, f, indent=2)

# Load existing custom commands
custom_commands = load_custom_commands()

# Welcome system configuration
WELCOME_CHANNEL_ID = 1283318089508978733  # Channel where welcome messages are posted
# WELCOME_BUTTON_TIMEOUT = 600  # 10 minutes in seconds - REMOVED

# Store pending welcome buttons
pending_welcome_buttons = {}

# Clear any old button data on startup
def clear_old_buttons():
    global pending_welcome_buttons
    pending_welcome_buttons = {}
    print("🧹 Cleared old button data")

# Welcome button view
class WelcomeButtonView(discord.ui.View):
    def __init__(self, user_id: int):
        super().__init__(timeout=None)  # No timeout - button stays forever
        self.user_id = user_id
    
    @discord.ui.button(label="Say Hi!", style=discord.ButtonStyle.green, custom_id="welcome_say_hi_v3")
    async def say_hi_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Check if the button was clicked by the intended user
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("❌ This welcome message is not for you!", ephemeral=True)
            return
        
        # Get the welcome channel
        welcome_channel = bot.get_channel(WELCOME_CHANNEL_ID)
        if not welcome_channel:
            await interaction.response.send_message("❌ Welcome channel not found!", ephemeral=True)
            return
        
        try:
            # Get basic user info safely
            user_name = str(interaction.user.name)
            user_id = str(interaction.user.id)
            
            # Get avatar safely
            try:
                if interaction.user.avatar:
                    avatar_url = interaction.user.avatar.url
                else:
                    avatar_url = interaction.user.default_avatar.url
            except:
                avatar_url = None
            
            # Get member object for guild-specific info
            guild = welcome_channel.guild
            member = guild.get_member(interaction.user.id)
            
            # Get display name from member if available
            if member and hasattr(member, 'display_name'):
                display_name = member.display_name
            else:
                display_name = user_name
            
            # Get avatar from member if available
            if member and member.avatar:
                avatar_url = member.avatar.url
            
            # Try to use webhook to send message as the player
            welcome_message = None
            webhook_used = False
            
            try:
                # Check if we have permission to create webhooks
                if not welcome_channel.permissions_for(welcome_channel.guild.me).manage_webhooks:
                    print(f"❌ No permission to manage webhooks in {welcome_channel.name}")
                    raise Exception("No webhook permissions")
                
                # Get existing webhooks first
                webhooks = await welcome_channel.webhooks()
                webhook = None
                
                # Look for an existing webhook we can use
                for existing_webhook in webhooks:
                    if existing_webhook.name == "Lemon Welcome Webhook":
                        webhook = existing_webhook
                        break
                
                # If no existing webhook, create a new one
                if not webhook:
                    webhook = await welcome_channel.create_webhook(name="Lemon Welcome Webhook")
                
                # Send welcome message through webhook with player's name and avatar
                welcome_text = f"👋 Hello everyone! I just joined!"
                await webhook.send(
                    content=welcome_text,
                    username=display_name,
                    avatar_url=avatar_url
                )
                
                webhook_used = True
                print(f"✅ Webhook message sent successfully for {display_name}")
                
            except Exception as webhook_error:
                # Fallback to regular bot message if webhook fails
                print(f"Webhook failed, using fallback: {webhook_error}")
                welcome_text = f"👋 **{display_name}** says: Hello everyone! I just joined!"
                welcome_message = await welcome_channel.send(welcome_text)
            
            # Send DM with appropriate message
            if webhook_used:
                # For webhook messages, we can't get a direct link, so send a general message
                dm_embed = discord.Embed(
                    title="🎉 Welcome to the Server!",
                    description=f"Thanks for saying hi! Your welcome message has been posted in {welcome_channel.mention} with your profile picture and name!",
                    color=0x00ff00
                )
            else:
                # For bot messages, we can provide a direct link
                dm_embed = discord.Embed(
                    title="🎉 Welcome to the Server!",
                    description=f"Thanks for saying hi! [Click here to see your welcome message]({welcome_message.jump_url})",
                    color=0x00ff00
                )
            
            await interaction.user.send(embed=dm_embed)
            
            # Update the original welcome message
            await interaction.response.edit_message(
                content="✅ **Welcome message sent!** Check your DMs for the link to your welcome post!",
                view=None
            )
            
            # Remove from pending buttons
            if self.user_id in pending_welcome_buttons:
                del pending_welcome_buttons[self.user_id]
                
        except Exception as e:
            await interaction.response.send_message(f"❌ An error occurred: {str(e)}", ephemeral=True)
    
    async def on_timeout(self):
        # No timeout - button stays forever
        pass

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guilds')
    
    # Clear old button data on startup
    clear_old_buttons()
    
    # Set bot status
    await bot.change_presence(activity=discord.Game(name=f"{os.getenv('BOT_PREFIX', '!')}help"))

@bot.event
async def on_member_join(member):
    """Send welcome message to new members"""
    try:
        # Create welcome embed
        welcome_embed = discord.Embed(
            title="🎉 Welcome to the Server!",
            description=f"Hi **{member.display_name}**! Welcome to our community!\n\n"
                       f"To introduce yourself to everyone, click the **Say Hi** button below. "
                       f"This will post a welcome message in our general channel and send you a link to it!\n\n"
                       f"*This button will stay available forever!*",
            color=0x00ff00,
            timestamp=datetime.utcnow()
        )
        welcome_embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
        welcome_embed.set_footer(text="Click the button below to say hi to everyone!")
        
        # Create welcome button view
        view = WelcomeButtonView(member.id)
        pending_welcome_buttons[member.id] = view
        
        # Send welcome message to the new member
        await member.send(embed=welcome_embed, view=view)
        
        print(f"✅ Welcome message sent to {member.display_name} ({member.id})")
        
    except discord.Forbidden:
        print(f"❌ Could not send DM to {member.display_name} - DMs are closed")
    except Exception as e:
        print(f"❌ Error sending welcome message to {member.display_name}: {str(e)}")

@bot.event
async def on_message(message):
    # Ignore messages from the bot itself
    if message.author == bot.user:
        return

    # Message deduplication - prevent processing the same message multiple times
    message_id = f"{message.id}_{message.author.id}_{message.content}"
    if message_id in processed_messages:
        return
    processed_messages.add(message_id)
    
    # Keep only last 500 processed messages to prevent memory issues
    if len(processed_messages) > 500:
        processed_messages.clear()

    # Check for custom commands first
    content = message.content.lower()
    if content in custom_commands:
        response = custom_commands[content]
        # Replace variables in the response
        response = response.replace('{user}', message.author.mention)
        response = response.replace('{username}', message.author.name)
        response = response.replace('{server}', message.guild.name)
        await message.channel.send(response)
        return

    # Process regular commands
    await bot.process_commands(message)

# Custom command management
@bot.command(name='addcommand')
@commands.has_permissions(administrator=True)
async def add_command(ctx, trigger: str, *, response: str):
    """Add a custom command"""
    trigger = trigger.lower()
    custom_commands[trigger] = response
    save_custom_commands()
    
    # Add a small delay to prevent rate limiting
    import asyncio
    await asyncio.sleep(0.5)
    
    await ctx.send(f'✅ Custom command `{trigger}` added successfully!')

@bot.command(name='removecommand')
@commands.has_permissions(administrator=True)
async def remove_command(ctx, trigger: str):
    """Remove a custom command"""
    trigger = trigger.lower()
    if trigger in custom_commands:
        del custom_commands[trigger]
        save_custom_commands()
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

# Utility commands
@bot.command(name='ping')
async def ping(ctx):
    """Check bot latency"""
    latency = round(bot.latency * 1000)
    await ctx.send(f'🏓 Pong! Latency: {latency}ms')

@bot.command(name='serverinfo')
async def server_info(ctx):
    """Display server information"""
    guild = ctx.guild
    embed = discord.Embed(title=f"Server Information", color=0x00ff00)
    embed.add_field(name="Server Name", value=guild.name, inline=True)
    embed.add_field(name="Server ID", value=guild.id, inline=True)
    embed.add_field(name="Owner", value=guild.owner.mention, inline=True)
    embed.add_field(name="Member Count", value=guild.member_count, inline=True)
    embed.add_field(name="Created At", value=guild.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Channels", value=len(guild.channels), inline=True)
    
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    
    await ctx.send(embed=embed)

@bot.command(name='userinfo')
async def user_info(ctx, member: discord.Member = None):
    """Display user information"""
    member = member or ctx.author
    embed = discord.Embed(title=f"User Information", color=0x00ff00)
    embed.add_field(name="Username", value=member.name, inline=True)
    embed.add_field(name="User ID", value=member.id, inline=True)
    
    # Remove joined date field entirely
    embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Status", value=str(member.status).title(), inline=True)
    embed.add_field(name="Top Role", value=member.top_role.mention, inline=True)
    
    if member.avatar:
        embed.set_thumbnail(url=member.avatar.url)
    
    await ctx.send(embed=embed)

@bot.command(name='clear')
@commands.has_permissions(manage_messages=True)
async def clear_messages(ctx, amount: int):
    """Clear a specified number of messages"""
    if amount > 100:
        await ctx.send("❌ Cannot delete more than 100 messages at once!")
        return
    
    deleted = await ctx.channel.purge(limit=amount + 1)  # +1 to include command message
    await ctx.send(f'✅ Deleted {len(deleted) - 1} messages!', delete_after=5)

# Moderation commands
@bot.command(name='kick')
@commands.has_permissions(kick_members=True)
async def kick_member(ctx, member: discord.Member, *, reason="No reason provided"):
    """Kick a member from the server"""
    try:
        await member.kick(reason=reason)
        embed = discord.Embed(title="Member Kicked", color=0xff0000)
        embed.add_field(name="Member", value=member.mention, inline=True)
        embed.add_field(name="Reason", value=reason, inline=True)
        embed.add_field(name="Kicked by", value=ctx.author.mention, inline=True)
        await ctx.send(embed=embed)
    except discord.Forbidden:
        await ctx.send("❌ I don't have permission to kick this member!")

@bot.command(name='ban')
@commands.has_permissions(ban_members=True)
async def ban_member(ctx, member: discord.Member, *, reason="No reason provided"):
    """Ban a member from the server"""
    try:
        await member.ban(reason=reason)
        embed = discord.Embed(title="Member Banned", color=0xff0000)
        embed.add_field(name="Member", value=member.mention, inline=True)
        embed.add_field(name="Reason", value=reason, inline=True)
        embed.add_field(name="Banned by", value=ctx.author.mention, inline=True)
        await ctx.send(embed=embed)
    except discord.Forbidden:
        await ctx.send("❌ I don't have permission to ban this member!")

# Fun commands
@bot.command(name='8ball')
async def eight_ball(ctx, *, question):
    """Ask the magic 8-ball a question"""
    responses = [
        "It is certain.", "It is decidedly so.", "Without a doubt.",
        "Yes - definitely.", "You may rely on it.", "As I see it, yes.",
        "Most likely.", "Outlook good.", "Yes.", "Signs point to yes.",
        "Reply hazy, try again.", "Ask again later.", "Better not tell you now.",
        "Cannot predict now.", "Concentrate and ask again.",
        "Don't count on it.", "My reply is no.", "My sources say no.",
        "Outlook not so good.", "Very doubtful."
    ]
    
    embed = discord.Embed(title="🎱 Magic 8-Ball", color=0x00ff00)
    embed.add_field(name="Question", value=question, inline=False)
    embed.add_field(name="Answer", value=discord.utils.get(responses), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='roll')
async def roll_dice(ctx, dice: str = "1d6"):
    """Roll dice in NdN format"""
    try:
        rolls, limit = map(int, dice.split('d'))
        results = [random.randint(1, limit) for _ in range(rolls)]
        total = sum(results)
        
        embed = discord.Embed(title="🎲 Dice Roll", color=0x00ff00)
        embed.add_field(name="Roll", value=dice, inline=True)
        embed.add_field(name="Results", value=", ".join(map(str, results)), inline=True)
        embed.add_field(name="Total", value=total, inline=True)
        await ctx.send(embed=embed)
    except:
        await ctx.send("❌ Invalid dice format! Use NdN (e.g., 2d6)")

# Welcome system commands
@bot.command(name='testwelcome')
@commands.has_permissions(administrator=True)
async def test_welcome(ctx):
    """Test the welcome system (admin only)"""
    try:
        # Create welcome embed
        welcome_embed = discord.Embed(
            title="🎉 Welcome to the Server!",
            description=f"Hi **{ctx.author.display_name}**! Welcome to our community!\n\n"
                       f"To introduce yourself to everyone, click the **Say Hi** button below. "
                       f"This will post a welcome message in our general channel and send you a link to it!\n\n"
                       f"*This button will stay available forever!*",
            color=0x00ff00,
            timestamp=datetime.utcnow()
        )
        welcome_embed.set_thumbnail(url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url)
        welcome_embed.set_footer(text="Click the button below to say hi to everyone!")
        
        # Create welcome button view
        view = WelcomeButtonView(ctx.author.id)
        pending_welcome_buttons[ctx.author.id] = view
        
        # Send welcome message to the author
        await ctx.author.send(embed=welcome_embed, view=view)
        await ctx.send("✅ Test welcome message sent to your DMs!")
        
    except discord.Forbidden:
        await ctx.send("❌ Could not send DM - please enable DMs from server members")
    except Exception as e:
        await ctx.send(f"❌ Error: {str(e)}")

@bot.command(name='welcomeinfo')
@commands.has_permissions(administrator=True)
async def welcome_info(ctx):
    """Show welcome system information"""
    welcome_channel = bot.get_channel(WELCOME_CHANNEL_ID)
    embed = discord.Embed(title="Welcome System Info", color=0x00ff00)
    embed.add_field(name="Welcome Channel", value=f"<#{WELCOME_CHANNEL_ID}>" if welcome_channel else "❌ Channel not found", inline=True)
    embed.add_field(name="Button Timeout", value="No timeout (permanent)", inline=True)
    embed.add_field(name="Pending Buttons", value=len(pending_welcome_buttons), inline=True)
    await ctx.send(embed=embed)

@bot.command(name='clearwelcomebuttons')
@commands.has_permissions(administrator=True)
async def clear_welcome_buttons(ctx):
    """Clear all pending welcome buttons"""
    global pending_welcome_buttons
    old_count = len(pending_welcome_buttons)
    pending_welcome_buttons = {}
    await ctx.send(f"🧹 Cleared {old_count} pending welcome buttons!")

@bot.command(name='restartwelcome')
@commands.has_permissions(administrator=True)
async def restart_welcome_system(ctx):
    """Restart the welcome system with clean state"""
    global pending_welcome_buttons
    pending_welcome_buttons = {}
    await ctx.send("🔄 Welcome system restarted! Old buttons will no longer work.")

@bot.command(name='newtestwelcome')
@commands.has_permissions(administrator=True)
async def new_test_welcome(ctx):
    """Send a completely new welcome message with fresh button"""
    try:
        # Create welcome embed with new version
        welcome_embed = discord.Embed(
            title="🎉 Welcome to the Server! (NEW VERSION)",
            description=f"Hi **{ctx.author.display_name}**! Welcome to our community!\n\n"
                       f"To introduce yourself to everyone, click the **Say Hi** button below. "
                       f"This will post a welcome message in our general channel and send you a link to it!\n\n"
                       f"*This is the NEW VERSION - old buttons won't work!*",
            color=0x00ff00,
            timestamp=datetime.utcnow()
        )
        welcome_embed.set_thumbnail(url=ctx.author.avatar.url if ctx.author.avatar else ctx.author.default_avatar.url)
        welcome_embed.set_footer(text="Click the button below to say hi to everyone!")
        
        # Create welcome button view with new version
        view = WelcomeButtonView(ctx.author.id)
        pending_welcome_buttons[ctx.author.id] = view
        
        # Send welcome message to the author
        await ctx.author.send(embed=welcome_embed, view=view)
        await ctx.send("✅ NEW VERSION welcome message sent to your DMs! (Old buttons won't work)")
        
    except discord.Forbidden:
        await ctx.send("❌ Could not send DM - please enable DMs from server members")
    except Exception as e:
        await ctx.send(f"❌ Error: {str(e)}")

# Import Google Sheets integration
try:
    from sheets_integration import GoogleSheetsManager, create_search_results_embed
    sheets_manager = GoogleSheetsManager()
    sheets_available = True
except ImportError as e:
    print(f"Google Sheets integration not available: {e}")
    sheets_available = False
except Exception as e:
    print(f"Error initializing Google Sheets: {e}")
    sheets_available = False

@bot.command(name='player')
async def lookup_player(ctx, *, search_term: str):
    """Look up player information from Google Sheets"""
    if not sheets_available:
        await ctx.send("❌ Google Sheets integration is not configured. Please check your setup.")
        return
    
    try:
        # Show typing indicator
        async with ctx.typing():
            # Search for the player
            results = sheets_manager.search_player(search_term)
            
            # Create and send the embed
            embed = create_search_results_embed(results, search_term)
            await ctx.send(embed=embed)
            
    except Exception as e:
        await ctx.send(f"❌ Error searching for player: {str(e)}")

@bot.command(name='lookup')
async def lookup_player_new(ctx, *, search_term: str):
    """Look up player information from Google Sheets (new command)"""
    if not sheets_available:
        await ctx.send("❌ Google Sheets integration is not configured. Please check your setup.")
        return
    
    try:
        # Show typing indicator
        async with ctx.typing():
            # Search for the player
            results = sheets_manager.search_player(search_term)
            
            # Create and send the embed
            embed = create_search_results_embed(results, search_term)
            await ctx.send(embed=embed)
            
    except Exception as e:
        await ctx.send(f"❌ Error searching for player: {str(e)}")

@bot.command(name='id')
async def lookup_by_id(ctx, *, id_search: str):
    """Look up player by ID (Game ID or Discord ID)"""
    if not sheets_available:
        await ctx.send("❌ Google Sheets integration is not configured. Please check your setup.")
        return
    
    try:
        # Show typing indicator
        async with ctx.typing():
            # Search for the player by ID
            results = sheets_manager.search_player(id_search)
            
            if not results:
                embed = discord.Embed(
                    title="🔍 ID Search Results",
                    description=f"No players found with ID: **{id_search}**",
                    color=0xff0000
                )
                embed.add_field(
                    name="💡 Tips",
                    value="• Try searching by Discord nickname with `!lookup <name>`\n"
                          "• Make sure the ID is correct\n"
                          "• Game IDs and Discord IDs are supported",
                    inline=False
                )
                embed.set_footer(text="📊 Data from Google Sheets")
                await ctx.send(embed=embed)
                return
            
            # Create a specialized embed for ID searches
            if len(results) == 1:
                player = results[0]
                embed = discord.Embed(
                    title="🎮 Player Found by ID",
                    description=f"**ID:** {id_search}",
                    color=0x00ff00
                )
                
                # Add player information
                if 'DC昵称' in player:
                    embed.add_field(name="Discord Nickname", value=player['DC昵称'], inline=True)
                if '游戏ID' in player:
                    embed.add_field(name="Game ID", value=player['游戏ID'], inline=True)
                if '是否流失' in player:
                    status_emoji = "🟢" if player['是否流失'] == '活跃' else "🔴"
                    embed.add_field(name="Status", value=f"{status_emoji} {player['是否流失']}", inline=True)
                if '完成自我介绍' in player:
                    intro_emoji = "✅" if player['完成自我介绍'] == 'TRUE' else "❌"
                    embed.add_field(name="Intro Complete", value=f"{intro_emoji} {player['完成自我介绍']}", inline=True)
                if '奖励已发送（50钻石）' in player:
                    reward_emoji = "💰" if player['奖励已发送（50钻石）'] == 'TRUE' else "❌"
                    embed.add_field(name="Reward Sent", value=f"{reward_emoji} {player['奖励已发送（50钻石）']}", inline=True)
                
                embed.set_footer(text="📊 Data from Google Sheets")
                embed.timestamp = discord.utils.utcnow()
                await ctx.send(embed=embed)
            else:
                # Multiple results - show list
                embed = discord.Embed(
                    title="🔍 Multiple Players Found",
                    description=f"Found {len(results)} players matching ID: **{id_search}**",
                    color=0xffff00
                )
                
                for i, player in enumerate(results[:5], 1):  # Limit to 5 results
                    nickname = player.get('DC昵称', 'Unknown')
                    game_id = player.get('游戏ID', 'Unknown')
                    status = player.get('是否流失', 'Unknown')
                    
                    embed.add_field(
                        name=f"{i}. {nickname}",
                        value=f"Game ID: {game_id}\nStatus: {status}",
                        inline=False
                    )
                
                if len(results) > 5:
                    embed.set_footer(text=f"Showing first 5 of {len(results)} results")
                
                await ctx.send(embed=embed)
            
    except Exception as e:
        await ctx.send(f"❌ Error searching for player by ID: {str(e)}")

@bot.command(name='playersheet')
@commands.has_permissions(administrator=True)
async def test_sheets_connection(ctx):
    """Test the Google Sheets connection"""
    if not sheets_available:
        await ctx.send("❌ Google Sheets integration is not configured.")
        return
    
    try:
        async with ctx.typing():
            # Test authentication
            sheets_manager.authenticate()
            
            # Try to get sheet data
            data = sheets_manager.get_sheet_data()
            
            if data:
                embed = discord.Embed(
                    title="✅ Google Sheets Connected",
                    description=f"Successfully connected to spreadsheet!\n\n"
                               f"**Spreadsheet ID:** {sheets_manager.spreadsheet_id}\n"
                               f"**Range:** {sheets_manager.range_name}\n"
                               f"**Rows found:** {len(data)}",
                    color=0x00ff00
                )
                await ctx.send(embed=embed)
            else:
                await ctx.send("❌ Connected to Google Sheets but no data found. Check your spreadsheet ID and range.")
                
    except Exception as e:
        await ctx.send(f"❌ Error testing Google Sheets connection: {str(e)}")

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
        await ctx.send(f"❌ An error occurred: {str(error)}")

# Run the bot
if __name__ == "__main__":
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        print("❌ No Discord token found! Please set DISCORD_TOKEN in your environment variables.")
        exit(1)
    
    bot.run(token) 