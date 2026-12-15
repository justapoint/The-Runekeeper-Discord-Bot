# Collects those counts and flushes them, and it holds the fallback favorite-word list, because message and word counts arrive faster than MySQL should be written, so they are buffered first.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import datetime, timedelta, timezone

from utils.database import db
from utils.random_utils import choice
from utils.settings import (
    DEFAULT_USER_COINS,
    LEVELS_VOICE_XP_TICK_SECONDS,
    LEVELS_XP_COOLDOWN,
    USER_ORPHAN_GC_BATCH_DELAY_SECONDS,
    USER_ORPHAN_GC_BATCH_SIZE,
    USER_STATS_FLUSH_WORD_THRESHOLD,
    USER_STATS_WORD_SPAM_JACCARD,
    USER_WORDS_GC_HOUR_UTC,
    USER_WORDS_GC_MIN_COUNT,
    USER_WORDS_GC_WEEKDAY,
)
from utils.word_normalizer import extract_russian_lemmas


class UserStatsBufferMixin:
    def _init_buffers(self) -> None:
        self._lock = asyncio.Lock()
        self._stats_buffer = defaultdict(
            lambda: {'messages_total': 0, 'messages_xp': 0, 'voice_ticks': 0}
        )
        self._words_buffer = defaultdict(dict)
        self._pending_word_tokens = 0
        self._last_message_lemmas: dict[int, frozenset[str]] = {}
        self._lemma_tasks: set[asyncio.Task] = set()
        self._lemma_chain: dict[int, asyncio.Task] = {}

    def record_message(self, user_id: int, content: str):
        self._stats_buffer[user_id]['messages_total'] += 1
        if not content:
            return
        try:
            previous = self._lemma_chain.get(user_id)
            task = asyncio.get_running_loop().create_task(
                self._record_lemmas_async(user_id, content, previous)
            )
            self._lemma_chain[user_id] = task
            self._lemma_tasks.add(task)
            task.add_done_callback(self._lemma_tasks.discard)
        except RuntimeError:
            self._apply_lemmas(user_id, extract_russian_lemmas(content))

    async def _record_lemmas_async(
        self,
        user_id: int,
        content: str,
        previous: asyncio.Task | None,
    ) -> None:
        try:
            lemmas = await asyncio.to_thread(extract_russian_lemmas, content)
            if previous is not None:
                await asyncio.wait({previous})
            self._apply_lemmas(user_id, lemmas)
        except Exception:
            pass

    async def _await_lemma_tasks(self) -> None:
        pending = [task for task in self._lemma_tasks if not task.done()]
        if pending:
            await asyncio.gather(*pending, return_exceptions=True)

    def _apply_lemmas(self, user_id: int, lemmas: list[str]) -> None:
        unique = frozenset(lemmas)
        if not unique:
            return
        previous = self._last_message_lemmas.get(user_id)
        self._last_message_lemmas[user_id] = unique
        # The same message posted again, or one almost the same, leaves the counter as it is.
        if previous:
            if unique == previous:
                return
            union = unique | previous
            if len(unique & previous) / len(union) >= USER_STATS_WORD_SPAM_JACCARD:
                unique = unique - previous
                if not unique:
                    return
        words = self._words_buffer[user_id]
        for lemma in unique:
            words[lemma] = words.get(lemma, 0) + 1
            self._pending_word_tokens += 1

    def record_text_xp(self, user_id: int):
        self._stats_buffer[user_id]['messages_xp'] += 1

    def record_voice_tick(self, user_id: int):
        self._stats_buffer[user_id]['voice_ticks'] += 1

    def should_flush_by_word_threshold(self) -> bool:
        return self._pending_word_tokens >= USER_STATS_FLUSH_WORD_THRESHOLD

    def has_pending_data(self) -> bool:
        return self._pending_word_tokens > 0 or any(
            any(counters.values()) for counters in self._stats_buffer.values()
        )

    def get_pending_word_tokens(self) -> int:
        return self._pending_word_tokens

    async def flush(self):
        await self._await_lemma_tasks()
        async with self._lock:
            stats = {uid: dict(data) for uid, data in self._stats_buffer.items() if any(data.values())}
            words = [(uid, word, count) for uid, items in self._words_buffer.items()
                     for word, count in items.items() if count > 0]
            self._stats_buffer.clear()
            self._words_buffer.clear()
            self._pending_word_tokens = 0
        try:
            await db.increment_user_stats_batch(stats)
            await db.upsert_user_words_batch(words)
        except Exception:
            async with self._lock:
                for uid, data in stats.items():
                    for key, value in data.items():
                        self._stats_buffer[uid][key] += value
                for uid, word, count in words:
                    self._words_buffer[uid][word] = self._words_buffer[uid].get(word, 0) + count
                self._pending_word_tokens = sum(
                    count for words in self._words_buffer.values() for count in words.values()
                )


# Stand-in favorite words when a profile has no real word yet.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# The bot picks one non-empty word. Any short words are fine. They are only a placeholder.
FALLBACK_FRUIT_WORDS = ("", "", "", "", "", "",
                        "", "", "", "", "", "", "",
                        "", "")


class UserStatsQueryMixin:
    async def get_stats_snapshot(self, user_id: int) -> dict:
        stored = await db.get_user_stats(user_id) or {}
        async with self._lock:
            pending = dict(self._stats_buffer.get(user_id, {}))
        return {
            'messages_total': int(stored.get('messages_total', 0)) + pending.get('messages_total', 0),
            'messages_xp': int(stored.get('messages_xp', 0)) + pending.get('messages_xp', 0),
            'voice_ticks': int(stored.get('voice_ticks', 0)) + pending.get('voice_ticks', 0),
            'duel_wins': int(stored.get('duel_wins', 0)),
            'duel_boss_wins': int(stored.get('duel_boss_wins', 0)),
            'duel_defenses': int(stored.get('duel_defenses', 0)),
            'coins': max(0, int(stored['coins']) if stored.get('coins') is not None else DEFAULT_USER_COINS),
        }

    async def get_activity_ratio(self, user_id: int) -> tuple[int, int]:
        stats = await self.get_stats_snapshot(user_id)
        voice = stats['voice_ticks'] * LEVELS_VOICE_XP_TICK_SECONDS
        text = stats['messages_xp'] * LEVELS_XP_COOLDOWN
        if voice + text <= 0:
            return 50, 50
        voice_pct = round(voice / (voice + text) * 100)
        return voice_pct, 100 - voice_pct

    async def get_favorite_word(self, user_id: int) -> tuple[str, int | None, bool]:
        await self._await_lemma_tasks()
        merged = {row['word']: int(row['count']) for row in await db.get_user_top_words(user_id, limit=50)}
        async with self._lock:
            pending = dict(self._words_buffer.get(user_id, {}))
        for word, delta in pending.items():
            merged[word] = merged.get(word, 0) + delta
        if not merged:
            return choice(FALLBACK_FRUIT_WORDS), None, True
        word = max(merged, key=lambda item: (merged[item], -len(item), item))
        return word, merged[word], False

    async def run_garbage_collection(self) -> int:
        return await db.garbage_collect_user_words(USER_WORDS_GC_MIN_COUNT)

    async def run_orphan_user_cleanup(self, present_user_ids: set[int]) -> dict[str, int]:
        orphans = sorted((await db.get_all_user_data_ids()) - present_user_ids)
        deleted_users = deleted_levels = 0
        size, delay = max(1, USER_ORPHAN_GC_BATCH_SIZE), max(0.0, USER_ORPHAN_GC_BATCH_DELAY_SECONDS)
        for offset in range(0, len(orphans), size):
            batch = orphans[offset:offset + size]
            try:
                deleted_levels += await db.delete_users_data(batch)
                deleted_users += len(batch)
                async with self._lock:
                    for user_id in batch:
                        self._stats_buffer.pop(user_id, None)
                        self._words_buffer.pop(user_id, None)
                    self._pending_word_tokens = sum(
                        count for words in self._words_buffer.values() for count in words.values()
                    )
            except Exception:
                pass
            if offset + size < len(orphans) and delay:
                await asyncio.sleep(delay)
        return {'found': len(orphans), 'deleted_users': deleted_users, 'deleted_levels': deleted_levels}

    @staticmethod
    def next_gc_at(now: datetime | None = None) -> datetime:
        now = now or datetime.now(timezone.utc)
        candidate = now.replace(hour=USER_WORDS_GC_HOUR_UTC, minute=0, second=0, microsecond=0)
        candidate += timedelta(days=(USER_WORDS_GC_WEEKDAY - now.weekday()) % 7)
        return candidate + timedelta(days=7) if candidate <= now else candidate

    @staticmethod
    def format_duration_until(target: datetime, now: datetime | None = None) -> str:
        seconds = max(0, int((target - (now or datetime.now(timezone.utc))).total_seconds()))
        days, seconds = divmod(seconds, 86400)
        hours, seconds = divmod(seconds, 3600)
        minutes, _ = divmod(seconds, 60)
        return ' '.join(filter(None, (f'{days} .' if days else '', f'{hours} .' if hours else '', f'{minutes} .')))


class UserStatsService(UserStatsBufferMixin, UserStatsQueryMixin):
    def __init__(self):
        self._init_buffers()


user_stats_service = UserStatsService()

__all__ = ['FALLBACK_FRUIT_WORDS', 'UserStatsService', 'user_stats_service']
