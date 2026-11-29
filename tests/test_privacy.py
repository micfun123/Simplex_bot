import asyncio
import json
import os
import sqlite3
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from cogs import privacy
from cogs.privacy import GUILD_TABLES, USER_TABLES, Privacy

USER, OTHER_USER, GUILD, OTHER_GUILD = 5, 6, 1, 2


@pytest.fixture
def dbs(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    os.mkdir("databases")
    with sqlite3.connect("databases/leveling.db") as db:
        db.execute("CREATE TABLE user_levels (guild_id INTEGER, user_id INTEGER, xp INTEGER)")
        db.executemany("INSERT INTO user_levels VALUES (?, ?, 10)", [(GUILD, USER), (OTHER_GUILD, USER), (GUILD, OTHER_USER)])
        db.execute("CREATE TABLE guild_config (guild_id INTEGER)")
        db.executemany("INSERT INTO guild_config VALUES (?)", [(GUILD,), (OTHER_GUILD,)])
    with sqlite3.connect("databases/birthdays.db") as db:
        db.execute("CREATE TABLE user_birthdays (user_id INTEGER PRIMARY KEY, birthday TEXT)")
        db.execute("INSERT INTO user_birthdays VALUES (?, '01/02')", (USER,))
    with sqlite3.connect("databases/rss.db") as db:
        db.execute("CREATE TABLE rss (name text, url text, channel text, guild text, lastpost text)")
        db.execute("INSERT INTO rss (guild) VALUES (?)", (str(GUILD),))
    # counting.db and every other table are missing on purpose: they must be skipped


def count(path, table, where=""):
    with sqlite3.connect(path) as db:
        return db.execute(f"SELECT COUNT(*) FROM {table} {where}").fetchone()[0]


def test_export_user(dbs):
    data = asyncio.run(privacy.export_user(USER))
    assert len(data["leveling.db:user_levels"]) == 2
    assert data["birthdays.db:user_birthdays"] == [{"user_id": USER, "birthday": "01/02"}]


def test_delete_user_data_everywhere_only_for_that_user(dbs):
    assert asyncio.run(privacy.delete_rows(USER_TABLES, USER)) == 3
    assert count("databases/leveling.db", "user_levels") == 1  # OTHER_USER kept
    assert count("databases/birthdays.db", "user_birthdays") == 0
    assert asyncio.run(privacy.export_user(USER)) == {}


def test_delete_guild_data_matches_text_columns(dbs):
    removed = asyncio.run(privacy.delete_rows(GUILD_TABLES, GUILD))
    assert removed == 4  # 2 user_levels + guild_config + rss
    assert count("databases/rss.db", "rss") == 0
    assert count("databases/leveling.db", "user_levels", f"WHERE guild_id = {OTHER_GUILD}") == 1


def make_cog(in_guilds=()):
    bot = MagicMock(prefixes={str(GUILD): "!", str(OTHER_GUILD): "?"})
    bot.get_guild.side_effect = lambda gid: object() if gid in in_guilds else None
    cog = Privacy.__new__(Privacy)  # skip __init__ so the real task loop isn't started
    cog.bot, cog.db_path = bot, "databases/privacy.db"
    return cog


def mark_removed(cog, guild_id, days_ago):
    asyncio.run(cog.on_guild_remove(SimpleNamespace(id=guild_id)))
    when = (datetime.now(timezone.utc) - timedelta(days=days_ago)).isoformat()
    with sqlite3.connect(cog.db_path) as db:
        db.execute("UPDATE removed_guilds SET removed_at = ? WHERE guild_id = ?", (when, guild_id))


def test_purge_only_after_retention_period(dbs):
    cog = make_cog()
    mark_removed(cog, GUILD, days_ago=31)
    mark_removed(cog, OTHER_GUILD, days_ago=5)
    asyncio.run(cog.purge_loop.coro(cog))

    assert count("databases/leveling.db", "guild_config", f"WHERE guild_id = {GUILD}") == 0
    assert count("databases/leveling.db", "guild_config", f"WHERE guild_id = {OTHER_GUILD}") == 1
    assert cog.bot.prefixes == {str(OTHER_GUILD): "?"}
    assert json.load(open("prefixes.json")) == {str(OTHER_GUILD): "?"}
    assert count(cog.db_path, "removed_guilds") == 1  # OTHER_GUILD still pending


def test_readded_guild_is_not_purged(dbs):
    cog = make_cog()
    mark_removed(cog, GUILD, days_ago=31)
    asyncio.run(cog.on_guild_join(SimpleNamespace(id=GUILD)))
    asyncio.run(cog.purge_loop.coro(cog))
    assert count("databases/leveling.db", "guild_config", f"WHERE guild_id = {GUILD}") == 1


def test_guild_still_present_is_never_purged(dbs):
    cog = make_cog(in_guilds={GUILD})
    mark_removed(cog, GUILD, days_ago=31)
    asyncio.run(cog.purge_loop.coro(cog))
    assert count("databases/leveling.db", "guild_config", f"WHERE guild_id = {GUILD}") == 1
    assert count(cog.db_path, "removed_guilds") == 0


OWNER = 99


def test_delete_button_only_works_for_the_owner_who_asked(dbs):
    async def run():
        view = privacy.ConfirmDelete(OWNER, USER)
        assert not await view.interaction_check(MagicMock(user=SimpleNamespace(id=USER)))
        assert await view.interaction_check(MagicMock(user=SimpleNamespace(id=OWNER)))
        interaction = MagicMock()
        interaction.response.edit_message = AsyncMock()
        await view.confirm.callback(interaction)
        return interaction

    interaction = asyncio.run(run())
    assert asyncio.run(privacy.export_user(USER)) == {}
    assert "Deleted 3 records" in interaction.response.edit_message.await_args.kwargs["content"]


def test_export_command_sends_to_dm_not_channel(dbs):
    ctx = MagicMock(send=AsyncMock(), author=MagicMock(send=AsyncMock()))
    asyncio.run(Privacy.export_user_data.callback(make_cog(), ctx, USER))
    assert "file" in ctx.author.send.await_args.kwargs
    assert "file" not in ctx.send.await_args.kwargs
