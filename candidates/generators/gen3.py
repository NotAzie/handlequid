from __future__ import annotations

from collections.abc import Iterable
from string import ascii_lowercase, digits

from state.models import Handle

# Ambiguous or visually confusing characters to exclude by default.
_DEFAULT_EXCLUDE = set("0o1li1")

# Characters that are valid in an Instagram username.
_ALPHABET = ascii_lowercase + digits

# A small blacklist of handles that are definitely taken or reserved.
# Extend this from curated lists; do not treat it as exhaustive.
DEFAULT_BLACKLIST: set[str] = set()


def generate_3char(
    alphabet: str = _ALPHABET,
    *,
    exclude: Iterable[str] | None = None,
    blacklist: Iterable[str] | None = None,
    prefix: str = "",
    suffix: str = "",
    min_length: int = 1,
    max_length: int = 3,
) -> Iterable[Handle]:
    """Generate candidate handles of length min_length..max_length.

    By default generates all 1..3 char lowercase-alphanumeric handles, which
    is a large space. For Instagram 3-char specifically you usually want just
    the 3-char slice; pass min_length=3, max_length=3.
    """
    # Use default exclude if none provided
    if exclude is None:
        exclude = _DEFAULT_EXCLUDE
    exclude_set = set(exclude)
    blacklist_set = set(blacklist or ())
    allowed = [ch for ch in alphabet if ch not in exclude_set]
    """Generate candidate handles of length min_length..max_length.

    By default generates all 1..3 char lowercase-alphanumeric handles, which
    is a large space. For Instagram 3-char specifically you usually want just
    the 3-char slice; pass min_length=3, max_length=3.
    """
    blacklist_set = set(blacklist or ())
    allowed = [ch for ch in alphabet if ch not in exclude_set]

    for length in range(min_length, max_length + 1):
        for combo in _combinations(allowed, length):
            value = prefix + "".join(combo) + suffix
            if value in blacklist_set:
                continue
            yield Handle(value=value, platform="instagram")


def _combinations(alphabet: list[str], length: int):
    # Iterative Cartesian product.
    if length == 0:
        yield ()
        return
    indices = [0] * length
    while True:
        yield tuple(alphabet[i] for i in indices)
        pos = length - 1
        while pos >= 0:
            indices[pos] += 1
            if indices[pos] < len(alphabet):
                break
            indices[pos] = 0
            pos -= 1
        else:
            return


def load_list(path: str) -> set[str]:
    """Load a one-handle-per-line text file into a set."""
    out: set[str] = set()
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#"):
                    out.add(s.lower())
    except FileNotFoundError:
        pass
    return out
