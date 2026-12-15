# Lemmatizes Russian words and drops words that are too short, because favorite-word stats should count a word once, whether it was typed in different forms.

import re

from utils.settings import USER_STATS_MIN_WORD_LENGTH

# Stop words and chat particles. Content nouns and verbs stay in the stats, so a favorite word can still be counted.
RUSSIAN_STOP_WORDS = frozenset({
    'а', 'без', 'бы', 'был', 'была', 'были', 'было', 'быть', 'в', 'вам', 'вами', 'вас',
    'ваш', 'ваша', 'ваше', 'ваши', 'ведь', 'во', 'вот', 'впрочем', 'все', 'всего', 'всем',
    'всеми', 'всему', 'всех', 'всю', 'вся', 'всё', 'вы', 'где', 'да', 'даже', 'для', 'до',
    'его', 'ее', 'ей', 'ему', 'если', 'есть', 'еще', 'ещё', 'ж', 'же', 'за', 'здесь', 'и',
    'из', 'или', 'им', 'ими', 'их', 'к', 'как', 'какая', 'какие', 'какой', 'когда', 'кого',
    'ком', 'кому', 'которая', 'которого', 'которой', 'которые', 'который', 'которых',
    'кто', 'куда', 'ли', 'лишь', 'между', 'меня', 'мне', 'мной', 'мною', 'мои', 'мой',
    'моя', 'моё', 'мы', 'на', 'над', 'надо', 'нам', 'нами', 'нас', 'наш', 'наша', 'наше',
    'наши', 'не', 'него', 'нее', 'ней', 'нем', 'нему', 'нет', 'нею', 'неё', 'ни', 'ним',
    'ними', 'них', 'но', 'ну', 'о', 'об', 'один', 'однако', 'он', 'она', 'они', 'оно', 'от',
    'по', 'под', 'пока', 'после', 'потом', 'потому', 'при', 'про', 'с', 'сам', 'сама',
    'сами', 'со', 'себе', 'себя', 'собой', 'собою', 'так', 'также', 'там', 'твой', 'твоя',
    'твоё', 'те', 'тебе', 'тебя', 'тем', 'теми', 'теперь', 'тех', 'то', 'тобой', 'тобою',
    'тогда', 'того', 'тоже', 'только', 'том', 'тому', 'тот', 'ту', 'тут', 'ты', 'у', 'уж',
    'уже', 'хотя', 'чего', 'чем', 'чему', 'через', 'что', 'чтоб', 'чтобы', 'эта', 'эти',
    'этим', 'этими', 'этих', 'это', 'этого', 'этой', 'этом', 'этому', 'этот', 'эту', 'я',
    'этот', 'просто', 'очень', 'можно', 'нужно', 'надо', 'типа', 'короче', 'крч',
    'привет', 'пока', 'здарова', 'здорово', 'ок', 'окей', 'ага', 'угу', 'хз',
    'lol', 'лол', 'блин', 'бля', 'блять', 'блядь', 'хах', 'хаха', 'хех', 'лмао',
})

URL_RE = re.compile(r'https?://\S+|www\.\S+', re.IGNORECASE)
CYRILLIC_WORD_RE = re.compile(r'[а-яё]+', re.IGNORECASE)
_INFINITIVE_ENDINGS = ('ти', 'ть', 'чь')
_VERB_POS = frozenset({'VERB', 'INFN', 'PRTF', 'PRTS', 'GRND'})

_morph = None
_morph_init_failed = False


def _get_morph():
    global _morph, _morph_init_failed
    if _morph_init_failed:
        return None
    if _morph is not None:
        return _morph
    try:
        import pymorphy3
        _morph = pymorphy3.MorphAnalyzer()
    except Exception:
        _morph_init_failed = True
        return None
    return _morph


def _is_verb_parse(parsed) -> bool:
    pos = getattr(parsed.tag, 'POS', None)
    return pos in _VERB_POS


def _lemmatize(word: str) -> str:
    morph = _get_morph()
    if morph is None:
        return word
    parsed = morph.parse(word)
    if not parsed:
        return word

    for item in parsed:
        if item.normal_form == word:
            return word

    # A word that already looks like an infinitive stays as it is.
    if word.endswith(_INFINITIVE_ENDINGS):
        infn = next((item for item in parsed if 'INFN' in item.tag and item.normal_form == word), None)
        if infn is not None:
            return word
        top = parsed[0]
        if _is_verb_parse(top) and top.normal_form != word:
            return word

    top = parsed[0]
    if _is_verb_parse(top):
        non_verb = next((item for item in parsed if not _is_verb_parse(item)), None)
        if non_verb is not None and non_verb.score >= top.score * 0.65:
            return non_verb.normal_form
    return top.normal_form


def extract_russian_lemmas(text: str) -> list[str]:
    """Turns a message into a list of Russian lemmas."""
    if not text:
        return []

    cleaned = URL_RE.sub(' ', text.lower())
    lemmas: list[str] = []
    for match in CYRILLIC_WORD_RE.finditer(cleaned):
        word = match.group()
        if len(word) < USER_STATS_MIN_WORD_LENGTH:
            continue
        if word in RUSSIAN_STOP_WORDS:
            continue
        lemma = _lemmatize(word)
        if len(lemma) < USER_STATS_MIN_WORD_LENGTH:
            continue
        if lemma in RUSSIAN_STOP_WORDS:
            continue
        lemmas.append(lemma)
    return lemmas
