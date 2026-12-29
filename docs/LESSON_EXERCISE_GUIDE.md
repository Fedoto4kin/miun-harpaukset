# Гайд по оформлению заданий (Annanda)

Практическое руководство по интерактивным упражнениям курса **«Miun harpaukšet karielan kieleh»**: как выбрать тип, собрать `Exercise.data`, связать с HTML-подводкой модуля и (при необходимости) добавить новый тип в код.

Составлено по аудиту объектов `lessons.exercise` в [`app/lessons/fixtures/lessons.json`](../app/lessons/fixtures/lessons.json) (уроки 1–25 залиты), схемам в [`app/lessons/exercises/`](../app/lessons/exercises/), Vue-фабрике и учебнику-источнику `Novak_Miun_harpaukset_v_petcat.pdf`. Гайд остаётся каноном оформления заданий для новых модулей и занятий.

Смежные документы:

- HTML подводок и тегов модулей — [`docs/LESSON_HTML_STYLE_GUIDE.md`](LESSON_HTML_STYLE_GUIDE.md)
- Короткий чеклист нового типа — [`.cursor/rules/exercises.mdc`](../.cursor/rules/exercises.mdc)
- Компактное правило для агента — [`.cursor/rules/lesson-exercises-guide.mdc`](../.cursor/rules/lesson-exercises-guide.mdc)

---

## 1. Архитектура

```
Lesson
  └── Module (Palane)
        ├── html_content     ← формулировка задания (CKEditor)
        ├── tags             ← write / task / listen / key / game / test
        ├── speeches[]       ← аудио → авто-тег listen
        └── exercises[]      ← Annanda: exercise_type + data + has_answers_check
              └── ExerciseFabricComponent → variants/*.vue
```

| Слой | Путь |
|---|---|
| Модель + enum | `app/lessons/models/exercise.py` |
| JSON Schema | `app/lessons/exercises/*.py` (`ExerciseSchema`) |
| Фабрика Vue | `client/src/components/lessons/exercises/ExerciseFabricComponent.vue` |
| API | `ExerciseSerializer`: `id`, `exercise_type`, `data`, `has_answers_check`, `order` |

**Инварианты:**

- Строка `exercise_type` совпадает на бэке (`ExerciseType.value`), в фикстуре и в `case` фабрики.
- Проверка ответов — **только на клиенте**; API отдаёт JSON as-is.
- Runtime-валидации `data` при save в admin **нет** (есть `schema.validate()` и тест `test_exercise_schemas.py` на `fill_default()`).
- Пустой `data` / `{}` при `pre_save` заполняется из `fill_default()`.

Показ: после HTML модуля рендерятся все `exercises` модуля (`ModuleContentComponent`). Порядок — поле **`Exercise.order`** (`null` по умолчанию), затем `id` (`Meta.ordering = ["order", "id"]`). Между блоками на модуле — `gap: 2rem`. На одном модуле может быть несколько Annanda (эталоны: L9 #2 → pk 40 `order=1` + 39 `order=2`; L14 #15 → pk 67/68). Если упражнений > 1 — **явно** проставляйте `order` (1, 2, …); иначе порядок уедет в порядок pk.

---

## 2. Роли: HTML, теги, JSON

| Что | Где | Зачем |
|---|---|---|
| Формулировка («Täyttä…», «Yhtyä…») | `Module.html_content` | Инструкция ученику; оформление — HTML-гайд (`1.25em` + `margin-left: 40px`) |
| Жанр блока | `Module.tags` | Иконки в UI: `write`, `task`, `listen`, `key`, `game`, `test` |
| Интерактив + ключ | `Exercise.data` | Пропуски, пары, слоты, поле филворда |
| Кнопка «проверить» / ключ | `has_answers_check` | См. §4; тег `key` ставится сигналом автоматически |

**Не всё задание из книги = Exercise.** ~26 модулей с тегами `task`/`write`/`game`/`test` **без** `Exercise` — свободный ответ, устно, «посмотри на картинку». Для таких достаточно HTML + тегов.

Типичные комбо на модулях с exercise:

| Комбо | Смысл |
|---|---|
| `write` + `listen` + `key` | Письменное с проверкой и аудио |
| `task` + `listen` + `key` | Задание/вопросы с проверкой |
| `test` + `listen` + `key` | Тест с выбором (`FillGapWithChoice`) |
| `game` | Игра (`FillWord`, `FillWordChain`, `InteractiveHint`, часть MatchPair) |
| `write` без `key` | Свободный ввод (`has_answers_check=False`) |

Теги `listen` и `key` в admin скрыты виджетом и **пересчитываются сигналами** (`app/lessons/signals.py`):

- `listen` — если у модуля есть `LessonSpeech`
- `key` — если есть хотя бы один `Exercise` с `has_answers_check=True`

Не проставляйте их вручную в фикстуре «наугад» — при следующем save через admin они перезапишутся. В dump/loaddata сигналы с `raw=True` пропускаются, поэтому в фикстуре теги уже сохранены как снимок.

---

## 3. Выбор типа по заданию из книги

Источник: учебник Новак. Сначала определите **педагогический жест**, потом тип:

| Задание в книге / методике | Тип | Частота в L1–14 |
|---|---|---:|
| Таблица парадигмы / мн.ч. / падежей с пропусками | **FillBlankTable** | 24+ |
| Таблица: слоты Ken? + reusable чип-банк + набор форм (ключ только на набор) | **FillBlankTableSlots** | 1 |
| Предложения / текст с пропусками | **FillBlankText** | 21 |
| Сопоставить пары (антонимы, перевод, «слово↔слово») | **MatchPair** | 7 |
| Вставить буквы/дифтонги в слово (ранние уроки) | **FillBlank** | 3 |
| Загадка / ответ по кнопке-подсказке | **InteractiveHint** | 3 |
| Собрать слово из слогов | **SyllableAssembly** | 2 |
| Тест: верно/неверно или выбор из вариантов | **FillGapWithChoice** | 2 |
| Сплошной текст + слоты (как MatchPair) + банк слов | **FillTextSlots** | 1 |
| Собрать предложение из групп слов | **SentenceAssembly** | 1 |
| То же, но часть слотов уже заполнена + пример | **SentenceAssemblyPrefilled** | 1 |
| Подставить имя/лексему в предложение-слот | **MatchPairSentenceSlot** | 1 |
| Один признак → несколько голов (или наоборот) | **MatchPairMultiple** | 1 |
| Филворд | **FillWord** | 1 |
| Цепочка букв: найти слова в одной строке (стыки могут пересекаться) | **FillWordChain** | 1 |
| Пропуски: слово проверяется по словарю, без закрытого ключа (столбики букв, карточки или сетка клеток) | **FillBlankDict** | 1 |
| Слова из заданных букв: закрытый список лемм, найденное слово — карточка | **FillFromLetters** | 0 |
| Рисование на фоне (циферблаты и т.п.) | **CanvasDrawing** | 1 |
| Рассортировать слова по корзинам (N→M, переменный счёт) | **SortBuckets** | 1 |
| Классический кроссворд (сетка + нумерованные слова + картинка/текст) | **Crossword** | 1 |
| Кроссворд без номеров: клик по строке, галерея картинок-подсказок | **Crossword** (`numbered: false`) | 0 |
| Таблица toži/valehuš (✓/✗) без Exercise | **HTML CSS-квиз** (L9.14, L14 #13) | — |
| Только обсуждение / свободный ответ / устно | HTML-only модуль | — |

Правила отбора:

1. **Таблица с ячейками** → `FillBlankTable`, даже если в книге это «список в две колонки».
2. **Связный текст / нумерованные предложения** → `FillBlankText` (набор) или **`FillTextSlots`** (слоты + банк, вид как MatchPair).
3. **Одна буква/слог внутри слова, без таблицы** (фонетика L1–2) → `FillBlank` (`[**:…]`, не `[n*:…]`).
4. **Выбор из готовых вариантов** (в т.ч. ✓/✗) → `FillGapWithChoice` (`[*n:…]`).
5. **Слова по категориям / корзинам** (переменное число на группу) → `SortBuckets`, не MatchPair.
6. Не изобретайте новый тип, пока задачу закрывает существующий. Новый тип — только если UI-поведение принципиально другое (см. §8).

---

## 4. `has_answers_check` и проверка на клиенте

| Значение | Когда |
|---|---|
| `true` (по умолчанию) | Есть ключ; тег `key` на модуле; confetti / кнопка проверки где поддерживается |
| `false` | Свободный ввод, банк слов снаружи, игра без «ключа» |

В фикстуре `False` у pk **13, 32, 33, 43, 56**.

Как Vue использует prop `hasCheck`:

| Тип | Поведение |
|---|---|
| FillBlankText, FillBlankTable, FillBlankTableSlots, FillGapWithChoice, FillTextSlots, SortBuckets, Crossword | Кнопка проверки через `v-if="hasCheck"` |
| FillBlank, SyllableAssembly | Live-проверка на вводе; кнопка не нужна |
| MatchPair*, SentenceAssembly* | Кнопка проверки всегда (prop почти не гейтит) |
| InteractiveHint | Ключ по клику (одна строка); проверки нет |
| FillWord | Слово засчитывается при нахождении; `hasCheck` нет |
| FillWordChain | Как FillWord, но одна цепочка; найденные буквы **не** фиксируются в поле; `hasCheck` нет |
| FillBlankDict | Кнопка проверки через `v-if="hasCheck"`; верно, если это словарная лемма допустимой части речи; при непустом префиксе слово должно с него начинаться; у `layout: grid` ещё нужна точная длина строки |
| FillFromLetters | Поле + знак проверки; верно, если нормализованный ввод есть в закрытом `words`; найденное слово — карточка, клик по ней открывает словарь; конфетти при `target` |
| CanvasDrawing | Свободное рисование; `hasCheck` не используется |
| Crossword | Live по слову при commit + кнопка проверки; confetti когда все entries верны |

Для свободных пропусков без ключа в Text/Table пишите `[N*:-]` и ставьте `has_answers_check=false`.

---

## 5. Шпаргалка маркеров

Три **разных** диалекта — не смешивать:

| Паттерн | Типы | Смысл |
|---|---|---|
| `[**:ANSWERS]` | **FillBlank** | Число `*` = ширина поля; ответы через `\|` |
| `[n*:ANSWERS{PREFILLED}]` | **FillBlankText**, **FillBlankTable**, **FillBlankTableSlots** | `n` → ширина `(n+2)em` (см. ниже); `{PREFILLED}` опционально |
| `[*n:ANSWERS]` | **FillGapWithChoice**, **FillTextSlots**, **FillBlankTableSlots** (слоты) | Звезда **перед** числом; в TableSlots свободные слоты — `[*n:-]` + reusable `variants` |
| `{TEXT}` | **FillBlankTable**, **FillBlankTableSlots** | Текст в span (не input) |
| `A\|B\|C` в `answers` | SentenceAssembly* | Разделитель слотов |
| `"row:col"` | FillWord `prefilledWords` | 1-based координаты ячеек |

Дополнительно:

- Альтернативные правильные ответы — **`|`**, не `/` (пример: `[**:ie|ua]`, `[*4:lehmiä|poččie|kanua]`).
- Мягкий знак в ключах и текстах — канон **U+02BC `ʼ`**. При проверке ввода (`FillBlankText` / `FillBlankTable` / `FillBlank` / `SyllableAssembly`) все варианты (`ʼ` `’` `ʹ` `'`) **игнорируются**: `alasʼtʼa` ≈ `alas't'a` ≈ `alasta` (`client/src/utils/exerciseAnswerNormalize.js`). В данных ключей пишите канон `ʼ`.
- **Ширина `[n*:…]` (Text/Table):** на клиенте `width = (n + 2) em` (`FillBlankTable` / `FillBlankText`). **Не** ставить `n` = числу букв ответа — поле раздувается, широкая таблица уезжает в горизонтальный скролл.
  - Компактный ориентир (парадигмы, ≥4 колонки форм): короткие формы **`4–5`**, `en`/`et`/`ei` + слово **`5–6`**, `emmä`/`että` + слово **`6–7`**. Канон: pk **99**, **107** (L19).
  - Prefill `{TEXT}` ширину считает сам (`len × 0.7 em`) — отдельно не задавать.
  - В Text / одиночных пропусках допустимо чуть шире; в широких Table — минимум.
- `[N*:-]` — пустой пропуск без ключа (~30 в фикстуре).

Семантика `{PREFILLED}` в Text/Table: в поле показывается значение из `{}`, а правильный ответ — то, что до `{…}`. Типичный сценарий «найди ошибку»: `[6*:on{olen}]` (показано `olen`, верно `on`). Обратный порядок в маркере — ошибка автора.

В **FillBlankText** ещё `{value|note}`: `note` — muted italic `(note)` рядом с полем (не в value). Пустой value: `[5*:ongen{|Min loi?}]` — вопрос из скобок книги как пометка (канон pk **109**, L19 #20 / 19.16). То же для `|kieldo`: `[3*:ei ollun{olla|kieldo}]` (pk **102**, L19 #10).

---

## 6. Карточки типов (схемы и каноны)

Канонические pk — эталоны для копирования при добавлении через Cursor. Полный реестр pk → урок/модуль — в §9.

### 6.1. FillBlankTable (24+)

**Когда:** падежные/числовые таблицы, «ед. ↔ мн.», колонки форм, парадигмы глагола (nygyne/endine × +/−).

```json
{
  "cols": 2,
  "rows": 6,
  "class": ["table-borderless"],
  "table": [
    [
      {"content": "vanhat kanat [7*:vanha kana]"},
      {"content": "puuhizet venehet [7*:puuhine veneh]"}
    ]
  ]
}
```

Парадигма (шапка `colspan`, образцы `{…}`, компактные `n`):

```json
{
  "cols": 5,
  "rows": 8,
  "class": ["text-center", "table-bordered"],
  "table": [
    [
      {"class": ["fw-bold", "align-middle"], "colspan": 5, "content": "<em>kerätä</em>"}
    ],
    [
      {"class": ["table-active"], "content": ""},
      {"class": ["table-info", "fw-bold"], "colspan": 2, "content": "nygyne aiga"},
      {"class": ["table-info", "fw-bold"], "colspan": 2, "content": "endine aiga"}
    ],
    [
      {"class": ["table-warning", "fw-bold"], "content": "mie"},
      {"content": "{keriän}"},
      {"content": "[5*:en keriä]"},
      {"content": "[4*:keräin]"},
      {"content": "[6*:en kerännyn]"}
    ]
  ]
}
```

- Канон (простая таблица): **pk=16** (mod 85, L5), **pk=15** (mod 84, L5).
- Канон (парадигма глагола, широкая): **pk=107** (mod 319, L19 #18 / 19.14); также pk **98**/**99** (L19 imperfekta).
- `rows` / `cols` = логическая ширина (с учётом `colspan`); `cols` у парадигмы = лицо + число колонок форм.
- `class` таблицы: для новых — **массив** `["text-center", "table-bordered"]` / `["table-borderless"]`.
- Ячейка: `{ "content", "class"?, "colspan"?, "rowspan"? }`. Шапка времени/леммы — `colspan` + `table-info`; лица — `table-warning`.
- Образцы из книги — `{форма}` (read-only span); пустые — `[n*:ключ]` с **компактным** `n` (§5: клиент делает `n+2` em). Не копировать длину строки в `n`.
- HTML в `content` допустим точечно (`<em>`, `<mark>`), без нужды не усложняйте.

### 6.1a. FillBlankTableSlots (1)

**Когда:** таблица падежных форм (набор) + колонка «кто» парковочными слотами; под таблицей чип-банк слов. Ключ: `[n*:ANSWERS…]` — по форме; слоты `[*n:-]` — только «заполнено» (какое животное — не важно). Чипы **не расходуются** — одно слово можно поставить в несколько слотов.

```json
{
  "cols": 4,
  "rows": 3,
  "class": ["table-bordered", "text-center"],
  "table": [
    [
      {"content": "<strong>Ken?</strong>"},
      {"content": "<strong>eläy</strong>"},
      {"content": "<strong>tulou</strong>"},
      {"content": "<strong>mänöy</strong>"}
    ],
    [
      {"content": "[*8:-]"},
      {"content": "[6*:muašša{mua}]"},
      {"content": "[6*:muašta{mua}]"},
      {"content": "[4*:muah{mua}]"}
    ]
  ],
  "variants": ["kondie", "čiili", "lindu"]
}
```

- Канон: **pk=84** (mod 264, L16 #10 / 16.08).
- UI: слот `pair-slot` + clear; клик слот → клик чип (чип остаётся в банке); набор форм с prefills; проверка только форм.
- Не путать с **FillBlankTable** (без банка) и **FillTextSlots** (one-shot consume в тексте).

### 6.2. FillBlankText (21)

**Когда:** предложения/абзацы с пропусками.

```json
{
  "texts": [
    {
      "text": [
        "Katti [6*:on] linnašša.",
        "Mie [6*:olen] karielane."
      ]
    }
  ]
}
```

- Канон: **pk=6** (mod 52, L3), **pk=29** (mod 132, L7).
- Опционально: `title` (HTML через `v-html`, класс `.exercise-title` — **шрифт body**, не `h1`–`h5`), `example` (строка с тем же маркером), `afterWord` (HTML под текстом).
- Текст вокруг пропусков тоже через `v-html` (как ячейки FillBlankTable): точечные `<em class="text-muted">…</em>`, `<i>`, `<strong>` и т.п.; маркеры `[n*:…]` не внутри тегов.
- Несколько блоков в `texts[]` — отдельные группы на экране.
- Элемент `text[]`: строка (целый ряд, как раньше) **или** объект `{ "content": "[n*:…]", "newLine": true }` — `newLine: true` явно начинает новый ряд; `{ex}` в prefills = пример (read-only) в том же ряду.
- check=false + `[N*:-]`: pk 13, 43, 56. Канон рядов с `newLine` / `{ex}`: **pk=66** (mod 229, L14).
- Два Annanda на одном модуле + `title` с `<mark>` на окончаниях: **pk=67/68** (mod 235, L14 #15; `order` 1/2).
- Ряд «[вопрос] слова [ответ]» без prefill/note рисуется парной строкой (канон pk **9**, `/lessons/3/55`). Пропуски с `{lemma|imperf.}` остаются обычным inline, даже если ряд начинается и кончается полем.

### 6.3. MatchPair (7)

**Когда:** однозначное сопоставление A↔B.

```json
{
  "title": "Taba",
  "questions": [
    {
      "pairs": [
        {"pair": "šyön", "word": "luzikalla", "example": true},
        {"pair": "abiekaš", "word": "veššelä"},
        {"pair": "laiska", "word": "ruadaja"}
      ]
    }
  ]
}
```

- Канон: **pk=54** (один `questions[0]` × много pairs), **pk=39** (с `title`); пример с `"example": true` — **pk=79** (L15.11).
- Опционально **`"example": true`**: слот предзаполнен верным `pair`, заблокирован (не очищается), ответ не в банке — как стрелка-пример в книге.
- Опционально **`"layout": "rows"`**: каждая пара на своей строке, выравнивание по левому краю; банк ответов справа, как у FillTextSlots (длинные половины пословиц; L25 #15). На узком экране банк по-прежнему в sheet.
- В `word` / `pair` допустим `\n`: при `layout: "rows"` половины стиха остаются на двух строках (кнопка, слот, банк, подсказка, мобильный sheet).
- Опционально **`"stack": true`**: слот продолжения стоит под началом, частушка читается сверху вниз. Канон: L25 #21.
- Предпочтительный стиль: **один** question-блок со многими `pairs`. Альтернатива в фикстуре — много questions по одному pair (pk 25, 44, 50); для новых не размножайте без причины.
- Проверка по **индексу** после shuffle UI: `pair` сопоставляется с `word` той же записи. Дубликаты `word` допустимы только если ключ однозначен по записи.
- Два exercise на модуле: 39 + 40 (разные `title`; `order` 2 и 1 — Ulgonägö первым). `title` тоже через `.exercise-title` (body-шрифт), не выносить те же ярлыки в `h5` HTML модуля.

### 6.4. FillBlank (3)

**Когда:** фонетика / вставка букв внутри слова (L1–2).

```json
[
  {
    "text": "ua, uo, iä, ie, yö:",
    "order": 1,
    "questions": [
      {"question": "l[**:iä]vä"},
      {"question": "n[**:ie|ua]gla"}
    ]
  }
]
```

- Канон: **pk=2**, **pk=1**.
- Корень JSON — **массив** блоков (не объект!).
- Маркер только `[**:…]` (звёздочки, без числа впереди).

### 6.5. SyllableAssembly (2)

```json
{
  "questions": [
    {"word": "omahine", "syllables": ["ne", "o", "hi", "ma"]}
  ]
}
```

- Канон: **pk=3**, **pk=5**.
- `syllables` — перемешанный набор; эталон — склейка в `word` (case-insensitive).

### 6.6. FillGapWithChoice (2)

**Когда:** тест с radio/checkbox (отдельные предложения).

```json
{
  "questions": [
    {
      "text": "Oksʼo Smirnova eläy [*4:Kozlovalla].",
      "type": "radio",
      "variants": ["Kozlovalla", "Mikulʼnʼalla", "Kagrapuussalla"]
    },
    {
      "text": "Smirnovat pijetäh [*4:lehmiä|poččie|kanua].",
      "type": "checkbox",
      "variants": ["lehmiä", "hevostʼa", "poččie", "kanua"]
    }
  ]
}
```

- Канон: **pk=22**, **pk=26** (✓/✗ через `&#10003;` / `&#10007;`).
- Маркер **`[*n:…]`** обязателен в `text`.
- Тег модуля обычно `test`.
- `"layout": "variants"` — без строки текста и пропуска: ученик выбирает слово среди кнопок `variants`. Канон данных: L25 #7 / pk **147** (упр. 5, «Ota poisʼ liiga šana»). В `text` остаётся только маркер с ключом, например `[*6:Šuomi]`. На L25 #7 вопросы с `"type": "checkbox"`: в ряду можно отметить несколько слов, проверка засчитывает точный набор из ключа.

### 6.6a. FillTextSlots (1)

**Когда:** сплошной текст книги с пропусками; слоты как у MatchPair (9/156); слова выбираются из банка (не набор).

```json
{
  "text": "Nouzi kova [*6:tuuli]. Kekšimättä [*8:pimeni]. …",
  "variants": ["tuuli", "pimeni", "vihmapilvi", "…"],
  "afterWord": "<p style=\"text-align: right;\"><em>Armaš šana -kniigašta</em></p>"
}
```

- Канон: **pk=65** (mod 227, L14 #7 / 14.05).
- Маркер **`[*n:ANSWERS]`** в одном `text` (как FillGapWithChoice).
- UI: слот `pair-slot bg-light` + clear; банк кнопок справа на десктопе; клик слот → клик слово. На узком экране банк и **ota poisʼ** (если слот заполнен) — в `SlotChoiceSheet`, иконка очистки у слота скрыта, как у MatchPair. Ширина слота держит ответ и подсказку целиком.
- `afterWord` — HTML между текстом и банком (источник).
- Не путать с **FillBlankText** (ввод) и **MatchPairSentenceSlot** (нумерованные строки).

### 6.7. SentenceAssembly (1)

```json
{
  "groups": [
    {"group": 1, "words": ["Mie", "Šie"]},
    {"group": 2, "words": ["pagizet", "elän"]},
    {"group": 3, "words": ["Tolmačušša.", "karielakši."]}
  ],
  "answers": [
    "Mie|elän|Tolmačušša.",
    "Šie|pagizet|karielakši."
  ],
  "template": {"count": 6, "slots": 3}
}
```

- Канон: **pk=8** (mod 54, L3).
- `template.slots` = число частей в каждой строке `answers`; `count` = сколько предложений собирает ученик.
- Все допустимые комбинации перечисляйте в `answers`.

### 6.8. SentenceAssemblyPrefilled (1)

Как SentenceAssembly, плюс:

```json
"template": {
  "count": 8,
  "slots": 4,
  "examples": [["Buabo", "on", "muamon ali tuaton", "muamo."]],
  "prefillers": [["Diedo", "on", "", ""]]
}
```

- Канон: **pk=19** (mod 93, L6).
- В `groups.words` допустим HTML (`buabo<b>n</b>`).
- `prefillers[i][j]` — фиксированный слот (`""` = заполняет ученик).

### 6.9. MatchPairSentenceSlot (1)

**Фактическая форма данных** (как в pk=31 и Vue-компоненте) — **не** совпадает с `fill_default`/схемой (схема ошибочно переиспользует MatchPair с `word`):

```json
{
  "variants": ["Nadʼo", "Sergo", "Onto", "…"],
  "questions": [
    {
      "pairs": [
        {
          "pair": "Onto",
          "sentence": "Hiän on Darʼun da Riigon vunukka, …"
        }
      ]
    }
  ]
}
```

- Канон: **pk=31** (mod 138, L7).
- `variants` — банк кнопок; `pair` — правильный ярлык для `sentence`.
- При добавлении копируйте **фикстуру/компонент**, не `fill_default()` схемы. Долг: выровнять schema под реальный JSON (см. §10).

### 6.10. MatchPairMultiple (1)

Как MatchPair, но `pair` может быть **строкой или массивом** (один `word` → несколько голов):

```json
{
  "questions": [
    {
      "pairs": [
        {"pair": "piä", "word": "kiherä"},
        {"pair": ["nenä", "tukka"], "word": "pitkä"}
      ]
    }
  ]
}
```

- Канон: **pk=35** (mod 149, L8).
- Выбранный вариант **не** исчезает из банка (можно использовать повторно).

### 6.11. FillWord (1)

```json
{
  "field": ["rdapitčolis", "arupzekakvk", "…"],
  "words": ["kulmat", "luomet", "…"],
  "prefilledWords": {
    "čolka": ["1:7", "1:8", "1:9", "2:8", "2:9"]
  }
}
```

- Канон: **pk=33** (mod 145, L8), обычно `has_answers_check=false`, тег `game`.
- `field` — строки одинаковой длины (буквы поля); координаты **1-based** `row:col`.
- `prefilledWords` опционален (уже «найденные» при старте).
- Найденные слова на широком экране справа от сетки; на узком — под филвордом, сетка занимает ширину контейнера.

### 6.11a. FillWordChain (1)

```json
{
  "chain": "puužiivattalvihmagielläzijärvikkunaittammiešuuristikanža",
  "words": ["puu", "žiivatta", "talvi"]
}
```

- Канон данных: L25 #3 / упр. 1 (цепочка + ключ Avuamet). `has_answers_check=true`, теги `task` + `key`.
- `chain` — одна строка букв; ученик выделяет непрерывный отрезок (в любую сторону, слово читается слева направо).
- Найденное слово попадает в список **под** цепочкой; клетки **не** остаются отмеченными — слова на стыках могут пересекаться.
- Цепочка всегда в одну строку: любой перенос ближе к середине рвёт хотя бы одно целевое слово. Если строка не влезает по ширине, поле прокручивается горизонтально.
- У поля есть свободные поля по краям и снизу (снизу больше, сверху меньше): за них можно зацепиться свайпом, не попадая в букву. На узком экране края с градиентом видны всегда, пока цепочку можно прокрутить в эту сторону; стрелки появляются, пока палец касается свободной зоны.
- На тачскрине свайп по пустому полю прокручивает цепочку. Буквы блокируют прокрутку: слово выбирается протягиванием по клеткам или двумя тапами (первая и последняя буква; повторный тап по первой снимает якорь). У края поля выделение само прокручивает цепочку.
- Не использовать для классической сетки — там `FillWord`.

### 6.11b. FillBlankDict (1)

Расклад `columns` (канон L25 упр. 2):

```json
{
  "layout": "columns",
  "columns": ["KARIELAZET", "RISTIKANŽAT"]
}
```

Расклад `cards` (картинка + поля; канон данных для L9 #3):

```json
{
  "layout": "cards",
  "pos": ["a."],
  "grid": 2,
  "cards": [
    {
      "image": "/media/uploads/2025/12/07/05_01.png",
      "blanks": ["", ""]
    }
  ]
}
```

- `has_answers_check=true`, тег `write`. `layout` можно не писать, если есть `columns`.
- `columns` — столбики первых букв; в каждом поле буква уже стоит, ученик дописывает слово.
- `cards[]` — карточка: опциональный `image`, `blanks` — префиксы полей. Пустая строка = пустое поле. `grid` — число карточек в ряд (по умолчанию 2).
- `pos` — опциональный список знаменательных частей речи; по умолчанию `s.` / `a.` / `v.` / `v. negat.` / `pron.` / `adv.` / `num.`.
- Закрытого ключа нет: по кнопке проверки клиент ищет введённую форму в `/lexicon/search/`. Верно, если это точная словарная лемма (`kukka`, не словоформа `kukalla`) и часть речи из `pos`. Если у поля есть префикс, слово должно с него начинаться. Служебные (`conj.` `partic.` `postp.` `prep.`) и междометия не засчитываются. Составной fallback поиска (`compound_of`) не засчитывается.
- Пока идёт словарная проверка, поля полупрозрачные и по центру блока полей крутится один спиннер на всё задание.
- После верного поля справа появляется кнопка с иконкой словаря (как в шапке урока): открывает попап с этим словом в поиске.
- Подсказки с готовым ответом нет: правильных слов много.
- Не использовать, если в книге один стабильный ответ на пропуск — там `FillBlankText` / `FillBlankTable`.
- Картинки задания держать в `cards[].image`, в HTML модуля оставлять только инструкцию.

Расклад `grid` (клетки; канон данных для L25 упр. 11):

```json
{
  "layout": "grid",
  "rows": ["K.", "K..", "K...", "K....", "K.....", "K......", "K.......", "K........", "K........."]
}
```

- `rows[]` — строки сетки: первая буква уже стоит, точки — пустые клетки. Длина строки = буквы префикса + число точек. Мягкий знак `ʼ` в длину не входит.
- UI: клетки как в книге, первая буква зафиксирована. Клик по строке открывает поле ввода, как у кроссворда; слово принимается, если начинается с этой буквы и совпадает с длиной строки.
- Проверка та же словарная, плюс слово должно совпасть с длиной строки. Если `pos` не задан, у сетки засчитывается любая словарная лемма, включая служебные: иначе строка из двух клеток на `K` не решается (`ka`).
- Столбики и карточки по-прежнему берут только знаменательные части речи.

### 6.11c. FillFromLetters (0)

Канон данных для L25 упр. 3 (закрытый ключ из словаря: все леммы, которые собираются из букв источника, любая часть речи):

```json
{
  "letters": "PRUAZNIEKKAVUATTIET",
  "target": 16,
  "words": [
    "a", "aitta", "aivin", "aiza", "akka", "ana", "aptekka", "arvata", "auttua",
    "avata", "avuan", "azie", "ei", "etiketta", "eu", "ezi", "i", "ikkuna",
    "itkie", "itku", "ka", "kaikin", "kaivua", "kakattua", "kana", "katata",
    "kate", "kateta", "kattua", "kautti", "kazi", "ken", "kettu", "kinku",
    "kirki", "kirpu", "kitkie", "kiuru", "kivi", "kiza", "kizata", "kravatti",
    "kuave", "kuin", "kuiva", "kuivata", "kukittua", "kukuta", "kun", "kuni",
    "kurie", "kurtka", "kuu", "naittua", "ne", "ni", "nu", "nua", "nuatti",
    "paikka", "paikkane", "painua", "pakkane", "pareta", "parnikka", "pattie",
    "perti", "pieni", "pii", "piirua", "pikkarane", "pikki", "pravnukka",
    "pruazniekka", "puara", "puata", "puine", "puu", "raipata", "raukka",
    "ravu", "razi", "reizi", "reuna", "riputtua", "rukka", "ruveta", "takka",
    "tarka", "tattari", "tavata", "tavu", "taza", "teatra", "tie", "tikku",
    "tipa", "tipakkazin", "tipane", "tipattua", "tirpua", "tiukkua", "tua",
    "tukka", "turki", "tuttava", "tuuva", "unettua", "uni", "unitaza", "uta",
    "vain", "vakka", "vara", "varane", "varata", "varianta", "veri", "vet",
    "vezi", "vierie", "viina", "virka", "viruta", "vuarna", "vuata", "vuate",
    "vuatteine", "vuattiet", "vunukka", "zakurie", "znuakku", "zvieri"
  ]
}
```

- `has_answers_check=false`, тег `write`: в книге у L25 упр. 3 только ручка, без Avuan. Проверка по закрытому списку всё равно работает. `letters` показывается в упражнении; в HTML модуля остаётся инструкция.
- `words` — закрытый список словарных лемм. Омонимы (`paikka`, `pakkane`, …) пишутся один раз. Служебные (`a`, `i`, `kun`, …) входят в ключ.
- `target` — сколько разных слов нужно найти, чтобы задание считалось выполненным. Для L25 упр. 3 это **16**. Ключ при этом остаётся полным списком допустимых лемм; после цели можно продолжать искать.
- Ученик вводит слово и жмёт проверку (или Enter). Верно, если нормализованный ввод совпадает с ключом (`ʼ` не мешает). Словоформа (`kukalla`) и слово с чужой буквой (`karielane`) не принимаются.
- Верное слово сначала всплывает анимацией, как в FillWord, затем становится карточкой. Клик по карточке (слово или иконка словаря) открывает попап шапки. Поле очищается и снова в фокусе. Повтор уже найденного слова снова показывает анимацию и подсвечивает карточку ~2 с.
- Буквы источника внутри одного слова нельзя тратить сверх запаса; для следующего слова запас снова полный.
- Когда найдено `target` разных слов, запускается конфетти. Справа от кнопки проверки — прогресс-бар; после цели он больше не заполняется.
- Не использовать для классического филворда (`FillWord`) и для пропусков с первой буквой (`FillBlankDict`).

### 6.12. InteractiveHint (3)

```json
{
  "questions": [
    {
      "text": "Kakši čikosʼtʼa reunakkeh eletäh, toine toista ei nähä.",
      "answer": "Šilmät",
      "hint_button": true
    }
  ]
}
```

- Канон: **pk=38** (mod 153, L8); также pk **61** (L12), **69** (L14 #17 / загадки); pk **74** (L15 #8 / падежные формы).
- Ключ по **клику** на кнопку (повторный клик скрывает); одновременно открыта одна строка. Автопроверки ввода нет.
- Опционально `"layout": "full"` — лемма слева, кнопка справа, ключ жёлтой полосой на всю строку (падежные парадигмы; pk=74). Без `layout` — оверлей поверх текста вопроса (загадки).
- Ключи загадок часто в разделе **Avuamet** в конце учебника, а не на странице упражнения.

### 6.13. CanvasDrawing (1)

```json
{
  "items": [
    {
      "image": "/media/uploads/2026/12/14/resized_01_4.png",
      "caption": "puoliyhekšän"
    }
  ]
}
```

- Канон: **pk=59** (mod 205, L12 #8), `has_answers_check=false`, тег `write`.
- Каждый item — canvas с фоном `image` и подписью `caption`; карандаш + очистка холста; проверки нет.

### 6.14. SortBuckets (1)

```json
{
  "buckets": [
    {"id": "kalat", "label": "Kalat"},
    {"id": "gribat", "label": "Gribat / šienet"},
    {"id": "marjat", "label": "Marjat"}
  ],
  "items": [
    {"text": "ahven", "bucket": "kalat"},
    {"text": "lisička", "bucket": "gribat"},
    {"text": "mussikka", "bucket": "marjat"}
  ],
  "afterWord": "<p>…</p>"
}
```

- Канон: **pk=106** (mod 318, L19 #16 / задание к 19.12).
- Чипы из банка кликом выбираются → клик по корзине кладёт; клик по чипу в корзине возвращает в банк.
- В каждой корзине **переменное** число слов (не N слотов × 1 слово).
- Не путать с **MatchPair** (1↔1, дублирует ярлыки корзин в банке).

### 6.15. Crossword (1)

```json
{
  "field": ["##....#...", "..."],
  "entries": [
    {
      "id": 1,
      "row": 2,
      "col": 0,
      "direction": "across",
      "answer": "pomidora",
      "clue": {
        "type": "image",
        "src": "/media/uploads/2026/12/17/l20_xw_01.png",
        "alt": "1"
      }
    },
    {
      "id": 5,
      "row": 0,
      "col": 4,
      "direction": "down",
      "answer": "diinʼa",
      "clue": { "type": "text", "text": "…" }
    }
  ]
}
```

- Канон: **pk=121** (mod 340, L20 #15 / Šanarissikkö); с предзаполнением — L21 #14/#15 (AŠTIET).
- `field[]` — строки одинаковой длины; `#` блок, `.` белая клетка (буквы только в `entries[].answer`).
- `entries[]`: `id` = номер на клетке; `row`/`col` 0-based старт; `direction` `across`|`down`; `answer` канон с `ʼ`; `clue.type` `image`|`text`.
- Опционально **`"prefilled": true`**: слово уже стоит в сетке (как серая вертикаль в книге), не кликается, не в rail, буквы серые; `clue` всё равно нужен схеме (можно короткий text).
- Клик по старту (или по миниатюре в боковой колонке) → подсветка слова + absolute input у стартовой клетки; при двух стартах в клетке — chooser →/↓.
- Длина слова = число клеток: буква + опциональный `ʼ` считаются одной клеткой.
- `has_answers_check=true` + теги `game` + `key`; боковая колонка на мобилке уходит под сетку. Сетка кроссворда стоит по центру левой колонки.

**Вариант без номеров** (L25 #10 / книга [8], сетка без цифр, картинки не привязаны к строкам):

```json
{
  "numbered": false,
  "hints": [
    {
      "type": "image",
      "src": "/media/uploads/2026/12/16/l18_02_17.png",
      "alt": "alazet"
    }
  ],
  "field": ["#####...#", "####....."],
  "entries": [
    {
      "id": 1,
      "row": 0,
      "col": 5,
      "direction": "across",
      "answer": "vyö"
    },
    {
      "id": 9,
      "row": 0,
      "col": 5,
      "direction": "down",
      "answer": "vuattiet",
      "prefilled": true
    }
  ]
}
```

- `"numbered": false`: цифры на клетках и в колонке не рисуются; `clue` у playable-entries не обязателен; `id` служебный.
- `"hints"` — галерея картинок/текста, **не** мапится на `entries`. Клик по картинке строку не выбирает.
- Клик по **любой** клетке горизонтали открывает ввод этой строки (не только стартовая клетка).
- Предзаполненная вертикаль (VUATTIET) — как AŠTIET в L21.
- Нумерованные кроссворды L20/L21 без этого флага не меняются.

---

## 7. Workflow: добавить задание через Cursor

Целевой сценарий — новые модули и занятия, плюс правки уже залитых уроков.

### 7.1. Контент (типовой путь)

1. **Найти/создать Module** в нужном уроке (`order`, теги жанра `write`/`task`/`game`/`test`).
2. **HTML-подводка** по [`LESSON_HTML_STYLE_GUIDE.md`](LESSON_HTML_STYLE_GUIDE.md):
   ```html
   <p style="margin-left: 40px;"><span style="font-size:1.25em;"><strong>Täyttä tyhjät.</strong></span></p>
   ```
   Банк слов, картинки, пример — в HTML; интерактив — в Exercise. Исключения: фон `CanvasDrawing` и картинки карточек `FillBlankDict` живут в `Exercise.data`.
3. **Выбрать тип** по §3; скопировать канон pk из §6 как скелет.
4. **Собрать `data`**: UTF-8, мягкий знак `ʼ`, альтернативы через `|`, корректные маркеры для типа.
5. **Добавить объект** `lessons.exercise` в фикстуру **или** создать через admin inline:
   - `module` = pk модуля
   - `exercise_type` = точная строка enum
   - `has_answers_check` = true/false по §4
   - `data` = JSON
6. Новый pk — следующий свободный (сейчас max **69**; pk 24 отсутствует — не переиспользовать без нужды).
7. Если на модуле ≥2 Exercise — заполнить `order` (1, 2, …).
8. Если есть аудио — `LessonSpeech` на модуль (тег `listen` появится при save).
9. Проверить в UI: `/lessons/{lessonId}/{moduleId}` — рендер, проверка, confetti, мобильная вёрстка.
10. При деплое контента: dump/loaddata `lessons` (как для HTML), не забыть теги после admin-save.

### 7.2. Чеклист автора (перед сдачей)

- [ ] Тип подходит к жесту из книги (§3)
- [ ] Маркеры из правильного диалекта (§5)
- [ ] `has_answers_check` согласован с наличием ключа и ожиданием тега `key`
- [ ] Мягкий знак `ʼ` (U+02BC)
- [ ] Для Table: `rows`/`cols` = реальные размеры; без рассинхрона
- [ ] Для Table/Text `[n*:…]`: компактный `n` (не = числу букв; учтён `n+2` em); широкие парадигмы — как pk 99/107
- [ ] Для SentenceAssembly*: все валидные предложения в `answers`
- [ ] Для MatchPairSentenceSlot: формат pk=31 (`variants` + `sentence`), не fill_default
- [ ] При ≥2 Exercise на модуле — явный `order`
- [ ] HTML-подводка не дублирует весь интерактив «вручную» inputs (исключения CSS-квиз: L9.14, L14 #13 — HTML-гайд §4.11)

### 7.3. Правка существующего

- Менять форму JSON существующего типа **без** миграции контента всех записей нельзя.
- Точечные правки ключей/опечаток в `data` — ок.
- Смена `exercise_type` у живого exercise — только вместе с полной пересборкой `data` под новую схему.

---

## 8. Workflow: добавить новый тип (разработка)

Когда UI нельзя выразить существующими типами:

1. Класс в `app/lessons/exercises/<name>_exercise.py` → `ExerciseSchema` (`schema`, `fill_default`).
2. Экспорт в `app/lessons/exercises/__init__.py`.
3. Значение в `ExerciseType` (`models/exercise.py`).
4. Маппинг в `Exercise.get_exercise_schema_instance`.
5. Vue-компонент в `client/src/components/lessons/exercises/variants/`.
6. `case` в `ExerciseFabricComponent.vue` (имя = `ExerciseType.value`).
7. Миграция `AlterField` на `exercise_type` choices.
8. Тест: `fill_default()` проходит `validate()` (`app/lessons/tests/test_exercise_schemas.py`).
9. Обновить этот гайд (§3, §6) и таблицу в `docs/AGENT_KNOWLEDGE.md`.

Props компонента: минимум `data`; если проверка опциональна — уважать `hasCheck`.

Краткий чеклист без прозы: [`.cursor/rules/exercises.mdc`](../.cursor/rules/exercises.mdc).

---

## 9. Реестр упражнений L1–14

| pk | type | check | L | mod | # | теги (снимок) |
|---:|------|:-----:|--:|----:|--:|------|
| 1 | FillBlank | ✓ | 1 | 20 | 6 | write+key |
| 2 | FillBlank | ✓ | 1 | 24 | 10 | write+key |
| 3 | SyllableAssembly | ✓ | 1 | 22 | 8 | write+key |
| 4 | FillBlank | ✓ | 2 | 39 | 10 | write+key |
| 5 | SyllableAssembly | ✓ | 2 | 41 | 12 | write+key |
| 6 | FillBlankText | ✓ | 3 | 52 | 10 | write+listen+key |
| 7 | FillBlankText | ✓ | 3 | 53 | 11 | task+listen+key |
| 8 | SentenceAssembly | ✓ | 3 | 54 | 12 | write+listen+key |
| 9 | FillBlankText | ✓ | 3 | 55 | 13 | write+listen+key |
| 10 | FillBlankText | ✓ | 4 | 71 | 12 | game+listen+key |
| 11 | MatchPair | ✓ | 5 | 72 | 2 | write+listen+key |
| 12 | FillBlankText | ✓ | 5 | 78 | 6 | task+listen+key |
| 13 | FillBlankText | ✗ | 5 | 75 | 5 | write |
| 14 | FillBlankTable | ✓ | 5 | 82 | 10 | write+listen+key |
| 15 | FillBlankTable | ✓ | 5 | 84 | 13 | write+listen+key |
| 16 | FillBlankTable | ✓ | 5 | 85 | 14 | write+listen+key |
| 17 | FillBlankTable | ✓ | 5 | 86 | 15 | task+listen+key |
| 18 | FillBlankText | ✓ | 5 | 87 | 16 | task+listen+key |
| 19 | SentenceAssemblyPrefilled | ✓ | 6 | 93 | 5 | write+listen+key |
| 20 | FillBlankTable | ✓ | 6 | 94 | 6 | write+listen+key |
| 21 | FillBlankTable | ✓ | 6 | 96 | 8 | write+listen+key |
| 22 | FillGapWithChoice | ✓ | 6 | 97 | 9 | listen+test+key |
| 23 | FillBlankTable | ✓ | 6 | 124 | 11 | task+listen+key |
| 25 | MatchPair | ✓ | 6 | 126 | 13 | game+listen+key |
| 26 | FillGapWithChoice | ✓ | 3 | 57 | 15 | listen+test+key |
| 27 | FillBlankText | ✓ | 7 | 129 | 3 | write+listen+key |
| 28 | FillBlankTable | ✓ | 7 | 131 | 5 | write+key |
| 29 | FillBlankText | ✓ | 7 | 132 | 6 | write+listen+key |
| 30 | FillBlankText | ✓ | 7 | 137 | 11 | task+listen+key |
| 31 | MatchPairSentenceSlot | ✓ | 7 | 138 | 12 | task+listen+key |
| 32 | FillBlankTable | ✗ | 7 | 140 | 14 | write |
| 33 | FillWord | ✗ | 8 | 145 | 4 | game |
| 34 | FillBlankTable | ✓ | 8 | 146 | 5 | write+listen+key |
| 35 | MatchPairMultiple | ✓ | 8 | 149 | 8 | task+listen+key |
| 36 | FillBlankTable | ✓ | 8 | 150 | 9 | task+listen+key |
| 37 | FillBlankTable | ✓ | 8 | 152 | 11 | write+listen+key |
| 38 | InteractiveHint | ✓ | 8 | 153 | 12 | game+listen+key |
| 39 | MatchPair | ✓ | 9 | 156 | 2 | task+listen+key |
| 40 | MatchPair | ✓ | 9 | 156 | 2 | task+listen+key |
| 41 | FillBlankTable | ✓ | 9 | 160 | 6 | task+listen+key |
| 42 | FillBlankText | ✓ | 9 | 161 | 7 | task+listen+key |
| 43 | FillBlankText | ✗ | 9 | 164 | 10 | task |
| 44 | MatchPair | ✓ | 9 | 166 | 12 | task+listen+key |
| 45 | FillBlankTable | ✓ | 10 | 175 | 6 | write+listen+key |
| 46 | FillBlankTable | ✓ | 10 | 176 | 7 | write+listen+key |
| 47 | FillBlankTable | ✓ | 10 | 177 | 8 | write+listen+key |
| 48 | FillBlankTable | ✓ | 11 | 186 | 4 | write+listen+key |
| 49 | FillBlankTable | ✓ | 11 | 188 | 6 | write+listen+key |
| 50 | MatchPair | ✓ | 11 | 190 | 8 | task+listen+key |
| 51 | FillBlankTable | ✓ | 11 | 191 | 9 | write+listen+key |
| 52 | FillBlankText | ✓ | 11 | 192 | 10 | write+listen+key |
| 53 | FillBlankText | ✓ | 11 | 193 | 11 | write+listen+key |
| 54 | MatchPair | ✓ | 11 | 194 | 12 | listen+key |
| 55 | FillBlankTable | ✓ | 11 | 196 | 14 | write+listen+key |
| 56 | FillBlankText | ✗ | 11 | 197 | 15 | write |
| 57 | FillBlankTable | ✓ | 12 | 201 | 4 | write+listen+key |
| 58 | FillBlankText | ✓ | 12 | 202 | 5 | write+listen+key |
| 59 | CanvasDrawing | ✗ | 12 | 205 | 8 | write |
| 60 | FillBlankText | ✓ | 12 | 206 | 9 | write+listen+key |
| 61 | InteractiveHint | ✓ | 12 | 210 | 13 | game+listen+key |
| 62 | FillBlankTable | ✓ | 13 | 214 | 4 | write+listen+key |
| 63 | FillBlankText | ✗ | 13 | 215 | 5 | write |
| 64 | FillBlankTable | ✓ | 13 | 216 | 6 | write+listen+key |
| 65 | FillTextSlots | ✓ | 14 | 227 | 7 | write+listen |
| 66 | FillBlankText | ✓ | 14 | 229 | 9 | write+key |
| 67 | FillBlankText | ✓ | 14 | 235 | 15 | write+listen+key (`order=1`) |
| 68 | FillBlankText | ✓ | 14 | 235 | 15 | write+listen+key (`order=2`) |
| 69 | InteractiveHint | ✓ | 14 | 237 | 17 | game+listen+key |

pk **24** в фикстуре отсутствует. У pk **39**/**40** (L9 #2) заданы `order` 2/1.

---

## 10. Известный долг и расхождения

Не блокеры для новых заданий, но учитывать:

1. **MatchPairSentenceSlot**: схема/`fill_default` = MatchPair (`word`), реальные данные и Vue = `variants` + `sentence`. Авторский источник истины — pk=31 + компонент.
2. **FillBlankTable `class`**: схема `string`, в фикстуре часто `list` (и пустой `[]`). Vue принимает оба.
3. **`rows` ≠ `len(table)`** у части старых Table (pk 21, 28, 45, 48, 49, 57) — для новых выравнивать.
3a. **Ширина `[n*:…]` = числу букв** — частая ошибка автора: клиент рисует `(n+2)em`, таблица разъезжается. Новые — по §5 / pk 99·107.
4. **Нет runtime validate** в admin — опечатка в маркере всплывёт только в UI.
5. **HTML внутри JSON** (`afterWord`, ячейки, `<b>` в words) — допустимо точечно; не превращать Exercise в второй CKEditor.
6. **CSS-квиз в HTML** (не Exercise): L9.14 и L14 #13 (toži/valehuš) — см. HTML-гайд §4.11. Не плодить третий вариант без нужды.
7. **Проверка мягкого знака**: typed-answer типы снимают `ʼ’ʹ'` перед сравнением (см. `exerciseAnswerNormalize.js`); в ключах всё равно пишите канон `ʼ`.
8. **`Exercise.order`**: nullable; без значения среди «пустых» сортировка по `id`. Для новых мульти-Annanda всегда задавать явно.

---

## 11. Быстрый выбор маркера (памятка)

```
Внутри слова, буквы/дифтонги     → FillBlank          [**:ie|ua]
Предложение / текст              → FillBlankText      [6*:on] или [6*:on{olen}]
Ячейка таблицы                   → FillBlankTable     [n*:…] компактно (n+2 em!) / {span}
Парадигма nygyne/endine          → FillBlankTable     colspan + pk 107; n=4…7, не len(ответ)
Таблица: слоты + набор + чипы    → FillBlankTableSlots [*8:-] + [6*:muašša{mua}] + variants
Тест с вариантами                → FillGapWithChoice  [*4:Kozlovalla]
Сплошной текст + слоты + банк    → FillTextSlots      [*6:tuuli] + variants
Пары слово↔слово                 → MatchPair
Пары слово↔несколько             → MatchPairMultiple
Имя/лексема → предложение        → MatchPairSentenceSlot
Слоги → слово                    → SyllableAssembly
Слова → предложение              → SentenceAssembly[+Prefilled]
Филворд                          → FillWord
Цепочка букв (одна строка)       → FillWordChain
Словарная лемма без закрытого ключа → FillBlankDict
  сетка клеток, первая буква и длина → FillBlankDict (`layout: grid`)
Слова из заданных букв (закрытый список лемм) → FillFromLetters
Загадка с подсказкой             → InteractiveHint
Рисование на картинке-фоне       → CanvasDrawing
Слова → корзины (N→M)            → SortBuckets
Кроссворд (сетка + подсказки)    → Crossword
  без цифр, клик по строке        → Crossword (`numbered: false`, `hints`)
Устно / свободно                 → только HTML модуля
```
