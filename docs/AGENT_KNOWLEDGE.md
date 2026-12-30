# База знаний для агентов — Miun harpaukšet karielan kieleh

Краткий справочник по проекту. Правила Cursor в `.cursor/rules/` подхватывают сжатые версии автоматически.

## 1. Назначение

Цифровая версия учебника тверского карельского (угрожаемый язык). Функции:

- словарь (прямой / обратный поиск, карточки, словоформы/парадигма, озвучка);
- уроки с модулями (HTML + аудио + упражнения + грамматический комментарий);
- грамматические таблицы.

## 2. Карта каталогов

```
miun-harpaukset/
├── app/                      # Django
│   ├── krl/                  # settings, urls, wsgi
│   ├── lexicon/              # модели словаря
│   ├── lessons/              # уроки, модули, упражнения, admin
│   │   ├── exercises/        # JSON Schema контракты типов
│   │   ├── models/
│   │   ├── admin/
│   │   └── fixtures/
│   ├── grammar/              # GrammarTable
│   ├── api_v0/               # REST API
│   └── requirements.txt
├── client/                   # Vue 3 SPA
│   └── src/
│       ├── components/
│       ├── services/
│       ├── router/
│       └── mixins/
├── services/                 # Docker + nginx
├── docker-compose.yml        # local dev
├── docker-compose.internal.yml  # prod-like
├── backlog.md
└── .cursor/rules/            # правила агентов
```

## 3. Модели предметной области

### Lessons

```
Lesson (number, title, slogan, description, is_enabled)
  └── Module (number, html_content, tags)
        ├── Exercise[] (exercise_type, data JSON, has_answers_check, order?)
        │     # Meta.ordering = order, id; при ≥2 Annanda на модуле — задавать order явно
        ├── GrammarComment? (OneToOne, html_content, lang, summary)
        └── LessonSpeech? (GenericFK: Lesson | Module)
```

Оформление модулей: HTML `docs/LESSON_HTML_STYLE_GUIDE.md`, задания `docs/LESSON_EXERCISE_GUIDE.md`. Все уроки учебника залиты (`backlog.md` → CONTENT-LESSONS).

`Module.html_content` может содержать плейсхолдер `[[widget:lesson_cover]]`.

### Lexicon

```
Word (word, word_clean, variant, additional, government, pos, speech, alias M2M)
  ├── Definition[] (lang: ru|fi, definition)
  ├── Stem[]          # основы из <code> в orig (+ pronouns)
  └── WordForm[]      # сгенерированные формы; alt_spellings — только поиск
GrammarForm           # слоты парадигмы (code, name_krl/ru, category)
Pos, Speech (медиа)
```

Алфавит: `ABCČDEFGHIJKLMNOPRSŠZŽTUVYÄÖ`. Нормализация: lower, `ü`→`y`, мягкий знак → снятие (`lexicon.ortho`, канон U+02BC).
`Word.government` — книжная помета управления послелогов/предлогов (`gen.`, `part.`, `trans. / ill. / adess.`), на карточке после бейджа POS. `additional` — отдельная спецификация вроде `Srašnoi (nedeli)`.

Поиск: `?query=` — exact лемма/форма/альт; при 0 hits — **compound-split** по словарю (`compound_parts` / `compound_of`, UI `A + B`); `?letter=` — алфавитная лента по лемме.  
Подсказки: префикс + чипы по веткам; уникальная точная форма → цепочка form→лемма (без compound-fallback).  
Оффлайн fill: `import_stems` / `import_pronouns` / `generate_wordforms` / `generate_diminutives` / `generate_possessives` / `generate_comparatives` → `dumpdata lexicon` → прод `loaddata` (без generate на сервере). Фикстура включает search-only `dim_*`/`poss_*`/`comp` (`MORPH-10` + `MORPH-COMP`).
`GrammarForm.category=diminutive|possessive|comparative` — только поиск/цепочки, не таблица парадигмы (`pieniskö` / `omistuš` / `komparativa`). Ярлыки глаголов — TERMINAT/учебник.  
Глаголы: III инф. с учебниковым `Ce→Co/Cö` (`tulomah`, `ravizomah`). Формы на `-huoh/-duoh/-tuoh` пока не генерируются. После `generate_wordforms --pos=v.` пересобрать `generate_interrogatives`. Словарные основы (`vardalo`) в поиск не индексируются.  
Сложения: `lexicon/compound_split.md`; края v1 — `backlog.md` → `COMPOUND-*`. Общее: `.cursor/rules/lexicon-morphology.mdc`, `backlog.md` → MORPH-*.

### Уроки → словарь (lookup)

| Устройство | Жест | UI |
|------------|------|-----|
| Desktop | выделение одного слова в `#lesson-frame` | floating tip «Šanakniiga» |
| Touch | короткий тап по слову (или выделение) | нижняя панель со словом + кнопка |

Компоненты: `WordSelectionLookup.vue` → `WordSearchPopupComponent` (в шапке урока). Упражнения и controls не перехватываются. На мобильных не полагаться на selection-tip рядом со словом — его перекрывает системное меню Copy/Select. FillBlankDict после верной проверки открывает тот же попап через кнопку-иконку словаря; FillFromLetters — кликом по карточке найденного слова (иконка словаря внутри карточки). Оба вызывают `openLessonDictionary` с леммой в поиске.

### Grammar

`GrammarTable(title, html_content, order, is_published)` — отдельно от комментариев в модулях.

## 4. REST API (`/api/v0/`)

| Метод | Путь | Назначение |
|-------|------|------------|
| GET | `/lessons/` | список уроков |
| GET | `/modules/` | модули |
| GET | `/modules/by-lesson/{id}/` | модули урока |
| GET | `/modules/{id}/content/` | полный контент модуля |
| GET | `/lexicon/search/` | поиск (`query` exact → compound fallback / `letter` browse) |
| GET | `/lexicon/reverse/` | обратный поиск |
| GET | `/lexicon/search-suggestions/` | подсказки |
| GET | `/lexicon/grouped-search-suggestions/` | подсказки + чипы форм |
| GET | `/lexicon/reverse-search-suggestions/` | подсказки reverse |
| GET | `/lexicon/word-card/{id}/` | карточка слова |
| GET | `/lexicon/word-card/{id}/paradigm/` | парадигма словоформ |
| GET | `/lexicon/pos/` | части речи |
| GET | `/grammar/`, `/grammar/{id}/` | таблицы |

API в основном **read-only**. Запись — через Django Admin.

## 5. Типы упражнений

| `exercise_type` | Backend schema | Vue component |
|-----------------|----------------|---------------|
| InteractiveHint | InteractiveHintExercise | InteractiveHintExerciseComponent |
| FillBlank | FillBlankExercise | FillBlankExerciseComponent |
| SyllableAssembly | SyllableAssemblyExercise | SyllableAssemblyExerciseComponent |
| FillBlankText | FillBlankTextExercise | FillBlankTextExerciseComponent |
| SentenceAssembly | SentenceAssemblySimpleExercise | SentenceAssemblyExerciseComponent |
| SentenceAssemblyPrefilled | SentenceAssemblyPrefilledExercise | SentenceAssemblyPrefilledComponent |
| MatchPair | MatchPairExercise | MatchPairExerciseComponent |
| MatchPairMultiple | MatchPairMultipleExercise | MatchPairMultiplyExerciseComponent |
| FillBlankTable | FillBlankTableExercise | FillBlankTableExerciseComponent |
| FillBlankTableSlots | FillBlankTableSlotsExercise | FillBlankTableSlotsExerciseComponent |
| MatchPairSentenceSlot | MatchPairSlotsExercise | MatchPairSentenceSlotExerciseComponent |
| FillGapWithChoice | FillGapWithChoiceExercise | FillGapWithChoiceExerciseComponent |
| FillTextSlots | FillTextSlotsExercise | FillTextSlotsExerciseComponent |
| FillWord | FillWordExercise | FillWordExerciseComponent |
| FillWordChain | FillWordChainExercise | FillWordChainExerciseComponent |
| FillBlankDict | FillBlankDictExercise | FillBlankDictExerciseComponent |
| FillFromLetters | FillFromLettersExercise | FillFromLettersExerciseComponent |
| CanvasDrawing | CanvasDrawingExercise | CanvasDrawingExerciseComponent |
| Crossword | CrosswordExercise | CrosswordExerciseComponent |
| FindErrorHint | FindErrorHintExercise | FindErrorHintExerciseComponent |
| SortBuckets | SortBucketsExercise | SortBucketsExerciseComponent |

Crossword: нумерованный канон L20/L21; вариант `"numbered": false` + `hints[]` — сетка без цифр, клик по клетке строки, картинки как несвязанные подсказки (L25 #10).
FillBlankDict: столбики / карточки; `"layout": "grid"` + `rows[]` — клетки, клик по строке открывает поле ввода, первая буква и длина, проверка по словарю (L25 #13/#14).
MatchPair `"layout": "rows"`: каждая пара на своей строке слева, банк ответов справа как у FillTextSlots (L25 #15). `\n` в `word`/`pair` сохраняет стихотворные строки. `"stack": true` ставит слот продолжения под началом (L25 #21).

Чеклист нового типа — в `.cursor/rules/exercises.mdc`.
Оформление контента / маркеры / каноны pk — `docs/LESSON_EXERCISE_GUIDE.md`, правило `.cursor/rules/lesson-exercises-guide.mdc`.
Ширина `[n*:…]` в Table/Text: клиент `(n+2)em` — не ставить `n` = len(ответ); широкие парадигмы — pk **99** / **107**.
Новые модули и занятия в отдельном пространстве оформлять по HTML- и Exercise-гайдам.

## 6. Frontend-маршруты

| Path | Компонент |
|------|-----------|
| `/` | HomeComponent |
| `/lexicon`, `/lexicon/:letter`, `/lexicon/search/:query`, `/lexicon/translate/:query` | LexiconComponent |
| `/lessons/:id?/:moduleId?` | LessonsComponent |
| `/grammar/:id` | GrammarTableDetail |
| `/authors`, `/books` | Authors / Books |
| `*` | NotFound |

## 7. Dev / Prod

**Стек:** Python 3.12, Django 5.2 LTS, PostgreSQL 16, Node 22, Vue 3.

**Local (`docker-compose.yml`):** nginx:80, django:8000, vue serve:8080, postgres, pgadmin:5050.

**Prod (`docker-compose.internal.yml` + host nginx на karielan-hub, user `krl`):** контейнеры `mhkk_web`, `mhkk_db`, build-only `mhkk_client`; статика → `/var/www/mhkk_client`. Деплой с локали: `../deploy.sh` → SSH `krl@karielan-hub` → `./upgrade.sh`. Passwordless sudo нет — SPA только через docker alpine (+ `chown` на `krl`); reload nginx для статики не нужен. Апгрейд PG major — dump/restore (§2.1).

Большой деплой уроков (фикстура + миграции): перед `reload_lessons_fixtures` снять дамп в `~/backups/`; после — проверить media по **HTTPS** (localhost HTTP `/media` может 404 из-за другого server block).

## 8. Админка

- Nested admin для Lesson → Module → Exercise / Speech / GrammarComment
- Exercise.data — JSONEditorWidget
- Module.html_content — CKEditor 5 (`django-ckeditor-5`; Insert Badge helper JS)
- Кнопки «+ Pagina» для привязки аудио

## 9. Соглашения при разработке

1. Сохранять существующие имена `exercise_type` и форму JSON.
2. HTTP-логику клиента держать в `services/`.
3. Карельский UI-текст и verbose_name не «русифицировать» без запроса.
4. Не коммитить секреты. `DEBUG` / `DJANGO_SECRET_KEY` — из env (compose); insecure fallback только при `DEBUG=True`.
5. Документация деплоя — на русском в `app/README.md`.
