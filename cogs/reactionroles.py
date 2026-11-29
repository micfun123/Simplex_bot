import discord
from discord.ext import commands
from discord import option
import aiosqlite
import sqlite3
import asyncio
import logging

# Setup logging
logger = logging.getLogger("simplex.reactionroles")

class ReactionRoles(commands.Cog):
    """🛠️ Let users pick roles with buttons or emoji reactions!"""
    
    def __init__(self, bot):
        self.bot = bot
        self.db_path = "databases/reactionroles.db"
        with sqlite3.connect(self.db_path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS reactionrole_menus (message_id INTEGER PRIMARY KEY, guild_id INTEGER)")

    # Slash Command Group for Reaction Roles
    rr = discord.SlashCommandGroup("reactionroles", "Manage button and emoji reaction roles")

    @rr.command(name="add", description="Add a role to the reaction roles list")
    @commands.has_permissions(manage_roles=True)
    @option("role", discord.Role, description="The role to add")
    @option("emoji", str, description="An emoji for this role (for the button menu)", default=None)
    async def add_role(self, ctx, role: discord.Role, emoji: str = None):
        """Add a role to the self-assign button menu."""
        if role.position >= ctx.guild.me.top_role.position:
            return await ctx.respond("❌ That role is above my highest role!", ephemeral=True)

        async with aiosqlite.connect(self.db_path) as db:
            # Check if already exists
            async with db.execute("SELECT * FROM reactionroles WHERE guild_id = ? AND role_id = ?", (ctx.guild.id, role.id)) as cursor:
                if await cursor.fetchone():
                    return await ctx.respond(f"❌ **{role.name}** is already in the list.", ephemeral=True)
            
            await db.execute("INSERT INTO reactionroles (guild_id, role_id, emoji) VALUES (?, ?, ?)", (ctx.guild.id, role.id, emoji))
            await db.commit()
            
        embed = discord.Embed(title="✅ Reaction Role Added", color=discord.Color.green())
        embed.description = f"**{role.name}** has been added to the system."
        if emoji:
            embed.add_field(name="Emoji", value=emoji)
        embed.set_footer(text="Use /reactionroles send_menu to post the buttons and emoji reactions. Use /autorole for join roles.")
        await ctx.respond(embed=embed)

    @rr.command(name="remove", description="Remove a role from the reaction roles list")
    @commands.has_permissions(manage_roles=True)
    @option("role", discord.Role, description="The role to remove")
    async def remove_role(self, ctx, role: discord.Role):
        """Remove a role from the system."""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT * FROM reactionroles WHERE guild_id = ? AND role_id = ?", (ctx.guild.id, role.id)) as cursor:
                if not await cursor.fetchone():
                    return await ctx.respond(f"❌ **{role.name}** is not in the list.", ephemeral=True)
            
            await db.execute("DELETE FROM reactionroles WHERE guild_id = ? AND role_id = ?", (ctx.guild.id, role.id))
            await db.commit()
            
        await ctx.respond(f"✅ Removed **{role.name}** from the reaction roles system.")

    @rr.command(name="list", description="List all reaction roles for this server")
    @commands.has_permissions(manage_roles=True)
    async def list_roles(self, ctx):
        """Show all roles currently configured."""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT role_id, emoji FROM reactionroles WHERE guild_id = ?", (ctx.guild.id,)) as cursor:
                rows = await cursor.fetchall()
                
        if not rows:
            return await ctx.respond("❌ No reaction roles have been set up yet.")
            
        embed = discord.Embed(title=f"📋 Reaction Roles for {ctx.guild.name}", color=discord.Color.blue())
        description = ""
        for role_id, emoji in rows:
            role = ctx.guild.get_role(role_id)
            emoji_str = f"{emoji} " if emoji else ""
            if role:
                description += f"- {emoji_str}{role.mention}\n"
            else:
                description += f"- {emoji_str}Unknown Role (`{role_id}`)\n"
        
        embed.description = description
        await ctx.respond(embed=embed)

    @rr.command(name="send_menu", description="Send the reaction role menu (buttons and emoji reactions)")
    @commands.has_permissions(manage_roles=True)
    @option("message", str, description="Custom message for the menu", default="Click the buttons below to pick your roles!")
    async def send_menu(self, ctx, message: str):
        """Create a button menu for self-assigning roles. Reacting with a role's emoji also works."""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT role_id, emoji FROM reactionroles WHERE guild_id = ?", (ctx.guild.id,)) as cursor:
                rows = await cursor.fetchall()
                
        if not rows:
            return await ctx.respond("❌ No roles set up. Use `/reactionroles add` first.", ephemeral=True)

        # Buttons carry no callback: on_interaction handles rr_ ids so menus keep working after a restart
        view = discord.ui.View(timeout=None)
        emojis = []
        
        for role_id, emoji in rows:
            role = ctx.guild.get_role(role_id)
            if not role: continue
            
            view.add_item(discord.ui.Button(
                label=role.name,
                style=discord.ButtonStyle.secondary,
                emoji=emoji,
                custom_id=f"rr_{role_id}"
            ))
            if emoji:
                emojis.append(emoji)

        if not view.children:
            return await ctx.respond("❌ None of the configured roles could be found.", ephemeral=True)

        embed = discord.Embed(title="🎭 Role Selection", description=message, color=discord.Color.purple())
        menu = await ctx.channel.send(embed=embed, view=view)

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("INSERT INTO reactionrole_menus (message_id, guild_id) VALUES (?, ?)", (menu.id, ctx.guild.id))
            await db.commit()

        for emoji in emojis:
            try:
                await menu.add_reaction(emoji)
            except discord.HTTPException as e:
                logger.warning(f"Could not add reaction {emoji} in guild {ctx.guild.id}: {e}")

        await ctx.respond("✅ Reaction role menu sent!", ephemeral=True)

    async def _is_menu_role(self, guild_id, role_id):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT 1 FROM reactionroles WHERE guild_id = ? AND role_id = ?", (guild_id, role_id)) as cursor:
                return await cursor.fetchone() is not None

    async def _reaction_role(self, payload):
        """Role for a reaction on one of our menus, or None."""
        if not payload.guild_id:
            return None
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT 1 FROM reactionrole_menus WHERE message_id = ?", (payload.message_id,)) as cursor:
                if not await cursor.fetchone():
                    return None
            async with db.execute("SELECT role_id, emoji FROM reactionroles WHERE guild_id = ?", (payload.guild_id,)) as cursor:
                rows = await cursor.fetchall()
        role_id = match_emoji(rows, str(payload.emoji))
        guild = self.bot.get_guild(payload.guild_id)
        return guild.get_role(role_id) if guild and role_id else None

    @commands.Cog.listener()
    async def on_interaction(self, interaction):
        """Toggle a role when a menu button is clicked."""
        custom_id = (interaction.data or {}).get("custom_id", "")
        if interaction.type != discord.InteractionType.component or not custom_id.startswith("rr_") or not interaction.guild:
            return

        role = interaction.guild.get_role(int(custom_id[3:]))
        # Old menus may still show roles that were removed from the list
        if not role or not await self._is_menu_role(interaction.guild.id, role.id):
            return await interaction.response.send_message("❌ This role is no longer available.", ephemeral=True)

        try:
            if role in interaction.user.roles:
                await interaction.user.remove_roles(role, reason="Simplex Reaction Role System")
                await interaction.response.send_message(f"✅ Removed **{role.name}**", ephemeral=True)
            else:
                await interaction.user.add_roles(role, reason="Simplex Reaction Role System")
                await interaction.response.send_message(f"✅ Added **{role.name}**", ephemeral=True)
        except discord.Forbidden:
            await interaction.response.send_message("❌ Missing permissions.", ephemeral=True)

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        if not payload.member or payload.member.bot:
            return
        role = await self._reaction_role(payload)
        if role:
            try:
                await payload.member.add_roles(role, reason="Simplex Reaction Role System")
            except discord.HTTPException as e:
                logger.error(f"Failed to add reaction role in guild {payload.guild_id}: {e}")

    @commands.Cog.listener()
    async def on_raw_reaction_remove(self, payload):
        role = await self._reaction_role(payload)
        if not role:
            return
        member = role.guild.get_member(payload.user_id)
        if member and not member.bot:
            try:
                await member.remove_roles(role, reason="Simplex Reaction Role System")
            except discord.HTTPException as e:
                logger.error(f"Failed to remove reaction role in guild {payload.guild_id}: {e}")

def match_emoji(rows, emoji):
    """Role id whose stored emoji matches the reacted one, ignoring the variation selector Discord may add or drop."""
    emoji = emoji.replace("\ufe0f", "")
    for role_id, stored in rows:
        if stored and stored.replace("\ufe0f", "") == emoji:
            return role_id
    return None

def setup(bot):
    bot.add_cog(ReactionRoles(bot))
