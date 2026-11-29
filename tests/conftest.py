import asyncio
import os

# bot.py exits on import without a token; tests never connect
os.environ.setdefault("DISCORD_TOKEN", "test-token")
# Python 3.12+ has no implicit loop, and discord.Client grabs one at import time
asyncio.set_event_loop(asyncio.new_event_loop())
