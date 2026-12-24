<template>
  <div
    class="crossword-exercise"
    :class="{ 'xw-is-mobile': isMobile }"
    ref="root"
  >
    <p v-if="data.title" class="exercise-title mb-3" v-html="data.title"></p>

    <div
      class="xw-layout"
      :class="{ 'xw-layout--hints': !isNumbered }"
    >
      <div class="xw-board-wrap" ref="boardWrap">
        <div class="table-responsive xw-grid-scroll" ref="gridScroll">
          <div
            class="xw-grid"
            :style="gridStyle"
            @click="onGridClick"
          >
            <div
              v-for="cell in flatCells"
              :key="cell.key"
              class="xw-cell"
              :class="cellClass(cell)"
              :data-row="cell.row"
              :data-col="cell.col"
              :ref="cell.isStart ? setStartRef(cell) : undefined"
            >
              <span v-if="isNumbered && cell.numbers.length" class="xw-num">
                {{ cell.numbers.join('/') }}
              </span>
              <span
                v-if="!cell.block"
                class="xw-letter"
                :class="letterClass(cell)"
              >{{ displayLetter(cell) }}</span>
            </div>
          </div>
        </div>

        <!-- Direction chooser: absolute on desktop, docked under grid on mobile -->
        <div
          v-if="directionChooser"
          class="xw-chooser"
          :class="{ 'xw-chooser--docked': isMobile }"
          :style="isMobile ? undefined : chooserStyle"
        >
          <button
            type="button"
            class="btn btn-sm btn-light border"
            @click="pickDirection('across')"
          >→</button>
          <button
            type="button"
            class="btn btn-sm btn-light border"
            @click="pickDirection('down')"
          >↓</button>
        </div>

        <!-- Input panel: floating beside word on desktop, full-width under grid on mobile -->
        <div
          v-if="activeEntry && !directionChooser"
          class="xw-popover"
          :class="{ 'xw-popover--docked': isMobile }"
          :style="isMobile ? undefined : popoverStyle"
        >
          <div v-if="isNumbered" class="xw-popover-num">{{ activeEntry.id }}</div>
          <div v-if="isNumbered && activeEntry.clue" class="xw-popover-clue">
            <img
              v-if="activeEntry.clue.type === 'image'"
              :src="activeEntry.clue.src"
              :alt="activeEntry.clue.alt || String(activeEntry.id)"
              class="xw-focus-img"
            />
            <div v-else class="xw-focus-text">{{ activeEntry.clue.text }}</div>
          </div>
          <div class="input-group">
            <input
              ref="answerInput"
              type="text"
              class="form-control xw-input"
              :class="{ 'is-invalid': hasConflict }"
              :value="draftAnswer"
              :maxlength="answerCellCount(activeEntry) * 2"
              autocomplete="off"
              autocorrect="off"
              spellcheck="false"
              @input="onDraftInput"
              @keydown.enter.prevent="commitActive"
              @keydown.escape.prevent="closeActive"
            />
            <button
              type="button"
              class="btn btn-outline-primary"
              title="Hyväksy"
              :disabled="hasConflict"
              @click="commitActive"
            >
              <font-awesome-icon :icon="['fas', 'check']" />
            </button>
          </div>
        </div>
      </div>

      <aside v-if="isNumbered" class="xw-rail" ref="rail">
        <div
          v-for="entry in sortedEntries"
          :key="entryKey(entry)"
          class="xw-rail-item"
          :class="{
            'xw-rail-active': isActive(entry),
            'xw-rail-done': !!solved[entryKey(entry)],
            'xw-rail-bad': results[entryKey(entry)] === false,
          }"
          @click="activateEntry(entry)"
        >
          <span class="xw-rail-id">{{ entry.id }}</span>
          <div class="xw-rail-clue">
            <img
              v-if="entry.clue && entry.clue.type === 'image'"
              :src="entry.clue.src"
              :alt="entry.clue.alt || String(entry.id)"
              class="xw-thumb"
            />
            <span v-else-if="entry.clue" class="xw-text-clue">{{ entry.clue.text }}</span>
          </div>
          <font-awesome-icon
            v-if="solved[entryKey(entry)]"
            class="xw-rail-ok text-success"
            :icon="['fas', 'check']"
          />
        </div>
      </aside>
      <aside v-else-if="hints.length" class="xw-hints">
        <div
          v-for="(hint, hintIndex) in hints"
          :key="'hint-' + hintIndex"
          class="xw-hint"
        >
          <img
            v-if="hint.type === 'image'"
            :src="hint.src"
            :alt="hint.alt || ''"
            class="xw-hint-img"
          />
          <span v-else class="xw-text-clue">{{ hint.text }}</span>
        </div>
      </aside>
    </div>

    <div v-if="data.afterWord" class="afterwords-section mt-3" v-html="data.afterWord"></div>

    <div class="d-flex justify-content-between mt-3">
      <div class="btn-group xw-special-chars">
        <SpecialCharsButtons @diacrt-click="handleDiacrtButtonClick" />
      </div>
      <div v-if="hasCheck" class="btn-group">
        <button
          class="btn btn-outline-primary"
          title="Kuotele otviettua"
          @click="checkAnswers"
        >
          <font-awesome-icon :icon="['fas', 'spell-check']" />
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import SpecialCharsButtons from '@/components/ui/SpecialCharsButtons.vue';
import { confettiMixin } from '@/mixins/confettiMixin.js';
import { answersMatch, normalizeExerciseAnswer } from '@/utils/exerciseAnswerNormalize.js';

const SOFT_SIGN_RE = /[\u02BC\u2019\u02B9']/;
const MOBILE_MQ = '(max-width: 700px)';
const CELL_PX_MIN = 14;
const CELL_PX_MAX = 30;

/** Split answer into grid cells: letter optionally followed by soft sign. */
function answerCells(answer) {
  const cells = [];
  const s = String(answer || '');
  for (let i = 0; i < s.length; i += 1) {
    const ch = s[i];
    if (SOFT_SIGN_RE.test(ch)) {
      if (cells.length) cells[cells.length - 1] += ch;
      continue;
    }
    if (i + 1 < s.length && SOFT_SIGN_RE.test(s[i + 1])) {
      cells.push(ch + s[i + 1]);
      i += 1;
    } else {
      cells.push(ch);
    }
  }
  return cells;
}

export default {
  name: 'CrosswordExercise',
  mixins: [confettiMixin],
  components: {
    SpecialCharsButtons,
  },
  props: {
    data: {
      type: Object,
      required: true,
    },
    hasCheck: {
      type: Boolean,
      default: true,
    },
  },
  data() {
    return {
      // entryKey -> filled answer string (canonical when solved)
      filled: {},
      // entryKey -> true when correct
      solved: {},
      // entryKey -> bool after check
      results: {},
      activeEntry: null,
      draftAnswer: '',
      directionChooser: null, // { row, col, entries, x, y }
      popoverPos: { top: 0, left: 0 },
      chooserPos: { top: 0, left: 0 },
      startEls: {},
      celebrated: false,
      showCheck: false,
      // previous fill while editing (restored on cancel, dropped on commit/clear)
      editBackup: null,
      isMobile: false,
      cellPx: 28,
      mediaQuery: null,
      resizeObserver: null,
    };
  },
  computed: {
    field() {
      return (this.data && this.data.field) || [];
    },
    rows() {
      return this.field.length;
    },
    cols() {
      return this.field[0] ? this.field[0].length : 0;
    },
    entries() {
      return (this.data && this.data.entries) || [];
    },
    isNumbered() {
      return this.data.numbered !== false;
    },
    hints() {
      return (this.data && this.data.hints) || [];
    },
    sortedEntries() {
      return this.entries
        .filter((e) => !e.prefilled)
        .slice()
        .sort((a, b) => a.id - b.id || a.direction.localeCompare(b.direction));
    },
    playableEntries() {
      return this.entries.filter((e) => !e.prefilled);
    },
    startsMap() {
      // "r:c" -> entries that start there
      const map = {};
      this.entries.forEach((e) => {
        const k = `${e.row}:${e.col}`;
        if (!map[k]) map[k] = [];
        map[k].push(e);
      });
      return map;
    },
    // Grid letters from filled words (active excluded while editing).
    // First writer wins — later words never silently overwrite a cell.
    committedPaint() {
      const skip = this.activeEntry ? this.entryKey(this.activeEntry) : null;
      return this.paintFilledLetters(skip);
    },
    committedLetters() {
      return this.committedPaint.letters;
    },
    draftLetters() {
      const letters = {};
      if (!this.activeEntry || !this.draftAnswer) return letters;
      const cells = this.cellsForEntry(this.activeEntry);
      const parts = answerCells(this.draftAnswer);
      for (let i = 0; i < cells.length && i < parts.length; i += 1) {
        const ck = `${cells[i].row}:${cells[i].col}`;
        letters[ck] = parts[i].replace(SOFT_SIGN_RE, '');
      }
      return letters;
    },
    // display: committed letters stay; draft only fills empty cells (or shows conflict)
    cellLetters() {
      const letters = { ...this.committedLetters };
      const others = this.committedLetters;
      Object.keys(this.draftLetters).forEach((ck) => {
        const draft = this.draftLetters[ck];
        const other = others[ck];
        if (!other) {
          letters[ck] = draft;
        } else if (
          normalizeExerciseAnswer(draft) !== normalizeExerciseAnswer(other)
        ) {
          // conflict: show typed letter in red over the crossing
          letters[ck] = draft;
        }
        // matching crossing letter: keep the one already on the grid
      });
      return letters;
    },
    // draft vs already-placed crossing letters (and any committed-vs-committed clashes)
    conflictCells() {
      const set = new Set(this.committedPaint.conflicts);
      const others = this.committedLetters;
      Object.keys(this.draftLetters).forEach((ck) => {
        const draft = this.draftLetters[ck];
        const other = others[ck];
        if (
          other
          && normalizeExerciseAnswer(draft) !== normalizeExerciseAnswer(other)
        ) {
          set.add(ck);
        }
      });
      return set;
    },
    hasConflict() {
      return this.conflictCells.size > 0;
    },
    // expected letter per white cell (from entries)
    expectedLetters() {
      const letters = {};
      this.entries.forEach((e) => {
        const cells = this.cellsForEntry(e);
        const parts = answerCells(e.answer || '');
        for (let i = 0; i < cells.length && i < parts.length; i += 1) {
          const ck = `${cells[i].row}:${cells[i].col}`;
          letters[ck] = parts[i].replace(SOFT_SIGN_RE, '');
        }
      });
      return letters;
    },
    activeCells() {
      if (!this.activeEntry) return new Set();
      return new Set(
        this.cellsForEntry(this.activeEntry).map((c) => `${c.row}:${c.col}`),
      );
    },
    flatCells() {
      const cells = [];
      const isWhite = (r, c) => {
        if (r < 0 || c < 0 || r >= this.rows || c >= this.cols) return false;
        const ch = (this.field[r] || '')[c];
        return ch != null && ch !== '#';
      };
      for (let r = 0; r < this.rows; r += 1) {
        const row = this.field[r] || '';
        for (let c = 0; c < this.cols; c += 1) {
          const ch = row[c] || '#';
          const block = ch === '#';
          const startKey = `${r}:${c}`;
          const starts = (this.startsMap[startKey] || []).filter((e) => !e.prefilled);
          const numbers = [...new Set(starts.map((e) => e.id))].sort((a, b) => a - b);
          const playable = this.playableEntriesAt(r, c);
          cells.push({
            key: startKey,
            row: r,
            col: c,
            block,
            numbers,
            isStart: numbers.length > 0,
            isPlayable: playable.length > 0,
            // single shared edges: always top+left; close right/bottom if no white neighbor
            edgeRight: !block && !isWhite(r, c + 1),
            edgeBottom: !block && !isWhite(r + 1, c),
          });
        }
      }
      return cells;
    },
    gridStyle() {
      const px = this.cellPx;
      return {
        gridTemplateColumns: `repeat(${this.cols}, ${px}px)`,
        '--xw-cell': `${px}px`,
        '--xw-letter-size': `${Math.max(10, Math.round(px * 0.55))}px`,
        '--xw-num-size': `${Math.max(7, Math.round(px * 0.32))}px`,
      };
    },
    popoverStyle() {
      if (this.isMobile) return {};
      const n = this.activeEntry ? this.answerCellCount(this.activeEntry) : 8;
      // ~0.75em per letter + padding + check button; min for short words / image
      const widthEm = Math.max(9.5, n * 0.85 + 3.2);
      return {
        top: `${this.popoverPos.top}px`,
        left: `${this.popoverPos.left}px`,
        width: `${widthEm}em`,
      };
    },
    chooserStyle() {
      return {
        top: `${this.chooserPos.top}px`,
        left: `${this.chooserPos.left}px`,
      };
    },
    allSolved() {
      const playable = this.playableEntries;
      return (
        playable.length > 0
        && playable.every((e) => this.solved[this.entryKey(e)])
      );
    },
    prefilledCells() {
      const set = new Set();
      this.entries.forEach((e) => {
        if (!e.prefilled) return;
        this.cellsForEntry(e).forEach((c) => set.add(`${c.row}:${c.col}`));
      });
      return set;
    },
  },
  watch: {
    data: {
      deep: true,
      handler() {
        this.resetState();
        this.$nextTick(() => this.updateCellSize());
      },
    },
    cols() {
      this.$nextTick(() => this.updateCellSize());
    },
    allSolved(done) {
      if (!done) {
        this.celebrated = false;
        return;
      }
      if (!this.celebrated) {
        this.celebrated = true;
        this.launchConfetti();
      }
    },
  },
  mounted() {
    document.addEventListener('click', this.onDocClick);
    this.mediaQuery = window.matchMedia(MOBILE_MQ);
    this.isMobile = this.mediaQuery.matches;
    if (this.mediaQuery.addEventListener) {
      this.mediaQuery.addEventListener('change', this.onMobileChange);
    } else if (this.mediaQuery.addListener) {
      this.mediaQuery.addListener(this.onMobileChange);
    }
    this.applyPrefills();
    this.$nextTick(() => {
      this.setupResizeObserver();
      this.updateCellSize();
    });
  },
  beforeUnmount() {
    document.removeEventListener('click', this.onDocClick);
    if (this.mediaQuery) {
      if (this.mediaQuery.removeEventListener) {
        this.mediaQuery.removeEventListener('change', this.onMobileChange);
      } else if (this.mediaQuery.removeListener) {
        this.mediaQuery.removeListener(this.onMobileChange);
      }
    }
    if (this.resizeObserver) {
      this.resizeObserver.disconnect();
      this.resizeObserver = null;
    }
  },
  methods: {
    onMobileChange(event) {
      this.isMobile = event.matches;
      this.$nextTick(() => {
        this.updateCellSize();
        if (this.activeEntry && !this.isMobile) {
          const el = this.startEls[`${this.activeEntry.row}:${this.activeEntry.col}`];
          this.placeFloatingUi(el);
        }
      });
    },
    setupResizeObserver() {
      if (typeof ResizeObserver === 'undefined') return;
      // Observe the scrollport (constrained width), not the max-content grid
      const el = this.$refs.gridScroll || this.$refs.boardWrap;
      if (!el) return;
      if (this.resizeObserver) this.resizeObserver.disconnect();
      this.resizeObserver = new ResizeObserver(() => {
        this.updateCellSize();
      });
      this.resizeObserver.observe(el);
    },
    updateCellSize() {
      if (!this.cols) return;
      const el = this.$refs.gridScroll || this.$refs.boardWrap;
      if (!el) return;
      // clientWidth of the scrollport stays within the lesson card
      const w = el.clientWidth;
      if (!w) return;
      const px = Math.floor(w / this.cols);
      this.cellPx = Math.min(CELL_PX_MAX, Math.max(CELL_PX_MIN, px));
    },
    scrollRailActiveIntoView() {
      if (!this.isMobile) return;
      const rail = this.$refs.rail;
      if (!rail) return;
      const active = rail.querySelector('.xw-rail-active');
      if (active && typeof active.scrollIntoView === 'function') {
        active.scrollIntoView({ inline: 'nearest', block: 'nearest' });
      }
    },
    entryKey(e) {
      return `${e.id}:${e.direction}`;
    },
    isActive(e) {
      return this.activeEntry && this.entryKey(this.activeEntry) === this.entryKey(e);
    },
    directionLabel(dir) {
      return dir === 'across' ? '→' : '↓';
    },
    playableEntriesAt(row, col) {
      return this.playableEntries.filter((entry) => (
        this.cellsForEntry(entry).some((cell) => cell.row === row && cell.col === col)
      ));
    },
    cellsForEntry(entry) {
      const cells = [];
      const len = answerCells(entry.answer || '').length;
      for (let i = 0; i < len; i += 1) {
        const row = entry.direction === 'down' ? entry.row + i : entry.row;
        const col = entry.direction === 'across' ? entry.col + i : entry.col;
        cells.push({ row, col });
      }
      return cells;
    },
    answerCellCount(entry) {
      return answerCells(entry.answer || '').length;
    },
    /**
     * Paint filled words onto the grid. First letter on a cell wins;
     * a later different letter is a conflict (not an overwrite).
     */
    paintFilledLetters(excludeKey) {
      const letters = {};
      const conflicts = new Set();
      this.entries.forEach((e) => {
        const key = this.entryKey(e);
        if (excludeKey && key === excludeKey) return;
        const ans = this.filled[key];
        if (!ans) return;
        const cells = this.cellsForEntry(e);
        const parts = answerCells(ans);
        for (let i = 0; i < cells.length && i < parts.length; i += 1) {
          const ck = `${cells[i].row}:${cells[i].col}`;
          const letter = parts[i].replace(SOFT_SIGN_RE, '');
          if (!letters[ck]) {
            letters[ck] = letter;
            continue;
          }
          if (normalizeExerciseAnswer(letters[ck]) !== normalizeExerciseAnswer(letter)) {
            conflicts.add(ck);
          }
        }
      });
      return { letters, conflicts };
    },
    clearEntryFill(key) {
      if (!this.filled[key] && this.solved[key] === undefined && this.results[key] === undefined) {
        return;
      }
      const nextFilled = { ...this.filled };
      const nextSolved = { ...this.solved };
      const nextResults = { ...this.results };
      delete nextFilled[key];
      delete nextSolved[key];
      delete nextResults[key];
      this.filled = nextFilled;
      this.solved = nextSolved;
      this.results = nextResults;
    },
    stashEditBackup(entry) {
      const key = this.entryKey(entry);
      this.editBackup = {
        key,
        filled: this.filled[key] || null,
        solved: this.solved[key],
        results: this.results[key],
      };
      this.clearEntryFill(key);
    },
    restoreEditBackup() {
      if (!this.editBackup) return;
      const { key, filled, solved, results } = this.editBackup;
      this.editBackup = null;
      if (filled == null) return;
      this.filled = { ...this.filled, [key]: filled };
      if (solved !== undefined) this.solved = { ...this.solved, [key]: solved };
      if (results !== undefined) this.results = { ...this.results, [key]: results };
    },
    dropEditBackup() {
      this.editBackup = null;
    },
    displayLetter(cell) {
      if (cell.block) return '';
      return this.cellLetters[cell.key] || '';
    },
    cellCheckStatus(cell) {
      if (!this.showCheck || cell.block) return null;
      const got = this.cellLetters[cell.key];
      if (!got) return 'empty';
      const exp = this.expectedLetters[cell.key] || '';
      if (normalizeExerciseAnswer(got) === normalizeExerciseAnswer(exp)) return 'ok';
      return 'bad';
    },
    letterClass(cell) {
      const status = this.cellCheckStatus(cell);
      const conflict = this.conflictCells.has(cell.key);
      const given = this.prefilledCells.has(cell.key);
      return {
        'text-success': status === 'ok' && !conflict && !given,
        'text-danger': status === 'bad' || conflict,
        'xw-letter-given': given,
      };
    },
    cellClass(cell) {
      if (cell.block) return { 'xw-block': true };
      const ck = cell.key;
      const active = this.activeCells.has(ck);
      const status = this.cellCheckStatus(cell);
      const conflict = this.conflictCells.has(ck);
      const given = this.prefilledCells.has(ck);
      return {
        'xw-white': true,
        'xw-start': this.isNumbered && cell.isStart && status !== 'empty',
        'xw-playable': !this.isNumbered && cell.isPlayable,
        'xw-active': active && !status && !conflict,
        'xw-filled': !!this.cellLetters[ck],
        'xw-given': given,
        'xw-edge-right': cell.edgeRight,
        'xw-edge-bottom': cell.edgeBottom,
        'bg-danger-subtle': (status === 'empty' || conflict) && !given,
      };
    },
    setStartRef(cell) {
      return (el) => {
        if (el) this.startEls[cell.key] = el;
      };
    },
    resetState() {
      this.filled = {};
      this.solved = {};
      this.results = {};
      this.activeEntry = null;
      this.draftAnswer = '';
      this.directionChooser = null;
      this.celebrated = false;
      this.showCheck = false;
      this.editBackup = null;
      this.startEls = {};
      this.applyPrefills();
    },
    applyPrefills() {
      const filled = { ...this.filled };
      const solved = { ...this.solved };
      this.entries.forEach((e) => {
        if (!e.prefilled) return;
        const key = this.entryKey(e);
        filled[key] = e.answer;
        solved[key] = true;
      });
      this.filled = filled;
      this.solved = solved;
    },
    onGridClick(ev) {
      const cellEl = ev.target.closest('.xw-cell');
      if (!cellEl || cellEl.classList.contains('xw-block')) {
        this.closeActive();
        return;
      }
      const row = Number(cellEl.dataset.row);
      const col = Number(cellEl.dataset.col);
      const candidates = this.isNumbered
        ? (this.startsMap[`${row}:${col}`] || []).filter((e) => !e.prefilled)
        : this.playableEntriesAt(row, col);
      if (!candidates.length) {
        this.closeActive();
        return;
      }
      ev.stopPropagation();
      if (candidates.length === 1) {
        this.activateEntry(candidates[0], cellEl);
        return;
      }
      this.restoreEditBackup();
      this.directionChooser = { row, col, entries: candidates };
      this.activeEntry = null;
      this.draftAnswer = '';
      if (!this.isMobile) {
        const wrap = this.$refs.boardWrap;
        const wrapRect = wrap.getBoundingClientRect();
        const cellRect = cellEl.getBoundingClientRect();
        this.chooserPos = {
          top: cellRect.bottom - wrapRect.top + 4,
          left: cellRect.left - wrapRect.left,
        };
      }
    },
    pickDirection(dir) {
      if (!this.directionChooser) return;
      const entry = this.directionChooser.entries.find((e) => e.direction === dir);
      this.directionChooser = null;
      if (entry) {
        const el = this.startEls[`${entry.row}:${entry.col}`];
        this.activateEntry(entry, el);
      }
    },
    clearCheck() {
      this.showCheck = false;
      this.results = {};
    },
    activateEntry(entry, startEl) {
      if (!entry || entry.prefilled) return;
      this.directionChooser = null;
      this.clearCheck();
      const same = this.activeEntry
        && this.entryKey(this.activeEntry) === this.entryKey(entry);
      if (same) {
        this.$nextTick(() => {
          const el = startEl || this.startEls[`${entry.row}:${entry.col}`];
          this.placeFloatingUi(el);
          this.scrollRailActiveIntoView();
          if (this.$refs.answerInput) {
            this.$refs.answerInput.focus();
          }
        });
        return;
      }
      // Cancel previous unfinished edit first
      this.restoreEditBackup();
      this.activeEntry = entry;
      const key = this.entryKey(entry);
      // Own previous text only — do not inject crossing letters into the input
      const prevSurface = this.filled[key] || '';
      this.stashEditBackup(entry);
      this.draftAnswer = prevSurface;
      this.$nextTick(() => {
        const el = startEl || this.startEls[`${entry.row}:${entry.col}`];
        this.placeFloatingUi(el);
        this.scrollRailActiveIntoView();
        if (this.$refs.answerInput) {
          this.$refs.answerInput.focus();
          if (prevSurface) this.$refs.answerInput.select();
        }
      });
    },
    placeFloatingUi(cellEl) {
      // Mobile uses docked panel in document flow — no absolute coords
      if (this.isMobile) return;
      const wrap = this.$refs.boardWrap;
      if (!wrap || !cellEl || !this.activeEntry) {
        this.popoverPos = { top: 8, left: 8 };
        return;
      }
      const wrapRect = wrap.getBoundingClientRect();
      const cellRect = cellEl.getBoundingClientRect();
      const cellLeft = cellRect.left - wrapRect.left;
      const cellTop = cellRect.top - wrapRect.top;
      const cellW = cellRect.width;
      const cellH = cellRect.height;
      const n = this.answerCellCount(this.activeEntry);
      const across = this.activeEntry.direction === 'across';
      // Bounding box of the active word on the board
      const wordLeft = cellLeft;
      const wordTop = cellTop;
      const wordRight = across ? cellLeft + n * cellW : cellLeft + cellW;
      const wordBottom = across ? cellTop + cellH : cellTop + n * cellH;

      const panelW = Math.max(160, n * 14 + 56);
      const panelH = 210;
      const gap = 8;
      const maxLeft = Math.max(0, wrapRect.width - panelW);
      const maxTop = Math.max(0, wrapRect.height - panelH);

      // Prefer side of the word so the panel does not cover target cells
      const candidates = [
        { left: wordRight + gap, top: wordTop }, // right
        { left: wordLeft - panelW - gap, top: wordTop }, // left
        { left: wordLeft, top: wordTop - panelH - gap }, // above
        { left: wordLeft, top: wordBottom + gap }, // below (last resort)
      ];
      let chosen = null;
      for (let i = 0; i < candidates.length; i += 1) {
        const c = candidates[i];
        if (c.left >= 0 && c.top >= 0 && c.left <= maxLeft && c.top <= maxTop) {
          chosen = c;
          break;
        }
      }
      if (!chosen) {
        chosen = {
          left: Math.min(Math.max(0, wordRight + gap), maxLeft),
          top: Math.min(Math.max(0, wordTop), maxTop),
        };
      }
      this.popoverPos = {
        left: Math.min(Math.max(0, chosen.left), maxLeft),
        top: Math.min(Math.max(0, chosen.top), maxTop),
      };
    },
    onDraftInput(ev) {
      this.clearCheck();
      const max = this.activeEntry ? this.answerCellCount(this.activeEntry) : 0;
      const trimmed = answerCells(ev.target.value).slice(0, max).join('');
      this.draftAnswer = trimmed;
      if (ev.target.value !== trimmed) {
        ev.target.value = trimmed;
      }
    },
    commitActive() {
      if (!this.activeEntry) return;
      this.clearCheck();
      const entry = this.activeEntry;
      const key = this.entryKey(entry);
      const raw = (this.draftAnswer || '').trim();
      // Empty draft = clear word from grid and close
      if (!raw) {
        this.dropEditBackup();
        this.clearEntryFill(key);
        this.activeEntry = null;
        this.draftAnswer = '';
        this.directionChooser = null;
        return;
      }
      if (this.hasConflict) return;
      const parts = answerCells(raw).slice(0, this.answerCellCount(entry));
      const surface = parts.join('');
      const others = this.paintFilledLetters(key).letters;
      const cells = this.cellsForEntry(entry);
      for (let i = 0; i < parts.length && i < cells.length; i += 1) {
        const ck = `${cells[i].row}:${cells[i].col}`;
        const letter = parts[i].replace(SOFT_SIGN_RE, '');
        if (
          others[ck]
          && normalizeExerciseAnswer(letter) !== normalizeExerciseAnswer(others[ck])
        ) {
          return;
        }
      }
      const ok = answersMatch(surface, [entry.answer]);
      this.dropEditBackup();
      this.filled = {
        ...this.filled,
        [key]: ok ? entry.answer : surface,
      };
      this.solved = { ...this.solved, [key]: ok };
      this.results = { ...this.results, [key]: ok };
      this.activeEntry = null;
      this.draftAnswer = '';
      this.directionChooser = null;
    },
    closeActive() {
      // Cancel edit → restore previous fill if any
      this.restoreEditBackup();
      this.activeEntry = null;
      this.draftAnswer = '';
      this.directionChooser = null;
    },
    onDocClick(ev) {
      if (!this.activeEntry && !this.directionChooser) return;
      // keep open only when interacting with the popover / chooser / another start / diacritics
      if (ev.target.closest('.xw-popover, .xw-chooser, .xw-start, .xw-playable, .xw-rail-item, .xw-special-chars')) {
        return;
      }
      this.closeActive();
    },
    handleDiacrtButtonClick(event) {
      if (!this.activeEntry) return;
      const char = event.target.dataset.char;
      if (!char) return;
      this.clearCheck();
      const input = this.$refs.answerInput;
      const max = this.answerCellCount(this.activeEntry);
      const cur = this.draftAnswer || '';
      const pos = input && typeof input.selectionStart === 'number'
        ? input.selectionStart
        : cur.length;
      const next = answerCells(`${cur.slice(0, pos)}${char}${cur.slice(pos)}`)
        .slice(0, max)
        .join('');
      this.draftAnswer = next;
      this.$nextTick(() => {
        if (!input) return;
        input.focus();
        const caret = Math.min(pos + char.length, next.length);
        input.selectionStart = input.selectionEnd = caret;
      });
    },
    checkAnswers() {
      const results = {};
      let allOk = true;
      this.entries.forEach((e) => {
        const key = this.entryKey(e);
        if (e.prefilled) {
          this.filled[key] = e.answer;
          this.solved[key] = true;
          results[key] = true;
          return;
        }
        const val = this.filled[key] || '';
        const ok = answersMatch(val, [e.answer]);
        results[key] = ok;
        if (ok) {
          this.filled[key] = e.answer;
          this.solved[key] = true;
        } else {
          this.solved[key] = false;
          allOk = false;
        }
      });
      this.filled = { ...this.filled };
      this.solved = { ...this.solved };
      this.results = results;
      this.showCheck = true;
      this.closeActive();
      if (allOk) {
        this.celebrated = true;
        this.launchConfetti();
      }
    },
  },
};
</script>

<style scoped>
.crossword-exercise {
  width: 100%;
  max-width: 100%;
  min-width: 0;
  box-sizing: border-box;
}

.exercise-title {
  font-size: 1.12em;
}

.xw-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(9rem, 14rem);
  gap: 1rem;
  align-items: start;
  width: 100%;
  max-width: 100%;
  min-width: 0;
}

.xw-board-wrap {
  position: relative;
  overflow: visible;
  width: 100%;
  max-width: 100%;
  min-width: 0;
  padding-bottom: 4.5rem; /* room for floating popover (desktop) */
}

/* Like Bootstrap .table-responsive: keep parent width, scroll the wide grid */
.xw-grid-scroll {
  display: block;
  width: 100%;
  max-width: 100%;
  min-width: 0;
  overflow-x: auto;
  overflow-y: hidden;
  -webkit-overflow-scrolling: touch;
}

.xw-grid {
  display: grid;
  gap: 0;
  background: transparent;
  border: none;
  width: max-content;
  max-width: none; /* allow wider than scrollport; parent scrolls */
  margin-left: auto;
  margin-right: auto;
}

.xw-cell {
  position: relative;
  width: var(--xw-cell, 1.75rem);
  height: var(--xw-cell, 1.75rem);
  box-sizing: border-box;
  user-select: none;
}

.xw-block {
  background: transparent;
  border: none;
  pointer-events: none;
}

.xw-white {
  background: #fff;
  border-top: 1px solid #212529;
  border-left: 1px solid #212529;
  cursor: default;
}

.xw-edge-right {
  border-right: 1px solid #212529;
}

.xw-edge-bottom {
  border-bottom: 1px solid #212529;
}

.xw-start {
  cursor: pointer;
  z-index: 1;
  background: #fff3cd;
}

.xw-playable {
  cursor: pointer;
}

.xw-active {
  background: #e7f1ff;
}

.xw-start.xw-active {
  background: #ffe69c;
}

.xw-filled .xw-letter {
  color: #212529;
}

.xw-given {
  background: #f1f3f5;
}

.xw-letter-given {
  color: #6c757d !important;
  font-weight: 700;
}

.xw-letter.text-success,
.xw-letter.text-danger {
  font-weight: 700;
}

.xw-num {
  position: absolute;
  top: 1px;
  left: 2px;
  font-size: var(--xw-num-size, 0.55rem);
  line-height: 1;
  font-weight: 700;
  color: #0d6efd;
  pointer-events: none;
}

.xw-letter {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  font-size: var(--xw-letter-size, 0.95rem);
  font-weight: 600;
  text-transform: lowercase;
  pointer-events: none;
}

.xw-popover {
  position: absolute;
  z-index: 5;
  min-width: 9.5rem;
  max-width: min(20rem, 100%);
  padding: 0.4rem;
  background: #fff;
  border: 1px solid #ced4da;
  border-radius: 0.375rem;
  box-shadow: 0 0.35rem 1rem rgba(0, 0, 0, 0.12);
  box-sizing: border-box;
}

.xw-popover-num {
  font-size: 0.85rem;
  font-weight: 700;
  line-height: 1.2;
  color: #0d6efd;
  text-align: left;
  margin-bottom: 0.2rem;
}

.xw-popover-clue {
  margin-bottom: 0.4rem;
  text-align: center;
}

.xw-popover .xw-input {
  min-width: 0;
  height: auto;
  min-height: 2.35rem;
  font-size: 1rem;
  padding: 0.5rem 0.7rem;
  line-height: 1.45;
}

.xw-popover .btn {
  padding-left: 0.7rem;
  padding-right: 0.7rem;
}

.xw-chooser {
  position: absolute;
  z-index: 6;
  display: flex;
  gap: 0.25rem;
}

.xw-chooser--docked {
  position: static;
  margin-top: 0.5rem;
  justify-content: center;
}

.xw-popover--docked {
  position: static;
  width: 100%;
  max-width: none;
  min-width: 0;
  margin-top: 0.75rem;
  box-shadow: none;
}

.xw-hints {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.45rem;
  padding: 0.35rem;
  border: 1px solid #dee2e6;
  border-radius: 0.375rem;
  background: #f8f9fa;
}

.xw-hint {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 3.6rem;
  padding: 0.25rem;
  background: #fff;
  border: 1px solid #e9ecef;
  border-radius: 0.25rem;
}

.xw-hint-img {
  display: block;
  max-width: 100%;
  max-height: 3.4rem;
  width: auto;
  height: auto;
  object-fit: contain;
}

.xw-rail {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  max-height: 34rem;
  overflow: auto;
  padding: 0.25rem;
  border: 1px solid #dee2e6;
  border-radius: 0.375rem;
  background: #f8f9fa;
}

.xw-rail-item {
  display: grid;
  grid-template-columns: 1.5rem 1fr auto;
  gap: 0.35rem;
  align-items: center;
  padding: 0.3rem 0.35rem;
  background: #fff;
  border: 1px solid #e9ecef;
  border-radius: 0.25rem;
  cursor: pointer;
}

.xw-rail-item:hover {
  border-color: #86b7fe;
}

.xw-rail-active {
  border-color: #0d6efd;
  box-shadow: 0 0 0 0.12rem rgba(13, 110, 253, 0.25);
}

.xw-rail-done {
  border-color: #198754;
}

.xw-rail-bad {
  border-color: #dc3545;
}

.xw-rail-id {
  font-weight: 700;
  font-size: 0.85rem;
  color: #0d6efd;
}

.xw-thumb {
  display: block;
  max-width: 100%;
  max-height: 3.2rem;
  width: auto;
  height: auto;
  object-fit: contain;
}

.xw-text-clue {
  font-size: 0.82rem;
  line-height: 1.25;
}

.xw-focus-img {
  display: block;
  max-width: 100%;
  max-height: 7rem;
  width: auto;
  height: auto;
  margin: 0 auto;
  object-fit: contain;
}

.xw-focus-text {
  padding: 0.25rem 0;
  font-size: 0.9rem;
  text-align: left;
}

.afterwords-section {
  font-size: 1em;
}

@media (max-width: 700px) {
  .xw-layout {
    grid-template-columns: minmax(0, 1fr);
  }

  .xw-board-wrap {
    padding-bottom: 0;
  }

  .xw-hints {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }

  .xw-hint-img {
    max-height: 2.8rem;
  }

  .xw-rail {
    min-width: 0;
    max-width: 100%;
    flex-direction: row;
    flex-wrap: nowrap;
    gap: 0.35rem;
    max-height: none;
    overflow-x: auto;
    overflow-y: hidden;
    -webkit-overflow-scrolling: touch;
    padding: 0.35rem;
  }

  .xw-rail-item {
    flex: 0 0 auto;
    width: 5.5rem;
    grid-template-columns: 1.25rem 1fr;
    grid-template-rows: auto auto;
  }

  .xw-rail-item .xw-rail-ok {
    grid-column: 1 / -1;
    justify-self: end;
  }

  .xw-thumb {
    max-height: 2.6rem;
  }

  .xw-popover--docked .xw-focus-img {
    max-height: 5rem;
  }
}
</style>
