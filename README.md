# Runekeeper 🎲

🇬🇧 **English** | [🇷🇺 Русский](README.ru.md) | [🇺🇦 Українська](README.uk.md) | [🇨🇿 Čeština](README.cs.md)

## Contents 📑

* [The bot](#the-bot) tells who Runekeeper is and what he can do.
  * [Functions](#functions) says what the bot is for.
  * [Commands](#commands) lists every command and what it does.
  * [Folders and files](#folders-and-files) says which file does which job.
* [Install](#install) is download, Python, MySQL, the `.env` needed to start, and the first run.
* [Configuration](#configuration) is where each piece is pointed, and how to add a second copy of it.
  * [Where he posts](#where-he-posts)
  * [Role buttons](#role-buttons)
  * [Voice rooms](#voice-rooms)
  * [Economy channel](#economy-channel)
  * [Level roles](#level-roles)
  * [Guilds](#guilds)
  * [Texts](#texts)
  * [Pictures and fonts](#pictures-and-fonts)
  * [Memes, status, and the rank card](#memes-status-and-the-rank-card)
  * [YouTube and Telegram](#youtube-and-telegram)
  * [How often he talks](#how-often-he-talks)
* [License and rules](#license-and-rules) says what you may do with this copy.

![Runekeeper](assets/cover.jpg)

## The bot 👀

Hello, traveler. I see you are interested in Discord, and more precisely in a Discord bot. This is my Discord bot, which I made for my own Discord server and talked about in this video on my channel: https://www.youtube.com/watch?v=CgTASPYGBUs.

If you want to try a bot like this on your server, this version is open to everyone, and anyone can change it their own way. The bot in this repository is a working skeleton, where I put in every function and mechanic I needed. Author texts, pictures, and the rest are not here. You will find and choose those yourself. Each function is usually here once, so this prototype is easier to work with.

Further down you can learn how to install this bot on your server, and how to grow it for what you need. I am far from a professional, and this repository can hide rough edges, bugs, and mistakes of mine. I will be glad if you find them and point them out, so I can fix them. I will also be glad of any support for this work.

### Functions ✨

The bot has a whole spread of functions for different needs.

#### Administration 🛡️

The bot has basic administration: an audit of changes to the server and its members, basic moderation tools such as clearing a chat, and a way for other members to report harmful messages and rule-breakers, so the work is easier for moderators. When a burst of messages hits the chat, the bot gives the author a timeout, so the flood stops at once. The bot can also create as many voice channels as people need, and members set those channels up themselves: a person steps into the lobby, receives a room, and decides its name, how many people fit, whether it is closed, and who may come in.

The bot keeps the server texts itself. On startup it posts and refreshes the rules, the guide, and the command list, and in the role and guild channels it places a picture with buttons: one button grants an interest role, another joins a guild. A member can quietly hand moderators a suggestion. The bot also watches the outside world on its own: it picks up free games from the stores and posts them into a news channel, posts new YouTube videos, and carries posts over from a public Telegram channel. Every few days it takes a copy of the database and drops the file into a backup channel, so the server data also lives in Discord.

#### Interactive commands 💬

The bot collects experience for every written message and for time spent in voice, and builds member profiles, a level system, and ways to use it. A profile gathers the level, the coins, the duels, and even a favorite word, and it is drawn as a card. Beside it lives a table of whoever is ahead by level. At the right step the bot grants a role and takes the previous one off, and it tells the chat about the new level. There are also light commands, for example one where the bot gives the member a random answer, picks one option from a list, throws a die, or builds a meme picture with avatars. If a command is typed with a slip, the bot offers a button with the command the person most likely meant. The bot fits its address to the person: they say how they want to be spoken to.

#### Mini-games 🎮

The bot has one built-in mini-game tied to an autobattle. Every so often a member types a command, receives currency on their profile, and can spend it on upgrades, new equipment, and other mini-games. An upgrade raises the danger: the odds on rolls and the income grow, and the new step brings new equipment. Equipment can be drawn from loot, sold, crafted into a piece of a higher rarity, or given to another person. The autobattle itself matches two people, looks at their items and dice, and hands out the reward. Beside it lives dice poker: a person stakes coins, throws a hand, and can reroll part of the dice. All of this economy speaks in its own channel, so the spending lives apart from ordinary talk.

🔑 In the end the server administrator controls all of it, from the most destructive commands to full information about any part of the bot. The administrator can set a person's level and coins, give or take items, put roles back in line with progress, clear out inactive members, wipe the economy, and close duels. A purge and a wipe wait for a confirmation and a password. The bot also reports how its systems are doing, from automod to the time of the next backup, when asked.

### Commands 📋

Some of these commands also sit in the app menu. Below is every command the bot accepts with `!`.

#### For everyone 👥

* `!help` shows a short pointer to the guide.
* `!profile` opens a profile: stats, a rank card, and an upgrade button when that upgrade is ready.
* `!leaderboard` draws the server level table.
* `!ball` gives a random answer to a question.
* `!choose` picks one option from a written list.
* `!roll` throws a die. A form like `к20` works too.
* `!meme` puts avatars on a meme picture.
* `!status` collects the currency gathered while the member was on the server and shows the status.
* `!loot` spends coins and grants an item.
* `!inventory` opens the inventory. Selling, crafting, gifts, and the coin balance live there too, and the words `sell`, `craft`, `gift`, and `money` open the same screen.
* `!duel` starts a duel. The opponent, the stake, the dice, and the items decide the result.
* `!poker` plays dice poker for a bet.
* `!c` sends moderators a report about the message this command replies to.
* `!suggestion` sends a suggestion.
* `!appeal` sets how the bot addresses the member: `male`, `female`, or `unknown`.

#### For moderators 🛡️

* `!clear` deletes the latest messages in this channel. With no number it takes 10, and it will not take more than 100 at once.
* `!ping` shows how long the bot takes to answer.
* `!automod` shows whether the burst check is on, and switches it with `on` and `off`.
* `!wordgc` says when the next cleanup of rare words in the stats will run.
* `!dbgc` says when the next cleanup of stale database rows will run.
* `!freegamesdebug` posts a few already seen free games into this channel, so the feed can be checked.
* `!backuptime` says how long remains until the next database backup.
* `!backupnow` sends a database copy to the backup channel right away.

#### For the owner 🔑

* `!setlevel` sets a member's chat level and lines up the level role.
* `!setmoney` sets a member's coin count.
* `!items` gives or takes items of one rarity.
* `!syncroles` walks the members and puts level roles and the duelist role back in line with the database.
* `!rune global inactive member purge protocol` removes inactive members. Before it runs, it asks for the password from `.env`.
* `!rune global economy duel wipe protocol` wipes the economy and asks for a password too.
* `!rune global duel feature lock protocol` locks or unlocks duels. It uses the same password as the wipe.
* `!tgrepostdebug` checks the Telegram repost and posts a trial message.

### Folders and files 📁

The root is the start. `main.py` starts the bot and loads the features. `main_ssl.py` prepares certificates, Discord intents, and keeps a second copy from starting. `config.py` reads `.env`. `ids.py` gathers channel and role numbers from `ids_channels.py` and `ids_roles.py`. `requirements.txt` lists the libraries. `.env.example` holds the empty names for your own `.env`.

`cogs` is the features. A folder or a file here does one job.

* `cogs/levels` grants experience and draws the rank card and the table.
* `cogs/levelup` raises the danger level for coins.
* `cogs/loot` runs loot, the inventory, selling, crafting, gifts, and status.
* `cogs/fun` holds the ball, choose, the die, memes, and the duel.
* `cogs/dice_poker` plays dice poker.
* `cogs/voice_channels` creates personal rooms and the panel that sets them up.
* `cogs/commands` holds help, chat clearing, suggestions, and the owner commands for level, coins, and items.
* `cogs/owner_maintenance` clears inactive members, wipes the economy, syncs roles, and locks duels.
* `cogs/user_stats` counts messages and words for the profile.
* `cogs/audit.py` writes the log of server changes.
* `cogs/automod.py` stops a burst of messages.
* `cogs/moderation.py` takes reports.
* `cogs/role_assignment.py` posts the role buttons.
* `cogs/guilds_channel.py` posts the guild panel.
* `cogs/rules_channel.py` and `cogs/guide_channel.py` keep the rules and the guide.
* `cogs/commands_list.py` and `cogs/bot_commands_channel.py` keep the command list.
* `cogs/free_games_notifications.py` posts free games.
* `cogs/youtube_notifications` posts new videos.
* `cogs/telegram_notifications` carries posts over from Telegram.
* `cogs/database_backup.py` drops a database copy into a channel.
* `cogs/events.py` catches commands and typos.

`utils` is the shared kitchen the features call.

* `utils/database` talks to MySQL.
* `utils/messages` stores the reply sentences.
* `utils/items` stores items, rarities, and prices.
* `utils/settings.py` stores pauses, prices, and xp steps.
* `utils/role_entries.py` stores the labels of the role buttons.
* `utils/commands_registry` stores the help text.
* `utils/levels.py` counts the xp curve.
* `utils/rank_card_theme.py` picks the card background and colors.
* `utils/economy_gates.py` decides which channel the economy runs in.

`assets` stores the pictures: memes, card backgrounds, guilds, status, and the cover. `fonts` is three font slots for the card and the table. The fonts themselves are not in this copy. The slot names live in `fonts/slots.py`.

## Install 🛠️

### Download 📥

1. Download the zip of this repository and unpack it.
2. Or clone it:

```bash
git clone <your-repo-url>
cd <folder-name>
```

Run the later commands from that folder.

### Python and the database 🐍

You need **Python 3.12** and **MySQL**.

Windows:

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Linux and macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a database, for example `bot_db`, plus a user and a password. The bot creates its tables on the first start. 🗄️

### The file that lets him start 🔐

Windows: `copy .env.example .env`

Linux and macOS: `cp .env.example .env`

Open `.env`. These lines are enough to log in and open the database. Channels, roles, and feeds are filled in the configuration section. An empty line stays off.

| Name | What to put |
| --- | --- |
| `DISCORD_TOKEN` | Bot token from the Discord developer portal |
| `COMMAND_PREFIX` | Command prefix. The template uses `!` |
| `DB_HOST` | Usually `localhost` |
| `DB_PORT` | Usually `3306` |
| `DB_USER` | MySQL user |
| `DB_PASSWORD` | MySQL password |
| `DB_NAME` | Database name, for example `bot_db` |
| `OWNER_ID` | Your Discord user id |
| `GLOBAL_PURGE_PASSWORD` | Password for the inactive purge |
| `GLOBAL_ECONOMY_WIPE_PASSWORD` | Password for the economy wipe |

In Discord turn on Developer Mode: Settings, Advanced, Developer Mode. Right click your own name, then Copy User ID, and paste it into `OWNER_ID`.

Do not commit `.env`. It holds the token and the passwords. 🤫

### Discord application 🤖

1. Open https://discord.com/developers/applications and create an application.
2. In Bot, reset the token and paste it into `DISCORD_TOKEN`.
3. Turn on the **Message Content** and **Server Members** intents.
4. In OAuth2, URL Generator, choose the `bot` scope.
5. Tick Send Messages, Embed Links, Attach Files, Read Message History, Manage Roles, Manage Channels, Moderate Members, and Mention Everyone.
6. Open the link and add the bot to your server.

The bot role must sit above the roles it gives out. Manage Channels is what lets him create voice rooms.

### Run ▶️

With the virtual environment on:

```bash
python main.py
```

The console shows the database, the cog list, and the bot name. The first start creates the tables. If it says another instance is already running, close the other window. The bot holds a lock on `127.0.0.1:48731`.

A panel stays quiet while its channel id is empty or its text is empty. That is normal until the next section is filled.

## Configuration ⚙️

Every id below goes in `.env`, under the name from `.env.example`. An empty id turns that piece off. The same id in two rows sends both outputs into one channel.

### Where he posts 📮

| Name | Where it posts |
| --- | --- |
| `AUDIT_AVATAR_NICK_ID` | Avatar and nickname |
| `AUDIT_BAN_LEAVE_ID` | Bans and leaves |
| `AUDIT_JOIN_ID` | Joins |
| `AUDIT_ROLES_PERMISSIONS_ID` | Roles and permissions |
| `AUDIT_VOICE_ID` | Voice |
| `CHANNEL_TEXT_ID` | Main chat, and the voice control panel |
| `CHANNEL_VOICE_ID` | Voice lobby. A join here creates a room |
| `CATEGORY_VOICE_CHANNELS_ID` | Category for those personal rooms |
| `CHANNEL_CHECK_ID` | Reports |
| `CHANNEL_COMMANDS_ID` | Full command list |
| `CHANNEL_BOT_COMMANDS_ID` | Short command panel |
| `CHANNEL_GUIDE_ID` | Guide |
| `CHANNEL_RULES_ID` | Rules |
| `CHANNEL_GUILDS_ID` | Guilds |
| `CHANNEL_LEVEL_UP_ID` | Level mail, and the one economy channel |
| `CHANNEL_TRASH_ID` | Spare id. Economy ignores it until you add it in `ECONOMY_CHANNEL_IDS` |
| `CHANNEL_LOOT_CATALOG_ID` | Item catalog |
| `CHANNEL_FREE_GAMES_NOTIFICATIONS_ID` | Free games |
| `CHANNEL_YOUTUBE_NOTIFICATIONS_ID` | YouTube |
| `CHANNEL_TELEGRAM_NOTIFICATIONS_ID` | Telegram |
| `CHANNEL_DB_BACKUP_ID` | Database backup |
| `CHANNEL_RECOMMENDATIONS_ID` | Suggestions |
| `ROLE_CHANNEL_PROGRAMMING_ID` | The one role-button panel |

Rules and the guide can find a channel by name when the id is empty. Rules look for `rules` or `правила`. The guide looks for `guide`, `гайд`, `bot-guide`, `гайд-по-боту`, or `справка-по-боту`. Those names live in `cogs/rules_channel.py` and `cogs/guide_channel.py`.

Economy commands (`!loot`, inventory, sell, craft, gifts, `!duel`, `!poker`, `!status`) run in the channels listed in `ECONOMY_CHANNEL_IDS` inside `utils/economy_gates.py`. The shipped list has `CHANNEL_LEVEL_UP_ID` only.

### Role buttons 🎭

On startup the bot posts one panel: a text, a picture under it, then buttons that give and take roles. The panel is the one dict in `ROLE_PANELS` inside `cogs/role_assignment.py`. The buttons are `ROLE_CHANNEL_1_ENTRIES` in `utils/role_entries.py`. This copy has two buttons, Python and Duelist.

```python
('Python', ROLE_1_PYTHON_ID, '🐍'),
```

The label is the text on the button. The id comes from `.env`. A role id left at 0 still shows the button, and the click says the role is not set. A label left empty still shows the button when the emoji is there.

**Another button on the same panel.** Copy that tuple. If the role is new:

1. Create the role and copy its id.
2. In `ids_roles.py` add `ROLE_1_NEW_ID = _env_int("ROLE_1_NEW_ID", 0)`.
3. Import that name in `ids.py`.
4. Add `ROLE_1_NEW_ID=` to `.env`.
5. Add `('Your label', ROLE_1_NEW_ID, '⭐')` to `ROLE_CHANNEL_1_ENTRIES`.

**A second panel in another channel.** Copy the dict in `ROLE_PANELS`. Give it a new `key`, a new channel id, and its own `entries` list. The new channel id is a new line in `ids_channels.py`, an import in `ids.py`, and a line in `.env`. Point `image` at a file you add in `assets/slots.py`. Restart. The bot role has to sit above every role it gives, or Discord refuses the click.

**Remove a button.** Delete its tuple. **Remove the whole panel.** Leave `channel_id` at 0, or delete the dict.

### Voice rooms 🔊

One lobby is the dict in `VOICE_LOBBIES` inside `cogs/voice_channels/runtime.py`.

1. Make a voice channel. Put its id in `CHANNEL_VOICE_ID`. A member who joins it gets a personal room and is moved into it.
2. Make a category for those rooms. Put its id in `CATEGORY_VOICE_CHANNELS_ID`. Leave the category at 0 and the rooms are created in the lobby's own category.
3. On the lobby channel in Discord, set the user limit and the bitrate. Every new room copies those two from the lobby.
4. Put the main text channel id in `CHANNEL_TEXT_ID`. The buttons for rename, limit, privacy, and kick are posted there.
5. `prefix` in the dict is the start of each room name. The number is added after it, so the first room is `Room 1`. Change the word in that dict.

**A second lobby that also creates rooms and moves people.** Copy the dict:

```python
VOICE_LOBBIES = [
    {
        'lobby_id': CHANNEL_VOICE_ID,
        'category_id': CATEGORY_VOICE_CHANNELS_ID,
        'prefix': 'Room ',
    },
    {
        'lobby_id': CHANNEL_VOICE_2_ID,
        'category_id': CATEGORY_VOICE_2_ID,
        'prefix': 'Table ',
    },
]
```

Add `CHANNEL_VOICE_2_ID` and `CATEGORY_VOICE_2_ID` the same way as the first pair: a line in `ids_channels.py`, an import in `ids.py`, and the names in `.env`. Each prefix has to be different so the bot can tell the two families of rooms apart. Joining either lobby creates a room in that lobby's category and moves the member there.

The panel sentences are the `VOICE_CHANNEL_` variables in `utils/messages/channels.py`. The picture is `voice_channel_panel_bard.png`. Empty rooms are checked every `VOICE_CHANNELS_CLEANUP_INTERVAL` seconds in `utils/settings.py`. The bot needs Manage Channels, and its role has to be allowed to create channels in that category.

### Economy channel 🪙

`ECONOMY_CHANNEL_IDS` in `utils/economy_gates.py` is the tuple of channels where the economy commands work. It ships with one id.

**A second economy channel.** Add `CHANNEL_TRASH_ID` to that tuple. The name is already in `ids_channels.py` and in `.env`. Paste the channel id there. Any further channel is a new id, then one more item in the tuple.

### Level roles 📈

`COMMUNICATION_LEVEL_ROLE_THRESHOLDS` in `utils/communication_levels.py` ships with one line: level 25 gives `ROLE_COMM_LEVEL_25_ID`, and a higher role replaces the lower one.

**Another level role.** The ids for 50, 75, and 100 are already in `ids_roles.py` and `.env`. Copy the tuple:

```python
COMMUNICATION_LEVEL_ROLE_THRESHOLDS = [
    (25, ROLE_COMM_LEVEL_25_ID),
    (50, ROLE_COMM_LEVEL_50_ID),
]
```

A brand new gate is a new id plus one more tuple. The title words for the bands stay in the same file.

### Guilds 🏳️

`GUILD_ENTRIES` in `cogs/guilds_channel.py` ships with one direction. The tuple is picture, text, role id, button label, and a unique button id. The button is built from that tuple.

**Another guild.** Copy the tuple. Give it a new picture name in `assets/guilds/slots.py`, a new text variable, a new role id (same steps as a role button), and a new `custom_id` that is not used yet. Restart.

`MODERATOR_ROLE_ID` is the role that can use moderator commands.

### Texts ✍️

Each line the bot says is a variable with empty quotes. Write your sentence inside.

```python
BALL_ERROR_NO_QUESTION = ""
```

becomes:

```python
BALL_ERROR_NO_QUESTION = "Ask a question!"
```

A list in square brackets is several versions of one reply. The bot picks one line at random. Copy a `""` line to add a version. Delete a line to remove one.

A panel is several variables in a row. Rules are a greeting and the rules text, sent in the order from `cogs/rules_channel.py`. The guide is the list inside `build_guide_sections` in `cogs/guide_channel.py`. A new block is a new variable in `utils/messages`, then a place in that list.

If the code nearby has `.format(...)`, the text can use those same names, for example `{user}`. A name that `.format(` does not pass will raise an error.

| File | What is there |
| --- | --- |
| `utils/messages/` | Replies, rules, guide, panels, errors |
| `utils/commands_registry/entries_*.py` | Help text: `description`, `detailed_description`, `usage`, `example` |
| `utils/items/catalog.py` | Item names and `FLAVOR_NAMES` |
| `utils/items/core.py` | Rarity names in `name_ru` |
| `utils/communication_levels.py` | Level titles |
| `utils/memes.py` | `title_ru` and `guide` |
| `utils/role_entries.py` | Button labels. Short names like `Python` are already filled |
| `utils/profile_settings.py` | Words for he, she, and unknown |
| `utils/user_stats_service.py` | `FALLBACK_FRUIT_WORDS`, backup favorite words |
| `cogs/dice_poker/config.py` | `OPPONENT_NAMES` |
| `cogs/loot/config.py` | Sell and craft button labels |
| `cogs/loot/views_sell.py` and `views_gift.py` | `cancel_label` |

Command words such as `шар`, `лут`, and `кинь` are already there. A different word goes in the same command file and in `utils/commands_registry/`. The die letters `к` and `д` stay, so `!кинь к20` works. Rarity words people can type live in `RARITY_ALIASES` in `cogs/loot/config.py`.

### Pictures and fonts 🖼️

Pictures and fonts are not in the repository. Each folder has `slots.py`. The name on the left is the file the bot looks for. Put your file next to it, with that same name.

| Folder | Used for |
| --- | --- |
| `assets/slots.py` | Rules, guide, voice panel, the one role picture |
| `assets/status/` | The one status picture |
| `assets/memes/` | The one meme template |
| `assets/guilds/` | The one guild picture |
| `assets/rank_card_backgrounds/` | Leaderboard, and the one rank-card background |
| `fonts/` | Rank card fonts |
| `cogs/boss_raid/images/` | Names only. No command reads this folder yet |

`code lang.png` contains a space. Keep the space, or change the path in the code too. The rank card looks for `fonts/letters.otf`, `fonts/digits.otf`, and `fonts/symbols.ttf`. Those names are empty slots. Put your own font files there, or change the paths in `utils/levels.py` and `utils/rank_card_theme.py`. The rank card needs the fonts. The rest of the bot starts without them.

A second picture of the same kind is a new name in that folder's `slots.py`, the file next to it, and the code that names it. Role pictures are the `image` field in `ROLE_PANELS`. Guild pictures are the first item of a `GUILD_ENTRIES` tuple.

### Memes, status, and the rank card 🎨

Each of these ships as one example. Copy it to add another.

**Another meme.** In `utils/memes.py` copy the `bonk` entry and give the new key its own `MemeTemplate`. Add the same filename in `assets/memes/slots.py`. The command is `!meme` plus that key.

**Another status picture.** Add the filename to `STATUS_IMAGE_FILES` in `utils/afk_status.py`, and add the same key to `STATUS_LOCATION_COLORS` and `STATUS_LOCATION_LINES` in `utils/messages/progress.py`. Put the file in `assets/status/slots.py`.

**Another rank-card background for later levels.** Copy the dict in `COMMUNICATION_LEVEL_BACKGROUND_PRESETS` in `utils/rank_card_theme.py`. Set `max_level` on the first one, and `min_level` on the new one, so the ranges do not overlap. Add the filename in `assets/rank_card_backgrounds/slots.py`. Avatar position on a meme is `cx`, `cy`, and `size` in `utils/memes.py`.

### YouTube and Telegram 📺

| Name | What to put |
| --- | --- |
| `YOUTUBE_API_KEY` | YouTube Data API v3 key. Empty skips video checks |
| `YOUTUBE_CHANNEL_1_ID` | Channel id that starts with `UC`, or a link like `https://www.youtube.com/@name` |
| `YOUTUBE_CHANNEL_1_NAME` | Label on the post. Can stay empty |
| `TELEGRAM_CHANNEL_1_URL` | Public link, like `https://t.me/name` |
| `TELEGRAM_CHANNEL_1_NAME` | Label on the repost. Can stay empty |

The shipped lists hold one YouTube source and one Telegram channel. Another YouTube source into the same Discord channel: in `cogs/youtube_notifications/youtube_notifications.py` copy the pair and add it to the list.

```python
YOUTUBE_CHANNEL_3_ID = os.environ.get("YOUTUBE_CHANNEL_3_ID", "")
YOUTUBE_CHANNEL_3_NAME = os.environ.get("YOUTUBE_CHANNEL_3_NAME", "")
```

And the line `{'id': YOUTUBE_CHANNEL_3_ID, 'name': YOUTUBE_CHANNEL_3_NAME or None}` inside `YOUTUBE_CHANNELS`. Add the same two names to `.env`. An empty id drops that source.

Another Telegram channel: the same steps in `cogs/telegram_notifications/telegram_notifications.py` with `TELEGRAM_CHANNEL_2_URL` and `TELEGRAM_CHANNEL_2_NAME`.

### How often he talks ⏱️

Numbers live in `utils/settings.py`. Restart after a change.

* `LEVEL_UP_NOTIFY_THRESHOLDS`: the second number is the level-up step. A bigger step means fewer posts. `1` means every level.
* `_RESULT_DELETE_AFTER` and `HELP_DELETE_AFTER`: seconds before a reply deletes itself.
* `YOUTUBE_POLL_INTERVAL_SECONDS`, `TELEGRAM_POLL_INTERVAL_SECONDS`, `FREE_GAMES_POLL_INTERVAL_SECONDS`: pause between checks.
* `AUTOMOD_MESSAGE_LIMIT` and `AUTOMOD_WINDOW_SECONDS`: how many messages in how many seconds count as spam.

## License and rules 📜

You can download this copy, run it on your server, and change it for yourself: the texts, the pictures, the commands, and how many channels there are.

The base of the bot stays the author's work. If you publish your own version, leave the name Runekeeper and a link to this repository in the description, so people can see where the base came from.

Texts, pictures, and fonts you add yourself stay yours. Author materials are not part of this copy.

The bot is given as it is. The author does not promise a start without mistakes. If you find a rough edge, write about it, so it can be fixed.

Run the bot within Discord's rules.
