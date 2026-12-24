# Бэклог — Miun harpaukšet

Собрано из `backlog.md`, TODO в коде и незакрытых заметок в README. Статусы: `open` | `done`.

---

## UX / продукт

| ID | Задача | Источник | Статус |
|----|--------|----------|--------|
| UX-1 | При скролле страницы урока держать аудиоплеер видимым (sticky/fixed) | `LessonHeaderComponent.vue` | done |
| UX-2 | Выставлять `document.title` с номером модуля при навигации по урокам | `LessonsComponent.vue` | done |
| UX-3 | Lookup слова из текста урока на touch: тап → нижняя панель (не selection-tip под системным меню) | `WordSelectionLookup.vue` | done |
| UX-4 | Кнопки проверки и подсказки упражнений — sticky снизу (всегда в зоне пальца/взгляда при длинных заданиях; учесть SlotChoiceSheet / mobile bottom bar) | идея L18 FillTextSlots/MatchPair; variants | open |
| UX-AUTH | Регистрация/вход: email+пароль, VK ID, Яндекс ID (без телефона в MVP). **После всех уроков и EX-REFACTOR.** | `docs/accounts-guide-project.md` | open |
| UX-PROGRESS | Сохранение прогресса (модуль/упражнение completed, last module); у авторизованного — **persist свободного ввода** (`ExerciseProgress.answers`: typed slots / CanvasDrawing) + restore; анонимный курс остаётся. **После всех уроков и EX-REFACTOR**, вместе с UX-AUTH. | `docs/accounts-guide-project.md` | open |
| UX-GUIDE | Гид: first-time overlay по `exercise_type` + мягкий nudge «продолжи урок» на сайте. **После всех уроков и EX-REFACTOR.** | `docs/accounts-guide-project.md` | open |
| UX-I18N | UI locale ru/fi для auth/гид/nudges/профиля (карельский chrome навбара — бренд). **После всех уроков и EX-REFACTOR.** | `docs/accounts-guide-project.md` | open |
| UX-TG | Telegram-гибрид (бот dig/карточки/deep-link + сайт для полного урока); UI ru/fi с карельским дублем ярлыков; тот же VPS; LLM «слово дня» позже с гейтом как в punzh-dict. Фаза 3 после UX-AUTH/PROGRESS; план бота — `telegram-bot-project.md` (создать при старте), стык — `docs/accounts-guide-project.md` | `telegram-bot-project.md` | open |

## Контент / упражнения

| ID | Задача | Источник | Статус |
|----|--------|----------|--------|
| CONTENT-LESSONS | Залиты **все** уроки учебника (L1–L25) | fill L25 | done |
| EX-1 | Добавить `title` в схему FillBlankText | `fill_blank_text_exercise.py` | done |
| EX-2 | Свободный ввод с проверкой нужной грамформы через словарь (`WordForm` + `GrammarForm`): ученик пишет свою лемму/фразу, система проверяет, что форма в нужном слоте (напр. part. sg.). Не сейчас — после стабилизации контента L13+. Данные в целом есть (парадигма s./a./pron./v. + dim/poss/comp search-only); дыры: нет форм у части лемм (MORPH-1/5), словосочетания (`pehmiedä pielušta`), API/схема упражнения (ожидаемый `GrammarForm.code` / POS), UX при нескольких допустимых леммах | идея L13 #5 (свободный партитив); `lexicon` WordForm | open |
| EX-3 | Печать письменных заданий для заполнения от руки: бланк с пропусками/линиями без ключей и UI-кнопок (print CSS / отдельный view). В первую очередь FillBlankText / FillBlankTable / FillBlank | идея UX; `docs/LESSON_EXERCISE_GUIDE.md` | open |
| EX-4 | Новый игровой тип: **выбор картинки(ок) + свободный ввод** (не MatchPair и не HTML-only). Кандидат — L18 #13 (18.12: сезон → midä panet piällä); картинки из банка 18.3 (`l18_02_*`). Сейчас модуль — FillBlankText `[N*:-]` без ключа; переделать после появления типа | идея L18 #13; `Pictures(color)` / uploads L18.3 | open |
| EX-5 | L20 #10 меню: после раскладки SortBuckets — **скачать PDF меню ресторана** («Kylläne karielane hirvi») из текущих корзин (вёрстка как бланк меню). Сейчас только confetti при пустом банке, без check | идея L20 #10 / 20.09; `SortBuckets` | open |
| EX-6 | Тип **Crossword**: классическая сетка + нумерованные starts, absolute input, side clues image\|text, check/confetti. Канон L20 #15 Šanarissikkö (pk=121 / mod 340) | план crossword; `CrosswordExercise` | done |
| EX-MOBILE | **Обязательная сверка мобильной версии** при приёмке модуля (и в большом регрессе EX-QA): узкая ширина + touch. В т.ч. **перенос строк**, где строка канонична (стихи, диалоги, метки с бейджем) — не ломать по словам/слогам; где важно — `white-space: nowrap` (гориз. scroll на мобилке ок). Триггер: L19 #24 Ongittajat / Kylän lapšet. | L19 #24; `docs/LESSON_HTML_STYLE_GUIDE.md` | open |
| EX-QA | **Ввод уроков закрыт** (CONTENT-LESSONS). Следующий шаг до EX-REFACTOR / UX-*: (1) автоматическая сверка консистентности оформления модулей (HTML-гайд, теги, маркеры Exercise, `ʼ`, widths, afterWord/`hr`, title vs HTML и т.п.); (2) затем большой ручной регресс — все модули подряд в UI **и на мобильной ширине** (см. EX-MOBILE: переносы строк, таблицы, sticky/bottom bar). | `docs/LESSON_*_GUIDE.md`, фикстура `lessons.json`, SPA | open |
| EX-REFACTOR | Заход рефакторинга **после EX-QA**, особенно упражнения: дубли в variants (check/normalize), общая фабрика/миксины, выравнивание JSON-схем и маркеров, устаревшие `fill_default`, docs (`LESSON_EXERCISE_GUIDE`). Перед UX-AUTH / прогрессом / гидом. | `exercises/variants/`, `ExerciseFabricComponent.vue`, `docs/LESSON_EXERCISE_GUIDE.md` | open |

## Лексикон / backend

| ID | Задача | Источник | Статус |
|----|--------|----------|--------|
| LX-1 | Вынести `Word.search_prepare` в сервисный слой | `lexicon/search.py` | done |
| LX-2 | Фильтровать ввод поиска по `KRL_ABC` | `lexicon/search.py` | done |

## Морфология словаря

**Фича закрыта (2026-11).** Scope ниже — всё `done`. Открытые `MORPH-1…9` / `COMPOUND-*` — не блокеры (контент / края v1), чинятся точечно; плейбук сложений: `app/lexicon/compound_split.md`.

| ID | Задача | Источник | Статус |
|----|--------|----------|--------|
| MORPH-CORE | Stem/WordForm для `s.`/`a.`/`pron.`/`v.`, поиск по формам, попап парадигмы, подсказки с чипами, `alt_spellings`, selection в уроках, фикстура на прод | `lexicon/*`, `api_v0`, client | done |
| MORPH-DIM | Продуктивные уменьшительные `s.` на `-ne` (поиск-цепочка; не в таблице парадигмы); skip при sibling `*ne` | `wordform_gen/diminutives`, `generate_diminutives` | done |
| MORPH-LABELS | Ярлыки глаголов `name_krl` по TERMINAT/учебнику (`prezensa`, `kondicionala`, `pričastija`/`aktiva`/`passiva`); фин. `myönteinen`/`kieltävä`, `1.yks.`/`1.mon.` оставлены | `rules_verbs*`, fixtures, `ParadigmPopup` | done |
| MORPH-POSS | Притяжательные `-ni`/`-š` (+ `-zeni`/`-zeš`) для поиска; не в таблице парадигмы; ярлыки `omistuš` / `pieniskö` | `wordform_gen/possessives`, `generate_possessives`; прод ~5.5k | done |
| MORPH-10 | Dims + possessives в фикстуре + прод `loaddata` | `lexicon.json` | done |
| MORPH-STEM-AUDIT | Аудит основ `s./a./pron./v.`; оверрайды `rebo`/`čuppu`/`elätti`; `regen_lemma` | `lexicon/stem_audit` | done |
| MORPH-COMPOUND | Fallback поиска: слитное сложение → разрез по словарю (`form_clean`/`word_clean`), exact-first; meta `compound_parts` + UI `A + B` | `compound_split.py`, `SearchViewList`, client | done |
| MORPH-COMP | Сравнительная `-mbi` для `a.` (search-only → база + `komparativa`); skip sibling/`hyvä`; не в таблице парадигмы | `wordform_gen/comparatives`, `generate_comparatives` | done |
| MORPH-GO | Вопросительная частица `-go` к любой форме знаменательного слова, включая уменьшительные и леммы без парадигмы (`adv.`/`num.`); не к служебным; search-only; ярлык `kyžymyš (-go) · …` | `wordform_gen/interrogatives`, `generate_interrogatives` | done |

Закрытый scope: импорт основ + генерация словоформ; exact search + `?letter=`; grouped suggestions; парадигма на карточке; lesson lookup (desktop tip / mobile bar); notranslate; `lexicon.json` loaddata (парадигма + dim + poss); search-only dim/poss; ярлыки глаголов; аудит основ + точечные фиксы слабых основ; **compound-split lookup** (учебник: `muamonkieli`, `eländäpaikka`; целая лемма не режется).

### Остаточные расхождения (контент / Dictorpus, вне scope фичи)

| ID | Тема | Детали | Статус |
|----|------|--------|--------|
| MORPH-1 | Пустой `orig` / нет основ | `Word` 6140 `hapan` (`a.`), 6141 `ryndäh\|ät` — `orig` пуст, Stem/WordForm = 0. Дозаполнить статьи, потом `import_stems` (+ gen). | open |
| MORPH-2 | Dictorpus `käzi` | dialect=47: `käzilöidä` помечена и как абессив мн., и как партитив мн. У нас абессив `käzittä` / `käzilöittä` — верно; баг разметки ВепКар. | open |
| MORPH-3 | Dictorpus `uni` | комитатив `uniloineh` (-neh) рядом с `-nke`. Grammatika → только `-nke` (`unenke`, `uninke`/`uniloinke`). | open |
| MORPH-4 | pl. tantum `vuattiet` | есть `/`-альты и косвенные мн.; `nom_pl=vuattiet` (лемма) в WordForm не пишется. Решить: всегда класть лемму в nom для `pl`. | open |
| MORPH-5 | `a.` без шаблона основ | `Word` 4179 `kogo` — в `orig` есть `<i>a.</i>`, но нет `<code>…</code>`; Stem/WordForm = 0 (несклоняемое / дефект статьи). | open |
| MORPH-6 | Апостроф мягкости | Канон хранения U+02BC `ʼ`; поиск снимает все варианты (`lexicon.ortho`, `normalize_soft_signs`). Dictorpus/учебник могут давать U+2019 — при сверке нормализовать. | done |
| MORPH-7 | Конд. `zin`/`sin` | Dictorpus иногда даёт пару `…zin`/`…sin` (и `zit`/`sit`); Grammatika — только `z`. Пример: `levittiäčie`. | open |
| MORPH-8 | `pron.` несклоняемые | `jogo`, `kudami`, `molen`, `moneš` — в глоссе Novak без gen/part, в тексте не склоняются. Пишем только `nom_sg`. | done |
| MORPH-NEG | Отрицательный глагол `ei` | Готовая парадигма (pres + imp); `import_negation_verb`; слоты `ind_pres_*_pos` / `imp_*_pos`. | done |
| MORPH-9 | `mi`/`nimi` помета `pl.` в orig | Код: override в `build_stems` (done). Осталось поправить HTML статей в словаре. | open |

### Сложения — края v1 (чинить по факту жалоб)

| ID | Тема | Детали | Статус |
|----|------|--------|--------|
| COMPOUND-1 | 3+ члена | `a+b+c` не режем рекурсивно; только один лучший бинарный разрез. | open |
| COMPOUND-2 | Дефис | `muamon-kieli` и т.п. не нормализуем отдельно от слитного. | open |
| COMPOUND-3 | Дубли части | Несколько `Word` на одну поверхность (напр. `paikka`) → несколько карточек; дедуп только по `id`. | open |
| COMPOUND-4 | Ложный разрез | Тюнинг: `MIN_PART_LEN`, `score_split` (+голова / `-n`); сначала тест в `test_compound_split.py`. См. `compound_split.md`. | open |
| COMPOUND-5 | Suggestions | Prefix-suggestions без compound-fallback (только exact search / lesson lookup). | open |

## Документация / DX

| ID | Задача | Источник | Статус |
|----|--------|----------|--------|
| DX-1 | Описать setup client (dev и prod) в `client/README.md` | `client/README.md` | done |
| DX-2 | Указать лицензию в корневом README | `README.md` | open |
| DX-3 | Удалить legacy: `fixutres.sh`, `letencrypypt.sh`, `docker-compose-prod.yml` | ревизия 2026-11 | done |
| DX-4 | Миграция на `GrammarForm.Category.DIMINUTIVE` (choices; схемы нет, Django ругается при migrate) | `grammar_form.py`, `0031_grammarform_category_choices` | done |
| DX-5 | WIP ASR в `.gitignore`: `asr_bench/`, `export_asr_gold`/`run_asr_bench`, `requirements-asr-bench.txt`, `voice-input-project.md` — локально сохраняем до решения по голосовому вводу | voice input | open |

## Техдолг (зафиксировано при обзоре, не из TODO)

| ID | Задача | Примечание | Статус |
|----|--------|------------|--------|
| TD-1 | Вынести `SECRET_KEY` / `DEBUG` в env для prod | `app/krl/settings.py` | done |
| TD-2 | В `exercises/__init__.py` в `__all__` указан `ExerciseSchema`, но не импортирован | мелочь | done |
| TD-3 | Свойство `Module.exercise` рекурсивно обращается к себе через `hasattr` | удалён мёртвый property | done |
| TD-4 | Заменить `django-ckeditor` (CKEditor 4 EOL) на `django-ckeditor-5` | `django-ckeditor-5`; Insert Badge JS; upload `/ckeditor5/`; storage `media/uploads/` | done |

---

## Как вести

1. Новые идеи — добавлять строкой в таблицы выше с уникальным ID.
2. После реализации — `open` → `done` и ссылка на PR/коммит по желанию.
3. Правила для агентов: `.cursor/rules/`, подробности: `docs/AGENT_KNOWLEDGE.md`.
