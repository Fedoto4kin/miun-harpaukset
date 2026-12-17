"""
Вопросительная частица -go → WordForm (category=interrogative), search-only.

Клеим -go к любой форме знаменательного слова: падеж/лицо, уменьшительное,
притяжательное, сравнительная степень, а также к самой лемме, если у неё
нет словоформы (наречие, числительное).
Служебные (conj./partic./postp./prep./interj.) не трогаем.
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
    GrammarForm.Category.DIMINUTIVE,
    GrammarForm.Category.POSSESSIVE,
    GrammarForm.Category.COMPARATIVE,
)

# Знаменательные части речи. Служебные и междометия — без -go.
_CONTENT_POS = ("s.", "a.", "v.", "v. negat.", "pron.", "adv.", "num.")
_LEMMA_CODE = "q_lemma"


def ensure_q_grammar_forms() -> dict:
    """Слоты q_{base_code} плюс q_lemma для леммы без словоформы."""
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
    GrammarForm.objects.update_or_create(
        code=_LEMMA_CODE,
        defaults={
            "name_krl": "kyžymyš (-go)",
            "name_ru": "вопросит. (-go)",
            "category": GrammarForm.Category.INTERROGATIVE,
            "sort_order": 3900,
        },
    )
    codes = [q_code(gf.code) for gf in base_gfs]
    codes.append(_LEMMA_CODE)
    return {gf.code: gf for gf in GrammarForm.objects.filter(code__in=codes)}


def _go_surface(form: str, lemma_cleans: set[str]) -> tuple[str, str] | None:
    """Поверхность+go и form_clean, либо None если форму пропускаем."""
    surface = attach_go(form)
    if not surface:
        return None
    orth_n = normalize_soft_sign(surface)
    clean = Word.search_prepare(orth_n)
    if not clean or clean.lower() in lemma_cleans:
        return None
    return orth_n, clean


def _citation(word: Word) -> str:
    return (word.word or "").replace("|", "").strip()


def rebuild_interrogatives_for_word(
    word: Word,
    gf_map: dict | None = None,
    *,
    lemma_cleans: set[str] | None = None,
) -> list[WordForm]:
    """Пересобрать q_-* WordForm одной леммы: формы + сама лемма, если её нет среди форм."""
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
    covered: set[str] = set()
    base_wfs = WordForm.objects.filter(
        word=word,
        grammar_form__category__in=_BASE_CATEGORIES,
    ).select_related("grammar_form")
    for wf in base_wfs:
        if wf.form_clean:
            covered.add(wf.form_clean)
        got = _go_surface(wf.form, lemma_cleans)
        if not got:
            continue
        orth_n, clean = got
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
    rows.extend(_lemma_rows(word, gf_map, lemma_cleans, covered))
    if rows:
        WordForm.objects.bulk_create(rows)
    return rows


def _lemma_rows(
    word: Word,
    gf_map: dict,
    lemma_cleans: set[str],
    covered: set[str],
) -> list[WordForm]:
    """-go к цитатной форме, если это знаменательное слово и формы с той же поверхностью нет."""
    pos = word.pos.abbr if word.pos_id else ""
    if pos not in _CONTENT_POS:
        return []
    qgf = gf_map.get(_LEMMA_CODE)
    if not qgf:
        return []
    citation = _citation(word)
    cit_clean = Word.search_prepare(citation)
    if not cit_clean or cit_clean in covered:
        return []
    got = _go_surface(citation, lemma_cleans)
    if not got:
        return []
    orth_n, clean = got
    return [
        WordForm(
            word=word,
            grammar_form=qgf,
            form=orth_n,
            form_clean=clean,
        )
    ]


class Command(BaseCommand):
    help = (
        "Generate interrogative -go WordForms for content-word forms "
        "and bare lemmas, search-only"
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
        covered: dict[int, set[str]] = {}

        for wf in qs.iterator(chunk_size=2000):
            if wf.form_clean:
                covered.setdefault(wf.word_id, set()).add(wf.form_clean)
            got = _go_surface(wf.form, lemma_cleans)
            if not got:
                rows_skip += 1
                continue
            orth_n, clean = got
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

        if not limit:
            word_qs = Word.objects.filter(pos__abbr__in=_CONTENT_POS).select_related(
                "pos"
            )
            if only:
                bare = only.replace("|", "")
                word_qs = word_qs.filter(
                    Q(word_clean__iexact=bare)
                    | Q(word__iexact=only)
                    | Q(word__iexact=bare)
                )
            for word in word_qs.iterator(chunk_size=500):
                for row in _lemma_rows(
                    word, gf_map, lemma_cleans, covered.get(word.id, set())
                ):
                    rows_ok += 1
                    to_create.append(row)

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
