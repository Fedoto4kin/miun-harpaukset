"""Импорт готовых парадигм местоимений (не runtime API)."""

from .data import (
    INDECLINABLE_LEMMAS,
    INTERROGATIVE_PARADIGMS,
    LEMMAS,
    PARADIGM,
    iter_lemma_forms,
)
from .load import (
    build_interrogative_wordform_rows,
    build_wordform_rows,
    ensure_interrogative_grammar_forms,
    ensure_pronoun_grammar_forms,
    resolve_interrogative_words,
)

__all__ = [
    "INDECLINABLE_LEMMAS",
    "INTERROGATIVE_PARADIGMS",
    "LEMMAS",
    "PARADIGM",
    "iter_lemma_forms",
    "build_wordform_rows",
    "build_interrogative_wordform_rows",
    "ensure_pronoun_grammar_forms",
    "ensure_interrogative_grammar_forms",
    "resolve_interrogative_words",
]
