"""Normalize a theme title into a stable key for hard filtering.

Raw theme strings are brittle: trailing spaces, casing, accents, and prefixes
like "Tema 2 - " all differ between the corrector's PDF and the generated
``.txt``. Both must collapse to the same key so retrieval stays within theme.
"""

from __future__ import annotations

import re
import unicodedata

_PREFIX = re.compile(r'^\s*tema\s*\d*\s*[-:]\s*')
_NON_ALNUM = re.compile(r'[^a-z0-9]+')


def normalize_theme(theme: str | None) -> str:
    if not theme:
        return ''
    text = unicodedata.normalize('NFKD', theme)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    text = text.lower()
    text = _PREFIX.sub('', text)
    text = _NON_ALNUM.sub(' ', text)
    return ' '.join(text.split()).strip()
