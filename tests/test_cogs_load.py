import asyncio
import os
from pathlib import Path

import pytest

import bot

COGS = sorted(p.stem for p in Path("cogs").glob("*.py"))


@pytest.mark.parametrize("cog", COGS)
def test_cog_loads(cog, tmp_path, monkeypatch):
    # Cogs open databases relative to the working directory
    monkeypatch.syspath_prepend(os.getcwd())
    monkeypatch.chdir(tmp_path)
    (tmp_path / "databases").mkdir()

    # Like bot.py's main(): some cogs start background tasks on load
    async def load():
        bot.bot.load_extension(f"cogs.{cog}")
        bot.bot.unload_extension(f"cogs.{cog}")

    asyncio.run(load())
