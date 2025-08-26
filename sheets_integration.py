import os
import discord
from google.oauth2 import service_account
from googleapiclient.discovery import build
import json
from typing import List, Dict, Optional, Tuple

# Google Sheets API setup
SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']

class GoogleSheetsManager:
    def __init__(self):
        self.creds = None
        self.service = None
        self.spreadsheet_id = os.getenv('GOOGLE_SHEETS_SPREADSHEET_ID')
        self.range_name = os.getenv('GOOGLE_SHEETS_RANGE', 'Sheet1!A:Z')
        self.credentials_file = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE', 'credentials.json')
        
    def authenticate(self):
        """Authenticate with Google Sheets API using service account"""
        try:
            # Try to load service account credentials
            if os.path.exists(self.credentials_file):
                self.creds = service_account.Credentials.from_service_account_file(
                    self.credentials_file, scopes=SCOPES)
                self.service = build('sheets', 'v4', credentials=self.creds)
                return True
            else:
                raise FileNotFoundError(
                    f"Credentials file '{self.credentials_file}' not found. "
                    "Please download your Google Sheets API service account credentials and save as 'credentials.json'"
                )
        except Exception as e:
            print(f"Error authenticating with service account: {e}")
            raise
    
    def get_sheet_data(self) -> List[List]:
        """Fetch data from Google Sheets"""
        if not self.service:
            self.authenticate()
        
        try:
            sheet = self.service.spreadsheets()
            result = sheet.values().get(
                spreadsheetId=self.spreadsheet_id,
                range=self.range_name
            ).execute()
            
            values = result.get('values', [])
            return values
        except Exception as e:
            print(f"Error fetching sheet data: {e}")
            return []
    
    def search_player(self, search_term: str) -> List[Dict]:
        """Search for a player in the spreadsheet"""
        data = self.get_sheet_data()
        if not data:
            return []
        
        # Assume first row contains headers
        headers = data[0] if data else []
        results = []
        
        # Convert search term to lowercase for case-insensitive search
        search_lower = search_term.lower()
        
        for row in data[1:]:  # Skip header row
            # Pad row to match header length
            while len(row) < len(headers):
                row.append("")
            
            # Create a dictionary of the row data
            row_dict = dict(zip(headers, row))
            
            # Search in common fields (adjust field names as needed)
            searchable_fields = [
                'discord_name', 'discord id', 'discord_id', 'discord name',
                'game_id', 'game id', 'player_id', 'player id',
                'username', 'name', 'id',
                'DC昵称', '游戏ID', '是否流失', '完成自我介绍', '奖励已发送（50钻石）'
            ]
            
            found = False
            for field in searchable_fields:
                if field in row_dict and search_lower in str(row_dict[field]).lower():
                    found = True
                    break
            
            if found:
                results.append(row_dict)
        
        return results

def create_player_embed(player_data: Dict, search_term: str) -> discord.Embed:
    """Create a Discord embed for player information"""
    embed = discord.Embed(
        title="🎮 Player Information",
        description=f"Search results for: **{search_term}**",
        color=0x00ff00
    )
    
    # Add fields for each piece of information
    for key, value in player_data.items():
        if value and str(value).strip():  # Only show non-empty values
            # Format the key name nicely
            formatted_key = key.replace('_', ' ').title()
            embed.add_field(
                name=formatted_key,
                value=str(value),
                inline=True
            )
    
    embed.set_footer(text="📊 Data from Google Sheets")
    embed.timestamp = discord.utils.utcnow()
    
    return embed

def create_search_results_embed(results: List[Dict], search_term: str) -> discord.Embed:
    """Create an embed showing multiple search results"""
    if not results:
        embed = discord.Embed(
            title="❌ No Players Found",
            description=f"No players found matching: **{search_term}**",
            color=0xff0000
        )
        embed.set_footer(text="Try searching with a different term")
        return embed
    
    if len(results) == 1:
        return create_player_embed(results[0], search_term)
    
    # Multiple results
    embed = discord.Embed(
        title="🔍 Multiple Players Found",
        description=f"Found {len(results)} players matching: **{search_term}**",
        color=0xffff00
    )
    
    for i, player in enumerate(results[:10], 1):  # Limit to 10 results
        # Try to get a display name from common fields
        display_name = (
            player.get('discord_name') or 
            player.get('discord name') or 
            player.get('username') or 
            player.get('name') or 
            f"Player {i}"
        )
        
        # Get additional info
        game_id = player.get('game_id') or player.get('game id', 'N/A')
        discord_id = player.get('discord_id') or player.get('discord id', 'N/A')
        
        embed.add_field(
            name=f"{i}. {display_name}",
            value=f"Game ID: {game_id}\nDiscord ID: {discord_id}",
            inline=False
        )
    
    if len(results) > 10:
        embed.set_footer(text=f"Showing first 10 of {len(results)} results. Try a more specific search.")
    
    return embed 