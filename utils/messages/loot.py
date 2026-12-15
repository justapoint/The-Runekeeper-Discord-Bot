# Holds those sentences. Fill the quotes. A blank sentence is skipped, because loot, inventory, sell, craft, and gift replies are wording, so they stay out of the economy math.

# What to do: replace every "" with your own sentence.
# Why it is empty: this copy ships without the author's wording, so you write yours.
# Why the bot still runs: a blank sentence is skipped, so that reply stays quiet.
# A list of "" is random variants. Copy a line to add one. Delete a line to remove one.
# Keep {curly} names exactly. The bot fills them. A renamed placeholder comes out blank.

from ids import CHANNEL_BOT_COMMANDS_ID

# Single loot result. The first line is the item layout. Keep {emoji}, {rarity}, and {name}. The empty quotes are your extra lines.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_SUCCESS = (
    '{emoji} **{rarity}** · **{name}**\n'
    ""
    ""
)

# Loot result when the item has a bonus. Keep {emoji}, {rarity}, {name}, and {bonus}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_SUCCESS_BONUS = (
    '{emoji} **{rarity}** · **{name}** {bonus}\n'
    ""
    ""
)

# Loot result for several items. Keep {items}. LOOT_MULTI_ITEM_LINE is one row inside it.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_SUCCESS_MULTI = (
    ""
    ""
    '{items}'
)

# One row inside a multi loot result. Keep the {curly} names for that item.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_MULTI_ITEM_LINE = ""

# Reply when the loot amount is not a positive number.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_ERROR_INVALID_AMOUNT = (
    ""
    ""
)

# Reply when the buyer cannot afford a stack of loot.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_ERROR_BULK_NOT_ENOUGH = (
    ""
    ""
)

# Reply when buy-all finds nothing to purchase.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_ERROR_ALL_NONE = (
    ""
)

# Loot line granted by a duel, one item, no bonus.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_FREE_DUEL = ""

# Loot line granted by a duel when the item has a bonus.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_FREE_DUEL_BONUS = ""

# Loot line granted by a duel when several items drop.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_FREE_DUEL_MULTI = ""

# Loot line after a duel win, one item.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_FREE_DUEL_WIN = ""

# Loot line after a duel win when the item has a bonus.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_FREE_DUEL_WIN_BONUS = ""

# Loot line after a duel win when several items drop.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_FREE_DUEL_WIN_MULTI = ""

# Reply when the buyer cannot afford one loot pull.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_ERROR_NOT_ENOUGH = ""

# Reply when the coin charge fails.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_ERROR_SPEND = ""

# Reply when the new item cannot be saved.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_ERROR_SAVE = ""

# Reply when loot is used outside the two economy channels.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_WRONG_CHANNEL = ""

# Reply when inventory is opened outside a server.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_GUILD_ONLY = ""

# Reply when inventory is opened outside the economy channels.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_WRONG_CHANNEL = ""

# Reply when the inventory has no items.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_EMPTY = ""

# Inventory title. Keep {user}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_EMBED_TITLE = '{user}'

# Line for the total sell value.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_EMBED_TOTAL = ""

# One rarity row in the inventory summary. Keep the {curly} names.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_RARITY_SUMMARY = ""

# One named item row. Keep {name}, {bonus_suffix}, and {price}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_NAMED_ITEM = '**{name}**{bonus_suffix} · **{price}**'

# Named item row when there are copies. Keep {name}, {count}, {bonus_suffix}, and {price}.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_NAMED_ITEM_COPIES = '**{name}** ×{count}{bonus_suffix} · **{price}**'

# Footer under legendary and chromatic items.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_NAMED_RARITY_FOOTER = ""

# Sell button label. A blank label hides the button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_BUTTON = ""

# Gift button label. A blank label hides the button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_GIFT_BUTTON = ""

# Craft button label. A blank label hides the button.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_CRAFT_BUTTON = ""

# Hint inside the sell item dropdown.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_SELECT_ITEM = ""

# Hint inside the sell quantity dropdown.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_SELECT_QTY = ""

# Reply when there is nothing to sell.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_EMPTY = ""

# Reply when that rarity has nothing to sell.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_EMPTY_RARITY = ""

# Reply when the chosen item is already gone.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_NO_ITEM = ""

# Reply when a sale is confirmed outside the economy channels.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_WRONG_CHANNEL = ""

# Reply when someone else uses this inventory menu.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_NOT_OWNER = ""

# Prompt that asks which rarity to sell.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_SELECT_RARITY = (
    ""
    ""
)

# Reply after one item is sold.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_SUCCESS = ""

# Reply after a stack is sold.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_SUCCESS_BULK = ""

# Reply after sell-all finishes.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_SUCCESS_ALL = ""

# Reply when the sale cannot be saved.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_FAILED = ""

# Reply when the sale is cancelled.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_CANCELLED = ""

# Reply when sell-all has no common, rare, or epic items.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
INVENTORY_SELL_ALL_EMPTY = ""

# Reply when a gift is confirmed outside the economy channels.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_WRONG_CHANNEL = ""

# Reply when a gift is attempted outside a server.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_GUILD_ONLY = ""

# Prompt that asks what to gift.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_PICK_PROMPT = (
    ""
    ""
    ""
)

# Hint for picking the receiver.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_SELECT_USER = ""

# Title of the popup that asks for the receiver.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_MODAL_USER_TITLE = ""

# Label on the receiver input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_MODAL_USER_LABEL = ""

# Grey example inside the receiver input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_MODAL_USER_PLACEHOLDER = ""

# Reply when the receiver cannot be found.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_ERROR_USER_NOT_FOUND = (
    ""
)

# Reply when no receiver was given.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_NEED_RECEIVER = ""

# Button label for gifting coins.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_BUTTON_COINS = ""

# Button label for gifting a legendary item.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_BUTTON_LEGENDARY = ""

# Button label for gifting a chromatic item.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_BUTTON_CHROMATIC = ""

# Title of the coin amount popup.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_MODAL_TITLE = ""

# Label on the coin amount input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_MODAL_AMOUNT_LABEL = ""

# Grey example inside the coin amount input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_MODAL_AMOUNT_PLACEHOLDER = ""

# Reply when someone tries to gift themselves.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_ERROR_SELF = ""

# Reply when someone tries to gift the bot.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_ERROR_BOT = ""

# Reply when the gift amount is not a positive number.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_ERROR_INVALID_AMOUNT = ""

# Reply when the sender cannot afford the gift.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_ERROR_NOT_ENOUGH = ""

# Reply when the coin transfer fails.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_ERROR_TRANSFER = ""

# Reply when there is no item to gift.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_ERROR_EMPTY = ""

# Reply when that rarity has no item to gift.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_ERROR_EMPTY_RARITY = ""

# Reply when the chosen item is already gone.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_ERROR_NO_ITEM = ""

# Reply when saving the gift fails.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_ERROR_FAILED = ""

# Reply when someone else uses this gift menu.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_NOT_OWNER = ""

# Reply when the gift is cancelled.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_CANCELLED = ""

# Hint inside the gift rarity dropdown. Keep {user} if it is there.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_SELECT_RARITY = ""

# Hint inside the gift item dropdown. Keep {user} if it is there.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_SELECT_ITEM = ""

# Public line after gifting coins, when the sender's profile gender is male.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_SUCCESS_COINS_MALE = ""

# Public line after gifting coins, when the sender's profile gender is female.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_SUCCESS_COINS_FEMALE = ""

# Public line after gifting coins, when the gender is unset.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_SUCCESS_COINS_UNKNOWN = ""

# Public line after gifting an item, male profile.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_SUCCESS_ITEM_MALE = ""

# Public line after gifting an item, female profile.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_SUCCESS_ITEM_FEMALE = ""

# Public line after gifting an item, gender unset.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
GIFT_SUCCESS_ITEM_UNKNOWN = ""

# Reply when craft is used outside the economy channels.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_WRONG_CHANNEL = ""

# Hint inside the craft rarity dropdown.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_SELECT_RARITY = ""

# Title of the craft quantity popup.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_QTY_MODAL_TITLE = ""

# Label on the craft quantity input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_QTY_LABEL = ""

# Grey example inside the craft quantity input.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_QTY_PLACEHOLDER = ""

# Reply when the craft quantity is not a positive number.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_QTY_INVALID = ""

# Reply when that rarity cannot be crafted.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_INVALID_RARITY = ""

# Reply when there are not enough lower-tier items.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_NOT_ENOUGH = ""

# Reply when the craft cannot be saved.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_FAILED_DB = ""

# Reply when one craft succeeds.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_RESULT_SINGLE_OK = ""

# Reply when one craft fails and the materials are spent.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_RESULT_SINGLE_FAIL = ""

# Reply after a batch of crafts, listing wins and losses.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_RESULT_ALL = ""

# Reply when a batch produces no new item.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_RESULT_ALL_NONE = ""

# One crafted item row. Keep the {curly} names.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
CRAFT_ITEM_LINE = ""

# Long catalog page that explains drop rates. Each quote is one line. The last line with the percent marks is the chance table, keep those numbers if you want the same math.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_CATALOG_GUIDE = (
    ""
    ""
    ""
    '\n\n'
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
    '≤40%: ×1.5, ≤20%: ×2, ≤10%: ×3.\n'
)

# Catalog page that explains what a duel pays out.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_CATALOG_DUEL_RESULT = (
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

# Catalog page that explains duel win chance.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_CATALOG_DUEL_CHANCE = (
    ""
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# First catalog message, before the rarity pages.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_CATALOG_INTRO = (
    ""
    ""
    ""
    ""
    ""
    ""
    ""
)

# Heading of one rarity page. Keep {curly} names for the rarity title.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_CATALOG_RARITY_HEADER = (
    ""
)

# Short line under a rarity heading.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_CATALOG_RARITY_BRIEF = (
    ""
)

# Note under the item list on a rarity page.
# Write your sentence in the quotes. A blank sentence stays quiet, because the bot skips it.
LOOT_CATALOG_LISTED_NOTE = ""
