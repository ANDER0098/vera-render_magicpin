from __future__ import annotations

import hashlib
import re
import unicodedata
from typing import Sequence

__all__ = [
    "normalize_text",
    "fingerprint",
    "is_auto_reply",
    "word_overlap",
    "ngrams",
]

_ROMANISATION: dict[str, str] = {
    "nahin": "nahi",
    "nahi": "nahi",
    "kyaa": "kya",
    "kya": "kya",
    "dhanyavaad": "thanks",
    "dhanyawad": "thanks",
    "shukriya": "thanks",
    "thanks": "thanks",
    "thank": "thank",
    "jee": "ji",
    "ji": "ji",
    "haan": "haan",
    "ha": "haan",
    "han": "haan",
}

_CANNED_PATTERNS: tuple[str, ...] = (
    "thank you for contacting",
    "thanks for contacting",
    "we will respond shortly",
    "our team will respond",
    "automated assistant",
    "i am an automated",
    "auto reply",
    "away from",
    "out of office",
    "will get back to you shortly",
    "aapki jaankari ke liye",
    "hamari team tak pahuncha",
)

_INTENT_MARKERS: frozenset[str] = frozenset(
    {
        "yes", "no", "not", "please", "pls", "send", "do", "did", "lets", "let",
        "can", "could", "would", "want", "need", "what", "whats", "how", "when",
        "where", "why", "who", "help", "interested", "stop", "message",
        "messaging", "share", "update", "check", "join", "book", "confirm",
        "next", "also", "btw", "me", "my", "i",
        "main", "mujhe", "mera", "meri", "kya", "karo", "kar", "karna",
        "bhejo", "bhej", "chahiye", "haan", "nahi", "batao", "bata", "bataiye",
        "dijiye", "boliye", "kijiye", "karni", "jarna", "judrna",
    }
)

_SPLIT_RE = re.compile(r"[^0-9a-zà-ÿ]+")
_ZERO_WIDTH_RE = re.compile(r"[\u200b\u200c\u200d\ufeff]")


def normalize_text(s: str) -> str:
    if not s:
        return ""
    decomposed = unicodedata.normalize("NFKD", s)
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    stripped = _ZERO_WIDTH_RE.sub(" ", stripped)
    lowered = unicodedata.normalize("NFKC", stripped.lower())
    tokens = [t for t in _SPLIT_RE.split(lowered) if t]
    folded = [_ROMANISATION.get(t, t) for t in tokens]
    return " ".join(folded)


def fingerprint(merchant_id: str | None, s: str) -> str:
    key = f"{merchant_id or '-'}::{normalize_text(s)}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def word_overlap(a: str, b: str) -> float:
    wa = frozenset(normalize_text(a).split())
    wb = frozenset(normalize_text(b).split())
    if not wa and not wb:
        return 1.0
    if not wa or not wb:
        return 0.0
    inter = len(wa & wb)
    return inter / (len(wa) + len(wb) - inter)


def is_auto_reply(s: str, *, seen_texts: Sequence[str] = ()) -> bool:
    norm = normalize_text(s)
    if not norm:
        return False
    for pattern in _CANNED_PATTERNS:
        if pattern in norm:
            return True
    for prior in seen_texts:
        if word_overlap(s, prior) >= 0.6:
            return True
    words = norm.split()
    if len(norm) > 20 and not any(w in _INTENT_MARKERS for w in words):
        return True
    return False


def ngrams(s: str, n: int = 8) -> set[tuple[str, ...]]:
    words = normalize_text(s).split()
    if n <= 0:
        return set()
    return {tuple(words[i : i + n]) for i in range(len(words) - n + 1)}
