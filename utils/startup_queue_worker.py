# Runs that loop and reads Discord's retry delay, because the wait, the retry, and the worker loop are mechanics the queue object should call.

from __future__ import annotations

import asyncio

import discord


def retry_after_seconds(exc: BaseException) -> float | None:
    status, retry = getattr(exc, 'status', None), getattr(exc, 'retry_after', None)
    if status != 429 and not (retry is not None and type(exc).__name__ == 'RateLimited'):
        return None
    try:
        return max(0.5, float(retry)) if retry is not None else 1.0
    except (TypeError, ValueError):
        return 1.0


class QueueWorkerMixin:
    async def _execute_coro(self, item) -> None:
        coro = item() if callable(item) and not asyncio.iscoroutine(item) else item
        if not asyncio.iscoroutine(coro):
            return
        for attempt in range(1, 6):
            try:
                await coro
                return
            except (discord.Forbidden, discord.NotFound):
                return
            except (discord.HTTPException, discord.RateLimited) as exc:
                retry = retry_after_seconds(exc)
                if retry is not None and attempt < 5:
                    await asyncio.sleep(retry)
                    if callable(item) and not asyncio.iscoroutine(item):
                        coro = item()
                        continue
                    return
                return

    async def _run_one(self, item) -> None:
        if self._sem is None:
            await self._execute_coro(item)
        else:
            async with self._sem:
                await self._execute_coro(item)

    async def run_queue(self) -> None:
        if self._worker_started:
            return
        self._worker_started, self._wake = True, asyncio.Event()
        self._sem = asyncio.Semaphore(self._concurrency)
        if self._wait_after_ready:
            await asyncio.sleep(self._wait_after_ready)
        processed, initial_count = 0, len(self._tasks)
        quarter_1 = half = quarter_3 = False
        if self._track_initial and not initial_count:
            self._mark_initial_startup_done(0)
        elif self._track_initial:
            print(f'{self.name}:   (  {initial_count} )')

        def check_milestones() -> None:
            nonlocal quarter_1, half, quarter_3
            if not self._track_initial or self._initial_milestones_done:
                return
            total = processed + len(self._tasks)
            if total <= 0:
                return
            if total >= 4 and processed >= total // 4 and not quarter_1:
                print(f'{self.name}:   ({total // 4}  {total})')
                quarter_1 = True
            if total >= 2 and processed >= total // 2 and not half:
                print(f'{self.name}:  ({total // 2}  {total})')
                half = True
            if total >= 4 and processed >= (3 * total) // 4 and not quarter_3:
                print(f'{self.name}:   ({(3 * total) // 4}  {total})')
                quarter_3 = True
        while True:
            in_flight: set[asyncio.Task] = set()
            while self._tasks or in_flight:
                while self._tasks and len(in_flight) < self._concurrency:
                    item = self._tasks.popleft()
                    async def wrapped(current=item):
                        await self._run_one(current)
                        await asyncio.sleep(self._delay)
                    in_flight.add(asyncio.create_task(wrapped()))
                if not in_flight:
                    break
                done, in_flight = await asyncio.wait(in_flight, return_when=asyncio.FIRST_COMPLETED)
                for task in done:
                    try:
                        await task
                    except Exception:
                        pass
                    processed += 1
                    check_milestones()
            if self._track_initial and not self._initial_milestones_done:
                self._mark_initial_startup_done(processed)
            assert self._wake is not None
            self._wake.clear()
            if not self._tasks:
                await self._wake.wait()

    def get_wait_after_ready_seconds(self) -> float:
        return self._wait_after_ready
