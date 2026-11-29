import asyncio
import os
import sqlite3
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import discord
import pytest

from cogs.reactionroles import ReactionRoles, match_emoji

GUILD_ID, ROLE_ID, MENU_ID = 1, 10, 100


@pytest.fixture
def cog(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    os.mkdir("databases")
    with sqlite3.connect("databases/reactionroles.db") as db:
        db.execute("CREATE TABLE reactionroles(guild_id int, role_id int, emoji text)")
        db.execute("INSERT INTO reactionroles VALUES (?, ?, ?)", (GUILD_ID, ROLE_ID, "🎙️"))
    role = SimpleNamespace(id=ROLE_ID, name="Mic")
    guild = MagicMock(id=GUILD_ID)
    guild.get_role.side_effect = lambda rid: role if rid == ROLE_ID else None
    role.guild = guild
    bot = MagicMock()
    bot.get_guild.return_value = guild
    cog = ReactionRoles(bot)
    with sqlite3.connect("databases/reactionroles.db") as db:
        db.execute("INSERT INTO reactionrole_menus VALUES (?, ?)", (MENU_ID, GUILD_ID))
    return cog, guild, role


def member(roles=()):
    return MagicMock(bot=False, roles=list(roles), add_roles=AsyncMock(), remove_roles=AsyncMock())


def test_match_emoji_ignores_variation_selector():
    rows = [(1, "😻"), (2, "🎙️"), (3, None), (4, "<:py:123>")]
    assert match_emoji(rows, "🎙") == 2
    assert match_emoji(rows, "<:py:123>") == 4
    assert match_emoji(rows, "🦀") is None


def button_click(guild, user, custom_id):
    return MagicMock(
        type=discord.InteractionType.component,
        data={"custom_id": custom_id},
        guild=guild,
        user=user,
        response=MagicMock(send_message=AsyncMock()),
    )


def test_button_toggles_role(cog):
    cog, guild, role = cog
    user = member()
    asyncio.run(cog.on_interaction(button_click(guild, user, f"rr_{ROLE_ID}")))
    user.add_roles.assert_awaited_once()

    user = member([role])
    asyncio.run(cog.on_interaction(button_click(guild, user, f"rr_{ROLE_ID}")))
    user.remove_roles.assert_awaited_once()


def test_button_for_removed_role_is_refused(cog):
    cog, guild, role = cog
    with sqlite3.connect("databases/reactionroles.db") as db:
        db.execute("DELETE FROM reactionroles")
    user = member()
    click = button_click(guild, user, f"rr_{ROLE_ID}")
    asyncio.run(cog.on_interaction(click))
    user.add_roles.assert_not_awaited()
    click.response.send_message.assert_awaited_once()


def test_reaction_only_counts_on_menu_messages(cog):
    cog, guild, role = cog
    user = member()
    payload = SimpleNamespace(guild_id=GUILD_ID, message_id=999, emoji="🎙", member=user, user_id=5)
    asyncio.run(cog.on_raw_reaction_add(payload))
    user.add_roles.assert_not_awaited()

    payload.message_id = MENU_ID
    asyncio.run(cog.on_raw_reaction_add(payload))
    user.add_roles.assert_awaited_once()

    guild.get_member.return_value = user
    asyncio.run(cog.on_raw_reaction_remove(payload))
    user.remove_roles.assert_awaited_once()
