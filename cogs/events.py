import discord
from discord.ext import commands, tasks
from discord import option
import aiosqlite
import httpx
import os
import asyncio
import logging
from datetime import datetime, time



TERMS_URL = "https://github.com/micfun123/Simplex_bot/blob/main/TOS.md"
SUPPORT_URL = "https://discord.gg/d2gjWqFsTP"


class Events(commands.Cog):
    """Bot event listeners and handlers."""

    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        print("------------------------------------")
        print(f"✅ Logged in as {self.bot.user} (ID: {self.bot.user.id})")
        print("------------------------------------")
        await self.update_status()


    async def update_status(self):
            await self.bot.change_presence(
                activity=discord.Game(name=f"been a good boy on {len(self.bot.guilds)} servers!")
            )

    
    @commands.Cog.listener()
    async def on_guild_join(self, guild):
        await self.update_status()
        await self.send_terms_notice(guild)

    async def send_terms_notice(self, guild):
        """Tell a new server that using the bot means accepting the terms."""
        channels = [guild.system_channel] + guild.text_channels
        channel = next((c for c in channels if c and c.permissions_for(guild.me).send_messages), None)
        if not channel:
            return
        embed = discord.Embed(
            title="👋 Thanks for adding Simplex!",
            description=(
                f"By adding or using Simplex you agree to its [Terms of Service and Privacy Policy]({TERMS_URL}).\n\n"
                "Admins: please let your members know, for example by linking the terms in your rules channel. "
                "Anyone can see or delete their data with `/privacy my_data` and `/privacy delete_my_data`.\n\n"
                f"Use `/` or `.help` to see commands. Support: {SUPPORT_URL}"
            ),
            color=discord.Color.blue(),
        )
        try:
            await channel.send(embed=embed)
        except discord.HTTPException as e:
            logging.getLogger("simplex.events").warning(f"Could not send terms notice in guild {guild.id}: {e}")


    @commands.Cog.listener()
    async def on_guild_remove(self, guild):
        await self.update_status()

    @commands.command(name="status", help="Check the bot's current status")
    async def status(self, ctx):
        """Check the bot's current status."""
        await ctx.send(f"✅ I'm currently active in {len(self.bot.guilds)} servers!")
        await self.update_status()

def setup(bot):
    bot.add_cog(Events(bot))
