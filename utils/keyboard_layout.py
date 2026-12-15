# Maps those layouts and builds the alias list, because members type the same command on a Russian or an English layout, and both must reach the same function.

# Keyboard layout helper.

# English layout typed as if the keys were Russian.
EN_TO_RU = str.maketrans(
    'qwertyuiop[]asdfghjkl;\'zxcvbnm,./QWERTYUIOP{}ASDFGHJKL:"ZXCVBNM<>?',
    'йцукенгшщзхъфывапролджэячсмитьбю.ЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ,'
)

# Russian layout typed as if the keys were English.
RU_TO_EN = str.maketrans(
    'йцукенгшщзхъфывапролджэячсмитьбю.ЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ,',
    'qwertyuiop[]asdfghjkl;\'zxcvbnm,./QWERTYUIOP{}ASDFGHJKL:"ZXCVBNM<>?'
)


def en_to_ru(text: str) -> str:
    """Returns the text as if those keys were the Russian layout, because a command typed on the English layout while the keys were meant as Russian still has to match."""
    return text.translate(EN_TO_RU)


def ru_to_en(text: str) -> str:
    """Returns the text as if those keys were the English layout, because a command typed on the Russian layout while the keys were meant as English still has to match."""
    return text.translate(RU_TO_EN)


def folded_variants(text: str) -> list[str]:
    """Returns those lowercase variants, because lookups try the typed text and both layout flips."""
    raw = (text or '').strip()
    if not raw:
        return []
    seen: list[str] = []
    keys: set[str] = set()
    for candidate in (raw, en_to_ru(raw), ru_to_en(raw)):
        key = candidate.casefold()
        if not key or key in keys:
            continue
        keys.add(key)
        seen.append(key)
    return seen


def expand_alias_set(values) -> frozenset[str]:
    """Returns that set, because an alias list has to include the layout flips of every name."""
    result: set[str] = set()
    for value in values:
        result.update(folded_variants(str(value)))
    return frozenset(result)


def alias_lookup(raw: str | None, mapping: dict):
    """Returns the mapped value when any layout of the word matches a key, because rarity names and similar maps are typed in either layout."""
    wanted = set(folded_variants(raw or ''))
    if not wanted:
        return None
    for key, value in mapping.items():
        if wanted.intersection(folded_variants(str(key))):
            return value
    return None


def token_in(raw: str | None, *accepted: str) -> bool:
    """Returns True when the token matches one of the accepted words, because a word like on or off is accepted in either layout."""
    if raw is None or not accepted:
        return False
    allowed = expand_alias_set(accepted)
    return any(variant in allowed for variant in folded_variants(raw))


def filter_layout_aliases(primary_name: str, aliases: list[str]) -> list[str]:
    """Returns the aliases that are not a layout flip of the command name, because public help should show real aliases, and hide the automatic layout flips."""
    accepted = [primary_name]
    visible: list[str] = []
    for alias in aliases:
        text = (alias or '').strip()
        if not text:
            continue
        key = text.lower()
        is_fold = False
        for source in accepted:
            src = (source or '').strip()
            if not src or key == src.lower():
                continue
            if key == en_to_ru(src).lower() or key == ru_to_en(src).lower():
                is_fold = True
                break
        if is_fold:
            continue
        accepted.append(text)
        visible.append(text)
    return visible


def command_aliases(*values: str, exclude: str | None = None) -> list[str]:
    """Returns those names, leaving out the primary name and keeping its layout flip, because discord.py needs the extra names, including the other keyboard layout."""
    result: list[str] = []
    seen: set[str] = set()
    excluded = {(exclude or "").strip().lower()} if exclude else set()

    for raw in values:
        text = (raw or "").strip()
        if not text:
            continue
        for candidate in (text, en_to_ru(text), ru_to_en(text)):
            normalized = candidate.strip()
            if not normalized:
                continue
            key = normalized.lower()
            if key in seen or key in excluded:
                continue
            seen.add(key)
            result.append(normalized)
    return result

