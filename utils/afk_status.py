# Computes the payout and picks the status picture, because status pay depends on time, item bonuses, and danger level, and that math must match what the database stored.

"""Lazy travel-income math for the status command."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from utils.danger_level import danger_roll_bonus
from utils.items import ITEMS, get_item
from utils.random_utils import choice, randint
from utils.settings import (
    STATUS_BASE_COINS_PER_TICK,
    STATUS_CAP_BASE,
    STATUS_CAP_PER_ATTACK,
    STATUS_IMAGE_LOCK_SECONDS,
    STATUS_TICK_SECONDS,
)

STATUS_IMAGE_DIR = Path('assets/status')
# One status picture. Add another filename here, plus the same name in STATUS_LOCATION_LINES.
STATUS_IMAGE_FILES = (
    'jungle.png',
)


@dataclass(frozen=True)
class AfkClaimResult:
    ticks: int
    cap: int
    gross: int
    capped: int
    monster_loss: int
    pvp_loss: int
    credited: int
    pending_left: int
    image_name: str
    image_changed: bool
    roll_a: int
    roll_b: int
    roll_c: int
    rival_id: int | None


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _bonus_total(item_counts: dict[str, int], kind: str) -> int:
    total = 0
    for item in ITEMS:
        if item.bonus is None or item.bonus.kind != kind:
            continue
        copies = max(0, int(item_counts.get(item.item_id, 0)))
        if copies:
            total += int(item.bonus.value) * copies
    return total


def compute_afk_cap(item_counts: dict[str, int], danger_level: int) -> int:
    attack = danger_roll_bonus(danger_level)
    cap_items = _bonus_total(item_counts, 'cap_bonus')
    return max(0, STATUS_CAP_BASE + attack * STATUS_CAP_PER_ATTACK + cap_items)


def compute_afk_gross(ticks: int, item_counts: dict[str, int]) -> int:
    if ticks <= 0:
        return 0
    flat = _bonus_total(item_counts, 'tick_flat')
    percent = _bonus_total(item_counts, 'tick_percent')
    per_tick = STATUS_BASE_COINS_PER_TICK + flat
    per_tick += per_tick * percent // 100
    return max(0, per_tick * ticks)


def pick_status_image(
    *,
    now: datetime,
    current_name: str | None,
    last_request_at: datetime | None,
) -> tuple[str, bool]:
    last = _as_utc(last_request_at)
    current = (current_name or '').strip()
    unlocked = last is None or (now - last).total_seconds() >= STATUS_IMAGE_LOCK_SECONDS
    if not unlocked and current in STATUS_IMAGE_FILES:
        return current, False
    pool = [name for name in STATUS_IMAGE_FILES if name != current] or list(STATUS_IMAGE_FILES)
    picked = choice(pool)
    return picked, picked != current


def status_image_path(image_name: str) -> Path:
    name = image_name if image_name in STATUS_IMAGE_FILES else STATUS_IMAGE_FILES[0]
    return STATUS_IMAGE_DIR / name


def pick_status_flavor(image_name: str) -> str:
    from utils.messages import STATUS_LOCATION_LINES

    name = image_name if image_name in STATUS_LOCATION_LINES else STATUS_IMAGE_FILES[0]
    lines = STATUS_LOCATION_LINES.get(name) or STATUS_LOCATION_LINES[STATUS_IMAGE_FILES[0]]
    return choice(lines)


def status_embed_color(image_name: str) -> int:
    from utils.messages import STATUS_LOCATION_COLORS

    return int(STATUS_LOCATION_COLORS.get(image_name) or 0x2F5C3A)


def calculate_afk_claim(
    *,
    now: datetime,
    last_status_at: datetime | None,
    pending_pvp: int,
    item_counts: dict[str, int],
    danger_level: int,
    current_image: str | None,
    last_image_at: datetime | None,
    rival_id: int | None,
) -> AfkClaimResult:
    last = _as_utc(last_status_at)
    elapsed = 0.0 if last is None else max(0.0, (now - last).total_seconds())
    ticks = int(elapsed // STATUS_TICK_SECONDS)
    cap = compute_afk_cap(item_counts, danger_level)
    gross = compute_afk_gross(ticks, item_counts)
    capped = min(gross, cap) if cap >= 0 else 0
    roll_a = randint(1, 20)
    roll_b = randint(1, 20)
    roll_c = randint(1, 20)
    loss_cut = _bonus_total(item_counts, 'loss_cut')
    penalty = max(0, roll_a + roll_b + roll_c - loss_cut)
    monster_loss = capped * penalty // 100
    after_fake = max(0, capped - monster_loss)
    pending = max(0, int(pending_pvp))
    pvp_loss = min(pending, after_fake)
    credited = after_fake - pvp_loss
    pending_left = pending - pvp_loss
    image_name, image_changed = pick_status_image(
        now=now,
        current_name=current_image,
        last_request_at=last_image_at,
    )
    return AfkClaimResult(
        ticks=ticks,
        cap=cap,
        gross=gross,
        capped=capped,
        monster_loss=monster_loss,
        pvp_loss=pvp_loss,
        credited=credited,
        pending_left=pending_left,
        image_name=image_name,
        image_changed=image_changed,
        roll_a=roll_a,
        roll_b=roll_b,
        roll_c=roll_c,
        rival_id=rival_id,
    )


def item_display_name(item_id: str) -> str:
    item = get_item(item_id)
    return item.name if item else item_id
