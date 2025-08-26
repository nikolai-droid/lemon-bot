# ========================================
# WELCOME BUTTON FEATURE FOR DISCORD BOT
# ========================================
# 
# This feature sends a welcome DM to new members with a "Say Hi!" button.
# When clicked, it posts a message in a designated channel using a webhook
# to make it appear as if the player sent it (with their profile picture and name).
#
# COPY THIS CODE INTO YOUR BOT'S MAIN FILE
# ========================================

import discord
from discord.ext import commands
from datetime import datetime

# ========================================
# CONFIGURATION - CHANGE THESE VALUES
# ========================================

# Set this to the channel ID where welcome messages should be posted
WELCOME_CHANNEL_ID = 1234567890123456789  # REPLACE WITH YOUR CHANNEL ID

# ========================================
# REQUIRED BOT INTENTS
# ========================================

# Make sure your bot has these intents enabled:
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

# ========================================
# WELCOME BUTTON SYSTEM
# ========================================

# Store pending welcome buttons
pending_welcome_buttons = {}

# Clear old button data on startup
def clear_old_buttons():
    global pending_welcome_buttons
    pending_welcome_buttons = {}
    print("🧹 Cleared old button data")

# Welcome button view class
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
        welcome_channel = interaction.client.get_channel(WELCOME_CHANNEL_ID)
        if not welcome_channel:
            await interaction.response.send_message("❌ Welcome channel not found!", ephemeral=True)
            return
        
        try:
            # Get user info
            user_name = str(interaction.user.name)
            guild = welcome_channel.guild
            member = guild.get_member(interaction.user.id)
            
            # Get display name
            if member and hasattr(member, 'display_name'):
                display_name = member.display_name
            else:
                display_name = user_name
            
            # Get avatar
            try:
                if member and member.avatar:
                    avatar_url = member.avatar.url
                elif interaction.user.avatar:
                    avatar_url = interaction.user.avatar.url
                else:
                    avatar_url = interaction.user.default_avatar.url
            except:
                avatar_url = None
            
            # Try to use webhook to send message as the player
            webhook_used = False
            
            try:
                # Check webhook permissions
                if not welcome_channel.permissions_for(guild.me).manage_webhooks:
                    raise Exception("No webhook permissions")
                
                # Get or create webhook
                webhooks = await welcome_channel.webhooks()
                webhook = None
                
                for existing_webhook in webhooks:
                    if existing_webhook.name == "Welcome Webhook":
                        webhook = existing_webhook
                        break
                
                if not webhook:
                    webhook = await welcome_channel.create_webhook(name="Welcome Webhook")
                
                # Send message through webhook (appears as if from the player)
                welcome_text = f"👋 Hello everyone! I just joined!"
                await webhook.send(
                    content=welcome_text,
                    username=display_name,
                    avatar_url=avatar_url
                )
                
                webhook_used = True
                print(f"✅ Webhook message sent successfully for {display_name}")
                
            except Exception as webhook_error:
                # Fallback to regular bot message
                print(f"Webhook failed, using fallback: {webhook_error}")
                welcome_text = f"👋 **{display_name}** says: Hello everyone! I just joined!"
                await welcome_channel.send(welcome_text)
            
            # Send DM with appropriate message
            if webhook_used:
                dm_embed = discord.Embed(
                    title="🎉 Welcome to the Server!",
                    description=f"Thanks for saying hi! Your welcome message has been posted in {welcome_channel.mention} with your profile picture and name!",
                    color=0x00ff00
                )
            else:
                dm_embed = discord.Embed(
                    title="🎉 Welcome to the Server!",
                    description=f"Thanks for saying hi! Your welcome message has been posted in {welcome_channel.mention}!",
                    color=0x00ff00
                )
            
            await interaction.user.send(embed=dm_embed)
            
            # Update the original welcome message
            await interaction.response.edit_message(
                content="✅ **Welcome message sent!** Check your DMs for confirmation!",
                view=None
            )
            
            # Remove from pending buttons
            if self.user_id in pending_welcome_buttons:
                del pending_welcome_buttons[self.user_id]
                
        except Exception as e:
            await interaction.response.send_message(f"❌ An error occurred: {str(e)}", ephemeral=True)

# ========================================
# REQUIRED BOT EVENTS
# ========================================

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guilds')
    
    # Clear old button data on startup
    clear_old_buttons()
    
    # Set bot status (optional)
    await bot.change_presence(activity=discord.Game(name="!help"))

@bot.event
async def on_member_join(member):
    """Send welcome message to new members"""
    try:
        # Create welcome embed
        welcome_embed = discord.Embed(
            title="🎉 Welcome to the Server!",
            description=f"Hi **{member.display_name}**! Welcome to our community!\n\n"
                       f"To introduce yourself to everyone, click the **Say Hi** button below. "
                       f"This will post a welcome message in our welcome channel with your profile picture and name!\n\n"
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

# ========================================
# SETUP INSTRUCTIONS
# ========================================

"""
STEP-BY-STEP SETUP:

1. COPY THE CODE ABOVE into your bot's main file

2. CHANGE THE WELCOME_CHANNEL_ID:
   - Right-click on the channel where you want welcome messages posted
   - Select "Copy ID" (Developer Mode must be enabled)
   - Replace the number in WELCOME_CHANNEL_ID = 1234567890123456789

3. MAKE SURE YOUR BOT HAS THESE PERMISSIONS:
   - Send Messages
   - Manage Webhooks
   - Use Slash Commands
   - Send Messages in DMs

4. ENABLE THESE INTENTS in Discord Developer Portal:
   - Message Content Intent
   - Server Members Intent
   - Presence Intent

5. RESTART YOUR BOT

That's it! New members will now get a welcome DM with a "Say Hi!" button.
When they click it, their message will appear in your welcome channel with their profile picture and name.

TROUBLESHOOTING:
- If webhooks don't work, the bot will fall back to regular messages
- Make sure the bot has "Manage Webhooks" permission in the welcome channel
- Check that the channel ID is correct
""" 