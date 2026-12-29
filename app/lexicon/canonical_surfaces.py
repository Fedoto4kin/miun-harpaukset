"""Канонические поверхности леммы / парадигмы / Stem.

Нужны, чтобы search-only слоты (продуктивные dim_*) не перекрывали
чужую словарную основу или готовую словоформу.
"""

from __future__ import annotations

from collections import defaultdict

from lexicon.models import GrammarForm, Stem, Word, WordForm
from lexicon.ortho import normalize_soft_sign

CANONICAL_CATEGORIES = (
    GrammarForm.Category.NOUN,
    GrammarForm.Category.VERB,
    GrammarForm.Category.PRON,
)


def canonical_surface(text: str) -> str:
    """Цитата без `|`, канон мягкого знака, lower."""
    return normalize_soft_sign((text or "").replace("|", "")).strip().lower()


def canonical_surface_owners() -> dict[str, set[int]]:
    """surface → id слов, у которых это лемма, канон. форма или основа."""
    owners: dict[str, set[int]] = defaultdict(set)
    for wid, word in Word.objects.values_list("id", "word"):
        key = canonical_surface(word)
        if key:
            owners[key].add(wid)
    for wid, form in WordForm.objects.filter(
        grammar_form__category__in=CANONICAL_CATEGORIES
    ).values_list("word_id", "form"):
        key = canonical_surface(form)
        if key:
            owners[key].add(wid)
    for wid, form in Stem.objects.values_list("word_id", "form"):
        key = canonical_surface(form)
        if key:
            owners[key].add(wid)
    return owners


def owned_by_other(owners: dict[str, set[int]], surface: str, word_id: int) -> bool:
    """True, если поверхность уже канон другой леммы."""
    key = canonical_surface(surface)
    if not key:
        return False
    ids = owners.get(key)
    if not ids:
        return False
    return any(other != word_id for other in ids)
