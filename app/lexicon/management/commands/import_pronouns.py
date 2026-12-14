"""
Загрузка готовых парадигм местоимений:
- личные/указательные (Mestoimenia.docx → data.LEMMAS)
- вопросительные с коротким рядом (ken: ke- / kene- alts)

Не генерирует из Stem: только WordForm для известных лемм pos=pron.
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from lexicon.models import WordForm
from lexicon.pronoun_import import (
    INTERROGATIVE_PARADIGMS,
    LEMMAS,
    build_interrogative_wordform_rows,
    build_wordform_rows,
    ensure_interrogative_grammar_forms,
    ensure_pronoun_grammar_forms,
    resolve_interrogative_words,
)
from lexicon.pronoun_import.load import resolve_pronoun_words


class Command(BaseCommand):
    help = "Import ready-made pronoun paradigms into WordForm"

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **options):
        dry_run = options["dry_run"]

        gf_map = ensure_pronoun_grammar_forms()
        words, missing = resolve_pronoun_words()

        self.stdout.write(
            f"personal: lemmas={len(LEMMAS)} matched={len(words)} "
            f"missing={missing or '—'}"
        )

        rows = build_wordform_rows(words, gf_map)
        word_ids = [w.id for w in words.values()]

        gf_int = ensure_interrogative_grammar_forms()
        words_int, missing_int = resolve_interrogative_words()
        self.stdout.write(
            f"interrogative: lemmas={len(INTERROGATIVE_PARADIGMS)} "
            f"matched={len(words_int)} missing={missing_int or '—'}"
        )
        rows_int = build_interrogative_wordform_rows(words_int, gf_int)
        word_ids_int = [w.id for w in words_int.values()]

        all_rows = rows + rows_int
        all_ids = word_ids + word_ids_int

        self.stdout.write(
            f"form_rows={len(all_rows)} "
            f"(personal={len(rows)} interrogative={len(rows_int)})"
        )

        if dry_run:
            self.stdout.write(self.style.WARNING("dry-run: DB not modified"))
            for r in rows_int:
                alts = r.alt_spellings or []
                extra = f" alts={alts}" if alts else ""
                self.stdout.write(
                    f"  {r.word.word_clean} {r.grammar_form.code}={r.form}{extra}"
                )
            return

        with transaction.atomic():
            deleted, _ = WordForm.objects.filter(word_id__in=all_ids).delete()
            WordForm.objects.bulk_create(all_rows, batch_size=500)

        self.stdout.write(
            self.style.SUCCESS(
                f"pronoun wordforms: deleted={deleted}, created={len(all_rows)}"
            )
        )
