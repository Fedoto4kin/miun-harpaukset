"""Тесты таблицы местоимений (без БД) + поиск ken (короткий ряд)."""

from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIClient

from lexicon.models import GrammarForm, Pos, Word, WordForm
from lexicon.pronoun_import.data import (
    INTERROGATIVE_PARADIGMS,
    LEMMAS,
    PARADIGM,
    iter_lemma_forms,
)
from lexicon.pronoun_import.load import (
    build_interrogative_wordform_rows,
    ensure_interrogative_grammar_forms,
)


class PronounTableTests(SimpleTestCase):
    def test_column_alignment(self):
        n = len(LEMMAS)
        for case, forms in PARADIGM.items():
            self.assertEqual(len(forms), n, msg=case)

    def test_nom_equals_lemma(self):
        for (lemma, _num), form in zip(LEMMAS, PARADIGM["nom"]):
            self.assertEqual(lemma, form)

    def test_mie_core(self):
        by_code = {
            code: form for lemma, _n, code, form in iter_lemma_forms() if lemma == "mie"
        }
        self.assertEqual(by_code["nom_sg"], "mie")
        self.assertEqual(by_code["gen_sg"], "miun")
        self.assertEqual(by_code["part_sg"], "miut")
        self.assertEqual(by_code["acc_sg"], "milma")
        self.assertEqual(by_code["iness_sg"], "miušša")
        self.assertEqual(by_code["ill_sg"], "miuh")

    def test_myo_uses_pl_codes(self):
        codes = {code for lemma, _n, code, _f in iter_lemma_forms() if lemma == "myö"}
        self.assertIn("nom_pl", codes)
        self.assertIn("acc_pl", codes)
        self.assertNotIn("nom_sg", codes)

    def test_slot_count(self):
        # 12 lemmas × 13 cases
        self.assertEqual(len(list(iter_lemma_forms())), 12 * 13)

    def test_ken_short_primary_long_alts(self):
        ken = INTERROGATIVE_PARADIGMS["ken"]
        self.assertEqual(ken["ess_sg"], ("kenä", ["kenenä"]))
        self.assertEqual(ken["transl_sg"], ("kekši", ["kenekši"]))
        self.assertEqual(ken["ades_sg"], ("kellä", ["kenellä"]))
        self.assertEqual(ken["nom_pl"], ("ket", []))


class KenInterrogativeSearchTests(TestCase):
    def setUp(self):
        self.pos = Pos.objects.create(abbr="pron.", name_ru="местоимение")
        for code, name_krl, name_ru, sort_order in (
            ("nom_sg", "yksikön nominativa", "ном. ед.", 10),
            ("ess_sg", "yksikön essiva", "эсс. ед.", 40),
            ("transl_sg", "yksikön translativa", "транс. ед.", 50),
            ("ades_sg", "yksikön adessiva-allativa", "адесс. ед.", 90),
            ("nom_pl", "monikon nominativa", "ном. мн.", 210),
        ):
            GrammarForm.objects.create(
                code=code,
                name_krl=name_krl,
                name_ru=name_ru,
                category=GrammarForm.Category.NOUN,
                sort_order=sort_order,
            )
        # остальные коды ken — тоже noun GrammarForm
        for code, (form, alts) in INTERROGATIVE_PARADIGMS["ken"].items():
            GrammarForm.objects.get_or_create(
                code=code,
                defaults={
                    "name_krl": code,
                    "name_ru": code,
                    "category": GrammarForm.Category.NOUN,
                    "sort_order": 500,
                },
            )
        self.ken = Word(word="ke|n", pos=self.pos)
        self.ken.save()
        gf_map = ensure_interrogative_grammar_forms()
        rows = build_interrogative_wordform_rows({"ken": self.ken}, gf_map)
        WordForm.objects.bulk_create(rows)

    def test_search_short_forms(self):
        client = APIClient()
        for q in ("kellä", "kenä", "kekši", "ket", "keššä"):
            resp = client.get("/api/v0/lexicon/search/", {"query": q})
            self.assertEqual(resp.status_code, 200, msg=q)
            rows = resp.json()
            self.assertTrue(rows, msg=q)
            self.assertEqual(rows[0]["word"], "ke|n", msg=q)

    def test_search_long_alts(self):
        client = APIClient()
        for q in ("kenellä", "kenenä", "kenekši"):
            resp = client.get("/api/v0/lexicon/search/", {"query": q})
            self.assertEqual(resp.status_code, 200, msg=q)
            rows = resp.json()
            self.assertTrue(rows, msg=q)
            self.assertEqual(rows[0]["word"], "ke|n", msg=q)
