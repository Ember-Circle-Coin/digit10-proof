"""Reversible helpers for the explicitly assigned MusCoRe entries.

AI-10 encodes A-Z only. Noitallion-12 validates ordered cable-colour pairs;
its electrical meanings/IDs are intentionally not inferred here.
"""
from __future__ import annotations

from typing import Any

AI_COLORS = (
    "Blue", "Orange", "Green", "Brown", "Grey",
    "White", "Pink", "Turquoise", "Yellow", "Purple",
)
NOITALLION_COLORS = AI_COLORS + ("Red Guardian", "Black")
COLOR_EMOJI = {
    "Blue": "🔵", "Orange": "🟠", "Green": "🟢", "Brown": "🟤",
    "Grey": "⚫", "White": "⚪", "Pink": "🩷", "Turquoise": "🩵",
    "Yellow": "🟡", "Purple": "🟣", "Red Guardian": "🔴", "Black": "▪️",
}

# A-J are single colours. K-Z are the first 16 ordered pairs in row-major order.
AI_GLYPH_TO_TOKEN: dict[str, tuple[str, ...]] = {
    chr(ord("A") + i): (color,) for i, color in enumerate(AI_COLORS)
}
AI_ORDERED_PAIRS = tuple(
    (base, stripe) for base in AI_COLORS for stripe in AI_COLORS
)
for offset, pair in enumerate(AI_ORDERED_PAIRS[:16], start=10):
    AI_GLYPH_TO_TOKEN[chr(ord("A") + offset)] = pair
AI_TOKEN_TO_GLYPH = {token: glyph for glyph, token in AI_GLYPH_TO_TOKEN.items()}

_COLOR_LOOKUP = {name.casefold(): name for name in NOITALLION_COLORS}
_COLOR_LOOKUP.update({emoji: name for name, emoji in COLOR_EMOJI.items()})


def _normalize_color(value: Any, *, allowed: tuple[str, ...]) -> str:
    if not isinstance(value, str):
        raise ValueError("Each colour must be a colour name or its MusCoRe symbol.")
    color = _COLOR_LOOKUP.get(value.strip().casefold()) or _COLOR_LOOKUP.get(value.strip())
    if color not in allowed:
        raise ValueError(f"{value!r} is not assigned in this MusCoRe layer.")
    return color


def encode_ai_text(text: str) -> dict[str, Any]:
    """Encode A-Z into known AI-10 single/pair tokens; preserve spaces as word groups."""
    if not isinstance(text, str):
        raise ValueError("Text must be a string.")
    words: list[list[list[str]]] = []
    current: list[list[str]] = []
    for index, char in enumerate(text.upper()):
        if char.isspace():
            if current:
                words.append(current)
                current = []
            continue
        token = AI_GLYPH_TO_TOKEN.get(char)
        if token is None:
            raise ValueError(
                f"Character {char!r} at position {index} has no assigned AI-10 glyph. "
                "Only A-Z are currently mapped."
            )
        current.append(list(token))
    if current:
        words.append(current)
    return {"layer": "AI-10", "words": words}


def format_ai_tokens(encoded: dict[str, Any]) -> str:
    """Format AI-10 words as colour names; '/' keeps ordered pairs explicit."""
    if encoded.get("layer") != "AI-10":
        raise ValueError("Expected an AI-10 encoding.")
    words = encoded.get("words")
    if not isinstance(words, list):
        raise ValueError("Encoding must contain a words list.")
    rendered_words = []
    for word in words:
        if not isinstance(word, list):
            raise ValueError("Each word must contain a list of colour tokens.")
        rendered = []
        for token in word:
            if not isinstance(token, list):
                raise ValueError("Each token must be a list of one or two colours.")
            normalized = tuple(_normalize_color(c, allowed=AI_COLORS) for c in token)
            if normalized not in AI_TOKEN_TO_GLYPH:
                raise ValueError("This AI-10 token has no assigned glyph.")
            rendered.append("/".join(normalized))
        rendered_words.append(" ".join(rendered))
    return " | ".join(rendered_words)


def decode_ai_tokens(words: Any) -> str:
    """Decode grouped AI-10 colour tokens to uppercase A-Z; reject unassigned pairs."""
    if isinstance(words, dict):
        if words.get("layer") != "AI-10":
            raise ValueError("Expected an AI-10 encoding.")
        words = words.get("words")
    if not isinstance(words, list):
        raise ValueError("Provide words as a list of lists of colour tokens.")
    decoded_words = []
    for word in words:
        if not isinstance(word, list):
            raise ValueError("Each word must be a list of colour tokens.")
        letters = []
        for token in word:
            if not isinstance(token, (list, tuple)) or len(token) not in (1, 2):
                raise ValueError("Each token must contain one colour or an ordered pair.")
            normalized = tuple(_normalize_color(c, allowed=AI_COLORS) for c in token)
            glyph = AI_TOKEN_TO_GLYPH.get(normalized)
            if glyph is None:
                raise ValueError("This ordered pair has no assigned AI-10 glyph.")
            letters.append(glyph)
        decoded_words.append("".join(letters))
    return " ".join(decoded_words)


def validate_noitallion_pair(base: str, stripe: str) -> dict[str, str]:
    """Validate and preserve a Noitallion-12 ordered pair without assigning meaning."""
    return {
        "layer": "Noitallion-12",
        "base": _normalize_color(base, allowed=NOITALLION_COLORS),
        "stripe": _normalize_color(stripe, allowed=NOITALLION_COLORS),
    }


def decode_noitallion_pair(pair: dict[str, Any]) -> str:
    """Read a validated Noitallion pair; does not infer a cable destination or function."""
    if not isinstance(pair, dict) or pair.get("layer") != "Noitallion-12":
        raise ValueError("Expected a Noitallion-12 ordered pair.")
    valid = validate_noitallion_pair(pair.get("base"), pair.get("stripe"))
    return f"{valid['base']} + {valid['stripe']}"
