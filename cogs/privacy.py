import discord
from discord.ext import commands, tasks
import aiosqlite
import io
import json
import logging
import os
from datetime import datetime, timedelta, timezone, time

# Setup logging
logger = logging.getLogger("simplex.privacy")

RETENTION_DAYS = 30

# (database, table, user column) for every table holding per-user data
USER_TABLES = [
    ("databases/leveling.db", "user_levels", "user_id"),
    ("databases/counting.db", "user_counts", "user_id"),
    ("databases/birthdays.db", "user_birthdays", "user_id"),
]

# (database, table, guild column) for every table holding per-server data
GUILD_TABLES = [
    ("databases/announcement.db", "server", "ServerID"),
    ("databases/autoroles.db", "autoroles", "guild_id"),
    ("databases/birthdays.db", "guild_config", "guild_id"),
    ("databases/counting.db", "counting", "guild_id"),
    ("databases/counting.db", "user_counts", "guild_id"),
    ("databases/Goodbye.db", "goodbye", "guild_id"),
    ("databases/Welcome.db", "welcome", "guild_id"),
    ("databases/leveling.db", "guild_config", "guild_id"),
    ("databases/leveling.db", "ignored_channels", "guild_id"),
    ("databases/leveling.db", "user_levels", "guild_id"),
    ("databases/log.db", "log", "GuildID"),
    ("databases/log.db", "log_ignore", "GuildID"),
    ("databases/mastodon.db", "mastodon", "guild_id"),
    ("databases/qotd.db", "qotd", "server_id"),
    ("databases/reactionroles.db", "reactionroles", "guild_id"),
    ("databases/reactionroles.db", "reactionrole_menus", "guild_id"),
    ("databases/rss.db", "rss", "guild"),  # TEXT column; SQLite affinity matches the int id
    ("databases/truthordare.db", "truthordare", "server_id"),
]


async def _existing(db, table):
    async with db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)) as cursor:
        return await cursor.fetchone() is not None


async def delete_rows(tables, target_id):
    """Delete every row matching target_id; returns the number of rows removed."""
    removed = 0
    for path, table, column in tables:
        if not os.path.exists(path):
            continue
        async with aiosqlite.connect(path) as db:
            if not await _existing(db, table):
                continue
            cursor = await db.execute(f'DELETE FROM "{table}" WHERE "{column}" = ?', (target_id,))
            removed += cursor.rowcount
            await db.commit()
    return removed


async def export_user(user_id):
    data = {}
    for path, table, column in USER_TABLES:
        if not os.path.exists(path):
            continue
        async with aiosqlite.connect(path) as db:
            if not await _existing(db, table):
                continue
            db.row_factory = aiosqlite.Row
            async with db.execute(f'SELECT * FROM "{table}" WHERE "{column}" = ?', (user_id,)) as cursor:
                rows = [dict(r) for r in await cursor.fetchall()]
        if rows:
            data[f"{os.path.basename(path)}:{table}"] = rows
    return data


class ConfirmDelete(discord.ui.View):
    def __init__(self, owner_id, user_id):
        super().__init__(timeout=60)
        self.owner_id = owner_id
        self.user_id = user_id

    async def interaction_check(self, interaction):
        return interaction.user.id == self.owner_id

    @discord.ui.button(label="Delete", style=discord.ButtonStyle.danger)
    async def confirm(self, button, interaction):
        removed = await delete_rows(USER_TABLES, self.user_id)
        logger.info(f"Deleted {removed} rows for user {self.user_id} on request")
        self.stop()
        await interaction.response.edit_message(content=f"✅ Deleted {removed} records for `{self.user_id}`.", view=None)

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary)
    async def cancel(self, button, interaction):
        self.stop()
        await interaction.response.edit_message(content="Cancelled. Nothing was deleted.", view=None)


class Privacy(commands.Cog):
    """🔒 Handle data requests and clean up after servers remove the bot."""

    def __init__(self, bot):
        self.bot = bot
        self.db_path = "databases/privacy.db"
        self.purge_loop.start()

    def cog_unload(self):
        self.purge_loop.cancel()

    # --- Data requests (bot owner only; users ask through support) ---

    @commands.command(name="exportuserdata", help="DM yourself the data held about a user")
    @commands.is_owner()
    async def export_user_data(self, ctx, user_id: int):
        data = await export_user(user_id)
        if not data:
            return await ctx.send(f"No personal data held for `{user_id}`.")
        file = discord.File(io.BytesIO(json.dumps(data, indent=2).encode()), filename=f"simplex-data-{user_id}.json")
        # DM so the export never lands in a shared channel
        await ctx.author.send(f"Data held for `{user_id}`:", file=file)
        await ctx.send("📬 Sent to your DMs.")

    @commands.command(name="deleteuserdata", help="Delete a user's XP, counting stats and birthday everywhere")
    @commands.is_owner()
    async def delete_user_data(self, ctx, user_id: int):
        data = await export_user(user_id)
        if not data:
            return await ctx.send(f"No personal data held for `{user_id}`.")
        records = sum(len(rows) for rows in data.values())
        await ctx.send(
            f"⚠️ Delete {records} records for `{user_id}` in every server? This can't be undone.",
            view=ConfirmDelete(ctx.author.id, user_id),
        )

    # --- Server data cleanup after removal ---

    async def _db(self):
        db = await aiosqlite.connect(self.db_path)
        await db.execute("CREATE TABLE IF NOT EXISTS removed_guilds (guild_id INTEGER PRIMARY KEY, removed_at TEXT)")
        return db

    @commands.Cog.listener()
    async def on_guild_remove(self, guild):
        db = await self._db()
        await db.execute(
            "INSERT OR REPLACE INTO removed_guilds (guild_id, removed_at) VALUES (?, ?)",
            (guild.id, datetime.now(timezone.utc).isoformat()),
        )
        await db.commit()
        await db.close()

    @commands.Cog.listener()
    async def on_guild_join(self, guild):
        # Re-added before the purge: keep its settings
        db = await self._db()
        await db.execute("DELETE FROM removed_guilds WHERE guild_id = ?", (guild.id,))
        await db.commit()
        await db.close()

    @tasks.loop(time=time(hour=3, minute=0))  # Runs at 3:00 AM UTC
    async def purge_loop(self):
        cutoff = (datetime.now(timezone.utc) - timedelta(days=RETENTION_DAYS)).isoformat()
        db = await self._db()
        async with db.execute("SELECT guild_id FROM removed_guilds WHERE removed_at < ?", (cutoff,)) as cursor:
            due = [r[0] for r in await cursor.fetchall()]

        for guild_id in due:
            # Never purge a server the bot is still in
            if self.bot.get_guild(guild_id) is None:
                removed = await delete_rows(GUILD_TABLES, guild_id)
                self._drop_prefix(guild_id)
                logger.info(f"Purged {removed} rows for guild {guild_id} removed over {RETENTION_DAYS} days ago")
            await db.execute("DELETE FROM removed_guilds WHERE guild_id = ?", (guild_id,))
        await db.commit()
        await db.close()

    @purge_loop.before_loop
    async def before_purge_loop(self):
        await self.bot.wait_until_ready()

    def _drop_prefix(self, guild_id):
        prefixes = getattr(self.bot, "prefixes", None)
        if prefixes is None or prefixes.pop(str(guild_id), None) is None:
            return
        with open("prefixes.json", "w") as f:
            json.dump(prefixes, f, indent=4)


def setup(bot):
    bot.add_cog(Privacy(bot))
