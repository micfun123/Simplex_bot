import asyncio
import os
import sqlite3
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from cogs.leveling import Leveling

GUILD_ID = 1


@pytest.fixture
def cog(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    os.mkdir("databases")
    with sqlite3.connect("databases/leveling.db") as db:
        db.execute("CREATE TABLE guild_config (guild_id INTEGER PRIMARY KEY, enabled INTEGER DEFAULT 1, wipe_on_leave INTEGER DEFAULT 0)")
        db.execute("CREATE TABLE ignored_channels (guild_id INTEGER, channel_id INTEGER, PRIMARY KEY (guild_id, channel_id))")
        db.execute("CREATE TABLE user_levels (guild_id INTEGER, user_id INTEGER, xp INTEGER DEFAULT 0, level INTEGER DEFAULT 0, total_xp INTEGER DEFAULT 0, PRIMARY KEY (guild_id, user_id))")
        db.executemany("INSERT INTO user_levels (guild_id, user_id, xp) VALUES (?, ?, 50)", [(GUILD_ID, 5), (GUILD_ID, 6), (2, 5)])
    return Leveling(MagicMock())


def rows():
    with sqlite3.connect("databases/leveling.db") as db:
        return sorted(db.execute("SELECT guild_id, user_id FROM user_levels").fetchall())


def leave(cog, user_id):
    asyncio.run(cog.on_member_remove(SimpleNamespace(id=user_id, guild=SimpleNamespace(id=GUILD_ID))))


def test_xp_kept_on_leave_by_default(cog):
    leave(cog, 5)
    assert rows() == [(1, 5), (1, 6), (2, 5)]


def test_xp_wiped_on_leave_when_enabled(cog):
    with sqlite3.connect("databases/leveling.db") as db:
        db.execute("INSERT INTO guild_config (guild_id, wipe_on_leave) VALUES (?, 1)", (GUILD_ID,))
    leave(cog, 5)
    # Only that member in that server
    assert rows() == [(1, 6), (2, 5)]
