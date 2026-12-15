# Holds those sentences. Fill the quotes. A blank sentence is skipped, because replies for help, errors, and small utilities are wording, so they stay out of the command logic.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

from ids import CHANNEL_BOT_COMMANDS_ID, CHANNEL_GUIDE_ID, CHANNEL_GUILDS_ID, CHANNEL_RULES_ID

# Generic reply when a command argument cannot be read.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_BAD_ARGUMENT = ""

# Reply when the command is still on cooldown. Keep {curly} names for the remaining time.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_COMMAND_ON_COOLDOWN = ""

# Fallback reply when a command crashes.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_GENERAL = ""

# Reply when a required argument is missing.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_MISSING_REQUIRED_ARGUMENT = ""

# Reply when a moderator-only command is used by someone else.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ERROR_NOT_MODERATOR = ""

# Reply when the prefix word is not a command.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
COMMAND_UNKNOWN = ""

# Same reply when the bot can suggest close commands. Keep {suggestions}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
COMMAND_UNKNOWN_WITH_SUGGESTIONS = (
    ""
    '{suggestions}'
)

# One suggestion row. Keep {prefix} and {command}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
COMMAND_SUGGESTION_LINE = '`{prefix}{command}`'

# Question asking if the person meant a close command.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
COMMAND_TYPO_HINT = ""

# Yes button on the typo hint.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
COMMAND_TYPO_YES = ""

# No button on the typo hint.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
COMMAND_TYPO_NO = ""

# Reply when someone else presses that yes or no button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
COMMAND_TYPO_NOT_YOURS = ""

# Reply when !clear asks for too many messages.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CLEAR_ERROR_LIMIT = ""

# Reply when there is nothing to delete.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CLEAR_ERROR_NO_MESSAGES = ""

# Reply after messages are deleted.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CLEAR_SUCCESS = ""

# Owner reply after a chat level is set.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SETLEVEL_SUCCESS = ""

# Owner reply when the level is not a valid number.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SETLEVEL_ERROR_INVALID_LEVEL = ""

# Owner reply when the new level cannot be saved.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SETLEVEL_ERROR_DB = ""

# Owner reply that shows how to type setlevel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SETLEVEL_USAGE = ""

# Owner reply after coins are set.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SETMONEY_SUCCESS = ""

# Owner reply when the coin amount is not a valid number.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SETMONEY_ERROR_INVALID = ""

# Owner reply when the new balance cannot be saved.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SETMONEY_ERROR_DB = ""

# Owner reply that shows how to type setmoney.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SETMONEY_USAGE = ""

# Owner reply that shows how to add or remove items.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ITEMS_USAGE = (
    ""
    ""
)

# Owner reply when the action is not add or delete.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ITEMS_ERROR_ACTION = ""

# Owner reply when the item count is invalid.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ITEMS_ERROR_AMOUNT = ""

# Owner reply when the rarity word is unknown.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ITEMS_ERROR_RARITY = ""

# Owner reply when the item change cannot be saved.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ITEMS_ERROR_DB = ""

# Owner reply when the delete matched no items.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ITEMS_ERROR_NOTHING = ""

# Owner reply after items are added.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ITEMS_SUCCESS_ADD = ""

# Owner reply after items are removed.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ITEMS_SUCCESS_DEL = ""

# The !help message. It points at four channels.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Keep the <#...> mentions. They become live channel links from the ids in .env. The empty quotes are your titles for those links.
HELP_REPLY = (
    ""
    f'📜 ** **  : <#{CHANNEL_RULES_ID}>\n\n'
    f'🎭      ?  : <#{CHANNEL_GUILDS_ID}>\n\n'
    f'✨  ,        : <#{CHANNEL_BOT_COMMANDS_ID}>\n\n'
    f'🗺️      ,    : <#{CHANNEL_GUIDE_ID}>\n\n'
    ""
)

# Reply when the leaderboard has no rows yet.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELS_ERROR_NO_DATA = ""

# Reply when the leaderboard cannot be loaded.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LEVELS_ERROR_TRY_LATER = ""

# The ping reply. Keep {curly} names for the latency.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
PING_RESPONSE = ""

# Word for a low ping. The cutoff is PING_MS_EXCELLENT_MAX in utils/settings.py.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
PING_QUALITY_EXCELLENT = ""

# Word for a middle ping.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
PING_QUALITY_NORMAL = ""

# Word for a high ping.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
PING_QUALITY_ACCEPTABLE = ""

# Title of a suggestion posted to the recommendations channel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SUGGESTION_EMBED_TITLE = ""

# Field name for who sent the suggestion.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SUGGESTION_EMBED_FIELD_AUTHOR = ""

# Field name when the suggestion is about someone else's message.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SUGGESTION_EMBED_FIELD_SOURCE_AUTHOR = ""

# Field name for the suggestion text.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SUGGESTION_EMBED_FIELD_TEXT = ""

# Field name for an extra comment.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SUGGESTION_EMBED_FIELD_COMMENT = ""

# Field name for the jump link.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SUGGESTION_EMBED_FIELD_LINK = ""

# Field name for attachments.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SUGGESTION_EMBED_FIELD_ATTACHMENTS = ""

# Reply when the suggestion text is empty.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SUGGESTION_ERROR_EMPTY = (
    ""
    ""
    ""
)

# Reply when CHANNEL_RECOMMENDATIONS_ID is empty.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SUGGESTION_ERROR_CHANNEL_NOT_CONFIGURED = ""

# Reply after the suggestion is posted.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
SUGGESTION_SUCCESS = ""

# Name of the right-click Apps menu item.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Discord shows this name in the menu. A blank name makes that menu fail to register, so write a short name here.
SUGGESTION_CONTEXT_MENU_NAME = ""

# Reply that shows how to set the profile gender with !appeal.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
APPEAL_USAGE = ""

# Reply after the profile gender is saved.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
APPEAL_SAVED = ""
