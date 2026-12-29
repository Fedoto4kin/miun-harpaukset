"""Основа глагола не должна перекрываться продуктивным dim и не ищется как vardalo."""

from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from lexicon.management.commands.generate_diminutives import ensure_dim_grammar_forms
from lexicon.models import GrammarForm, Pos, Stem, Word, WordForm


class VerbStemNotInSearchTests(TestCase):
    def setUp(self):
        self.pos_v = Pos.objects.create(abbr="v.", name_ru="глагол")
        self.pos_s = Pos.objects.create(abbr="s.", name_ru="существительное")
        self.gf_inf = GrammarForm.objects.create(
            code="inf1",
            name_krl="I infinitiva",
            name_ru="I инфинитив",
            category=GrammarForm.Category.VERB,
            sort_order=600,
        )
        self.gf_3sg = GrammarForm.objects.create(
            code="ind_pres_3sg_pos",
            name_krl="indikativa prezensa 3.yks. myönteinen",
            name_ru="инд. през. 3 ед.",
            category=GrammarForm.Category.VERB,
            sort_order=80,
        )
        ensure_dim_grammar_forms()

        self.verb = Word(word="kala|sʼtʼua", pos=self.pos_v)
        self.verb.save()
        for n, form in [
            (0, "kalasʼtʼua"),
            (1, "kalasʼsʼa"),
            (2, "kalasʼtʼa"),
            (3, "kalassi"),
            (4, "kalasti"),
            (5, "kalasʼtʼa"),
            (6, "kalasseta"),
            (7, "kalassett"),
        ]:
            Stem.objects.create(
                word=self.verb, number=n, form=form, stem_type=f"verb_{n}"
            )
        WordForm.objects.create(
            word=self.verb, grammar_form=self.gf_inf, form="kalasʼtʼua"
        )
        WordForm.objects.create(
            word=self.verb, grammar_form=self.gf_3sg, form="kalasʼtʼau"
        )

        self.kala = Word(word="kal|a", pos=self.pos_s)
        self.kala.save()
        Stem.objects.create(word=self.kala, number=0, form="kala", stem_type="noun_0")

        call_command("generate_diminutives")

    def test_search_kalastja_returns_neither_diminutive_nor_stem(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "kalasʼtʼa"})
        self.assertEqual(resp.status_code, 200)
        rows = resp.json()
        words = {row["word"] for row in rows}
        self.assertNotIn("kal|a", words)
        labels = [
            lab for row in rows for lab in (row.get("matched_form_labels_krl") or [])
        ]
        self.assertFalse(any("vardalo" in lab for lab in labels))
        self.assertFalse(any("pieniskö" in lab for lab in labels))

    def test_diminutive_kala_keeps_non_colliding_forms(self):
        self.assertTrue(
            WordForm.objects.filter(
                word=self.kala,
                grammar_form__code="dim_nom_sg",
                form="kalane",
            ).exists()
        )
        self.assertFalse(
            WordForm.objects.filter(
                word=self.kala,
                grammar_form__code="dim_part_sg",
                form="kalasʼtʼa",
            ).exists()
        )

    def test_search_kalane_still_diminutive(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "kalane"})
        self.assertEqual(resp.status_code, 200)
        rows = resp.json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["word"], "kal|a")
        labels = rows[0]["matched_form_labels_krl"] or []
        self.assertTrue(any("pieniskö" in lab for lab in labels))
