# Holds those numbers. Restart the bot after a change, because timing, prices, and xp steps are balance, so they live in code where you can see them next to each other.

# Knobs for timing, prices, and xp. Change a number here when you want the bot to feel different.
# Why they live in code: they are balance, not secrets, so they do not belong in .env.
# Restart the bot after a change. Nothing here is read from .env.

# How often empty personal voice rooms are deleted, in seconds.
VOICE_CHANNELS_CLEANUP_INTERVAL = 60
# Wait after a command before the same person can run it again, in seconds.
COMMAND_COOLDOWN = 10
# How long a "wrong usage" hint stays on screen, in seconds.
COMMAND_USAGE_HINT_DELAY = 30
# Wait between role button clicks for one person, in seconds. Stops double clicks from racing.
ROLE_BUTTON_COOLDOWN = 3

# Coins and duels. These numbers are the economy. Raising DUEL_WIN_COINS makes fights pay more.
DEFAULT_USER_COINS = 300  # Coins a new profile starts with.
DUEL_WIN_COINS = 100  # Coins the winner takes.
DUEL_LOSS_COINS = 100  # Coins the loser pays.
DUEL_COOLDOWN = 30  # Seconds before the same person can duel again.
DUEL_RESULT_DELETE_AFTER = 60  # Seconds before the duel result message is removed.
DUEL_MATCH_CHANCE_CENTER = 50  # Target win chance when the bot picks an opponent.
DUEL_MATCH_CHANCE_DELTA = 15  # How far from 50 percent a matchup may sit.
DUEL_FAIR_MIN_CHANCE = 35  # Below this, the opponent is treated as too strong for a normal fight.
DUEL_FAIR_BONUS_DELTA = 2  # Extra filter on item bonus difference.
DUEL_BOSS_MAX_CHANCE = 30  # A boss fight only happens when the attacker's win chance is at or below this.
DUEL_SELECT_MAX = 25  # Discord allows at most 25 options in one select menu.
STATUS_TICK_SECONDS = 300  # One idle tick. 300 seconds is 5 minutes.
STATUS_BASE_COINS_PER_TICK = 50  # Coins earned per idle tick before bonuses.
STATUS_CAP_BASE = 10_000  # Coin cap before danger bonuses.
STATUS_CAP_PER_ATTACK = 1_000  # Extra cap for each +1 attack from danger level.
STATUS_IMAGE_LOCK_SECONDS = 3 * 3600  # The status picture stays for 3 hours, then it may change.
STATUS_RESULT_DELETE_AFTER = 60
ECONOMY_WIPE_COINS = 100  # Coins left for everyone after an owner economy wipe.
FUN_RESULT_DELETE_AFTER = 60  # ball and choose results.
LEVELS_RESULT_DELETE_AFTER = 60  # leaderboard result.
CRAFT_RESULT_DELETE_AFTER = 30
STATS_RESULT_DELETE_AFTER = 60
SELL_RESULT_DELETE_AFTER = 30
LOOT_RESULT_DELETE_AFTER = 60
INV_RESULT_DELETE_AFTER = 60
POKER_RESULT_DELETE_AFTER = 60  # Dice poker result.
OWNER_RESULT_DELETE_AFTER = 10  # setlevel, setmoney, and items results. Short, because they are admin replies.

# Loot prices. LOOT_COST_COINS is one pull. Bulk is slightly higher so "buy all" is not the same bargain.
LOOT_COST_COINS = 100
LOOT_BULK_COST_COINS = 110  # Price of one container when buying a stack or all.
LOOT_LEGENDARY_SURCHARGE_COINS = 10  # Added to the price once for each legendary the buyer already holds.
LOOT_SELL_COMMISSION_PERCENT = 5  # Percent kept by the shop on a normal sale.
LOOT_SELL_ALL_COMMISSION_PERCENT = 10  # Higher percent on sell-all, so dumping a bag pays less.
LOOT_CRAFT_SUCCESS_SIDES = 3  # The craft roll is 1, 2, or 3.
LOOT_CRAFT_SUCCESS_HITS = 2  # Rolls 1 and 2 succeed. Roll 3 fails. That is two chances out of three.
# How many items of the tier below you spend to attempt one craft.
# The keys must stay rare, epic, legendary, chromatic. Those are the tier you are crafting toward.
LOOT_CRAFT_COST: dict[str, int] = {
    'rare': 5,        # common items spent to attempt a rare
    'epic': 10,       # rare items spent to attempt an epic
    'legendary': 10,  # epic items spent to attempt a legendary
    'chromatic': 5,   # legendary items spent to attempt a chromatic
}

# How often the bot asks YouTube for new videos, in seconds. 300 is 5 minutes.
YOUTUBE_POLL_INTERVAL_SECONDS = 300

# How often the bot asks Telegram for new posts, in seconds.
TELEGRAM_POLL_INTERVAL_SECONDS = 300
# Pause after each Telegram repost so a backlog does not arrive as one flood.
TELEGRAM_CATCHUP_DELAY_SECONDS = 3.0

# How often free game stores are checked, in seconds. 1800 is 30 minutes.
FREE_GAMES_POLL_INTERVAL_SECONDS = 1800

# How often a database backup file is posted to Discord, in hours. 72 is 3 days.
# The file is sent to the channel. It is not kept on disk after that.
DB_BACKUP_INTERVAL_HOURS = 72
# Discord's upload cap is about 25 MB. This stays under it so the request still fits.
DB_BACKUP_DISCORD_MAX_BYTES = 24 * 1024 * 1024

XP_PER_MESSAGE_MIN = 1
XP_PER_MESSAGE_MAX = 2
# The bot picks one of these values at random for each message that earns xp.
# (1 + 1 + 2) / 3 is about 1.33 xp per message.
# With a 5 second cooldown that is about 960 xp per hour of active chat.
XP_PER_MESSAGE_VALUES = (1, 1, 2)
# Level curve. LEVEL_BASE is the xp for the first steps. LEVEL_MULTIPLIER grows each level.
# Tuned so level 100 takes about 6 months at roughly 74 minutes of voice and 30 minutes of chat a day.
# Change the multiplier if you want levels to come faster or slower. Higher means a steeper curve.
LEVEL_BASE = 50
LEVEL_MULTIPLIER = 1.0573

# Seconds before the help pointer message deletes itself.
HELP_DELETE_AFTER = 60

# Ping labels, in milliseconds. Under EXCELLENT is the best label. Under NORMAL is the middle label. Above that is the last label.
PING_MS_EXCELLENT_MAX = 100
PING_MS_NORMAL_MAX = 200

# Seconds before the same message author can earn xp again. Stops one person from farming xp by spamming.
LEVELS_XP_COOLDOWN = 5
# Voice xp uses the same 1, 1, 2 package, but less often: 60 percent of active chat.
# Chat once per 5 seconds is about 960 xp per hour. Voice at this ratio is about 576 xp per hour.
LEVELS_VOICE_XP_RATIO = 0.6
LEVELS_VOICE_XP_TICK_SECONDS = LEVELS_XP_COOLDOWN / LEVELS_VOICE_XP_RATIO
XP_PER_VOICE_TICK_VALUES = (1, 1, 2)

# When a level-up is announced in chat.
# Each pair is (highest level included, announce every Nth level).
# The last pair uses None as the highest level, so it covers every level after the previous pair.
# Early levels tick often, so the announce is rarer. Later levels announce every level.
LEVEL_UP_NOTIFY_THRESHOLDS = (
    (24, 5),   # levels 1-24: announce every 5th level
    (49, 2),   # levels 25-49: announce every 2nd level
    (None, 1), # level 50 and above: announce every level
)

# How member stats are saved. The buffer flushes on a timer or when enough words pile up.
USER_STATS_FLUSH_INTERVAL_MINUTES = 5
USER_STATS_FLUSH_WORD_THRESHOLD = 1000
USER_STATS_MIN_WORD_LENGTH = 3  # Shorter words are ignored for the favorite-word counter.
# Near-duplicate messages do not move the favorite-word counter. 0.8 means 80 percent the same words.
USER_STATS_WORD_SPAM_JACCARD = 0.8
USER_WORDS_GC_MIN_COUNT = 3  # Words seen fewer times than this can be cleaned up.
# Weekly cleanup of word counts and departed members. 0 is Monday, hour is UTC.
USER_WORDS_GC_WEEKDAY = 0
USER_WORDS_GC_HOUR_UTC = 3
# People who are on none of the bot's servers are deleted in small batches so the database is not locked for long.
USER_ORPHAN_GC_BATCH_SIZE = 25
USER_ORPHAN_GC_BATCH_DELAY_SECONDS = 0.5

# Anti-spam. More than LIMIT messages inside WINDOW seconds starts a timeout of TIMEOUT minutes.
AUTOMOD_MESSAGE_LIMIT = 10
AUTOMOD_WINDOW_SECONDS = 10
AUTOMOD_TIMEOUT_MINUTES = 10

# Shortest gap between two audit posts in the same channel, in seconds.
# A burst of role edits would otherwise hit Discord's rate limit and drop logs.
AUDIT_MIN_INTERVAL_SECONDS = 0.8

# Gap between startup jobs such as reposting panels, in seconds. Same reason: stay under Discord's rate limit.
STARTUP_QUEUE_DELAY_SECONDS = 1.0
# Wait after login before the startup queue runs, so every cog has time to register its jobs.
STARTUP_QUEUE_WAIT_AFTER_READY_SECONDS = 2.0
# Background posts (Telegram and similar) use their own queue so they do not block commands.
BACKGROUND_QUEUE_DELAY_SECONDS = 0.8
BACKGROUND_QUEUE_CONCURRENCY = 1
# How many old messages a panel refresh may scan, and the pause between deleting and sending one panel.
PANEL_HISTORY_SCAN_LIMIT = 100
PANEL_INTERNAL_DELAY_SECONDS = 0.8
# Discord refuses a message body longer than this. Panels are split before they reach it.
DISCORD_MESSAGE_CONTENT_LIMIT = 2000
# MySQL pool size. Raise MAXSIZE if many commands hit the database at once.
DB_POOL_MINSIZE = 1
DB_POOL_MAXSIZE = 10

# Owner tools. SYNC is the pause between role fixes. PURGE is the pause between kicks.
OWNER_SYNC_DELAY_SECONDS = 0.7
OWNER_PURGE_KICK_DELAY_SECONDS = 1.2
OWNER_PURGE_CONFIRM_TIMEOUT_SECONDS = 60  # The whole confirm chain (button, math, password) must finish within this.
