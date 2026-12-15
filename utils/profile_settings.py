# Defines those three values and the words shown for each, because the profile can address a member as he, she, or unknown, and that choice is a stored setting.

USER_SETTING_APPEAL_GENDER = 'appeal_gender'

APPEAL_GENDER_MALE = 'male'
APPEAL_GENDER_FEMALE = 'female'
APPEAL_GENDER_UNKNOWN = 'unknown'

APPEAL_GENDER_VALUES = (
    APPEAL_GENDER_MALE,
    APPEAL_GENDER_FEMALE,
    APPEAL_GENDER_UNKNOWN,
)

def normalize_appeal_gender(value: str | None) -> str:
    """Maps the value onto male, female, or unknown, because stored gender values must stay inside the three supported choices."""
    if value not in APPEAL_GENDER_VALUES:
        return APPEAL_GENDER_UNKNOWN
    return value


def get_appeal_gender_label(value: str) -> str:
    """Returns that form of address for the saved gender, because the bot addresses a member with a word that matches the saved gender."""
    # Words the bot uses when it addresses someone, picked from the saved gender.
    # Write the word in the quotes. A blank word means that gender has no form of address.
    labels = {
        APPEAL_GENDER_MALE: "",
        APPEAL_GENDER_FEMALE: "",
        APPEAL_GENDER_UNKNOWN: "",
    }
    normalized = normalize_appeal_gender(value)
    return labels.get(normalized, labels[APPEAL_GENDER_UNKNOWN])


def get_appeal_gender_stats_label(value: str) -> str:
    """Returns the card label for the saved gender, because the profile card shows a short gender word."""
    # Short gender word on the profile card. Same three keys. Write what the card should show.
    labels = {
        APPEAL_GENDER_MALE: "",
        APPEAL_GENDER_FEMALE: "",
        APPEAL_GENDER_UNKNOWN: "",
    }
    normalized = normalize_appeal_gender(value)
    return labels.get(normalized, labels[APPEAL_GENDER_UNKNOWN])
