# Gathers every message module so other files can import from utils.messages, because cogs should import a sentence by name from one place, even though the sentences are split by topic.

# Every sentence the bot can send is imported from the files in this folder.
# Fill the quotes in those files. This file only gathers them so other code can `from utils.messages import ...`.

from .commands_fun import *
from .commands_misc import *
from .ops import *
from .channels import *
from .progress import *
from .loot import *
from .owner_maintenance import *
