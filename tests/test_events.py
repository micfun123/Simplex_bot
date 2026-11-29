import asyncio
from unittest.mock import AsyncMock, MagicMock

from cogs.events import Events


def channel(can_send):
    c = MagicMock(send=AsyncMock())
    c.permissions_for.return_value.send_messages = can_send
    return c


def test_terms_notice_uses_first_channel_it_can_send_in():
    blocked, allowed = channel(False), channel(True)
    guild = MagicMock(system_channel=blocked, text_channels=[blocked, allowed])
    asyncio.run(Events(MagicMock()).send_terms_notice(guild))
    blocked.send.assert_not_awaited()
    assert "Terms of Service" in allowed.send.await_args.kwargs["embed"].description


def test_terms_notice_skipped_without_any_sendable_channel():
    guild = MagicMock(system_channel=None, text_channels=[channel(False)])
    asyncio.run(Events(MagicMock()).send_terms_notice(guild))  # must not raise
