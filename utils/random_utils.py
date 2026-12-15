# Offers a small wrapper around random, because several features need a random pick, and calling random directly scatters that choice.

import random


_rng = random.SystemRandom()


def choice(seq):
    """Returns a random element from the sequence, using the system random generator, because features that pick one item should share one random source."""
    if not seq:
        raise IndexError('Cannot choose from an empty sequence')
    return _rng.choice(seq)


def sample(seq, k: int):
    """Returns k random elements with no repeats, because some features need several distinct random items."""
    items = list(seq)
    n = len(items)
    if k < 0:
        raise ValueError('k must be >= 0')
    if k > n:
        raise ValueError('Sample larger than population')
    return _rng.sample(items, k)


def randint(a, b):
    """Returns a random integer from a through b inclusive, using the system random generator, because rolls and xp need a whole number inside a range."""
    if a > b:
        raise ValueError('Invalid range: a must be <= b')
    return _rng.randint(a, b)
