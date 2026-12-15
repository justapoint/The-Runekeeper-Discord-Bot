# Connects MySQL, loads the cogs, logs into Discord, and syncs slash commands when they changed, because this is the file you run. Every feature is loaded from here, so there is one place that decides what starts.

import asyncio

import aiomysql
import discord
from discord.ext import commands

from config import COMMAND_PREFIX, DISCORD_TOKEN
from main_ssl import build_intents, ensure_single_instance, safe_asyncio_exception_handler, setup_ssl, tree_fingerprint
from utils.database import db

# Only modules that define async def setup(bot). Mixin and helper files stay out of this list.
# Cog modules loaded at startup. A cog is one feature package with a setup() function.
# To add a feature that lives in cogs/your_file.py, put its module name in ROOT_COGS.
# A feature that lives in a folder goes in SUBDIR_COGS as folder: [module].
# Leave a name out and that feature does not load. The rest still start.
ROOT_COGS = (
    'events',
    'automod',
    'moderation',
    'audit',
    'database_backup',
    'commands_list',
    'role_assignment',
    'guilds_channel',
    'guide_channel',
    'rules_channel',
    'bot_commands_channel',
    'free_games_notifications',
)

SUBDIR_COGS = {
    'youtube_notifications': ['youtube_notifications'],
    'telegram_notifications': ['telegram_notifications'],
    'dice_poker': ['dice_poker'],
    'levelup': ['levelup'],
    'levels': ['levels'],
    'fun': ['fun'],
    'loot': ['loot'],
    'voice_channels': ['voice_channels'],
    'user_stats': ['user_stats'],
    'commands': ['commands'],
    'owner_maintenance': ['owner_maintenance'],
}


async def load_extensions(bot):
    """Connects MySQL, then loads each module in ROOT_COGS, SUBDIR_COGS, and the startup queue, because every feature is a cog, and the database has to be up before those cogs load."""
    try:
        await db.connect()
        print('Database connected')
    except (aiomysql.Error, OSError) as error:
        print(f'Database connection failed: {error}')
        raise SystemExit(1)
    loaded, errors = [], []
    modules = [f'cogs.{name}' for name in ROOT_COGS]
    for subdir, names in SUBDIR_COGS.items():
        modules.extend(f'cogs.{subdir}.{name}' for name in names)
    modules.append('cogs.startup_queue_runner')
    for module in modules:
        try:
            await bot.load_extension(module)
            loaded.append(module.removeprefix('cogs.'))
        except Exception as error:
            errors.append(f'{module.removeprefix("cogs.")}: {error}')
            import traceback
            traceback.print_exc()
    print(f'Cogs loaded: {len(loaded)}')
    for error in errors:
        print(f'Cog error: {error}')


async def sync_app_commands(bot):
    """Skips the sync when the tree hash is unchanged, syncs the tree to each guild, then clears the global command list, because slash commands should update when the tree changes, and a second global copy would duplicate menu entries."""
    count, fingerprint = len(bot.tree.get_commands()), tree_fingerprint(bot)
    try:
        previous = await db.get_slash_tree_hash()
    except aiomysql.Error:
        previous = None
    if previous == fingerprint:
        print(f'Slash commands unchanged (hash={fingerprint[:12]}…, tree={count}) - sync ')
        return
    print(f'Slash commands in tree: {count} (hash changed - syncing)')
    synced_any = False
    for guild in bot.guilds:
        try:
            bot.tree.copy_global_to(guild=guild)
            synced = len(await bot.tree.sync(guild=guild))
            print(f'Slash commands synced to guild {guild.name} ({guild.id}): {synced}')
            synced_any = True
        except discord.HTTPException as error:
            print(f'Guild slash sync failed ({guild.id}): {error}')
    if not synced_any:
        print('Guild slash sync failed, global commands left in place')
        return
    # A global copy beside the guild copy shows two entries in the app menu, so the global list is cleared after the guild sync.
    app_id = bot.application_id or (bot.user.id if bot.user else None)
    if not app_id:
        print('Global command cleanup skipped: no application id')
        return
    try:
        await bot.http.bulk_upsert_global_commands(app_id, [])
    except discord.HTTPException as error:
        print(f'Global slash cleanup failed: {error}')
        return
    print('Global slash commands cleared so context menus stay singular')
    try:
        await db.set_slash_tree_hash(fingerprint)
    except aiomysql.Error:
        pass


if __name__ == '__main__':
    if not ensure_single_instance():
        print('Startup blocked: another bot instance is already running')
        raise SystemExit(1)
    setup_ssl()
    class RuneBot(commands.Bot):
        async def on_command_error(self, ctx, error):
            # Unknown prefix commands are handled in Events, so this handler stays quiet for CommandNotFound.
            """Ignores CommandNotFound and sends every other command error to the base handler, because unknown prefix commands are answered by Events, so the default error log would repeat them."""
            if isinstance(error, commands.CommandNotFound):
                return
            await super().on_command_error(ctx, error)

    bot = RuneBot(command_prefix=COMMAND_PREFIX, intents=build_intents())
    bot.remove_command('help')
    slash_commands_synced = False

    @bot.event
    async def setup_hook():
        """Installs the asyncio exception handler and loads the cogs, because extensions and the background error printer have to be in place before the bot is ready."""
        asyncio.get_event_loop().set_exception_handler(safe_asyncio_exception_handler)
        await load_extensions(bot)

    @bot.event
    async def on_ready():
        """Prints the login and schedules a single delayed sync, because slash sync should run once, after Discord has finished connecting."""
        global slash_commands_synced
        print(f'Logged in as {bot.user} ({bot.user.id if bot.user else "?"})')
        if slash_commands_synced:
            return
        slash_commands_synced = True

        async def delayed_sync():
            """Waits three seconds, then syncs slash commands, because syncing the moment Discord connects can race the cache."""
            await asyncio.sleep(3.0)
            await sync_app_commands(bot)

        asyncio.create_task(delayed_sync())

    try:
        bot.run(DISCORD_TOKEN)
    except discord.LoginFailure:
        print('Error: Invalid bot token')
    except discord.HTTPException as error:
        print(f'Startup error: {error}')
    except OSError as error:
        print(f'Startup error: {error}')
