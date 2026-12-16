"""
Вопросительная частица -go → WordForm (category=interrogative), search-only.

Клеим -go к каноническим формам noun/verb/pron (не dim/poss/comp).
Skip: аналитика с пробелом; уже *go; surface+go совпадает с word_clean леммы.
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q

from lexicon.models import GrammarForm, Word, WordForm
from lexicon.ortho import normalize_soft_sign
from lexicon.wordform_gen.interrogatives import (
    attach_go,
    q_code,
    q_label_krl,
    q_label_ru,
)

_BASE_CATEGORIES = (
    GrammarForm.Category.NOUN,
    GrammarForm.Category.VERB,
    GrammarForm.Category.PRON,
)


def ensure_q_grammar_forms() -> dict:
    """Слоты q_{base_code} по всем noun/verb/pron GrammarForm."""
    base_gfs = list(
        GrammarForm.objects.filter(category__in=_BASE_CATEGORIES).order_by(
            "sort_order", "code"
        )
    )
    for gf in base_gfs:
        GrammarForm.objects.update_or_create(
            code=q_code(gf.code),
            defaults={
                "name_krl": q_label_krl(gf.name_krl),
                "name_ru": q_label_ru(gf.name_ru),
                "category": GrammarForm.Category.INTERROGATIVE,
                "sort_order": 3000 + gf.sort_order,
            },
        )
    codes = [q_code(gf.code) for gf in base_gfs]
    return {gf.code: gf for gf in GrammarForm.objects.filter(code__in=codes)}


def rebuild_interrogatives_for_word(
    word: Word,
    gf_map: dict | None = None,
    *,
    lemma_cleans: set[str] | None = None,
) -> list[WordForm]:
    """Пересобрать q_-* WordForm для одной леммы из её noun/verb/pron форм."""
    gf_map = gf_map or ensure_q_grammar_forms()
    if lemma_cleans is None:
        lemma_cleans = {
            c.lower()
            for c in Word.objects.exclude(word_clean="").values_list(
                "word_clean", flat=True
            )
            if c
        }

    WordForm.objects.filter(
        word=word,
        grammar_form__category=GrammarForm.Category.INTERROGATIVE,
    ).delete()

    rows: list[WordForm] = []
    base_wfs = WordForm.objects.filter(
        word=word,
        grammar_form__category__in=_BASE_CATEGORIES,
    ).select_related("grammar_form")
    for wf in base_wfs:
        surface = attach_go(wf.form)
        if not surface:
            continue
        orth_n = normalize_soft_sign(surface)
        clean = Word.search_prepare(orth_n)
        if not clean or clean.lower() in lemma_cleans:
            continue
        qgf = gf_map.get(q_code(wf.grammar_form.code))
        if not qgf:
            continue
        rows.append(
            WordForm(
                word=word,
                grammar_form=qgf,
                form=orth_n,
                form_clean=clean,
            )
        )
    if rows:
        WordForm.objects.bulk_create(rows)
    return rows


class Command(BaseCommand):
    help = (
        "Generate interrogative -go WordForms from noun/verb/pron forms, " "search-only"
    )

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--limit", type=int, default=0)
        parser.add_argument(
            "--word",
            default="",
            help="Только одна лемма (word_clean или с |)",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        limit = options["limit"]
        only = (options["word"] or "").strip()

        gf_map = ensure_q_grammar_forms()
        if not gf_map:
            self.stderr.write("Failed to ensure interrogative GrammarForm rows")
            return

        lemma_cleans = {
            c.lower()
            for c in Word.objects.exclude(word_clean="").values_list(
                "word_clean", flat=True
            )
            if c
        }

        qs = (
            WordForm.objects.filter(grammar_form__category__in=_BASE_CATEGORIES)
            .select_related("grammar_form", "word")
            .order_by("word_id", "grammar_form__sort_order", "id")
        )
        if only:
            bare = only.replace("|", "")
            qs = qs.filter(
                Q(word__word_clean__iexact=bare)
                | Q(word__word__iexact=only)
                | Q(word__word__iexact=bare)
            )
        if limit:
            qs = qs[:limit]

        to_create = []
        rows_ok = 0
        rows_skip = 0

        for wf in qs.iterator(chunk_size=2000):
            surface = attach_go(wf.form)
            if not surface:
                rows_skip += 1
                continue
            orth_n = normalize_soft_sign(surface)
            clean = Word.search_prepare(orth_n)
            if not clean or clean.lower() in lemma_cleans:
                rows_skip += 1
                continue
            qgf = gf_map.get(q_code(wf.grammar_form.code))
            if not qgf:
                rows_skip += 1
                continue
            rows_ok += 1
            to_create.append(
                WordForm(
                    word_id=wf.word_id,
                    grammar_form=qgf,
                    form=orth_n,
                    form_clean=clean,
                )
            )

        self.stdout.write(
            f"rows_ok={rows_ok} skipped={rows_skip} form_rows={len(to_create)}"
        )
        if dry_run:
            self.stdout.write(self.style.WARNING("dry-run: DB not modified"))
            return

        with transaction.atomic():
            deleted_qs = WordForm.objects.filter(
                grammar_form__category=GrammarForm.Category.INTERROGATIVE,
            )
            if only:
                bare = only.replace("|", "")
                deleted_qs = deleted_qs.filter(
                    Q(word__word_clean__iexact=bare)
                    | Q(word__word__iexact=only)
                    | Q(word__word__iexact=bare)
                )
            deleted, _ = deleted_qs.delete()
            WordForm.objects.bulk_create(to_create, batch_size=1000)

        self.stdout.write(
            self.style.SUCCESS(
                f"interrogatives: deleted={deleted}, created={len(to_create)}"
            )
        )
