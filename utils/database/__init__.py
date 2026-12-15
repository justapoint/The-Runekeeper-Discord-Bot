# Builds the Database class from those mixins. Other code imports db from here, because the bot should talk to MySQL through one object, even though each table group has its own file.

from .afk import AfkMixin
from .connection import ConnectionMixin
from .danger import DangerMixin
from .duels import DuelsMixin
from .inventory import InventoryMixin
from .settings_store import SettingsMixin
from .stats import StatsMixin
from .support import BackupMixin, CoinsMixin, IntegrationsMixin, SchemaMixin, VoiceMixin
from .users import UsersMixin


class Database(
    ConnectionMixin,
    SchemaMixin,
    UsersMixin,
    SettingsMixin,
    StatsMixin,
    DuelsMixin,
    CoinsMixin,
    DangerMixin,
    InventoryMixin,
    IntegrationsMixin,
    VoiceMixin,
    BackupMixin,
    AfkMixin,
):
    """MySQL access layer split by domain (users, economy, …)."""


db = Database()
