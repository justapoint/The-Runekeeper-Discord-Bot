# Holds those sentences. Fill the quotes. A blank sentence is skipped, because panel sentences for rules, guilds, roles, and voice are edited often and should sit away from the posting code.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

# ==================== ROLE ASSIGNMENT ====================

# Shared intro pasted into every role channel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Each role header below inserts this block. Write it once and every role panel gets it.
ROLE_CHANNEL_BODY = (
    ""
    ""
    ""
)

# Second shared paragraph under the role intro. The blank line at the end keeps spacing.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_CHANNEL_EXPLANATION = (
    ""
    ""
    '\u200B\n'
)

# Programming role panel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# The f-string builds the title and then inserts ROLE_CHANNEL_BODY. Write the title words inside the f-string and the shared text in ROLE_CHANNEL_BODY.
ROLE_CHANNEL_1_HEADER = (
    f'##    🔮\n\n{ROLE_CHANNEL_BODY}'
)

# 3D role panel. Same pattern as the programming header.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_CHANNEL_3D_HEADER = (
    f'##   3D 🍁\n\n{ROLE_CHANNEL_BODY}'
)

# Music role panel. Same pattern as the programming header.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_CHANNEL_MUSIC_HEADER = (
    f'##    🎵\n\n{ROLE_CHANNEL_BODY}'
)

# Drawing role panel. Same pattern as the programming header.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_CHANNEL_DRAWING_HEADER = (
    f'##    🎨\n\n{ROLE_CHANNEL_BODY}'
)

# Interests panel while duels are enabled. The extra quotes are the duelist explanation.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# ROLE_CHANNEL_INTERESTS_HEADER_NO_DUELIST is used when duels are locked, so write both.
ROLE_CHANNEL_INTERESTS_HEADER = (
    f'##   \n\n{ROLE_CHANNEL_BODY}\n\n'
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# Interests panel while duels are locked. Leave out the duelist pitch here.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_CHANNEL_INTERESTS_HEADER_NO_DUELIST = (
    f'##   \n\n{ROLE_CHANNEL_BODY}\n\n'
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# Reply when that role button has no role id in .env.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_ERROR_NOT_CONFIGURED = ""

# Reply when the role id is set but the role was deleted on Discord.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_ERROR_NOT_FOUND = ""

# Reply when the bot is missing Manage Roles.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_ERROR_NO_PERMISSIONS = ""

# Reply when Discord rejects the role change for another reason.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_ERROR_ROLE_ASSIGN = ""

# Reply when the member record cannot be loaded.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_ERROR_USER_INFO = ""

# Reply when the server record cannot be loaded.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_ERROR_GUILD_INFO = ""

# Reply when the role button is pressed again too soon.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_ERROR_ON_COOLDOWN = ""

# Reply when the role was granted.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_SUCCESS_ADDED = ""

# Reply when the role was taken off. The same button toggles.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_SUCCESS_REMOVED = ""

# Reply when removing one role also removes a linked role.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
ROLE_SUCCESS_REMOVED_WITH_SECONDARY = (
    ""
)

# Label on the programming guild button. A blank label hides the button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILD_BUTTON_LABEL_PROGRAMMING = "Guild"

# Label on the 3D guild button. A blank label hides the button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILD_BUTTON_LABEL_3D = ""

# Label on the drawing guild button. A blank label hides the button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILD_BUTTON_LABEL_DRAWING = ""

# Label on the writing guild button. A blank label hides the button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILD_BUTTON_LABEL_WRITING = ""

# Label on the music guild button. A blank label hides the button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILD_BUTTON_LABEL_MUSIC = ""

# First message of the rules panel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Order is greeting, then the tavern picture, then RULES_CHANNEL_MESSAGE. That order is set in cogs/rules_channel.py.
RULES_CHANNEL_GREETING = (
    ""
    ""
    ""
)

# Second text of the rules panel, after the picture. Each quote is one line of the message.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
RULES_CHANNEL_MESSAGE = (
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# First message of the guild panel, before the direction blocks.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILDS_CHANNEL_GREETING = (
    ""
    "" 
    "" 
    ""
    "" 
    "" 
    ""
    '\u200B\n'
)

# Text posted with programming.png. The pair is listed in cogs/guilds_channel.py.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILDS_CHANNEL_PROGRAMMING = (
    ""
    ""
    ""
)

# Text posted with guild_3d.png.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILDS_CHANNEL_3D = (
    ""
    ""
    ""
)

# Text posted with drawing.png.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILDS_CHANNEL_DRAWING = (
    ""
    ""
    ""
)

# Text posted with writing.png.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILDS_CHANNEL_WRITING = (
    ""
    ""
    ""
)

# Text posted with music.png.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILDS_CHANNEL_MUSIC = (
    ""
    ""
    ""
)

# Last guild message. The role buttons are attached to this message.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUILDS_CHANNEL_BUTTONS_PROMPT = (
    ""
    ""
    ""
    ""
)

# Opening of the guide. It is posted on its own, before the sections below.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUIDE_CHANNEL_INTRO = (
    ""
    ""
    ""
    ""
    ""
    ""
)

# Levels section of the guide.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Keep {xp_min}, {xp_max}, {cooldown}, {voice_tick}, {role_25}, {role_50}, {role_75}, and {role_100}. build_guide_sections in cogs/guide_channel.py fills them.
GUIDE_CHANNEL_LEVELS_SECTION = (
    '\u200B\n'
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# Voice rooms section of the guide.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUIDE_CHANNEL_VOICE_SECTION = (
    '\u200B\n'
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# Closing section of the guide.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GUIDE_CHANNEL_ABOUT_SECTION = (
    '\u200B\n'
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# Intro of the command panel about slash commands.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BOT_COMMANDS_SLASH_SECTION = (
    ""
    ""
    ""
    ""
    ""
    ""
)

# Intro of the command panel about how command text is laid out.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BOT_COMMANDS_LAYOUT_SECTION = (
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# Heading above profile and leaderboard in the command panel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BOT_COMMANDS_CATEGORY_COMMUNICATION = ""

# Heading above ball, choose, roll, and meme.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BOT_COMMANDS_CATEGORY_FUN = ""

# Heading above duels and poker while duels are on.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BOT_COMMANDS_CATEGORY_MINIGAMES = (
    ""
    ""
)

# Heading used instead when duels are locked, so only poker is listed.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BOT_COMMANDS_CATEGORY_MINIGAMES_POKER_ONLY = (
    ""
    ""
)

# Heading above help, appeal, suggestion, and the check command.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
BOT_COMMANDS_CATEGORY_TAVERN = (
    ""
    ""
)

# Shape of one command block in the panel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
# Keep {primary_name}. The empty quotes are the lines under the command name: description, usage, example.
BOT_COMMANDS_COMMAND_TEMPLATE = (
    '\u200B\n'
    '### `{primary_name}`\n'
    ""
    ""
    ""
    ""
    ""
)

# Body of the voice lobby panel. Each quote is one line.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_EMBED_DESCRIPTION = (
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# Title of the voice lobby panel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_EMBED_TITLE = ""

# Reply when a personal voice room cannot be created.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_CREATE = ""

# Reply when the user limit is outside 0 to 99.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_LIMIT_INVALID = ""

# Reply when the user limit is not a number.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_LIMIT_NOT_NUMBER = ""

# Reply when someone sets a limit while not in their room.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_LIMIT_REQUIRES_VOICE = ""

# Reply when the new room name is empty.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_NAME_EMPTY = ""

# Reply when Discord rejects the new room name.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_NAME_RENAME = ""

# Reply when the room name hits the word filter.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_NAME_FORBIDDEN = ""

# Reply when the bot cannot edit that voice channel.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_NO_PERMISSIONS_CHANNEL = ""

# Reply when the bot cannot create voice channels.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_NO_PERMISSIONS_CREATE = ""

# Reply when someone else tries to manage the room.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_ONLY_CREATOR = (
    ""
)

# Reply when someone else tries to rename the room.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_ONLY_CREATOR_RENAME = (
    ""
)

# Reply when a rename is attempted from outside the room.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_RENAME_REQUIRES_VOICE = ""

# Reply when the room was made private.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_PRIVATE_SUCCESS = ""

# Reply when the room was made public again.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_UNPRIVATE_SUCCESS = ""

# Reply when a room setting fails to save.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_SETTINGS_UPDATE = ""

# Reply when the kick target cannot be resolved.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_KICK_INVALID_USER = ""

# Reply when the kick target is not in the room.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_KICK_USER_NOT_IN_CHANNEL = ""

# Reply when the target cannot be kicked, such as the bot or the owner.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_KICK_PROTECTED_USER = ""

# Reply when Discord rejects the kick.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_KICK_FAILED = ""

# Reply when someone was removed from the room.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_KICK_SUCCESS = ""

# Reply when that person cannot be unblocked.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_UNKICK_PROTECTED_USER = ""

# Reply when removing the block fails.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_ERROR_UNKICK_FAILED = ""

# Reply when the person may enter the room again.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_UNKICK_SUCCESS = ""

# Label on the user-limit input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_MODAL_LIMIT_LABEL = ""

# Grey example inside the user-limit input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_MODAL_LIMIT_PLACEHOLDER = ""

# Title of the user-limit popup.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_MODAL_LIMIT_TITLE = ""

# Label on the rename input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_MODAL_RENAME_LABEL = ""

# Grey example inside the rename input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_MODAL_RENAME_PLACEHOLDER = ""

# Title of the rename popup.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
VOICE_CHANNEL_MODAL_RENAME_TITLE = ""
