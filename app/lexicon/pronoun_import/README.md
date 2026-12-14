# pronoun_import — готовые парадигмы местоимений

Источник:
- `Mestoimenia.docx` — личные и указательные (`LEMMAS` / `PARADIGM`);
- вопросительные с двойной основой — `INTERROGATIVE_PARADIGMS`
  (`ken`: короткий ряд `ke-` как primary, длинный `kene-` в `alt_spellings`).

Данные вшиты в `data.py` (не runtime). `generate_wordforms --pos=pron.`
эти леммы пропускает.

```bash
python manage.py test lexicon.tests.test_pronoun_import
python manage.py import_pronouns [--dry-run]
```

Аккузатив (`acc_sg` / `acc_pl`) создаётся при импорте личных, если ещё нет в БД.
Остальные падежи — существующие `GrammarForm` noun (`nom_sg` …).
