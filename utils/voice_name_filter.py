# Checks the name against the banned fragments, because a personal room name is chosen by a member, so a blocked word has to be rejected before the channel is renamed.

from typing import Optional, Tuple

# Easy-to-extend list of banned fragments for voice channel names.
# The check runs on a normalized string (lowercase plus a partial leet and mixed-script swap).
BANNED_NAME_FRAGMENTS = (
    # Russian profanity and insults
    'хуй', 'хуи', 'хуе', 'пизд', 'еба', 'ёба', 'ебл', 'бля', 'бляд', 'сука', 'сучк', 'мраз',
    'гандон', 'мудак', 'пидор', 'пидр', 'долбоеб', 'уеб', 'ублюд', 'шлюх',
    # Latin script (common variants)
    'fuck', 'fuk', 'fck', 'bitch', 'slut', 'whore', 'asshole', 'dick', 'cunt', 'motherf',
    # Political insults (common forms)
    'ватник', 'укроп', 'хохл', 'москал', 'кацап', 'рашист', 'фашик', 'либераст',
    # Racial and ethnic insults (common forms)
    'ниггер', 'nigger', 'nigga', 'чурк', 'хач', 'узкоглаз', 'жид',
)

_LEET_TRANS = str.maketrans({
    '0': 'o',
    '1': 'i',
    '3': 'e',
    '4': 'a',
    '5': 's',
    '6': 'b',
    '7': 't',
    '@': 'a',
    '$': 's',
    '!': 'i',
})


def normalize_name(value: str) -> str:
    """Lowercases the name and applies the leet letter swaps, because banned fragments are stored in a plain lowercase form."""
    return value.casefold().translate(_LEET_TRANS)


def get_forbidden_fragment(name: str) -> Optional[str]:
    """Returns the first banned fragment found in the name, or None, because a rename should name the fragment that blocked it."""
    normalized = normalize_name(name)
    for fragment in BANNED_NAME_FRAGMENTS:
        if fragment in normalized:
            return fragment
    return None


def has_forbidden_fragment(name: str) -> Tuple[bool, Optional[str]]:
    """Returns whether the name is banned and the matching fragment, because callers need both a yes or no and the fragment that matched."""
    fragment = get_forbidden_fragment(name)
    return (fragment is not None), fragment
