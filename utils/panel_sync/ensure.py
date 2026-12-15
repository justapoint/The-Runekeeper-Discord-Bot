# Compares the saved panel with the new one and updates the channel, because reposting a panel on every restart would spam the channel, so something has to edit it only when it changed.

"""Keeps channel panels current."""

from __future__ import annotations
import asyncio
from typing import Any
import discord
from utils.startup_queue import startup_queue
from .ops import MessageStatus, _edit_text_parts_if_possible, _messages_status, _register_views, _spec_has_payload, _validate_specs
from .refresh import _persist_panel_state, _refresh_panel, panel_store
from .spec import PanelMessageSpec, content_hash
_session_done: set[str] = set()
_session_queued: set[str] = set()
_ensure_lock = asyncio.Lock()

def _refresh_reason(*, state: dict[str, Any] | None, channel_id: int, digest: str, old_ids: list[int], specs_len: int, status: MessageStatus | None) -> str:
    if not state:
        return ""
    if int(state.get('channel_id') or 0) != channel_id:
        return ""
    if len(old_ids) != specs_len:
        return f'  {len(old_ids)}!={specs_len}'
    if state.get('content_hash') != digest:
        return ""
    if status == 'missing':
        return ""
    return ""

async def ensure_channel_panel(*, bot: discord.Client, panel_key: str, channel: discord.TextChannel, specs: list[PanelMessageSpec], label: str='Panel', queue=None, force: bool=False, await_now: bool=False) -> str:
    """Keeps one panel current.

    Returns:
        'session_skip' | 'unchanged' | 'queued_edit' | 'queued_refresh'
    """
    specs = [spec for spec in specs if _spec_has_payload(spec)]
    if not specs:
        return 'unchanged'
    target_queue = queue if queue is not None else startup_queue
    if force:
        _session_done.discard(panel_key)
        _session_queued.discard(panel_key)
    if panel_key in _session_done or panel_key in _session_queued:
        _register_views(bot, specs)
        return 'session_skip'
    try:
        _validate_specs(specs, label)
    except ValueError as e:
        print(str(e))
        return 'unchanged'
    digest = content_hash(specs)
    async with _ensure_lock:
        if panel_key in _session_done or panel_key in _session_queued:
            _register_views(bot, specs)
            return 'session_skip'
        try:
            state = await panel_store.get(panel_key)
        except Exception as e:
            print(f'{label}:      : {e}')
            state = None
        old_ids: list[int] = []
        if state and int(state.get('channel_id') or 0) == channel.id:
            old_ids = [int(x) for x in state.get('message_ids') or []]
        hash_matches = (
            bool(state)
            and int(state.get('channel_id') or 0) == channel.id
            and state.get('content_hash') == digest
            and len(old_ids) == len(specs)
        )
        # A matching hash skips Discord. Views come back through add_view.
        if hash_matches:
            print(f'{label}:   , ')
            _register_views(bot, specs)
            _session_done.add(panel_key)
            return 'unchanged'

        status: MessageStatus | None = None
        if old_ids:
            status = await _messages_status(channel, old_ids)

        can_try_edit = (
            bool(old_ids)
            and len(old_ids) == len(specs)
            and status == 'ok'
            and not any(spec.file_path is not None for spec in specs)
        )
        if can_try_edit:
            print(f'{label}:   edit (content_hash )')

            async def _edit_job(
                b=bot,
                key=panel_key,
                ch=channel,
                sp=list(specs),
                oids=list(old_ids),
                dg=digest,
                lb=label,
            ):
                try:
                    if await _edit_text_parts_if_possible(ch, oids, sp):
                        await _persist_panel_state(
                            key, channel_id=ch.id, digest=dg, message_ids=oids, label=lb,
                        )
                        _register_views(b, sp)
                        _session_done.add(key)
                        print(f'{lb}:    edit')
                        return
                    print(f'{lb}: edit  ,  refresh')
                    await _refresh_panel(b, key, ch, sp, old_message_ids=oids, label=lb)
                    _session_done.add(key)
                except Exception as e:
                    print(f'{lb}:   : {e}')
                    raise
                finally:
                    _session_queued.discard(key)

            if await_now:
                await _edit_job()
                return 'queued_edit'
            target_queue.add_task(_edit_job)
            _session_queued.add(panel_key)
            return 'queued_edit'

        reason = _refresh_reason(
            state=state, channel_id=channel.id, digest=digest,
            old_ids=old_ids, specs_len=len(specs), status=status,
        )
        print(f'{label}:   refresh ({reason})')

        async def _job(b=bot, key=panel_key, ch=channel, sp=list(specs), oids=list(old_ids), lb=label):
            try:
                await _refresh_panel(b, key, ch, sp, old_message_ids=oids, label=lb)
                _session_done.add(key)
            except Exception as e:
                print(f'{lb}:   : {e}')
                raise
            finally:
                _session_queued.discard(key)
        if await_now:
            await _job()
            return 'queued_refresh'
        target_queue.add_task(_job)
        _session_queued.add(panel_key)
        return 'queued_refresh'
