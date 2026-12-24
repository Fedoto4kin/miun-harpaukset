# Гайд по оформлению HTML-текстов уроков

Практическое руководство по вёрстке полей `Module.html_content` и `GrammarComment.html_content` для курса **«Miun harpaukšet karielan kieleh»**.

Составлено по аудиту HTML в `app/lessons/fixtures/lessons.json` (уроки **1–14** заполнены; 15–25 — в основном обложки-заготовки; **35** грамматических комментариев) с учётом **CKEditor 5** и клиентского рендеринга Vue 3 + Bootstrap 5. Базовый аудит типографики — по L1–12; эталоны L13–14 добавлены в §4.11–4.14.

---

## 1. Архитектура хранения и показа

### Где живёт HTML

- **`Module.html_content`** (`app/lessons/models/module.py`) — основной учебный контент модуля (palane): заголовки, тексты, диалоги, словарные блоки, грамматические таблицы, пословицы, подводки к упражнениям.
- **`GrammarComment.html_content`** (`app/lessons/models/grammar_comment.py`) — сворачиваемый справочный комментарий на русском (`lang="ru"`), показывается под контентом и упражнениями модуля. Поле `summary` на фронтенде **не выводится** (`GrammarCommentSerializer` отдаёт только `id`, `html_content`, `lang`) — это служебная заметка для поиска и навигации в Django Admin.

### Как HTML рендерится на фронтенде

- Глобально подключён **Bootstrap 5** (`bootstrap/dist/css/bootstrap.min.css`) и проектные шрифты (`client/src/assets/css/fonts.css`, импортируется в `App.vue`):
  - `body` → `MHKKFont`
  - `h1..h6` → `MHKKFont-head` (поэтому `<h3>`/`<h4>` визуально отличаются от просто крупного `<strong><span style="font-size:1.25em;">`)
- **Таблицы CKEditor 5 (`<figure class="table">`)**: CKEditor 5 при сохранении оборачивает таблицу в `<figure class="table"><table>…</table></figure>` и переносит класс `table` на `<figure>`. Мост в `client/src/assets/css/content-tables.css` (и `app/static_src/css/ckeditor5_content.css` в админке) центрирует `figure.table` и прокидывает переменные Bootstrap (`--bs-table-bg` и др.) на вложенный `<table>`, поэтому классы `table-info` / `table-warning` / `table-active` работают одинаково и для старых `<table class="table">`, и для новых `<figure class="table"><table>`.
- **Модуль** (`client/src/components/lessons/ModuleContentComponent.vue`):
  - `html_content` вставляется через `v-html` внутрь `<div class="table-responsive">`, поэтому широкие таблицы получают горизонтальный скролл на узких экранах.
  - Если `html_content` содержит маркер `[[widget:lesson_cover]]`, `LessonsComponent.vue` полностью заменяет вывод компонентом `LessonCoverContentComponent.vue`, сбрасывая `exercises`, `tags` и `grammar_comment` и подставляя аудио самого урока (`lesson.speech`).
- **Грамматический комментарий** (`client/src/components/lessons/GrammarCommentsComponent.vue`):
  - Рендерится внутри сворачиваемой Bootstrap-карточки (`.comment-content`, `line-height: 1.6`, фон `#f8f9fa`).
  - Компонент уже задаёт scoped-стили для `h1..h4`, `ul`/`ol`, `li`, `table`/`th`/`td` (белый фон, серый `th`, границы `#dee2e6`, `padding: 0.75rem`), `blockquote` и `code` — дублировать их инлайновыми стилями не нужно.
- **Словарный lookup в тексте урока** (`client/src/components/lessons/WordSelectionLookup.vue`):
  - На десктопе срабатывает по выделению слова, на touch-устройствах — по короткому тапу внутри `#lesson-frame` (кроме `a, button, input, textarea, select, .modal, .exercise-container`).
  - **Критичное ограничение вёрстки**: на мобильных слово читается из **одного текстового DOM-узла** (`Node.TEXT_NODE`), а допустимые символы слова — `[\p{L}\p{N}ʼ'’-]`. Поэтому:
    - Не оставляйте мягкие переносы `&shy;` (`\u00AD`) из PDF — они разрывают слово для словаря.
    - Не разбивайте одно слово случайными пустыми тегами (`Smirn</span><span>ovin` в `L6.10`).
    - Инлайн-выделение части слова (`<u>`, `<mark>`, `<strong>` внутри формы, как `m<u>ua</u>ta` или `yhet<mark>tä</mark>`) допустимо только там, где это методически нужно (фонетика/окончания), с пониманием, что тап по такому слову на мобильном захватит только фрагмент.
    - Отделяйте бейдж от слова пробелом (`ajua <span class="badge ...">5</span>`), иначе слово и цифра сольются.

---

## 2. Общие правила типографики и символов

### Заголовки и размеры текста (модули)

В уроках 1–12 сложилась чёткая 4-уровневая шкала:

| Назначение | HTML-паттерн | Примеры |
|---|---|---|
| Тематический заголовок раздела (часто КАПСОМ) | `<h3 style="text-align: center;"><strong>...</strong></h3>` или без `<strong>` | `L1.2`, `L2.13`, `L3.2`, `L5.2`, `L8.3` |
| Заголовок текста, таблицы, карточки пословиц | `<h4 style="text-align: center;"><strong>...</strong></h4>` | `L3.5`, `L3.6`, `L4.3`, `L7.8`, `L7.15` |
| Инструкция / формулировка задания / подводка к упражнению | `<p style="margin-left: 40px;"><span style="font-size:1.25em;"><strong>...</strong></span></p>` | `L1.6`, `L3.10`, `L5.7`, `L11.7` |
| Основной читаемый текст (диалоги, рассказы, списки, таблицы слов) | `<span style="font-size:1.12em;">...</span>` | `L2.14`, `L3.3`, `L6.10`, `L7.8` |
| Крупный акцентный текст в карточке пословиц | `<p class="lead">...</p>` | `L7.15`, `L9.16`, `L10.14` |
| Компактная таблица парадигм / обычный абзац | базовый размер (`1em`, без обёртки `font-size`) | `L1.16`, `L3.6`, `L11.3` |

Рекомендации:
- Для заголовка задания над текстом или таблицей в центре используйте `<p style="text-align: center;"><span style="font-size:1.25em;"><strong>...</strong></span></p>`, для инструкции слева (особенно перед интерактивным упражнением) — `<p style="margin-left: 40px;"><span style="font-size:1.25em;"><strong>...</strong></span></p>`.
- Внутри одного модуля держите единый размер основного текста (`1.12em` для текстов/диалогов/списков или базовый `1em` для плотных таблиц), не смешивая без причины `1em` и `1.12em`.
- Не оставляйте пустые абзацы `<p>&nbsp;</p>` в конце модуля (в старых уроках они попали в 52 модуля как след CKEditor 4).

### Акценты и выделения

- `<strong>` — формулировки заданий, заголовки таблиц, местоимения в шапках, выделение окончаний/основ в таблицах (`<em>kučč<strong>uo</strong></em>`), разделитель вариантов `<strong>/</strong>` в этикетных формулах (`L2.13`). Не используйте вложенный `<strong><strong>...</strong></strong>` (встречается в `L8.11`).
- `<em>` — словоформы в парадигмах (`<em>ota-n</em>` в `L1.16`, `<em>Sergo</em>` в `L3.17`, `<em>kučč<strong>uo</strong></em>` в `L11.3`).
- `<u>` — точечное подчёркивание дифтонга или суффикса в фонетике и грамматике (`m<u>ua</u>ta` в `L1.11`, `kylä-<u>ššä</u>` в `L3.8`).
- `<mark>` — точечная подсветка изменяемого окончания в памятках и подводках (`yhet<mark>ttä</mark>`, `yhte<mark>h</mark>` в `L12.6`; L14 #15 — `<mark>-na</mark>` / `<mark>-nä</mark>`, `<mark>-kši</mark>`).
- **Бейдж-маркер** (тип спряжения, номер пункта):
  ```html
  <span style="white-space: nowrap;">ajua <span class="badge badge-secondary bg-secondary" style="font-size:0.7em;">5</span></span>
  ```
  Классы `badge badge-secondary bg-secondary` дублируют Bootstrap 4 и Bootstrap 5 (для совместимости с превью CKEditor 5 и клиентом). Обёртка `white-space: nowrap` не даёт бейджу оторваться от слова при переносе строки (`L11.7`).

### Карельская орфография, пунктуация и HTML-сущности

- **Символы алфавита**: в CKEditor 5 сохраняются как прямой UTF-8 (`ä`, `ö`, `š`, `č`, `ž`, `ʼ`), а в legacy-контенте CKEditor 4 встречаются HTML-сущности (`&auml;`, `&ouml;`, `&scaron;`, `&Scaron;`, `&rsquo;`). В новых модулях пишите напрямую в UTF-8.
- **Мягкий знак (палатализация)**:
  - Канон проекта (как в словаре `normalize_soft_signs`) — **U+02BC `ʼ`** (`Oksʼo`, `Tʼoma`, `familʼja`, `minʼnʼa`).
  - В модулях 1–12 встречаются оба варианта: `&rsquo;` (219 раз) и `ʼ` U+02BC (148 раз). `WordSelectionLookup` распознаёт `ʼ`, `'` и `’`, но для единообразия со словарём и поиском в новых текстах используйте **`ʼ` (U+02BC)**.
- **Тире и дефис**:
  - Реплики диалогов и пары «форма – форма» (`tuli – tuuli`, `istuo – istuočie`) — короткое тире **`–`** (`&ndash;`), не дефис `-`.
  - Дефис `-` — только для морфемной границы (`kylä-ššä`, `ota-n`) и дефисных написаний (`Tʼoma-poigane`, `olla-aziešana`).
- **Абзацный отступ в связных текстах**:
  - В уроках 6–7 (`L6.10`, `L7.8`) красная строка сделана через `&nbsp; &nbsp; `, а в уроке 10 (`L10.10`) — через `margin-left: 40px`. Предпочтительнее обычные абзацы `<p>` с единым отступом или `text-indent`, без цепочек `&nbsp;`.

---

## 3. Таблицы Bootstrap

В модулях уроков 1–12 использовано 86 таблиц — это главный инструмент как для парадигм, так и для многоколоночной вёрстки.

### Классы таблиц

| Класс | Назначение | Частота в L1–L12 |
|---|---|---|
| `table table-borderless` | Колоночная раскладка без сетки: диалоги, списки слов, стихи, шутки, «текст + картинка», памятки | 42 |
| `table table-bordered` | Грамматические парадигмы, алфавит, таблицы склонения/спряжения, схемы для пересказа (`tell`), сетка картинок | 29 |
| `table` | Простые таблицы с горизонтальными разделителями Bootstrap (часто вместе с `td.table-info`) | 10 |

Всегда указывайте базовый класс `table` вместе с модификатором (не `class="table-bordered"` в одиночку).

### Цветовая семантика ячеек и строк

В `CKEDITOR_5_CONFIGS["default"]["style"]["definitions"]` и `ckeditor5_content.css` зафиксированы три канонических цвета Bootstrap:

- **`table-info`** (голубой `#cff4fc`) — шапки столбцов и строк (`th`/`td`/`tr`), информационные рамки «Запомни» (`remember`), этикетные памятки (`L2.13`, `L3.2`), числительные (`L4.3`).
- **`table-warning`** (жёлтый `#fff3cd`) — акцентные колонки/ячейки: местоимения в парадигмах (`L3.6`), чередующиеся основы (`L5.9`, `L5.11`), опорная левая колонка в схемах `tell` (`L3.17`, `L4.9`).
- **`table-active`** (серый `rgba(0,0,0,.075)`) — пустая угловая ячейка на пересечении шапок строки и столбца (`L1.16`, `L10.4`).

### Выравнивание и ширины

- В грамматических таблицах ячейки обычно центрируются: `style="text-align: center; vertical-align: middle;"`.
- Для вертикальных заголовков групп строк (`Yksivartalozet`, `Kaksivartalozet` в `L11.3` и `GC L11.7`) используется:
  ```html
  <th class="table-info" rowspan="7" style="writing-mode: sideways-lr; text-align: center; vertical-align: middle; min-width: 30px;">Yksivartalozet</th>
  ```
- **Ширина таблиц**:
  - В старых уроках 12 разных ширин (`300px`, `400px`, `500px`, `600px`, `700px`, `800px`, `900px` и `70%`, `80%`, `90%`, `100%`) + устаревшие HTML4-атрибуты `align="center" border="0" cellpadding="1" cellspacing="1"`.
  - **Рекомендуемый стандарт для новых уроков**: не задавать HTML4-атрибуты (`border`, `cellpadding`, `cellspacing`, `align`). Использовать `mx-auto` для центрирования и адаптивную ширину:
    - компактная памятка / 1–2 колонки: `style="max-width: 500px;"` или `style="max-width: 600px;"`
    - широкая грамматическая таблица / 4+ колонок: `style="width: 100%;"` (при необходимости `max-width: 800px;`)
  - Избегать вложенных таблиц-обёрток (как `width: 900px` в `L10.4` или двойная таблица в `L2.13`) — они ломают мобильную адаптивность.

---

## 4. Шаблоны модулей по типам

Ниже — канонические шаблоны для новых уроков (очищенные от legacy-атрибутов CKEditor 4), сопоставленные с реальными эталонами из уроков 1–12.

### 4.1. Обложка урока (модуль № 1)

Эталоны: `L1.1`–`L25.1` (все 25 уроков). Теги не ставятся, упражнения и комментарий не добавляются.

```html
<p>[[widget:lesson_cover]]</p>
```

### 4.2. Подводка к интерактивному упражнению (`write`, `task`, `test`, `game`, `key`)

Эталоны: `L1.6`, `L3.10`–`L3.13`, `L5.2`, `L6.5`–`L6.9`, `L11.4`, `L12.4`.

```html
<p style="margin-left: 40px;"><span style="font-size:1.25em;"><strong>Täyvennä tabličča. Kirjuta šanat monikon nominativašša.</strong></span></p>
```

Если упражнение открывает новую тему, добавляется заголовок `<h3>` сверху (`L5.2`, `L8.11`):

```html
<h3 style="text-align: center;"><strong>MITYŠ?</strong></h3>

<p style="margin-left: 40px;"><span style="font-size:1.25em;"><strong>Löyvä vaštamielizet tunnuššanat</strong></span></p>
```

### 4.3. Списки слов, числительные, речевой этикет (`vocabulary`, `listen`)

Эталоны: `L2.13`, `L3.2`, `L4.3`, `L6.3`, `L7.4`.

```html
<h3 style="text-align: center;">PAGINAETIKETTA</h3>

<table class="table table-borderless mx-auto" style="max-width: 600px;">
  <tbody>
    <tr>
      <td class="table-info">
        <p><span style="font-size:1.12em;">– Kuin šilma kučutah?<br />
        – Milma kučutah Oksʼo.</span></p>
      </td>
      <td class="table-info">
        <p><span style="font-size:1.12em;">Kuin dielat? / Kuin aziet?<br />
        Passibo, hyvin.</span></p>
      </td>
    </tr>
  </tbody>
</table>
```

Для списков глаголов/слов с указанием типа спряжения или класса (`L11.7`):

```html
<p style="margin-left: 40px;"><span style="font-size:1.25em;"><strong>Luve da kiännä aziešanat.</strong></span></p>

<p style="font-size:1.12em;">
  <span style="white-space: nowrap;">ajua <span class="badge badge-secondary bg-secondary" style="font-size:0.7em;">5</span></span>,
  <span style="white-space: nowrap;">aštuo <span class="badge badge-secondary bg-secondary" style="font-size:0.7em;">1</span></span>,
  <span style="white-space: nowrap;">eččie <span class="badge badge-secondary bg-secondary" style="font-size:0.7em;">3</span></span>
</p>
```

### 4.4. Диалоги, стихи, шутки (`dialogue`, `smile`, `read`)

Эталоны: `L2.11`, `L2.14`, `L3.3`, `L6.14`, `L11.16`.

Несколько коротких диалогов или миниатюр раскладываются в 2 колонки через `table table-borderless`; разделитель отдельных фрагментов в одной ячейке — `***`.

```html
<p style="text-align: center;"><span style="font-size:1.25em;"><strong>Luve dialogat da luaji omat</strong></span></p>

<table class="table table-borderless mx-auto" style="max-width: 600px;">
  <tbody>
    <tr>
      <td><span style="font-size:1.12em;">– Terveh, Varvo!<br />
      – Terveh! Tule tervehenä!<br />
      – Passibo.</span></td>
      <td><span style="font-size:1.12em;">– Prostikkua milma, missä on pošta?<br />
      – Pošta on ka šielä.<br />
      – Passibo avunnašta.</span></td>
    </tr>
    <tr>
      <td colspan="2"><span style="font-size:1.12em;">– Jiägiä tervehenä!<br />
      – Nägiečemmä!</span></td>
    </tr>
  </tbody>
</table>
```

### 4.5. Связный текст для чтения (`read`)

Эталоны: `L6.10`, `L7.8`, `L10.10`.

```html
<h4 style="text-align: center;"><strong>Suadibapäivä</strong></h4>

<p><span style="font-size:1.12em;">Jyrrillä da Oksʼolla on suadibapäivä. Hiän perehellä on 10 vuotta...</span></p>

<p><span style="font-size:1.12em;">Oksʼon vanhembie kučutah Riigo da Darʼu...</span></p>
```

### 4.6. Грамматическая таблица (`grammar`)

Эталоны: `L1.16`, `L3.6`, `L5.9`, `L5.11`, `L11.3`.

```html
<h4 style="text-align: center;"><strong>Aziešanoin muuttuačenda</strong></h4>

<table class="table table-bordered mx-auto" style="max-width: 700px;">
  <tbody>
    <tr>
      <th class="table-info" colspan="4" style="text-align: center;">olla</th>
    </tr>
    <tr>
      <td class="table-warning" style="text-align: center;"><strong>mie</strong></td>
      <td style="text-align: center;">olen</td>
      <td style="text-align: center;">en ole</td>
      <td style="text-align: center;">olengo</td>
    </tr>
  </tbody>
</table>
```

Для матриц с угловой пустой ячейкой (`L1.16`, `L10.4`) используйте `td.table-active` в левом верхнем углу и `td.table-info` / `th.table-info` в шапках.

### 4.7. Памятка «Запомни» (`remember`)

Эталоны: `L1.5`, `L2.4`, `L2.9`, `L7.7`, `L12.6`.

Короткая рамка на голубом фоне (`table-info`):

```html
<table class="table table-borderless mx-auto" style="max-width: 500px;">
  <tbody>
    <tr>
      <td class="table-info" style="text-align: center;">
        <span style="font-size:1.25em;">tuli – tuuli<br />
        rida – riida<br />
        lukku – luukku</span>
      </td>
    </tr>
  </tbody>
</table>
```

При выделении изменяемых суффиксов в памятке допустим `<mark>` (`L12.6`):

```html
<p>10 minuuttua yhet<mark>tä</mark> (kahet<mark>ta</mark>, kolmat<mark>ta</mark>).</p>
```

### 4.8. Пословицы (`proverbs`)

Эталоны: `L7.15`, `L9.16`, `L10.14` (единый устоявшийся паттерн во всех 3 модулях).

```html
<p style="margin-left: 40px;"><span style="font-size:1.25em;"><strong>Oletgo yhtä mieldä?</strong></span></p>

<div class="card">
  <div class="card-header">
    <h4><span style="font-size:1.25em;"><strong>Šanapolvet</strong></span></h4>
  </div>
  <div class="card-body" style="background-color: #fff3cd;">
    <p class="lead">Ken ruaduo varajau, a kedä i ruado.</p>
    <p class="lead">Šielä on eluo, missä on neruo.</p>
  </div>
</div>
```

### 4.9. Схемы для рассказа (`tell`)

Эталоны: `L3.17`, `L4.9`, `L8.10`, `L10.13`.

Структура из 3 частей:
1. Инструкция (`margin-left: 40px`, `1.25em`, `<strong>`).
2. Образец рассказа (1 абзац `1.12em` обычным текстом).
3. Таблица `table table-bordered` (`width: 100%`) с опорными полями в левом столбце (`table-warning` или `table-info`) и данными персонажей курсивом `<em>`.

### 4.10. Иллюстрации

Эталоны: `L4.7`, `L5.7`, `L6.10`, `L7.9`, `L12.7`.

- Загрузка изображений идёт через CKEditor 5 в `/media/uploads/YYYY/MM/DD/...` (`app/krl/ckeditor5_storage.py`).
- **Текст + иллюстрация рядом**: 2-колоночная `table table-borderless` (`L5.7`) либо обтекание `float: right` / `float: left` в начале абзаца (`L6.10`, `L7.9`).
- **Галерея / сетка картинок с подписями**: `table table-borderless` или `table table-bordered`, по 2–3 ячейки в ряду, `text-align: center` (`L12.7`). Сетка картинок с проверяемыми полями под ними — карточки `FillBlankDict` (`L9.3`), картинки в `Exercise.data`.
- Добавляйте `class="img-fluid"` (или `max-width: 100%; height: auto;`) для крупных картинок (`500px–600px`), чтобы они не выходили за пределы экрана на смартфонах.
- Не оборачивайте `<img>` в `<strong>` (`L8.3`, `L8.11`) и без нужды в `<a href="...">` (`L7.12`).

### 4.11. CSS-квиз toži / valehuš (исключение, не Exercise)

Когда в книге таблица утверждений с выбором **toži / valehuš** (✓/✗) и штатный `FillGapWithChoice` даёт лишний UI — допустим **CSS-квиз в HTML модуля** (тег `test` + `listen` при аудио).

| Эталон | Модуль | Паттерн |
|---|---|---|
| L9.14 | `/lessons/9/168` | скрытые radio + sibling-селекторы, результат блоками |
| L14 #13 (14.10) | mod 233 | scoped-класс `.quiz-tf-1410`, таблица, radio только внизу строки; границы Bootstrap-like |

Правила для копии:
- Стили **scoped** своим классом-обёрткой (не глобальные `#optionA` без нужды).
- Не дублировать третий «изобретённый» квиз, если подходит один из эталонов.
- Верный выбранный пункт красится в `#2f9e44`: клиент по этому цвету запускает confetti, когда все группы radio отвечены верно.
- Остальной интерактив — через `Exercise` (`docs/LESSON_EXERCISE_GUIDE.md`).

### 4.12. Справочные «колёса» / схемы с подписями на картинке

Эталон: **L14 #8 (AIGA)** — год / неделя / день.

- Подписи **запекаются в PNG** (не HTML-оверлей поверх TIFF).
- Один модуль на одну тему, даже если в книге три разворота (`08_01`–`03`): сверху год, снизу неделя+день в `table-borderless`.
- `class="img-fluid"`, разумный `max-width` (год ~700px, боковые ~380–420px).
- Имена файлов в `Pictures/` **не** равны номеру упражнения — путь даёт человек или согласование в пересказе.

### 4.13. Устные списки + иллюстрация (две колонки)

Эталон: **L14 #12** (`Konža näin on?`) — слева фразы `1.12em`, справа crop сезонного круга.

```html
<table class="table table-borderless" style="width: 100%;">
  <tbody>
    <tr>
      <td style="vertical-align: top; width: 48%;">…фразы…</td>
      <td style="vertical-align: top; text-align: center;">
        <img class="img-fluid" src="/media/uploads/…/aiga_seasons_center.png" alt="…" />
      </td>
    </tr>
  </tbody>
</table>
```

Теги: обычно `task` + `listen`. Exercise не обязателен (устный ответ).

### 4.14. Primietat / памятки без карточки пословиц

Если в книге блок «Primietat» / обычная памятка **без** жанра пословиц — обычный текстовый модуль (`1.12em` или грамтаблица), **не** `.card` / `Šanapolvet` / `lead`. Карточка §4.8 — только при теге `proverbs`.

`GrammarComment` часто вешается на **тот же** модуль, что и связанный текст/задание (L14: адессив-эссив на модуле с вопросами; транслатив на Primietat).

---

## 5. Грамматические комментарии (`GrammarComment`)

В фикстуре **35** комментариев (`lang="ru"`; L1–14). Компонент `GrammarCommentsComponent.vue` рендерит их в сворачиваемой карточке с готовыми стилями для заголовков, списков и таблиц.

### Сложившиеся конвенции

1. **Термины и определения** — выделяются жирным:
   ```html
   <p><strong>Дифтонг</strong> – звукосочетание из двух разных гласных звуков, произносимых слитно.</p>
   ```
2. **Карельские примеры** — выделяются курсивом (`<em>`), а **русский перевод** — в кавычках после формы:
   ```html
   <p><em>käzi</em> ‘рука’ – <em>kazi</em> ‘кошка’, <em>šilmä</em> ‘глаз’ – <em>šilma</em> ‘тебя’.</p>
   ```
   В текстах L1–L6 преобладают лингвистические одинарные кавычки `‘...’` (`&lsquo;...&rsquo;`, 1110 раз), в L9–L12 — ёлочки `«...»` (64 раза). Внутри одного комментария держите один стиль (предпочтительно лингвистические `‘...’` — это стандарт учебника Новак).
3. **Разделы внутри длинного комментария**:
   - В старых комментариях (`L6.7`) заголовки сделаны через `<p><b>ЛИЧНЫЕ МЕСТОИМЕНИЯ</b></p>`, хотя `GrammarCommentsComponent.vue` уже стилизует `<h3>` и `<h4>` (`color: #2c3e50; margin-top: 1.5rem; margin-bottom: 1rem;`). Для новых комментариев используйте `<h4>`.
4. **Перечни значений падежей / правил** — `<ol>` или `<ul>`.
   - Для акцента на конкретном пункте в длинном списке использовался `<li class="bg-warning">` (`L4.4`, `L6.4`, `L6.8`, `L6.12`). В Bootstrap 5 `bg-warning` даёт яркий жёлтый фон; мягче смотрится `bg-warning-subtle` или `table-warning`.
5. **Таблицы внутри комментария** (`GC L11.7`):
   - `GrammarCommentsComponent.vue` сам оформляет `<table>`, `<th>`, `<td>`, но **не оборачивает** комментарий в `.table-responsive` (в отличие от `ModuleContentComponent.vue`). Поэтому широкие таблицы внутри комментария нужно оборачивать вручную: `<div class="table-responsive"><table class="table table-bordered">...</table></div>`.
6. **Поле `summary`** (для Django Admin):
   - Пишется кратко по-русски, через запятую перечисляет ключевые темы (в L1–L12 приняты маркеры вроде `📌 инессив` для падежей, `⚠️` для важных оговорок). Заполняйте его для всех новых комментариев (сейчас пусто у `L5.12` и `L7.5`).

### Что чистить при переносе комментариев из Word / PDF

- Убирать `style="margin-bottom:13px"` на `<p>` и `<li>` (попало в 165 `<p>` и 98 `<li>` из Word/CKEditor 4) — у Bootstrap и `.comment-content` уже есть нормальные отступы.
- Использовать семантические `<strong>` / `<em>` вместо `<b>` / `<i>` (в L1–L6 доминируют `<i>` — 2255 раз и `<b>` — 122 раза; CKEditor 5 по умолчанию генерирует `<strong>` и `<em>`).
- Вычищать артефакты копипаста: случайные номера страниц в тексте (например, `79` в `GC L6.7`: `2 л. мн. työ (tei-) 79 ‘вы’`) и пустые spacer-картинки (как 1×1 GIF в `GC L6.12`).
- Избегать ручных `<br />` в конце каждой строки абзаца (`GC L10.3`) — браузер переносит строки сам.

---

## 6. Памятка по работе в CKEditor 5 админки

Конфигурация редактора находится в `app/krl/settings.py` (`CKEDITOR_5_CONFIGS["default"]`), превью-стили — в `app/static_src/css/ckeditor5_content.css`, кнопка бейджа — в `app/static_src/js/ckeditor5_insert_badge.js` (`KrlCKEditor5Widget`).

### Делается штатными кнопками CKEditor 5

- **Заголовки**: выпадающий список `Heading` → `Heading 3` (`h3`), `Heading 4` (`h4`), `Heading 5` (`h5`), `Heading 6` (`h6`).
- **Начертания**: `Bold` (`<strong>`), `Italic` (`<i>` в CKEditor 5 / `<em>` в старых уроках — визуально идентичны), `Underline` (`<u>`).
- **Размеры шрифта**: `Font Size` → `0.5em`, `0.75em`, `1em`, `1.12em`, `1.25em`, `1.5em`, `1.75em`.
- **Отступ инструкции (`margin-left: 40px`)**: кнопка `Indent`.
- **Выравнивание**: `Alignment` (left / center / right).
- **Списки**: `Bulleted List`, `Numbered List`.
- **Стили из меню `Styles`** (превью работает прямо в редакторе):
  - `Badge` → `<span class="badge badge-secondary bg-secondary">`
  - `Table Cell Yellow` → `<td class="table-warning">`
  - `Table Cell Blue` → `<td class="table-info">`
  - `Table Cell Grey` → `<td class="table-active">`
- **Быстрая вставка бейджа**: кнопка **`Insert Badge`** над полем редактора (доступна в `ModuleForm` и `GrammarCommentInline`, вставляет `<span class="badge badge-secondary bg-secondary">1.</span>&nbsp;`).
- **Таблицы и картинки**: `Insert Table` (объединение ячеек, свойства ячейки) и `Insert Image` (загружает в `/media/uploads/`).

### Требует переключения в `Source` (`sourceEditing`)

`htmlSupport` в конфиге разрешает любые теги, классы и стили, поэтому ручной HTML сохраняется без затирания. Блоки `<style>` в визуальном режиме скрыты (CSS не должен отображаться текстом); править их через `Source`. Через `Source` добавляются:

- Классы самой таблицы Bootstrap: `class="table table-bordered"` или `class="table table-borderless"` + `mx-auto` и `max-width`.
- Обёртка `<div class="table-responsive">` для широкой таблицы внутри `GrammarComment`.
- Карточка пословиц: `<div class="card">`, `card-header`, `card-body`, `<p class="lead">`.
- Подсветка окончания `<mark>...</mark>`.
- Неразрывная связка слова с бейджем `<span style="white-space: nowrap;">...</span>` и мелкий размер бейджа `font-size:0.7em`.
- Вертикальный заголовок `writing-mode: sideways-lr`.
- Маркер обложки `<p>[[widget:lesson_cover]]</p>`.

---

## 7. Аудит расхождений в уроках 1–12 и стандарт для новых уроков

Таблица ключевых несогласованностей, обнаруженных в `app/lessons/fixtures/lessons.json` (из-за эволюции вёрстки и переезда с CKEditor 4 на CKEditor 5):

| Категория | Что найдено в уроках 1–12 | Единый стандарт для новых уроков (13–25) |
|---|---|---|
| Legacy-атрибуты таблиц | В 84 из 86 таблиц стоят `cellpadding="1" cellspacing="1"`, в 83 — `border="0"/"1"`, в 56 — `align="center"/"left"`; `L9.3` раньше держал сетку картинок таблицей без базового класса `table` (теперь карточки `FillBlankDict`; `L2.13` исправлен на проде; `L10.4` — осознанная вёрстка) | Классы Bootstrap (`table table-bordered` / `table table-borderless`) или штатный `<figure class="table">` из CKEditor 5, без HTML4-атрибутов |
| Ширины таблиц | 12 разных вариантов (`300px`..`900px` и `70%`..`100%`) | 3 пресета: `max-width: 500px` (памятки), `max-width: 600px` (диалоги/2 колонки), `width: 100%` (парадигмы и многоколоночные таблицы) |
| Мягкий знак | В модулях вперемешку `&rsquo;` (219) и `ʼ` U+02BC (148); в комментариях `&rsquo;` (1196) и `&#39;` (83), `ʼ` — 0 | Единообразно `ʼ` (U+02BC) во всех карельских формах |
| Мягкие переносы `&shy;` | `L6.10` (`Tytöš&shy;šyöššä`, `mu&shy;žik&shy;kua`) — ломает `WordSelectionLookup` | Запрещены; вычищать при копировании из PDF |
| Пустые хвосты `<p>&nbsp;</p>` | В 52 модулях в конце (до 3 подряд, напр. `L7.7`) | Удалять перед сохранением |
| Вложенные / лишние теги | `<strong><strong>` (`L8.11`), разорванный `Smirn</span><span>ovin` (`L6.10`), `<strong><img></strong>` (`L8.3`, `L8.11`) | Проверять через `Source` после правок |
| Размер текста в модулях | Иногда `1.12em` (`L6.10`, `L7.8`), иногда `1em` (`L8.14`, `L10.13`), иногда вообще без `span` (`L8.13`, `L10.10`, `L11.16`) | `1.25em` + `<strong>` для инструкции, `1.12em` для читаемого текста/диалогов/списков, базовый `1em` для плотных таблиц |
| `GrammarComment`: теги и отступы | В L1–L6 преобладают `<b>`/`<i>` и `style="margin-bottom:13px"` (263 раза), в L9–L12 — `<strong>`/`<em>` и чистые `<p>` | Только `<strong>`/`<em>`, `<h4>` для подзаголовков, без инлайнового `margin-bottom:13px` |
| `GrammarComment`: кавычки переводов | `‘...’` в L1–L6 (1110) vs `«...»` в L9–L12 (64) vs `'...'` в `L4.4`/`L6.8` | Единообразно `‘...’` для переводов значений |
| `GrammarComment`: артефакты | Номер страницы `79` в тексте (`GC L6.7`), 1×1 GIF (`GC L6.12`), ручные `<br />` по ширине строки (`GC L10.3`), пустые `summary` (`L5.12`, `L7.5`) | Вычитывать при вставке; всегда заполнять `summary` |
| Адаптивность картинок | Фиксированные `width: 600px; height: ...` без `max-width: 100%` (`L5.7`, `L7.9`, `L7.12`) | Добавлять `class="img-fluid"` или `max-width: 100%; height: auto;` |
