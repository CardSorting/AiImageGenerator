"""
Discord Views for subscription management
"""

import discord
import os
import logging

logger = logging.getLogger(__name__)

class SubscriptionButtonView(discord.ui.View):
    """Button view for subscription actions"""
    
    def __init__(self, server_invite_url: str):
        super().__init__(timeout=300)  # 5 minute timeout
        self.server_invite_url = server_invite_url
    
    @discord.ui.button(
        label="Join Server & Subscribe", 
        style=discord.ButtonStyle.green,
        emoji="🚀"
    )
    async def join_server_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Handle join server button click"""
        try:
            embed = discord.Embed(
                title="🎨 Welcome to the Creative Hive!",
                description=f"Click the link below to join our Discord server and access subscription options:",
                color=0x00ff00
            )
            
            embed.add_field(
                name="🔗 Server Invite",
                value=f"**[Join Our Discord Server]({self.server_invite_url})**",
                inline=False
            )
            
            embed.add_field(
                name="📋 Next Steps",
                value=(
                    "1. Join the server using the link above\n"
                    "2. Look for subscription options in the server\n"
                    "3. Choose your tier and subscribe\n"
                    "4. Return here to start creating!"
                ),
                inline=False
            )
            
            embed.set_footer(text="🐝 We're excited to have you in the hive!")
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except Exception as e:
            logger.error(f"Error in join server button: {e}")
            await interaction.response.send_message(
                "❌ Sorry, there was an error. Please try the `/subscribe` command instead.",
                ephemeral=True
            )
    
    @discord.ui.button(
        label="Check My Credits", 
        style=discord.ButtonStyle.blurple,
        emoji="💎"
    )
    async def check_credits_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Handle check credits button click"""
        try:
            # Import here to avoid circular imports
            from bot import bot
            
            embed = bot.credit_service.create_subscription_embed(interaction.user)
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except Exception as e:
            logger.error(f"Error in check credits button: {e}")
            await interaction.response.send_message(
                "❌ Sorry, there was an error checking your credits. Please try the `/credits` command instead.",
                ephemeral=True
            )