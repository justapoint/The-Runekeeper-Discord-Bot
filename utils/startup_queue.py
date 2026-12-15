# Queues those calls and blocks commands while the startup queue is still running, because startup sends a lot of messages, and Discord answers 429 unless the sends wait their turn.

"""Discord queues with a pause between tasks and a retry on 429."""

from __future__ import annotations

from collections import deque
from collections.abc import Coroutine
from typing import Any, Callable

import discord
from discord.ext import commands

from utils.settings import BACKGROUND_QUEUE_CONCURRENCY, BACKGROUND_QUEUE_DELAY_SECONDS, STARTUP_QUEUE_DELAY_SECONDS, STARTUP_QUEUE_WAIT_AFTER_READY_SECONDS
from utils.startup_queue_worker import QueueWorkerMixin, retry_after_seconds

TaskItem = Coroutine[Any, Any, None] | Callable[[], Coroutine[Any, Any, None]]


class StartupCommandsBlocked(commands.CheckFailure):
    pass


_retry_after_seconds = retry_after_seconds


class PacedDiscordQueue(QueueWorkerMixin):
    """A queue that pauses between tasks and retries on 429."""

    __slots__ = (
        'name',
        '_tasks',
        '_delay',
        '_wait_after_ready',
        '_wake',
        '_worker_started',
        '_initial_milestones_done',
        '_track_initial',
        '_concurrency',
        '_sem',
    )

    def __init__(
        self,
        name: str,
        *,
        delay: float,
        wait_after_ready: float = 0.0,
        track_initial: bool = False,
        concurrency: int = 1,
    ):
        """Stores the name, the delay, and whether this queue gates commands, because startup posts and background deletes need their own pace."""
        self.name = name
        self._tasks: deque[TaskItem] = deque()
        self._delay = delay
        self._wait_after_ready = wait_after_ready
        self._wake: asyncio.Event | None = None
        self._worker_started = False
        self._initial_milestones_done = False
        self._track_initial = track_initial
        self._concurrency = max(1, int(concurrency))
        self._sem: asyncio.Semaphore | None = None

    def is_initial_startup_done(self) -> bool:
        """Returns True when this queue does not gate commands, or when that first pass is done, because commands open to everyone only after the startup posts have finished."""
        if not self._track_initial:
            return True
        return self._initial_milestones_done

    def can_run_commands(self, user: discord.abc.User, guild: discord.Guild | None) -> bool:
        """Returns True for that owner, and for everyone once startup is done, because during startup only the server owner may run commands."""
        if not self._track_initial or self._initial_milestones_done:
            return True
        if guild is not None and user.id == guild.owner_id:
            return True
        return False

    def add_task(self, coro: TaskItem) -> None:
        """Appends the coroutine and wakes the worker, because panels and deletes are scheduled instead of fired all at once."""
        self._tasks.append(coro)
        if self._wake is not None:
            self._wake.set()

    def add_delete(self, bot: discord.Client, channel_id: int, message_id: int) -> None:
        """Queues a fetch and delete for that message, because old panel messages are removed by id after the new ones are up."""

        async def _delete() -> None:
            """Fetches the message and deletes it, and stays quiet when it is already gone, because the delete itself runs later, inside the queue."""
            try:
                channel = bot.get_channel(channel_id)
                if channel and isinstance(channel, discord.TextChannel):
                    msg = await channel.fetch_message(message_id)
                    await msg.delete()
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                pass
            except Exception:
                pass

        self.add_task(_delete)

    def _mark_initial_startup_done(self, processed: int) -> None:
        """Records that and prints how many tasks ran, because the command gate opens when the startup queue has drained."""
        if not self._track_initial or self._initial_milestones_done:
            return
        self._initial_milestones_done = True
        print(f'{self.name}:    ({processed})')

startup_queue = PacedDiscordQueue(
    'Startup queue',
    delay=STARTUP_QUEUE_DELAY_SECONDS,
    wait_after_ready=STARTUP_QUEUE_WAIT_AFTER_READY_SECONDS,
    track_initial=True,
    concurrency=1,
)

background_queue = PacedDiscordQueue(
    'Background queue',
    delay=BACKGROUND_QUEUE_DELAY_SECONDS,
    wait_after_ready=0.0,
    track_initial=False,
    concurrency=BACKGROUND_QUEUE_CONCURRENCY,
)

StartupQueue = PacedDiscordQueue
