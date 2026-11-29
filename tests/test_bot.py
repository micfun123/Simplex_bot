import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import discord

import bot


def message(guild_id=None):
    return SimpleNamespace(guild=SimpleNamespace(id=guild_id) if guild_id else None)


def test_get_prefix(monkeypatch):
    monkeypatch.setattr(bot, "prefixes", {"42": "!"})
    assert bot.get_prefix(None, message()) == "."
    assert bot.get_prefix(None, message(1)) == "."
    assert bot.get_prefix(None, message(42)) == "!"


def test_load_prefixes(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert bot.load_prefixes() == {}
    (tmp_path / "prefixes.json").write_text("not json")
    assert bot.load_prefixes() == {}
    (tmp_path / "prefixes.json").write_text(json.dumps({"1": "?"}))
    assert bot.load_prefixes() == {"1": "?"}


def ctx():
    return MagicMock(send=AsyncMock(), channel=MagicMock(purge=AsyncMock()))


def test_clear_rejects_non_positive_amounts():
    c = ctx()
    asyncio.run(bot.clear.callback(c, 0))
    c.channel.purge.assert_not_awaited()

    asyncio.run(bot.clear.callback(c, 3))
    c.channel.purge.assert_awaited_once_with(limit=4)


def test_echo_does_not_ping():
    c = ctx()
    asyncio.run(bot.echo.callback(c, content="@everyone <@&1>"))
    mentions = c.send.await_args.kwargs["allowed_mentions"]
    assert mentions.to_dict() == discord.AllowedMentions.none().to_dict()
