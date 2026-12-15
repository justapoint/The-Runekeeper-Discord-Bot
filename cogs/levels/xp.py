# Grants communication xp and announces a level-up when the step says to, because xp has to be granted from chat and voice on a timer, which is a different job from drawing the card.

"""Grants communication xp, checks voice eligibility, and sends level-up notices."""

from __future__ import annotations
import sys
import discord
from ids import CHANNEL_LEVEL_UP_ID, CHANNEL_VOICE_ID
from utils.communication_levels import sync_communication_level_role
from utils.database import db
from utils.levels import get_xp_required_for_next_level, should_announce_level_up
from utils.messages import LEVEL_UP_NOTIFICATION_VARIANTS
from utils.profile_settings import APPEAL_GENDER_UNKNOWN, USER_SETTING_APPEAL_GENDER, normalize_appeal_gender
from utils.random_utils import choice
from utils.user_stats_service import user_stats_service

def is_eligible_for_voice_xp(member, channel) -> bool:
    """Returns True when the member is in a real voice channel with at least one other unmuted person, because voice xp is for people who are actually in a conversation, so a lobby, an AFK channel, or a muted member stays out."""
    if member.bot or not isinstance(channel, discord.VoiceChannel):
        return False
    if channel.id == CHANNEL_VOICE_ID:
        return False
    afk_channel = channel.guild.afk_channel
    if afk_channel and channel.id == afk_channel.id:
        return False
    voice_state = member.voice
    if not voice_state or voice_state.channel != channel:
        return False
    if voice_state.deaf or voice_state.self_deaf or voice_state.mute or voice_state.self_mute:
        return False
    eligible_humans = 0
    for other in channel.members:
        if other.bot:
            continue
        other_state = other.voice
        if not other_state or other_state.deaf or other_state.self_deaf or other_state.mute or other_state.self_mute:
            continue
        eligible_humans += 1
    return eligible_humans >= 2

async def send_level_up_notification(bot, member, new_level, fallback_channel=None):
    """Picks the level-up channel, chooses a sentence for the saved gender, and sends it, because a level-up should be announced in the level channel, with wording that matches how the member is addressed."""
    level_up_channel = fallback_channel
    if CHANNEL_LEVEL_UP_ID:
        configured_channel = bot.get_channel(CHANNEL_LEVEL_UP_ID)
        if isinstance(configured_channel, discord.TextChannel):
            level_up_channel = configured_channel
    if not isinstance(level_up_channel, discord.TextChannel):
        return
    user_gender = await db.get_user_setting(member.id, USER_SETTING_APPEAL_GENDER, default=APPEAL_GENDER_UNKNOWN)
    normalized_gender = normalize_appeal_gender(user_gender)
    notification_variants = LEVEL_UP_NOTIFICATION_VARIANTS.get(normalized_gender, LEVEL_UP_NOTIFICATION_VARIANTS[APPEAL_GENDER_UNKNOWN])
    level_up_text = choice(notification_variants).format(mention=member.mention, level=new_level)
    await level_up_channel.send(level_up_text)

async def grant_communication_xp(bot, member, xp_gain, level_up_fallback_channel=None, *, xp_source: str | None=None, user_data=None):
    """Adds the xp, rolls one level when the bar fills, syncs the level role, and announces when the step says to, because chat and voice both add the same kind of xp, and a level change has to update the role and the announcement."""
    user_id = member.id
    if user_data is None:
        if xp_source == 'text':
            user_data = await db.get_or_create_user(user_id)
        else:
            user_data = await db.get_user_data(user_id)
            if not user_data:
                return None
    if not user_data:
        return None
    old_level = user_data['level']
    old_xp = user_data['xp']
    xp_to_next_level = get_xp_required_for_next_level(old_level)
    new_xp = old_xp + xp_gain
    new_level = old_level
    if new_xp >= xp_to_next_level:
        new_level += 1
        new_xp = 0
    await db.update_user_xp(user_id, new_xp, new_level)
    if xp_source == 'text':
        user_stats_service.record_text_xp(user_id)
    elif xp_source == 'voice':
        user_stats_service.record_voice_tick(user_id)
    if new_level != old_level:
        try:
            await sync_communication_level_role(member, new_level)
        except (discord.Forbidden, discord.HTTPException) as e:
            print(f'Communication role sync error: {e}', file=sys.stderr)
    if new_level > old_level and should_announce_level_up(new_level):
        await send_level_up_notification(bot, member, new_level, level_up_fallback_channel)
    return (old_level, new_level)

async def grant_duel_victory_xp(bot, member, xp_gain: int, level_up_fallback_channel=None):
    """Adds the xp, walks every level that fills, syncs the role, and announces each level the step allows, because a duel win can be worth more than one level, so leftover xp has to carry through several levels."""
    if xp_gain <= 0 or member is None or getattr(member, 'bot', False):
        return None
    user_id = member.id
    user_data = await db.get_user_data(user_id)
    if not user_data:
        return None
    old_level = int(user_data['level'])
    new_level = old_level
    new_xp = int(user_data['xp']) + int(xp_gain)
    leveled_to: list[int] = []
    while True:
        xp_to_next = get_xp_required_for_next_level(new_level)
        if new_xp < xp_to_next:
            break
        new_xp -= xp_to_next
        new_level += 1
        leveled_to.append(new_level)
    await db.update_user_xp(user_id, new_xp, new_level)
    if new_level != old_level:
        try:
            await sync_communication_level_role(member, new_level)
        except (discord.Forbidden, discord.HTTPException) as e:
            pass
    for reached in leveled_to:
        if should_announce_level_up(reached):
            await send_level_up_notification(bot, member, reached, level_up_fallback_channel)
    return (old_level, new_level)
