# Holds those sentences. Fill the quotes. A blank sentence is skipped, because automod, audit, and backup lines are wording, so they stay out of the listeners.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

# Chat announcements when someone gains a chat level.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Ten-style lists per gender. The bot picks one line at random. male, female, and unknown follow the profile.
LEVEL_UP_NOTIFICATION_VARIANTS = {
    'male': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
    'female': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
    'unknown': [
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
        "",
    ],
}

# Body of a new-video post.
# Keep {mention} and {url}. The raw url must stay so Discord can show the video preview.
YOUTUBE_NOTIFICATION_CONTENT = '{mention}\n{url}'

# Body of a copied Telegram post.
# Keep {text}. It is the post text.
TELEGRAM_NOTIFICATION_CONTENT = '{text}'

# Filename used when a Telegram photo is reuploaded.
# Discord needs a filename. Change it only if you want a different file name on the upload.
TELEGRAM_NOTIFICATION_PHOTO_FILENAME = 'telegram_photo.jpg'

# Invisible spacer posted between Telegram copies so the posts do not merge.
# Keep the zero-width character. Replacing it with a normal sentence would add a visible post.
TELEGRAM_NOTIFICATION_SEPARATOR = '\u200b'

# Owner debug reply when a Telegram copy was posted.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
TELEGRAM_REPOST_DEBUG_SENT = ""

# Owner debug reply when the channel had nothing new.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
TELEGRAM_REPOST_DEBUG_EMPTY = ""

# Owner debug reply when Telegram could not be read.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
TELEGRAM_REPOST_DEBUG_FETCH_FAILED = ""

# Owner debug reply when no Telegram source is configured.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
TELEGRAM_REPOST_DEBUG_NO_CHANNELS = ""

# Owner debug reply when the Discord destination channel is missing.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
TELEGRAM_REPOST_DEBUG_CHANNEL_MISSING = ""

# Title of a free-game post.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
FREE_GAMES_NOTIFICATION_EMBED_TITLE = ""

# Reply when someone who is not a moderator runs the free-games debug command.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
FREE_GAMES_DEBUG_ACCESS_DENIED = ""

# Debug reply when there are no free games stored yet.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
FREE_GAMES_DEBUG_EMPTY_STATE = ""

# Debug reply after a free-game check is posted.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
FREE_GAMES_DEBUG_SENT = ""

# Title of a moderation report embed.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_EMBED_TITLE = ""

# Field name for the person who filed the report.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_EMBED_FIELD_APPLICANT = ""

# Field name for the author of the reported message.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_EMBED_FIELD_AUTHOR = ""

# Field name for the channel of the reported message.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_EMBED_FIELD_CHANNEL = ""

# Field name for the reported message text.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_EMBED_FIELD_CONTENT = ""

# Field name for attachments on the reported message.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_EMBED_FIELD_ATTACHMENTS = ""

# How the attachment count is written.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_EMBED_FIELD_ATTACHMENTS_COUNT = ""

# Field name for the jump link.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_EMBED_FIELD_MESSAGE_LINK = ""

# Footer of the moderation report.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_EMBED_FOOTER = ""

# Word used for a member-filed check report.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_TYPE_CHECK = ""

# Reply to the member after their report is filed.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_SUCCESS_CHECK = ""

# Reply when the bot cannot DM the member about the report.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
MODERATION_REPORT_DM_DISABLED = ""

# Title of the anti-spam log embed.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_EMBED_TITLE = ""

# Field name for the timed-out member.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_EMBED_FIELD_USER = ""

# Field name for that member's id.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_EMBED_FIELD_USER_ID = ""

# Field name for the nickname.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_EMBED_FIELD_NICK = ""

# Field name for how many messages tripped the filter.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_EMBED_FIELD_MESSAGES_COUNT = ""

# Field name for what the bot did.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_EMBED_FIELD_ACTION = ""

# The action word, such as the timeout itself.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_EMBED_ACTION_TIMEOUT = ""

# Footer of the anti-spam log.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_EMBED_FOOTER = ""

# Reply when a moderator turns anti-spam on.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_COMMAND_ON = ""

# Reply when a moderator turns anti-spam off.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_COMMAND_OFF = ""

# Reply when a non-moderator tries to change anti-spam.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_COMMAND_ERROR_NOT_MODERATOR = ""

# Reply when the anti-spam command argument is not on or off.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_COMMAND_ERROR_ARGUMENT = ""

# Reply when anti-spam is already on.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_COMMAND_ALREADY_ON = ""

# Reply when anti-spam is already off.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_COMMAND_ALREADY_OFF = ""

# Reply that reports whether anti-spam is on. Keep {status} if it is there.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_COMMAND_STATUS = ""

# Word used for the on state inside the status reply.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_STATUS_ENABLED = ""

# Word used for the off state inside the status reply.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
AUTOMOD_STATUS_DISABLED = ""
