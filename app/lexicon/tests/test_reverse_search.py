"""Reverse-поиск по переводам: ё и е эквивалентны."""

from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIClient

from lexicon.models import Definition, GrammarForm, Pos, Word, WordForm
from lexicon.search import normalize_definition_search


class NormalizeDefinitionSearchTests(SimpleTestCase):
    def test_yo_to_ye(self):
        self.assertEqual(
            normalize_definition_search("Ягнёнок"),
            "ягненок",
        )
        self.assertEqual(
            normalize_definition_search("козлёнок"),
            "козленок",
        )

    def test_empty(self):
        self.assertEqual(normalize_definition_search(""), "")


class DefinitionLcaseSaveTests(TestCase):
    def setUp(self):
        self.pos = Pos.objects.create(abbr="s.", name_ru="существительное")
        self.word = Word(word="vuonna", pos=self.pos)
        self.word.save()

    def test_save_normalizes_yo(self):
        d = Definition(
            word=self.word,
            lang="ru",
            definition="ягнёнок, козлёнок",
        )
        d.save()
        self.assertEqual(d.definition_lcase, "ягненок, козленок")
        self.assertEqual(d.definition, "ягнёнок, козлёнок")


class ReverseSearchApiTests(TestCase):
    def setUp(self):
        self.pos = Pos.objects.create(abbr="s.", name_ru="существительное")
        self.word = Word(word="vuonna", pos=self.pos)
        self.word.save()
        Definition.objects.create(
            word=self.word,
            lang="ru",
            definition="ягненок",
        )
        self.client = APIClient()

    def test_reverse_search_with_yo(self):
        resp = self.client.get("/api/v0/lexicon/reverse/", {"query": "ягнёнок"})
        self.assertEqual(resp.status_code, 200)
        words = {row["word"] for row in resp.json()}
        self.assertIn("vuonna", words)

    def test_reverse_search_with_ye(self):
        resp = self.client.get("/api/v0/lexicon/reverse/", {"query": "ягненок"})
        self.assertEqual(resp.status_code, 200)
        words = {row["word"] for row in resp.json()}
        self.assertIn("vuonna", words)

    def test_reverse_suggestions_with_yo(self):
        resp = self.client.get(
            "/api/v0/lexicon/reverse-search-suggestions/",
            {"query": "ягнё"},
        )
        self.assertEqual(resp.status_code, 200)
        defs = {row["word"] for row in resp.json()}
        self.assertIn("ягненок", defs)

    def test_reverse_search_has_paradigm_false_without_forms(self):
        resp = self.client.get("/api/v0/lexicon/reverse/", {"query": "ягненок"})
        self.assertEqual(resp.status_code, 200)
        rows = [row for row in resp.json() if row["id"] == self.word.id]
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]["has_paradigm"])

    def test_reverse_search_has_paradigm_true_with_case_forms(self):
        gf = GrammarForm.objects.create(
            code="nom_sg",
            name_krl="yksikön nominativa",
            name_ru="номинатив ед.ч.",
            category=GrammarForm.Category.NOUN,
            sort_order=1,
        )
        WordForm.objects.create(word=self.word, grammar_form=gf, form="vuonna")
        resp = self.client.get("/api/v0/lexicon/reverse/", {"query": "ягненок"})
        self.assertEqual(resp.status_code, 200)
        rows = [row for row in resp.json() if row["id"] == self.word.id]
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]["has_paradigm"])

    def test_reverse_search_has_paradigm_false_for_search_only_forms(self):
        gf = GrammarForm.objects.create(
            code="q_lemma",
            name_krl="kyžymyš (-go)",
            name_ru="вопрос. частица",
            category=GrammarForm.Category.INTERROGATIVE,
            sort_order=300,
        )
        WordForm.objects.create(word=self.word, grammar_form=gf, form="vuonnago")
        resp = self.client.get("/api/v0/lexicon/reverse/", {"query": "ягненок"})
        self.assertEqual(resp.status_code, 200)
        rows = [row for row in resp.json() if row["id"] == self.word.id]
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]["has_paradigm"])
