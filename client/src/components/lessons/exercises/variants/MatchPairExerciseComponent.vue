<template>
  <div
    class="match-pair-exercise"
    :class="{
      'is-rows-layout': isRowsLayout,
      'is-verse-layout': hasVerseLines,
      'is-stack-pairs': isStackedPairs,
    }"
  >
    <div :class="{ 'rows-workarea': isRowsLayout }">
    <div :class="{ 'rows-main': isRowsLayout }">
    <!-- Заголовок упражнения -->
    <p v-if="data.title" class="exercise-title mb-3" v-html="data.title"></p>

    <div
      v-for="(question, questionIndex) in data.questions"
      :key="questionIndex"
      class="words-pairs-container"
      :class="{ 'is-rows': isRowsLayout }"
    >
      <div class="words-container">
        <div v-for="(word, index) in words[questionIndex]" :key="index"
          class="d-flex align-items-center mb-2 position-relative">
          <button class="btn btn-sm word-button me-2"
            :class="{
              'btn-outline-secondary': !isBadgeWord(word),
              'word-button-badge': isBadgeWord(word),
              'btn-selected': selectedWordIndex === index && selectedQuestionIndex === questionIndex,
              'is-example': isExample(questionIndex, index),
            }"
            @click="!isExample(questionIndex, index) && selectWord(questionIndex, index)"
            :disabled="isExample(questionIndex, index)"
            v-html="word">
          </button>
          <div class="input-group pair-slot-container position-relative input-wrapper"
            @click="!isExample(questionIndex, index) && selectWord(questionIndex, index)">
            <span
              :style="slotBoxStyle(questionIndex, index)"
              class="pair-slot form-control"
              :class="isExample(questionIndex, index) ? 'pair-slot-example' : 'bg-light'"
            >
              {{ userAnswers[questionIndex][index] ? userAnswers[questionIndex][index] : '&nbsp;' }}
            </span>

            <!-- Подсказка поверх слота -->
            <div
              v-if="isShowHints && !isExample(questionIndex, index) && hintForField[questionIndex]?.[index]"
              class="hint-overlay"
              :style="slotSizeStyle"
            >
              {{ getCorrectPair(questionIndex, index) }}
            </div>

            <div v-if="!isMobile" class="input-group-append">
              <button class="btn btn-link btn-clear btn-sm"
                :class="{ 'text-black': !!userAnswers[questionIndex][index] && !isExample(questionIndex, index), 'text-secondary': !userAnswers[questionIndex][index] || isExample(questionIndex, index) }"
                :disabled="!userAnswers[questionIndex][index] || isExample(questionIndex, index)"
                @click.stop="clearSlot(questionIndex, index)">
                <font-awesome-icon :icon="['fas', 'delete-left']" />
              </button>
            </div>
            <span v-if="results[questionIndex][index] !== undefined && !isExample(questionIndex, index)"
              class="position-absolute result-icon">
              <font-awesome-icon :icon="results[questionIndex][index] ? ['fas', 'check'] : ['fas', 'xmark']"
                :class="results[questionIndex][index] ? 'text-success' : 'text-danger'" />
            </span>
          </div>
        </div>
      </div>
    </div>
    <div v-if="!isRowsLayout" class="divider mt-1">
      <hr />
    </div>

    <div v-show="!isMobile && !isRowsLayout" class="fixed-height pairs-container mt-3 desktop-bank">
      <div class="pairs-container">
        <button v-for="(pair, index) in shuffledPairs" :key="index" class="btn btn-outline-secondary btn-sm pair-button"
          @click="selectPair(index)" :disabled="!pairsEnabled || isPairSelected(index)">
          {{ pair }}
        </button>
      </div>
    </div>

    <div v-if="!isRowsLayout || isMobile" class="d-flex justify-content-end mt-2">
      <div class="btn-group">
        <HintButton @show-hint="toggleShowHints" />
        <button class="btn btn-outline-primary" @click="checkAnswers" title="Kuotele otviettua">
          <font-awesome-icon :icon="['fas', 'spell-check']" />
        </button>
      </div>
    </div>
    </div>

      <aside v-if="isRowsLayout" v-show="!isMobile" class="bank-sticky">
        <div class="pairs-container">
          <button v-for="(pair, index) in shuffledPairs" :key="index" class="btn btn-outline-secondary btn-sm pair-button"
            @click="selectPair(index)" :disabled="!pairsEnabled || isPairSelected(index)">
            {{ pair }}
          </button>
        </div>
        <div class="d-flex justify-content-end mt-2 bank-actions">
          <div class="btn-group">
            <HintButton @show-hint="toggleShowHints" />
            <button class="btn btn-outline-primary" @click="checkAnswers" title="Kuotele otviettua">
              <font-awesome-icon :icon="['fas', 'spell-check']" />
            </button>
          </div>
        </div>
      </aside>
    </div>

    <SlotChoiceSheet
      :show="sheetOpen"
      :options="availablePairs"
      title="Valliče"
      :show-clear="sheetShowClear"
      @select="onSheetSelect"
      @clear="onSheetClear"
      @close="closeSheet"
    />

    <div v-if="data.afterWord" class="afterwords-section mt-3" v-html="data.afterWord"></div>
  </div>
</template>

<script>
import HintButton from '@/components/ui/HintButtonComponent.vue';
import SlotChoiceSheet from '@/components/ui/SlotChoiceSheet.vue';
import { confettiMixin } from '@/mixins/confettiMixin.js';

const MOBILE_MQ = '(max-width: 767.98px)';

export default {
  name: 'MatchPairExercise',
  mixins: [confettiMixin],
  components: {
    HintButton,
    SlotChoiceSheet,
  },
  props: {
    data: {
      type: Object,
      required: true,
    },
    hasCheck: {
      type: Boolean,
      required: false,
      default: true,
    },
  },
  data() {
    return {
      selectedQuestionIndex: 0,
      selectedWordIndex: 0,
      selectedPairIndex: null,
      checkResult: false,
      words: [],
      shuffledPairs: [],
      userAnswers: [],
      isShowHints: false,
      pairsEnabled: true,
      results: [],
      hintForField: [],
      focusedSlots: [],
      isMobile: false,
      sheetOpen: false,
      mediaQuery: null,
    };
  },
  computed: {
    isRowsLayout() {
      return this.data.layout === 'rows';
    },
    hasVerseLines() {
      return this.data.questions.some((question) =>
        question.pairs.some((pair) =>
          String(pair.word || '').includes('\n') || String(pair.pair || '').includes('\n')
        )
      );
    },
    isStackedPairs() {
      return this.data.stack === true;
    },
    longestPairLength() {
      const allPairs = this.data.questions.flatMap(question => question.pairs.map(pair => pair.pair));
      return Math.max(...allPairs.map(pair => pair.length)) * 0.8;
    },
    /** Desktop: fixed em width. Mobile and rows: fill remaining row (stable empty/filled). */
    slotSizeStyle() {
      if (this.isMobile || this.isRowsLayout) {
        return { width: '100%', minWidth: '0', maxWidth: '100%' };
      }
      const em = `${this.longestPairLength}em`;
      return { width: em, minWidth: em };
    },
    availablePairs() {
      return this.shuffledPairs.filter((pair, index) => !this.isPairSelected(index));
    },
    sheetShowClear() {
      if (!this.isMobile || this.selectedWordIndex === null) return false;
      const q = this.selectedQuestionIndex;
      const i = this.selectedWordIndex;
      if (this.isExample(q, i)) return false;
      return !!this.userAnswers[q]?.[i];
    },
  },
  mounted() {
    this.mediaQuery = window.matchMedia(MOBILE_MQ);
    this.isMobile = this.mediaQuery.matches;
    if (this.mediaQuery.addEventListener) {
      this.mediaQuery.addEventListener('change', this.onViewportChange);
    } else {
      this.mediaQuery.addListener(this.onViewportChange);
    }
  },
  beforeUnmount() {
    if (this.mediaQuery) {
      if (this.mediaQuery.removeEventListener) {
        this.mediaQuery.removeEventListener('change', this.onViewportChange);
      } else {
        this.mediaQuery.removeListener(this.onViewportChange);
      }
    }
  },
  methods: {
    onViewportChange(event) {
      this.isMobile = event.matches;
      if (!this.isMobile) this.closeSheet();
    },
    slotBoxStyle(questionIndex, index) {
      const color = this.results[questionIndex][index] === undefined
        ? 'black'
        : (this.results[questionIndex][index] ? 'green' : 'red');
      return { ...this.slotSizeStyle, color };
    },
    isBadgeWord(word) {
      return typeof word === 'string' && word.includes('badge');
    },
    isExample(questionIndex, index) {
      return !!this.data.questions[questionIndex]?.pairs[index]?.example;
    },
    initializeAnswers() {
      this.userAnswers = this.data.questions.map((question) =>
        question.pairs.map((pair) => (pair.example ? pair.pair : ''))
      );
      this.words = this.data.questions.map(question => question.pairs.map(pair => pair.word));
      this.shuffleData();
      this.selectFirstEditableSlot();
    },
    shuffleData() {
      this.words = this.data.questions.map(question => question.pairs.map(pair => pair.word));
      // Example pairs stay in the slot and are omitted from the bank
      const allPairs = this.data.questions.flatMap((question) =>
        question.pairs.filter((pair) => !pair.example).map((pair) => pair.pair)
      );
      this.shuffledPairs = this.shuffleArray(allPairs);
    },
    shuffleArray(array) {
      const shuffledArray = array.slice();
      for (let i = shuffledArray.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [shuffledArray[i], shuffledArray[j]] = [shuffledArray[j], shuffledArray[i]];
      }
      return shuffledArray;
    },
    selectFirstEditableSlot() {
      for (let q = 0; q < this.userAnswers.length; q++) {
        const idx = this.userAnswers[q].findIndex(
          (answer, i) => answer === '' && !this.isExample(q, i)
        );
        if (idx !== -1) {
          this.selectedQuestionIndex = q;
          this.selectedWordIndex = idx;
          this.pairsEnabled = true;
          return;
        }
      }
      this.selectedWordIndex = null;
      this.pairsEnabled = false;
    },
    findNextEmptySlot(fromQuestionIndex, fromWordIndex) {
      const tryFind = (qStart, wStart) => {
        for (let q = qStart; q < this.userAnswers.length; q++) {
          const start = q === qStart ? wStart : 0;
          for (let i = start; i < this.userAnswers[q].length; i++) {
            if (this.userAnswers[q][i] === '' && !this.isExample(q, i)) {
              return { questionIndex: q, wordIndex: i };
            }
          }
        }
        return null;
      };

      return (
        tryFind(fromQuestionIndex, fromWordIndex + 1) ||
        tryFind(0, 0)
      );
    },
    selectWord(questionIndex, index) {
      if (this.isExample(questionIndex, index)) {
        return;
      }
      this.selectedQuestionIndex = questionIndex;
      this.selectedWordIndex = index;
      this.pairsEnabled = true;

      // Показываем подсказку для выбранного слота, если включены подсказки
      if (this.isShowHints) {
        this.updateHintsForSlot(questionIndex, index);
      }

      this.resetResults();
      if (this.isMobile) this.sheetOpen = true;
    },
    selectPair(index) {
      if (this.selectedWordIndex !== null && !this.isExample(this.selectedQuestionIndex, this.selectedWordIndex)) {
        const currentPair = this.userAnswers[this.selectedQuestionIndex][this.selectedWordIndex];
        if (currentPair) {
          this.shuffledPairs.push(currentPair);
        }

        this.userAnswers[this.selectedQuestionIndex][this.selectedWordIndex] = this.shuffledPairs[index];
        this.shuffledPairs.splice(index, 1);

        const next = this.findNextEmptySlot(this.selectedQuestionIndex, this.selectedWordIndex);
        if (next) {
          this.selectedQuestionIndex = next.questionIndex;
          this.selectedWordIndex = next.wordIndex;

          if (this.isShowHints) {
            this.updateHintsForSlot(next.questionIndex, next.wordIndex);
          }
        } else {
          this.pairsEnabled = false;
        }
      }
      this.resetResults();
    },
    onSheetSelect(pair) {
      const index = this.shuffledPairs.indexOf(pair);
      if (index !== -1) this.selectPair(index);
      this.closeSheet();
    },
    onSheetClear() {
      if (this.selectedWordIndex === null) return;
      this.clearSlot(this.selectedQuestionIndex, this.selectedWordIndex);
      // Keep sheet open so learner can pick a new pair for the emptied slot
    },
    closeSheet() {
      this.sheetOpen = false;
    },
    clearSlot(questionIndex, index) {
      if (this.isExample(questionIndex, index)) {
        return;
      }
      const removedPair = this.userAnswers[questionIndex][index];
      if (removedPair) {
        this.shuffledPairs.push(removedPair);
        this.userAnswers[questionIndex][index] = '';
        this.selectedQuestionIndex = questionIndex;
        this.selectedWordIndex = index;
        this.pairsEnabled = true;

        // Показываем подсказку для очищенного слота, если включены подсказки
        if (this.isShowHints) {
          this.updateHintsForSlot(questionIndex, index);
        }
      }
      this.resetResults();
    },

    isWordSelected(questionIndex, index) {
      return !!this.userAnswers[questionIndex][index];
    },
    isPairSelected(index) {
      return this.userAnswers.flat().includes(this.shuffledPairs[index]);
    },
    checkAnswers() {
      this.resetResults();
      let allCorrect = true;
      // Сопоставляем ответ с правильной парой ПО ИНДЕКСУ, а не по тексту слова.
      // words[questionIndex] строится из pairs.map(p => p.word), поэтому индексы
      // совпадают один-в-один. Это позволяет корректно обрабатывать одинаковые
      // слова с разными парами (например, два "kohalline").
      this.results = this.userAnswers.map((answers, questionIndex) =>
        answers.map((answer, index) => {
          const correctPair = this.data.questions[questionIndex].pairs[index].pair;
          const isCorrect = correctPair === answer;
          if (!isCorrect) {
            allCorrect = false;
          }
          return isCorrect;
        })
      );
      this.checkResult = true;

      if (allCorrect) {
        this.launchConfetti();
      }
    },

    resetResults() {
      this.checkResult = false;
      // Используем длину пар КАЖДОГО вопроса, а не только первого.
      this.results = this.data.questions.map(question => Array(question.pairs.length).fill(undefined));
    },

    getCorrectPair(questionIndex, index) {
      // Берём пару по индексу, чтобы одинаковые слова не конфликтовали.
      return this.data.questions[questionIndex].pairs[index].pair;
    },
    toggleShowHints(show) {
      this.isShowHints = show;

      if (show) {
        // Показываем подсказки для ВСЕХ слотов
        this.hintForField = this.data.questions.map((question) =>
          Array(question.pairs.length).fill(true)
        );
      } else {
        // Скрываем все подсказки
        this.hintForField = this.data.questions.map(() => []);
      }
    },

    updateHintsForSlot(questionIndex, slotIndex) {
      if (!this.hintForField[questionIndex]) {
        this.hintForField[questionIndex] = [];
      }

      // Сбрасываем все подсказки
      this.hintForField = this.data.questions.map(() => []);

      // Показываем подсказку только для текущего слота
      if (!this.hintForField[questionIndex]) {
        this.hintForField[questionIndex] = [];
      }
      this.hintForField[questionIndex][slotIndex] = true;
    }
  },
  created() {
    this.initializeAnswers();
    this.resetResults();
    this.hintForField = this.data.questions.map(() => []);
    this.focusedSlots = this.data.questions.map(() => []);
  }
};
</script>

<style scoped>
.exercise-title {
  color: #2c3e50;
  font-weight: 600;
}

.words-pairs-container {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.words-container,
.pairs-container {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  justify-content: center;
}

.words-pairs-container.is-rows {
  align-items: stretch;
  width: 100%;
}

.words-pairs-container.is-rows .words-container {
  flex-direction: column;
  flex-wrap: nowrap;
  justify-content: flex-start;
  align-items: stretch;
  width: 100%;
}

.words-pairs-container.is-rows .words-container > .d-flex {
  width: 100%;
  justify-content: flex-start;
}

.words-pairs-container.is-rows .word-button {
  text-align: left;
}

.words-pairs-container.is-rows .pair-slot {
  text-align: left;
}

/* Стихотворные половины: \n в word/pair остаётся переносом строки */
.match-pair-exercise.is-verse-layout .word-button,
.match-pair-exercise.is-verse-layout .pair-button,
.match-pair-exercise.is-verse-layout .pair-slot,
.match-pair-exercise.is-verse-layout .hint-overlay {
  white-space: pre-line;
}

.match-pair-exercise.is-verse-layout .word-button {
  flex: 0 0 auto;
  width: max-content;
  max-width: 100%;
}

.match-pair-exercise.is-verse-layout .pair-slot {
  overflow: visible;
  text-overflow: unset;
  /* две строки стиха: пустой слот той же высоты, что и заполненный */
  min-height: calc(2 * 1.5em + 0.5rem + 2px);
  height: calc(2 * 1.5em + 0.5rem + 2px);
}

.match-pair-exercise.is-verse-layout .hint-overlay {
  white-space: pre-line !important;
  overflow: visible;
  text-overflow: unset;
  text-align: left;
  height: auto;
  min-height: calc(100% - 3px);
  line-height: 1.35;
  padding: 0.2rem 0.45rem;
}

.match-pair-exercise.is-verse-layout .words-container > .d-flex {
  align-items: stretch;
}

/* Продолжение под началом: частушка читается сверху вниз */
.match-pair-exercise.is-stack-pairs .words-container > .d-flex {
  flex-direction: column;
  align-items: stretch;
  margin-bottom: 0.85rem !important;
}

.match-pair-exercise.is-stack-pairs .word-button {
  width: 100%;
  max-width: 100%;
  margin-right: 0 !important;
  margin-bottom: 0.2rem;
}

.match-pair-exercise.is-stack-pairs .pair-slot-container {
  width: 100%;
}

.rows-workarea {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(10rem, 1fr);
  gap: 1rem 1.25rem;
  align-items: start;
}

.rows-main {
  min-width: 0;
}

.words-pairs-container.is-rows .pair-slot-container {
  flex: 1 1 auto;
  min-width: 0;
}

.words-pairs-container.is-rows .pair-slot {
  flex: 1 1 auto !important;
  width: 100% !important;
  min-width: 0 !important;
}

.words-pairs-container.is-rows .hint-overlay {
  width: 100% !important;
  min-width: 0 !important;
  max-width: 100%;
}

.bank-sticky {
  position: -webkit-sticky;
  position: sticky;
  top: var(--lesson-sticky-offset, 6.5rem);
  z-index: 4;
  align-self: start;
  min-width: 0;
  background: var(--bs-body-bg, #fff);
  padding: 0.5rem 0.65rem;
  border: 1px solid #e9ecef;
  border-radius: 0.375rem;
}

.bank-sticky .pairs-container {
  flex-direction: column;
  flex-wrap: nowrap;
  align-items: stretch;
  justify-content: flex-start;
}

.bank-sticky .pair-button {
  width: 100%;
  white-space: normal;
}

.match-pair-exercise.is-verse-layout .bank-sticky .pair-button {
  white-space: pre-line;
}

.pairs-container.fixed-height {
  min-height: 2.5em;
  align-items: flex-start;
}

@media (max-width: 767.98px) {
  .desktop-bank,
  .bank-sticky {
    display: none !important;
  }

  .rows-workarea {
    display: block;
  }

  .match-pair-exercise {
    max-width: 100%;
    min-width: 0;
    overflow-x: clip;
  }

  .words-pairs-container,
  .words-container {
    width: 100%;
    max-width: 100%;
    min-width: 0;
  }

  .words-container {
    justify-content: flex-start;
    align-items: stretch;
  }

  .words-container > .d-flex {
    flex-wrap: nowrap;
    width: 100%;
    max-width: 100%;
    min-width: 0;
  }

  .word-button {
    flex-shrink: 0;
    max-width: 45%;
  }

  .match-pair-exercise.is-verse-layout .words-container > .d-flex,
  .match-pair-exercise.is-stack-pairs .words-container > .d-flex {
    flex-wrap: wrap;
    flex-direction: column;
  }

  .match-pair-exercise.is-verse-layout .word-button,
  .match-pair-exercise.is-stack-pairs .word-button {
    max-width: 100%;
    width: 100%;
    white-space: pre-line;
  }

  .match-pair-exercise.is-verse-layout .pair-slot-container,
  .match-pair-exercise.is-stack-pairs .pair-slot-container {
    width: 100%;
  }

  .pair-slot-container {
    cursor: pointer;
    flex: 1 1 auto;
    min-width: 0;
    max-width: 100%;
  }

  .pair-slot {
    flex: 1 1 auto !important;
    width: 100% !important;
    min-width: 0 !important;
  }

  .hint-overlay {
    width: 100% !important;
    min-width: 0 !important;
    max-width: 100%;
  }

  .result-icon {
    right: 0.35em;
  }
}

.word-button,
.pair-button {
  text-align: left;
  white-space: nowrap;
}

.word-button-badge {
  border: none;
  background: transparent;
  padding: 0.15rem 0.25rem;
  box-shadow: none;
}

.word-button-badge:hover,
.word-button-badge:focus,
.word-button-badge:active {
  border: none;
  background: transparent;
  box-shadow: none;
}

.word-button.btn-selected {
  background-color: #e9f5ff;
  border-color: #007bff;
}

.word-button-badge.btn-selected {
  background-color: #e9f5ff;
  border: none;
}

.word-button.btn-selected:hover {
  background-color: rgba(var(--bs-secondary-rgb)) !important;
}

.word-button.is-example {
  opacity: 0.85;
  cursor: default;
}

.pair-slot-container {
  display: flex;
  flex-wrap: nowrap; /* BS5 .input-group wraps; keep clear on same line as slot */
  align-items: center;
}

.pair-slot {
  border: 1px dashed #ddd !important;
  padding: 0.25rem 0.5rem;
  text-align: center;
  margin-right: 0.5rem;
  position: relative;
  z-index: 1;
  box-sizing: border-box;
  flex: 0 0 auto !important; /* do not grow with answer text (avoids layout jump) */
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.input-group-append {
  flex-shrink: 0;
}

.btn-clear {
  flex-shrink: 0;
  white-space: nowrap;
}

.pair-slot-example {
  background-color: #fff3cd !important;
  border-color: #ffeaa7 !important;
  color: #856404 !important;
}

.divider {
  width: 100%;
  text-align: center;
}

.result-icon {
  width: 1.5em;
  top: 50%;
  right: 1.1em;
  transform: translateY(-50%);
  z-index: 3;
}

.hint-overlay {
  font-size: 0.9em;
  line-height: 2;
  height: calc(100% - 3px);
}
</style>
