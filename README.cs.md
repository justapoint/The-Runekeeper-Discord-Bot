# Runekeeper 🎲

[🇬🇧 English](README.md) | [🇷🇺 Русский](README.ru.md) | [🇺🇦 Українська](README.uk.md) | 🇨🇿 **Čeština**

## Obsah 📑

* [Popis](#popis) říká, kdo je Runekeeper a co umí.
  * [Funkce](#funkce) říká, k čemu je bot sestavený.
  * [Příkazy](#příkazy) vypisuje každý příkaz a co dělá.
  * [Složky a soubory](#složky-a-soubory) říká, který soubor má jakou práci.
* [Instalace](#instalace) je stažení, Python, MySQL, `.env` pro start a první spuštění.
* [Nastavení](#nastavení) říká, kam každá část kouká a jak přidat druhou stejnou.
  * [Kam píše](#kam-píše)
  * [Tlačítka rolí](#tlačítka-rolí)
  * [Hlasové místnosti](#hlasové-místnosti)
  * [Ekonomický kanál](#ekonomický-kanál)
  * [Role úrovní](#role-úrovní)
  * [Cechy](#cechy)
  * [Texty](#texty)
  * [Obrázky a písma](#obrázky-a-písma)
  * [Memy, status a karta ranku](#memy-status-a-karta-ranku)
  * [YouTube a Telegram](#youtube-a-telegram)
  * [Jak často mluví](#jak-často-mluví)
* [Licence a pravidla](#licence-a-pravidla) říká, co s touto kopií smíš.

![Runekeeper](assets/cover.jpg)

## Popis 👀

Ahoj, poutníku. Vidím, že tě zajímá Discord, a přesněji Discord bot. Tohle je můj projekt Discord bota, který jsem udělal pro svůj Discord server a o kterém jsem mluvil v tomhle videu na svém kanálu: https://www.youtube.com/watch?v=CgTASPYGBUs.

Pokud chceš takového bota vyzkoušet na svém serveru, tahle verze je otevřená pro všechny a každý si ji může upravit po svém. Verze bota v tomto repozitáři je funkční kostra, do které jsem dal všechny funkce a mechaniky, které jsem potřeboval. Autorské texty, obrázky a zbytek tu nejsou. To všechno si najdeš a vybereš sám. Funkce bota jsou tu obvykle po jedné, aby se s tímto prototypem lépe pracovalo.

Dál se dozvíš, jak tohoto bota nainstalovat na svůj server a jak ho rozšířit podle svých potřeb. Nejsem profesionál a v tomto repozitáři se můžou skrývat nedodělky, bugy a chyby z mé strany. Budu rád, když je najdeš a ukážeš na ně, abych je mohl opravit. Také budu rád za jakoukoli podporu téhle práce.

### Funkce ✨

Bot má celou sadu funkcí pro různé potřeby a požadavky.

#### Administrace 🛡️

Bot má základní administraci: audit změn serveru a jeho členů, základní nástroje moderace jako vyčištění chatu a možnost, aby ostatní členové nahlásili škodlivé zprávy a narušitele, aby měli moderátoři jednodušší práci. Když se do chatu sype shluk zpráv, bot sám dá autorovi timeout, aby proud hned ustal. Bot také umí vytvořit libovolný počet hlasových kanálů a členové si je nastavují sami: člověk vejde do lobby, dostane vlastní místnost a sám rozhodne, jak se jmenuje, kolik lidí se vejde, jestli je zavřená a koho pustit dovnitř.

Serverové texty drží bot sám. Při startu vyloží a obnoví pravidla, průvodce a seznam příkazů a v kanálech rolí a cechů postaví obrázek s tlačítky: jedním tlačítkem si člověk vezme roli zájmu, druhým vstoupí do cechu. Člen může potichu předat moderátorům návrh. Vnější svět bot také hlídá sám: bere údaje o hrách zdarma z obchodů a vypisuje je do zpravodajského kanálu, posílá nová videa z YouTube a přenáší příspěvky z veřejného Telegramu. Jednou za pár dní sejme kopii databáze a položí soubor do kanálu zálohy, aby data serveru ležela i na Discordu.

#### Interaktivní příkazy 💬

Bot sbírá zkušenosti za každou napsanou zprávu a za čas v hlasu a skládá uživatelské profily, systém úrovní a práci s ním. Profil sbírá úroveň, mince, souboje a dokonce oblíbené slovo a kreslí se jako karta. Vedle žije tabulka těch, kdo jsou v úrovni vpředu. Na správném stupni bot sám dá roli a předchozí sundá a o nové úrovni řekne do chatu. Jsou tu i odlehčené příkazy, například ten, kde bot dá uživateli náhodnou odpověď, vybere jednu možnost ze seznamu, hodí kostkou nebo složí obrázek memu z avatarů. Když je příkaz napsaný s překlepem, bot nabídne tlačítko s tou variantou, kterou člověk nejspíš myslel. Oslovení bot přizpůsobí člověku: ten sám řekne, jak na něj mluvit.

#### Minihry 🎮

Bot má jednu vestavěnou komplexní mechaniku minihry navázanou na autobattle. Čas od času uživatel napíše příkaz, dostane měnu na svůj profil a může ji utrácet za vylepšení, nové vybavení a další minihry. Vylepšení zvedá nebezpečí: rostou šance na hodech i samotný příjem a s novým stupněm přichází nové vybavení. Vybavení se dá vytáhnout z lootu, prodat, složit craftingem do věci vyšší vzácnosti nebo darovat jinému člověku. Samotný autobattle svede dva lidi, podívá se na předměty a kostky a sám rozdá odměnu. Vedle žije poker v kostkách: člověk vsadí mince, hodí ruku a může část kostek přehodit. Celá tahle ekonomika mluví ve vlastním kanálu, aby herní útraty žily stranou od běžného hovoru.

🔑 Nakonec má všechno pod kontrolou administrátor serveru, od nejničivějších příkazů až po úplné informace o jakékoli části systému bota. Administrátor může člověku nastavit úroveň a mince, dát nebo vzít předměty, vrátit role do souladu s postupem, vyčistit neaktivní, vynulovat ekonomiku a zavřít souboje. Čištění a vynulování čekají na potvrzení a heslo. Stav systémů, od automod až po termín další zálohy, bot také poví, když se ho zeptáte.

### Příkazy 📋

Část příkazů je i v menu aplikace. Níže je každý příkaz, který bot bere přes `!`.

#### Pro všechny 👥

* `!help` ukáže krátkou nápovědu.
* `!profile` otevře profil: statistiku, kartu ranku a tlačítko vylepšení, když je připravené.
* `!leaderboard` nakreslí tabulku úrovní serveru.
* `!ball` dá náhodnou odpověď na otázku.
* `!choose` vybere jednu možnost z napsaného seznamu.
* `!roll` hodí kostkou. Hodí se i zápis jako `к20`.
* `!meme` položí avatary na obrázek memu.
* `!status` vybere měnu nasbíranou za čas na serveru a ukáže status.
* `!loot` utratí mince a dá předmět.
* `!inventory` otevře inventář. Prodej, crafting, dar a zůstatek žijí tamtéž a volají se slovy `sell`, `craft`, `gift` a `money`.
* `!duel` začne souboj. Soupeř, sázka, kostky a předměty rozhodnou výsledek.
* `!poker` hraje poker v kostkách o sázku.
* `!c` pošle moderátorům hlášení o zprávě, na kterou se tímto příkazem odpovídá.
* `!suggestion` pošle návrh.
* `!appeal` nastaví, jak bot člověka oslovuje: `male`, `female` nebo `unknown`.

#### Pro moderátory 🛡️

* `!clear` smaže poslední zprávy v tomto kanálu. Bez čísla bere 10 a víc než 100 najednou nevezme.
* `!ping` ukáže, jak dlouho botu trvá odpovědět.
* `!automod` ukáže, jestli je ochrana proti shluku zpráv zapnutá, a přepíná ji slovy `on` a `off`.
* `!wordgc` řekne, kdy poběží další úklid vzácných slov ve statistikách.
* `!dbgc` řekne, kdy poběží další úklid starých řádků databáze.
* `!freegamesdebug` pošle několik už viděných her zdarma do tohoto kanálu, aby šlo zdroj zkontrolovat.
* `!backuptime` řekne, kolik zbývá do další zálohy databáze.
* `!backupnow` hned pošle kopii databáze do kanálu zálohy.

#### Pro vlastníka 🔑

* `!setlevel` nastaví členovi úroveň chatu a srovná roli úrovně.
* `!setmoney` nastaví členovi počet mincí.
* `!items` dá nebo vezme předměty jedné vzácnosti.
* `!syncroles` projde členy a vrátí role úrovní a roli duelanta do souladu s databází.
* `!rune global inactive member purge protocol` vyčistí neaktivní. Před spuštěním se ptá na heslo z `.env`.
* `!rune global economy duel wipe protocol` vynuluje ekonomiku a také se ptá na heslo.
* `!rune global duel feature lock protocol` zamkne nebo odemkne souboje. Heslo je stejné jako u vynulování.
* `!tgrepostdebug` zkontroluje repost z Telegramu a pošle zkušební zprávu.

### Složky a soubory 📁

Kořen má na starosti start. `main.py` spouští bota a připojuje funkce. `main_ssl.py` připraví certifikáty, záměry Discordu a nedovolí start druhé kopie. `config.py` čte `.env`. `ids.py` sbírá čísla kanálů a rolí z `ids_channels.py` a `ids_roles.py`. `requirements.txt` vypisuje knihovny. `.env.example` drží prázdná jména pro vlastní `.env`.

`cogs` jsou samotné funkce. Složka nebo soubor tady dělá jednu práci.

* `cogs/levels` sbírá zkušenosti a kreslí kartu ranku a tabulku.
* `cogs/levelup` zvedá úroveň nebezpečí za mince.
* `cogs/loot` točí loot, inventář, prodej, crafting, dary a status.
* `cogs/fun` drží kouli, výběr, kostku, mem a souboj.
* `cogs/dice_poker` hraje poker v kostkách.
* `cogs/voice_channels` vytváří vlastní místnosti a panel jejich nastavení.
* `cogs/commands` skládá nápovědu, čištění chatu, návrhy a příkazy vlastníka na úroveň, mince a předměty.
* `cogs/owner_maintenance` čistí neaktivní, nuluje ekonomiku, srovnává role a zamyká souboje.
* `cogs/user_stats` počítá zprávy a slova pro profil.
* `cogs/audit.py` píše deník změn serveru.
* `cogs/automod.py` zastaví shluk zpráv.
* `cogs/moderation.py` bere hlášení.
* `cogs/role_assignment.py` vykládá tlačítka rolí.
* `cogs/guilds_channel.py` vykládá panel cechu.
* `cogs/rules_channel.py` a `cogs/guide_channel.py` drží pravidla a průvodce.
* `cogs/commands_list.py` a `cogs/bot_commands_channel.py` drží seznam příkazů.
* `cogs/free_games_notifications.py` vypisuje hry zdarma.
* `cogs/youtube_notifications` posílá nová videa.
* `cogs/telegram_notifications` přenáší příspěvky z Telegramu.
* `cogs/database_backup.py` položí kopii databáze do kanálu.
* `cogs/events.py` chytá příkazy a překlepy.

`utils` je společná kuchyně, kterou funkce volají.

* `utils/database` mluví s MySQL.
* `utils/messages` drží věty odpovědí.
* `utils/items` drží předměty, vzácnosti a ceny.
* `utils/settings.py` drží pauzy, ceny a kroky zkušeností.
* `utils/role_entries.py` drží popisky tlačítek rolí.
* `utils/commands_registry` drží texty nápovědy.
* `utils/levels.py` počítá křivku zkušeností.
* `utils/rank_card_theme.py` vybírá pozadí a barvy karty.
* `utils/economy_gates.py` rozhoduje, ve kterém kanálu běží ekonomika.

`assets` drží obrázky: memy, pozadí karty, cechy, status a obálku. `fonts` jsou tři sloty písem pro kartu a tabulku. Samotná písma v této kopii nejsou, jména slotů leží v `fonts/slots.py`.

## Instalace 🛠️

### Stažení 📥

1. Stáhněte zip tohoto repozitáře a rozbalte ho.
2. Nebo ho naklonujte:

```bash
git clone <your-repo-url>
cd <folder-name>
```

Další příkazy spouštějte z této složky.

### Python a databáze 🐍

Potřebujete **Python 3.12** a **MySQL**.

Windows:

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Linux a macOS:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Vytvořte databázi, třeba `bot_db`, uživatele a heslo. Tabulky bot založí při prvním startu. 🗄️

### Soubor, bez kterého nenastartuje 🔐

Windows: `copy .env.example .env`

Linux a macOS: `cp .env.example .env`

Otevřete `.env`. Tyto řádky stačí na přihlášení a otevření databáze. Kanály, role a zdroje se vyplňují v části nastavení. Prázdný řádek tu část vypne.

| Jméno | Co napsat |
| --- | --- |
| `DISCORD_TOKEN` | Token bota z portálu vývojáře Discordu |
| `COMMAND_PREFIX` | Předpona příkazů. V šabloně je `!` |
| `DB_HOST` | Obvykle `localhost` |
| `DB_PORT` | Obvykle `3306` |
| `DB_USER` | Uživatel MySQL |
| `DB_PASSWORD` | Heslo MySQL |
| `DB_NAME` | Jméno databáze, třeba `bot_db` |
| `OWNER_ID` | Vaše uživatelské id na Discordu |
| `GLOBAL_PURGE_PASSWORD` | Heslo čištění neaktivních |
| `GLOBAL_ECONOMY_WIPE_PASSWORD` | Heslo vynulování ekonomiky |

Na Discordu zapněte režim vývojáře: Nastavení, Pokročilé, Režim vývojáře. Pravý klik na své jméno, Kopírovat ID uživatele, vložte ho do `OWNER_ID`.

`.env` do gitu nedávejte. Je v něm token a hesla. 🤫

### Aplikace Discord 🤖

1. Otevřete https://discord.com/developers/applications a vytvořte aplikaci.
2. V části Bot obnovte token a vložte ho do `DISCORD_TOKEN`.
3. Zapněte intenty **Message Content** a **Server Members**.
4. V OAuth2, URL Generator, zvolte scope `bot`.
5. Zaškrtněte Send Messages, Embed Links, Attach Files, Read Message History, Manage Roles, Manage Channels, Moderate Members a Mention Everyone.
6. Otevřete odkaz a přidejte bota na server.

Role bota musí sedět nad rolemi, které rozdává. Oprávnění Manage Channels potřebuje, aby zakládal hlasové místnosti.

### Spuštění ▶️

Se zapnutým virtuálním prostředím:

```bash
python main.py
```

V konzoli se ukáže databáze, seznam modulů a jméno bota. První start založí tabulky. Když napíše, že už běží jiná kopie, zavřete to okno. Bot drží zámek na `127.0.0.1:48731`.

Panel mlčí, dokud je id kanálu prázdné nebo text prázdný. Tak to má být, dokud není vyplněná další část.

## Nastavení ⚙️

Každé id níže se píše do `.env`, pod jménem z `.env.example`. Prázdné id tu část vypne. Stejné id na dvou řádcích pošle oba výstupy do jednoho kanálu.

### Kam píše 📮

| Jméno | Kam píše |
| --- | --- |
| `AUDIT_AVATAR_NICK_ID` | Avatar a přezdívka |
| `AUDIT_BAN_LEAVE_ID` | Bany a odchody |
| `AUDIT_JOIN_ID` | Příchody |
| `AUDIT_ROLES_PERMISSIONS_ID` | Role a oprávnění |
| `AUDIT_VOICE_ID` | Hlas |
| `CHANNEL_TEXT_ID` | Hlavní chat a panel ovládání hlasu |
| `CHANNEL_VOICE_ID` | Hlasová lobby. Vstup sem založí místnost |
| `CATEGORY_VOICE_CHANNELS_ID` | Kategorie pro tyto vlastní místnosti |
| `CHANNEL_CHECK_ID` | Hlášení |
| `CHANNEL_COMMANDS_ID` | Úplný seznam příkazů |
| `CHANNEL_BOT_COMMANDS_ID` | Krátký panel příkazů |
| `CHANNEL_GUIDE_ID` | Průvodce |
| `CHANNEL_RULES_ID` | Pravidla |
| `CHANNEL_GUILDS_ID` | Cechy |
| `CHANNEL_LEVEL_UP_ID` | Pošta úrovní a jediný ekonomický kanál |
| `CHANNEL_TRASH_ID` | Rezervní id. Ekonomika ho nehlídá, dokud ho nepřidáte do `ECONOMY_CHANNEL_IDS` |
| `CHANNEL_LOOT_CATALOG_ID` | Katalog předmětů |
| `CHANNEL_FREE_GAMES_NOTIFICATIONS_ID` | Hry zdarma |
| `CHANNEL_YOUTUBE_NOTIFICATIONS_ID` | YouTube |
| `CHANNEL_TELEGRAM_NOTIFICATIONS_ID` | Telegram |
| `CHANNEL_DB_BACKUP_ID` | Záloha databáze |
| `CHANNEL_RECOMMENDATIONS_ID` | Návrhy |
| `ROLE_CHANNEL_PROGRAMMING_ID` | Jediný panel s tlačítky rolí |

Pravidla a průvodce umí najít kanál podle jména, když je id prázdné. Pravidla hledají `rules` nebo `правила`. Průvodce hledá `guide`, `гайд`, `bot-guide`, `гайд-по-боту` nebo `справка-по-боту`. Ta jména jsou v `cogs/rules_channel.py` a `cogs/guide_channel.py`.

Ekonomické příkazy (`!loot`, inventář, prodej, crafting, dárky, `!duel`, `!poker`, `!status`) běží v kanálech ze seznamu `ECONOMY_CHANNEL_IDS` v `utils/economy_gates.py`. V dodávce je tam jen `CHANNEL_LEVEL_UP_ID`.

### Tlačítka rolí 🎭

Při startu bot pošle jeden panel: text, pod ním obrázek, pak tlačítka, která dávají a berou role. Panel je jeden slovník v `ROLE_PANELS` uvnitř `cogs/role_assignment.py`. Tlačítka jsou `ROLE_CHANNEL_1_ENTRIES` v `utils/role_entries.py`. V téhle kopii jsou dvě tlačítka, Python a Duelist.

```python
('Python', ROLE_1_PYTHON_ID, '🐍'),
```

Popisek je text na tlačítku. Id se bere z `.env`. Id role nechané na nule tlačítko neschová: kliknutí řekne, že role není nastavená. Prázdný popisek tlačítko pořád ukáže, když emoji na místě je.

**Další tlačítko na stejném panelu.** Zkopírujte tu n-tici. Když je role nová:

1. Vytvořte roli a zkopírujte její id.
2. V `ids_roles.py` přidejte `ROLE_1_NEW_ID = _env_int("ROLE_1_NEW_ID", 0)`.
3. Importujte to jméno v `ids.py`.
4. Přidejte `ROLE_1_NEW_ID=` do `.env`.
5. Přidejte `('Váš popisek', ROLE_1_NEW_ID, '⭐')` do `ROLE_CHANNEL_1_ENTRIES`.

**Druhý panel v jiném kanálu.** Zkopírujte slovník v `ROLE_PANELS`. Dejte mu nový `key`, nové id kanálu a vlastní seznam `entries`. Nové id kanálu je nový řádek v `ids_channels.py`, import v `ids.py` a řádek v `.env`. Do `image` napište soubor, který přidáte do `assets/slots.py`. Restartujte. Role bota musí sedět nad každou rolí, kterou dává, jinak Discord kliknutí odmítne.

**Sundat tlačítko.** Smažte jeho n-tici. **Sundat celý panel.** Nechte `channel_id` na nule, nebo slovník smažte.

### Hlasové místnosti 🔊

Jedna lobby je slovník v `VOICE_LOBBIES` uvnitř `cogs/voice_channels/runtime.py`.

1. Udělejte hlasový kanál. Jeho id zapište do `CHANNEL_VOICE_ID`. Kdo do něj vejde, dostane vlastní místnost a bot ho tam přesune.
2. Udělejte kategorii pro ty místnosti. Její id zapište do `CATEGORY_VOICE_CHANNELS_ID`. Nechte kategorii na nule a místnosti vzniknou v kategorii samotné lobby.
3. Na kanálu lobby na Discordu nastavte limit lidí a bitrate. Každá nová místnost si ty dvě hodnoty zkopíruje z lobby.
4. Id hlavního textového kanálu zapište do `CHANNEL_TEXT_ID`. Tlačítka přejmenování, limitu, soukromí a vyhození se posílají tam.
5. `prefix` ve slovníku je začátek jména místnosti. Číslo se dopíše za něj, takže první místnost se jmenuje `Room 1`. Slovo se mění v tom slovníku.

**Druhá lobby, která taky zakládá místnosti a přesouvá lidi.** Zkopírujte slovník:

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

Přidejte `CHANNEL_VOICE_2_ID` a `CATEGORY_VOICE_2_ID` stejně jako první dvojici: řádek v `ids_channels.py`, import v `ids.py` a jména v `.env`. Předpony se musí lišit, aby bot rozeznal dvě rodiny místností. Vstup do kterékoli lobby založí místnost v kategorii té lobby a přesune člověka tam.

Věty panelu jsou proměnné `VOICE_CHANNEL_` v `utils/messages/channels.py`. Obrázek je `voice_channel_panel_bard.png`. Prázdné místnosti se kontrolují každých `VOICE_CHANNELS_CLEANUP_INTERVAL` sekund. Číslo je v `utils/settings.py`. Bot potřebuje oprávnění Manage Channels a jeho role musí smět zakládat kanály v té kategorii.

### Ekonomický kanál 🪙

`ECONOMY_CHANNEL_IDS` v `utils/economy_gates.py` je n-tice kanálů, kde ekonomické příkazy fungují. V dodávce je tam jedno id.

**Druhý ekonomický kanál.** Přidejte `CHANNEL_TRASH_ID` do té n-tice. Jméno už je v `ids_channels.py` a v `.env`. Vložte tam id kanálu. Každý další kanál je nové id a jedna položka navíc v n-tici.

### Role úrovní 📈

`COMMUNICATION_LEVEL_ROLE_THRESHOLDS` v `utils/communication_levels.py` se dodává s jedním řádkem: úroveň 25 dá `ROLE_COMM_LEVEL_25_ID` a vyšší role sundá nižší.

**Další role úrovně.** Id pro 50, 75 a 100 už jsou v `ids_roles.py` a v `.env`. Zkopírujte n-tici:

```python
COMMUNICATION_LEVEL_ROLE_THRESHOLDS = [
    (25, ROLE_COMM_LEVEL_25_ID),
    (50, ROLE_COMM_LEVEL_50_ID),
]
```

Úplně nový stupeň je nové id a jedna n-tice navíc. Slova titulů zůstávají ve stejném souboru.

### Cechy 🏳️

`GUILD_ENTRIES` v `cogs/guilds_channel.py` se dodává s jedním směrem. N-tice je obrázek, text, id role, popisek tlačítka a jedinečné id tlačítka. Tlačítko se skládá z té n-tice.

**Další cech.** Zkopírujte n-tici. Dejte jí nové jméno obrázku v `assets/guilds/slots.py`, novou textovou proměnnou, nové id role (stejné kroky jako u tlačítka role) a nové `custom_id`, které ještě není. Restartujte.

`MODERATOR_ROLE_ID` je role, která smí používat moderátorské příkazy.

### Texty ✍️

Každá věta bota je proměnná s prázdnými uvozovkami. Napište svou větu dovnitř.

```python
BALL_ERROR_NO_QUESTION = ""
```

se změní na:

```python
BALL_ERROR_NO_QUESTION = "Zeptejte se!"
```

Seznam v hranatých závorkách je několik verzí jedné odpovědi. Bot vezme jeden řádek náhodně. Zkopírujte řádek `""`, když chcete verzi přidat. Smažte řádek, když ji chcete pryč.

Panel je několik proměnných za sebou. Pravidla jsou pozdrav a text pravidel. Bot je pošle v pořadí z `cogs/rules_channel.py`. Průvodce je seznam uvnitř `build_guide_sections` v `cogs/guide_channel.py`. Nový blok je nová proměnná v `utils/messages` a místo v tom seznamu.

Když je v kódu poblíž `.format(...)`, text může použít stejná jména, třeba `{user}`. Jméno, které `.format(` nepředá, vyhodí chybu.

| Soubor | Co tam je |
| --- | --- |
| `utils/messages/` | Odpovědi, pravidla, průvodce, panely, chyby |
| `utils/commands_registry/entries_*.py` | Text nápovědy: `description`, `detailed_description`, `usage`, `example` |
| `utils/items/catalog.py` | Jména předmětů a `FLAVOR_NAMES` |
| `utils/items/core.py` | Jména vzácností v `name_ru` |
| `utils/communication_levels.py` | Tituly úrovní |
| `utils/memes.py` | `title_ru` a `guide` |
| `utils/role_entries.py` | Popisky tlačítek. Krátká jména jako `Python` už vyplněná jsou |
| `utils/profile_settings.py` | Slova pro on, ona a neznámé |
| `utils/user_stats_service.py` | `FALLBACK_FRUIT_WORDS`, náhradní oblíbená slova |
| `cogs/dice_poker/config.py` | `OPPONENT_NAMES` |
| `cogs/loot/config.py` | Popisky tlačítek prodeje a craftingu |
| `cogs/loot/views_sell.py` a `views_gift.py` | `cancel_label` |

Slova příkazů jako `шар`, `лут` a `кинь` už na místě jsou. Jiné slovo se píše do stejného souboru příkazu a do `utils/commands_registry/`. Písmena kostky `к` a `д` zůstávají, proto `!кинь к20` funguje. Slova vzácností, která lidé mohou napsat, jsou v `RARITY_ALIASES` v `cogs/loot/config.py`.

### Obrázky a písma 🖼️

Obrázky a písma v repozitáři nejsou. V každé složce je `slots.py`. Jméno vlevo je soubor, který bot hledá. Dejte svůj soubor vedle, se stejným jménem.

| Složka | K čemu |
| --- | --- |
| `assets/slots.py` | Pravidla, průvodce, hlasový panel, jeden obrázek rolí |
| `assets/status/` | Jeden obrázek statusu |
| `assets/memes/` | Jedna šablona memu |
| `assets/guilds/` | Jeden obrázek cechu |
| `assets/rank_card_backgrounds/` | Žebříček a jedno pozadí karty ranku |
| `fonts/` | Písma karty ranku |
| `cogs/boss_raid/images/` | Jen jména. Žádný příkaz tuhle složku zatím nečte |

V `code lang.png` je mezera. Mezeru nechte, nebo změňte cestu i v kódu. Karta ranku hledá `fonts/letters.otf`, `fonts/digits.otf` a `fonts/symbols.ttf`. To jsou prázdné sloty. Dejte tam vlastní soubory písem, nebo změňte cesty v `utils/levels.py` a `utils/rank_card_theme.py`. Karta ranku písma potřebuje. Zbytek bota nastartuje i bez nich.

Druhý obrázek stejného druhu je nové jméno v `slots.py` té složky, soubor vedle a kód, který to jméno říká. Obrázky rolí jsou pole `image` v `ROLE_PANELS`. Obrázky cechů jsou první položka n-tice `GUILD_ENTRIES`.

### Memy, status a karta ranku 🎨

Každá z těchto částí se dodává jako jeden příklad. Zkopírujte ho, když chcete další.

**Další mem.** V `utils/memes.py` zkopírujte záznam `bonk` a novému klíči dejte vlastní `MemeTemplate`. Stejné jméno souboru přidejte do `assets/memes/slots.py`. Příkaz je `!meme` a ten klíč.

**Další obrázek statusu.** Přidejte jméno souboru do `STATUS_IMAGE_FILES` v `utils/afk_status.py` a stejný klíč do `STATUS_LOCATION_COLORS` a `STATUS_LOCATION_LINES` v `utils/messages/progress.py`. Soubor dejte přes `assets/status/slots.py`.

**Další pozadí karty ranku pro pozdější úrovně.** Zkopírujte slovník v `COMMUNICATION_LEVEL_BACKGROUND_PRESETS` v `utils/rank_card_theme.py`. Prvnímu nastavte `max_level`, novému `min_level`, aby se rozsahy nepřekrývaly. Jméno souboru přidejte do `assets/rank_card_backgrounds/slots.py`. Poloha avataru na memu je `cx`, `cy` a `size` v `utils/memes.py`.

### YouTube a Telegram 📺

| Jméno | Co napsat |
| --- | --- |
| `YOUTUBE_API_KEY` | Klíč YouTube Data API v3. Prázdný přeskočí kontrolu videí |
| `YOUTUBE_CHANNEL_1_ID` | Id kanálu, začíná na `UC`, nebo odkaz jako `https://www.youtube.com/@name` |
| `YOUTUBE_CHANNEL_1_NAME` | Popisek příspěvku. Může zůstat prázdný |
| `TELEGRAM_CHANNEL_1_URL` | Veřejný odkaz, třeba `https://t.me/name` |
| `TELEGRAM_CHANNEL_1_NAME` | Popisek repostu. Může zůstat prázdný |

V dodávce je jeden zdroj YouTube a jeden kanál Telegramu. Další kanál YouTube do stejného kanálu Discordu: v `cogs/youtube_notifications/youtube_notifications.py` zkopírujte dvojici a přidejte ji do seznamu.

```python
YOUTUBE_CHANNEL_3_ID = os.environ.get("YOUTUBE_CHANNEL_3_ID", "")
YOUTUBE_CHANNEL_3_NAME = os.environ.get("YOUTUBE_CHANNEL_3_NAME", "")
```

A řádek `{'id': YOUTUBE_CHANNEL_3_ID, 'name': YOUTUBE_CHANNEL_3_NAME or None}` dovnitř `YOUTUBE_CHANNELS`. Stejná dvě jména přidejte do `.env`. Prázdné id ten zdroj vyhodí.

Další kanál Telegramu: stejné kroky v `cogs/telegram_notifications/telegram_notifications.py` s `TELEGRAM_CHANNEL_2_URL` a `TELEGRAM_CHANNEL_2_NAME`.

### Jak často mluví ⏱️

Čísla jsou v `utils/settings.py`. Po změně bota restartujte.

* `LEVEL_UP_NOTIFY_THRESHOLDS`: druhé číslo je krok oznámení úrovně. Větší krok znamená méně příspěvků. `1` znamená každou úroveň.
* `_RESULT_DELETE_AFTER` a `HELP_DELETE_AFTER`: sekundy, po kterých se odpověď smaže sama.
* `YOUTUBE_POLL_INTERVAL_SECONDS`, `TELEGRAM_POLL_INTERVAL_SECONDS`, `FREE_GAMES_POLL_INTERVAL_SECONDS`: pauza mezi kontrolami.
* `AUTOMOD_MESSAGE_LIMIT` a `AUTOMOD_WINDOW_SECONDS`: kolik zpráv za kolik sekund se počítá jako spam.

## Licence a pravidla 📜

Tuto kopii můžeš stáhnout, spustit na svém serveru a upravit pro sebe: texty, obrázky, příkazy a počet kanálů.

Základ bota zůstává prací autora. Když zveřejníš vlastní verzi, nech v popisu jméno Runekeeper a odkaz na tento repozitář, aby bylo vidět, odkud základ pochází.

Texty, obrázky a písma, která přidáš sám, zůstávají tvoje. Autorské materiály v této kopii nejsou.

Bot se dává tak, jak je. Autor neslibuje start bez chyb. Najdeš nedodělek, napiš o něm, aby se dal opravit.

Bota spouštěj podle pravidel Discordu.
