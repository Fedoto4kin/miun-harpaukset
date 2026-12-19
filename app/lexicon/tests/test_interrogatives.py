"""Вопросительная частица -go: поиск-цепочка, не в парадигме."""

from django.test import TestCase
from rest_framework.test import APIClient

from lexicon.management.commands.generate_interrogatives import (
    ensure_q_grammar_forms,
    rebuild_interrogatives_for_word,
)
from lexicon.models import GrammarForm, Pos, Word, WordForm
from lexicon.wordform_gen.interrogatives import attach_go, q_code, q_label_krl


class InterrogativeRulesTests(TestCase):
    def test_attach_go(self):
        self.assertEqual(attach_go("olet"), "oletgo")
        self.assertEqual(attach_go("on"), "ongo")
        self.assertEqual(attach_go("tervehenä"), "tervehenägo")
        self.assertEqual(attach_go("äijä"), "äijägo")
        self.assertIsNone(attach_go("ei ole"))
        self.assertIsNone(attach_go("digo"))
        self.assertIsNone(attach_go(""))

    def test_labels(self):
        self.assertEqual(
            q_label_krl("indikativa prezensa 2.yks. myönteinen"),
            "kyžymyš (-go) · indikativa prezensa 2.yks. myönteinen",
        )
        self.assertEqual(q_code("ind_pres_2sg_pos"), "q_ind_pres_2sg_pos")


class InterrogativeSearchApiTests(TestCase):
    def setUp(self):
        self.pos_v = Pos.objects.create(abbr="v.", name_ru="глагол")
        self.pos_s = Pos.objects.create(abbr="s.", name_ru="существительное")
        self.gf_2sg = GrammarForm.objects.create(
            code="ind_pres_2sg_pos",
            name_krl="indikativa prezensa 2.yks. myönteinen",
            name_ru="инд. през. 2л. ед. утв.",
            category=GrammarForm.Category.VERB,
            sort_order=20,
        )
        self.gf_3sg = GrammarForm.objects.create(
            code="ind_pres_3sg_pos",
            name_krl="indikativa prezensa 3.yks. myönteinen",
            name_ru="инд. през. 3л. ед. утв.",
            category=GrammarForm.Category.VERB,
            sort_order=30,
        )
        self.gf_ess = GrammarForm.objects.create(
            code="ess_sg",
            name_krl="yksikön essiva",
            name_ru="эссив ед.ч.",
            category=GrammarForm.Category.NOUN,
            sort_order=40,
        )
        ensure_q_grammar_forms()

        self.olla = Word(word="ol|la", pos=self.pos_v)
        self.olla.save()
        WordForm.objects.create(word=self.olla, grammar_form=self.gf_2sg, form="olet")
        WordForm.objects.create(word=self.olla, grammar_form=self.gf_3sg, form="on")
        WordForm.objects.create(
            word=self.olla,
            grammar_form=GrammarForm.objects.get(code="q_ind_pres_2sg_pos"),
            form="oletgo",
        )
        WordForm.objects.create(
            word=self.olla,
            grammar_form=GrammarForm.objects.get(code="q_ind_pres_3sg_pos"),
            form="ongo",
        )

        self.terveh = Word(word="terveh", pos=self.pos_s)
        self.terveh.save()
        WordForm.objects.create(
            word=self.terveh, grammar_form=self.gf_ess, form="tervehenä"
        )
        WordForm.objects.create(
            word=self.terveh,
            grammar_form=GrammarForm.objects.get(code="q_ess_sg"),
            form="tervehenägo",
        )

        # Лемма *go — exact по лемме, без ложного dig+go
        self.digo = Word(word="dig|o", pos=self.pos_s)
        self.digo.save()

    def test_search_oletgo(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "oletgo"})
        self.assertEqual(resp.status_code, 200)
        rows = resp.json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["word"], "ol|la")
        self.assertEqual(rows[0]["matched_form"], "oletgo")
        labels = rows[0]["matched_form_labels_krl"]
        self.assertTrue(any(lab.startswith("kyžymyš (-go)") for lab in labels))
        self.assertIsNone(rows[0].get("compound_parts"))

    def test_search_ongo(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "ongo"})
        self.assertEqual(resp.status_code, 200)
        rows = resp.json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["word"], "ol|la")
        self.assertEqual(rows[0]["matched_form"], "ongo")
        labels = rows[0]["matched_form_labels_krl"]
        self.assertTrue(any("kyžymyš (-go)" in lab for lab in labels))

    def test_search_tervehenago(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "tervehenägo"})
        self.assertEqual(resp.status_code, 200)
        rows = resp.json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["word"], "terveh")
        labels = rows[0]["matched_form_labels_krl"]
        self.assertTrue(any("kyžymyš (-go) · yksikön essiva" in lab for lab in labels))

    def test_lemma_digo_not_shadowed(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "digo"})
        self.assertEqual(resp.status_code, 200)
        rows = resp.json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["word"], "dig|o")
        self.assertIsNone(rows[0].get("matched_form"))
        self.assertIsNone(rows[0].get("compound_parts"))

    def test_paradigm_excludes_interrogatives(self):
        client = APIClient()
        resp = client.get(f"/api/v0/lexicon/word-card/{self.olla.id}/paradigm/")
        self.assertEqual(resp.status_code, 200)
        codes = {row["code"] for row in resp.json()["forms"]}
        self.assertIn("ind_pres_2sg_pos", codes)
        self.assertNotIn("q_ind_pres_2sg_pos", codes)
        forms = " ".join(row["form"] for row in resp.json()["forms"])
        self.assertNotIn("oletgo", forms)
        self.assertNotIn("ongo", forms)

    def test_suggestions_base_form_chains_despite_go_sibling(self):
        """olet / kangiloilla: -go sibling не должен ломать form→лемма."""
        client = APIClient()
        resp = client.get(
            "/api/v0/lexicon/grouped-search-suggestions/",
            {"query": "olet"},
        )
        self.assertEqual(resp.status_code, 200)
        rows = [r for r in resp.json() if r.get("word_id") == self.olla.id]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["matched_form"], "olet")
        self.assertNotIn("sample_forms", rows[0])

    def test_suggestions_exact_go_still_chains(self):
        client = APIClient()
        resp = client.get(
            "/api/v0/lexicon/grouped-search-suggestions/",
            {"query": "oletgo"},
        )
        self.assertEqual(resp.status_code, 200)
        rows = [r for r in resp.json() if r.get("word_id") == self.olla.id]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["matched_form"], "oletgo")
        labels = rows[0]["matched_form_labels_krl"]
        self.assertTrue(any("kyžymyš (-go)" in lab for lab in labels))


class InterrogativeContentWordTests(TestCase):
    """-go к уменьшительному и к лемме без парадигмы; не к служебному слову."""

    def setUp(self):
        self.pos_s = Pos.objects.create(abbr="s.", name_ru="существительное")
        self.pos_adv = Pos.objects.create(abbr="adv.", name_ru="наречие")
        self.pos_conj = Pos.objects.create(abbr="conj.", name_ru="союз")
        self.gf_nom = GrammarForm.objects.create(
            code="nom_sg",
            name_krl="yksikön nominativa",
            name_ru="номинатив ед.ч.",
            category=GrammarForm.Category.NOUN,
            sort_order=10,
        )
        self.gf_dim = GrammarForm.objects.create(
            code="dim_nom_sg",
            name_krl="pieniskö (-ne) · yksikön nominativa",
            name_ru="уменьш. (-ne) · номинатив ед.ч.",
            category=GrammarForm.Category.DIMINUTIVE,
            sort_order=1010,
        )
        self.kazi = Word(word="kazi", pos=self.pos_s)
        self.kazi.save()
        WordForm.objects.create(word=self.kazi, grammar_form=self.gf_nom, form="kazi")
        WordForm.objects.create(word=self.kazi, grammar_form=self.gf_dim, form="kazine")
        self.adv = Word(word="aigazeh", pos=self.pos_adv)
        self.adv.save()
        self.conj = Word(word="da", pos=self.pos_conj)
        self.conj.save()
        rebuild_interrogatives_for_word(self.kazi)
        rebuild_interrogatives_for_word(self.adv)
        rebuild_interrogatives_for_word(self.conj)

    def test_search_kazinego(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "kazinego"})
        self.assertEqual(resp.status_code, 200)
        rows = resp.json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["word"], "kazi")
        self.assertEqual(rows[0]["matched_form"], "kazinego")
        labels = rows[0]["matched_form_labels_krl"]
        self.assertIn(
            "kyžymyš (-go) · pieniskö (-ne) · yksikön nominativa",
            labels,
        )

    def test_lemma_form_is_not_duplicated(self):
        codes = set(
            WordForm.objects.filter(word=self.kazi, form="kazigo").values_list(
                "grammar_form__code", flat=True
            )
        )
        self.assertEqual(codes, {"q_nom_sg"})

    def test_search_adverb_go(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "aigazehgo"})
        self.assertEqual(resp.status_code, 200)
        rows = resp.json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["word"], "aigazeh")
        self.assertEqual(rows[0]["matched_form"], "aigazehgo")
        self.assertEqual(rows[0]["matched_form_labels_krl"], ["kyžymyš (-go)"])

    def test_conjunction_has_no_go(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "dago"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), [])
        self.assertFalse(
            WordForm.objects.filter(word=self.conj, form_clean="dago").exists()
        )

    def test_adverb_has_paradigm_false_despite_q_lemma(self):
        """q_lemma у наречия — поиск, не таблица: кнопки muutokšet нет."""
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "aigazeh"})
        self.assertEqual(resp.status_code, 200)
        rows = [r for r in resp.json() if r["id"] == self.adv.id]
        self.assertEqual(len(rows), 1)
        self.assertFalse(rows[0]["has_paradigm"])

        card = client.get(f"/api/v0/lexicon/word-card/{self.adv.id}/")
        self.assertEqual(card.status_code, 200)
        self.assertFalse(card.json()["has_paradigm"])

        paradigm = client.get(f"/api/v0/lexicon/word-card/{self.adv.id}/paradigm/")
        self.assertEqual(paradigm.status_code, 200)
        self.assertEqual(paradigm.json()["forms"], [])

    def test_noun_has_paradigm_true_with_case_forms(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"query": "kazi"})
        self.assertEqual(resp.status_code, 200)
        rows = [r for r in resp.json() if r["id"] == self.kazi.id]
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]["has_paradigm"])

    def test_letter_browse_adverb_has_paradigm_false(self):
        client = APIClient()
        resp = client.get("/api/v0/lexicon/search/", {"letter": "A"})
        self.assertEqual(resp.status_code, 200)
        by_id = {r["id"]: r for r in resp.json()}
        self.assertIn(self.adv.id, by_id)
        self.assertFalse(by_id[self.adv.id]["has_paradigm"])

        resp_k = client.get("/api/v0/lexicon/search/", {"letter": "K"})
        self.assertEqual(resp_k.status_code, 200)
        by_id_k = {r["id"]: r for r in resp_k.json()}
        self.assertIn(self.kazi.id, by_id_k)
        self.assertTrue(by_id_k[self.kazi.id]["has_paradigm"])
