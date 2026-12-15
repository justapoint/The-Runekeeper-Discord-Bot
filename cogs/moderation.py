# The !c command and the message menu forward that message into the check channel, because members need a way to hand a message to moderators without arguing in public.

import sys

import discord
from discord import app_commands
from discord.ext import commands

from ids import CHANNEL_CHECK_ID, MODERATOR_ROLE_ID
from utils.keyboard_layout import command_aliases
from utils.messages import (
    MODERATION_REPORT_TYPE_CHECK,
    MODERATION_REPORT_SUCCESS_CHECK,
    MODERATION_REPORT_DM_DISABLED,
    MODERATION_REPORT_EMBED_TITLE,
    MODERATION_REPORT_EMBED_FIELD_APPLICANT,
    MODERATION_REPORT_EMBED_FIELD_AUTHOR,
    MODERATION_REPORT_EMBED_FIELD_CHANNEL,
    MODERATION_REPORT_EMBED_FIELD_CONTENT,
    MODERATION_REPORT_EMBED_FIELD_ATTACHMENTS,
    MODERATION_REPORT_EMBED_FIELD_ATTACHMENTS_COUNT,
    MODERATION_REPORT_EMBED_FIELD_MESSAGE_LINK,
    MODERATION_REPORT_EMBED_FOOTER,
)
from utils.reply_message import resolve_replied_message
from utils.temp_messages import send_temp_message, send_temp_dm


async def _do_send_report(
    bot,
    guild,
    applicant,
    reported_message,
    target_channel_id,
    report_type,
) -> bool:
    """Sends that embed to the target channel and returns whether the send worked, because a report has to reach moderators with the message, the author, and the attachments."""
    if not target_channel_id:
        return False
    target_channel = bot.get_channel(target_channel_id)
    if not target_channel:
        return False
    moderator_role = guild.get_role(MODERATOR_ROLE_ID) if MODERATOR_ROLE_ID else None
    embed = discord.Embed(
        title=MODERATION_REPORT_EMBED_TITLE.format(report_type=report_type),
        color=discord.Color.red(),
        timestamp=reported_message.created_at,
    )
    embed.add_field(
        name=MODERATION_REPORT_EMBED_FIELD_APPLICANT,
        value=f'{applicant.mention} ({applicant.id})',
        inline=True,
    )
    embed.add_field(
        name=MODERATION_REPORT_EMBED_FIELD_AUTHOR,
        value=f'{reported_message.author.mention} ({reported_message.author.id})',
        inline=True,
    )
    embed.add_field(
        name=MODERATION_REPORT_EMBED_FIELD_CHANNEL,
        value=reported_message.channel.mention,
        inline=False,
    )
    content = reported_message.content
    if content:
        embed.add_field(
            name=MODERATION_REPORT_EMBED_FIELD_CONTENT,
            value=content[:1024] if len(content) > 1024 else content,
            inline=False,
        )
    if reported_message.attachments:
        embed.add_field(
            name=MODERATION_REPORT_EMBED_FIELD_ATTACHMENTS,
            value=MODERATION_REPORT_EMBED_FIELD_ATTACHMENTS_COUNT.format(
                count=len(reported_message.attachments)
            ),
            inline=False,
        )
        if reported_message.attachments[0].proxy_url:
            embed.set_image(url=reported_message.attachments[0].proxy_url)
    embed.add_field(
        name=MODERATION_REPORT_EMBED_FIELD_MESSAGE_LINK,
        value=f'[  ]({reported_message.jump_url})',
        inline=False,
    )
    embed.set_footer(text=MODERATION_REPORT_EMBED_FOOTER.format(message_id=reported_message.id))
    mention_text = f'{moderator_role.mention} ' if moderator_role else ''
    try:
        await target_channel.send(mention_text, embed=embed)
    except Exception as e:
        print(f'Moderation _do_send_report: failed to send to channel: {e}', file=sys.stderr)
        return False
    if reported_message.attachments and len(reported_message.attachments) > 1:
        for attachment in reported_message.attachments[1:]:
            try:
                file = await attachment.to_file()
                await target_channel.send(file=file)
            except Exception as e:
                print(f'Moderation _do_send_report: failed to send attachment: {e}', file=sys.stderr)
    return True


class Moderation(commands.Cog):
    def __init__(self, bot):
        """Stores the bot and registers that menu, because reports are also a message context menu."""
        self.bot = bot
        self.bot.tree.add_command(app_commands.ContextMenu(
            name="",
            callback=self._context_check,
            allowed_installs=app_commands.AppInstallationType(guild=True, user=False),
        ))

    async def send_report(
        self,
        ctx,
        target_channel_id,
        report_type,
        success_message,
    ):
        """Finds the replied message, sends the report, deletes the command, and confirms in a DM, because the prefix report command and the menu share the same delivery."""
        if not target_channel_id:
            await ctx.message.delete()
            return

        reported_message = await resolve_replied_message(ctx.message)

        if reported_message is None or not isinstance(reported_message, discord.Message):
            try:
                await ctx.message.delete()
            except (discord.Forbidden, discord.HTTPException):
                pass
            return

        ok = await _do_send_report(
            self.bot, ctx.guild, ctx.author, reported_message,
            target_channel_id, report_type,
        )
        if not ok:
            await ctx.message.delete()
            return

        try:
            await ctx.message.delete()
        except (discord.Forbidden, discord.HTTPException):
            pass

        sent = await send_temp_dm(ctx.author, success_message, delay=30)
        if not sent:
            await send_temp_message(ctx, MODERATION_REPORT_DM_DISABLED, delay=30)

    async def _context_check(self, interaction: discord.Interaction, message: discord.Message):
        """Sends that report to the check channel and answers ephemerally, because the context menu reports the message that was clicked."""
        if not interaction.guild or not CHANNEL_CHECK_ID:
            await interaction.response.send_message("", ephemeral=True)
            return
        ok = await _do_send_report(
            self.bot, interaction.guild, interaction.user, message,
            CHANNEL_CHECK_ID, MODERATION_REPORT_TYPE_CHECK,
        )
        if ok:
            await interaction.response.send_message(MODERATION_REPORT_SUCCESS_CHECK, ephemeral=True)
        else:
            await interaction.response.send_message("", ephemeral=True)

    @commands.command(name='c', aliases=command_aliases('c', 'chk', 'check', 'проверка', exclude='c'))
    async def check_report(self, ctx):
        """Sends that reply to the check channel, because members report a message by replying to it with the prefix command."""
        await self.send_report(ctx, CHANNEL_CHECK_ID, MODERATION_REPORT_TYPE_CHECK, MODERATION_REPORT_SUCCESS_CHECK)


async def setup(bot):
    """Adds the Moderation cog to the bot, because discord.py loads this cog by calling setup."""
    await bot.add_cog(Moderation(bot))
