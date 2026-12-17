<template>
  <div class="match-pair-exercise">
    <div v-for="(question, questionIndex) in data.questions" :key="questionIndex" class="words-pairs-container">
      <div class="words-container">
        <div v-for="(word, index) in shuffledWords[questionIndex]" :key="index"
          class="d-flex align-items-center mb-2 position-relative">
          <button class="btn btn-outline-secondary btn-sm word-button me-2" @click="selectWord(questionIndex, index)"
            :class="{ 'btn-selected': selectedWordIndex === index && selectedQuestionIndex === questionIndex }">
            {{ word }}
          </button>
          <div class="input-group pair-slot-container position-relative input-wrapper"
            @click="selectWord(questionIndex, index)">
            <span
              :style="slotBoxStyle(questionIndex, index)"
              class="pair-slot bg-light form-control"
            >
              {{ userAnswers[questionIndex][index] ? userAnswers[questionIndex][index] : '&nbsp;' }}
            </span>
            
            <!-- Подсказка поверх слота -->
            <div
              v-if="isShowHints && hintForField[questionIndex]?.[index]"
              class="hint-overlay"
              :style="slotSizeStyle"
            >
              <span class="hint-content">
                {{ getCorrectPairDisplay(word, questionIndex) }}
              </span>
            </div>
            
            <div v-if="!isMobile" class="input-group-append" style="z-index: 3;">
              <button class="btn btn-link btn-clear btn-sm"
                :class="{ 'text-black': !!userAnswers[questionIndex][index], 'text-secondary': !userAnswers[questionIndex][index] }"
                :disabled="!userAnswers[questionIndex][index]" @click.stop="clearSlot(questionIndex, index)">
                <font-awesome-icon :icon="['fas', 'delete-left']" />
              </button>
            </div>
            <span v-if="results[questionIndex][index] !== undefined" class="position-absolute result-icon">
              <font-awesome-icon :icon="results[questionIndex][index] ? ['fas', 'check'] : ['fas', 'xmark']"
                :class="results[questionIndex][index] ? 'text-success' : 'text-danger'" />
            </span>
          </div>
        </div>
      </div>
    </div>
    <div class="divider mt-1">
      <hr />
    </div>

    <div v-show="!isMobile" class="fixed-height pairs-container mt-3 desktop-bank">
      <div class="pairs-container">
        <button v-for="(pair, index) in shuffledPairs" :key="index" class="btn btn-outline-secondary btn-sm pair-button"
          @click="selectPair(index)" :disabled="!pairsEnabled">
          {{ pair }}
        </button>
      </div>
    </div>

    <div class="d-flex justify-content-end mt-2">
      <div class="btn-group">
        <HintButton @show-hint="toggleShowHints" />
        <button class="btn btn-outline-primary" @click="checkAnswers" title="Kuotele otviettua">
          <font-awesome-icon :icon="['fas', 'spell-check']" />
        </button>
      </div>
    </div>

    <SlotChoiceSheet
      :show="sheetOpen"
      :options="availablePairs"
      title="Valliče"
      :clear-label="sheetClearLabel"
      @select="onSheetSelect"
      @clear="onSheetClear"
      @close="closeSheet"
    />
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
      shuffledWords: [],
      shuffledPairs: [],
      userAnswers: [],
      isShowHints: false,
      pairsEnabled: true,
      results: [],
      hintForField: [],
      isMobile: false,
      sheetOpen: false,
      mediaQuery: null,
    };
  },
  computed: {
    longestPairLength() {
      const allPairs = this.data.questions.flatMap(question => 
        question.pairs.flatMap(pair => 
          Array.isArray(pair.pair) ? pair.pair : [pair.pair]
        )
      );
      return Math.max(...allPairs.map(pair => pair.length)) * 0.8;
    },
    slotSizeStyle() {
      if (this.isMobile) {
        return { width: '100%', minWidth: '0', maxWidth: '100%' };
      }
      const em = `${this.longestPairLength}em`;
      return { width: em, minWidth: em };
    },
    availablePairs() {
      const used = this.userAnswers.flat().filter(Boolean);
      const current =
        this.selectedWordIndex !== null
          ? this.userAnswers[this.selectedQuestionIndex]?.[this.selectedWordIndex]
          : '';
      // Bank keeps unique labels; hide ones already placed in other slots
      return this.shuffledPairs.filter((pair) => !used.includes(pair) || pair === current);
    },
    sheetClearLabel() {
      if (!this.isMobile || this.selectedWordIndex === null) return '';
      const q = this.selectedQuestionIndex;
      const i = this.selectedWordIndex;
      return this.userAnswers[q]?.[i] ? 'Poista' : '';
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
    initializeAnswers() {
      this.userAnswers = this.data.questions.map(question => Array(question.pairs.length).fill(''));
      this.shuffledWords = this.data.questions.map(question => question.pairs.map(pair => pair.word));
      this.shuffleData();
    },
    shuffleData() {
      const allPairs = this.data.questions.flatMap(question =>
        question.pairs.flatMap(pair =>
          Array.isArray(pair.pair) ? pair.pair : [pair.pair]
        )
      );
      const uniquePairs = [...new Set(allPairs)];
      this.shuffledPairs = this.shuffleArray(uniquePairs);
    },
    shuffleArray(array) {
      const shuffledArray = array.slice();
      for (let i = shuffledArray.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [shuffledArray[i], shuffledArray[j]] = [shuffledArray[j], shuffledArray[i]];
      }
      return shuffledArray;
    },
    selectWord(questionIndex, index) {
      this.selectedQuestionIndex = questionIndex;
      this.selectedWordIndex = index;
      this.pairsEnabled = true;
      this.resetResults();
      if (this.isMobile) this.sheetOpen = true;
    },
    selectPair(index) {
      if (this.selectedWordIndex !== null) {
        const currentPair = this.userAnswers[this.selectedQuestionIndex][this.selectedWordIndex];
        if (currentPair) {
          this.shuffledPairs.push(currentPair);
        }

        this.userAnswers[this.selectedQuestionIndex][this.selectedWordIndex] = this.shuffledPairs[index];

        let nextEmptySlotIndex = null;

        for (let i = this.selectedWordIndex + 1; i < this.userAnswers[this.selectedQuestionIndex].length; i++) {
          if (this.userAnswers[this.selectedQuestionIndex][i] === '') {
            nextEmptySlotIndex = i;
            break;
          }
        }

        if (nextEmptySlotIndex === null) {
          nextEmptySlotIndex = this.userAnswers[this.selectedQuestionIndex].findIndex(answer => answer === '');
        }

        if (nextEmptySlotIndex === -1) {
          for (let i = this.selectedQuestionIndex + 1; i < this.userAnswers.length; i++) {
            nextEmptySlotIndex = this.userAnswers[i].findIndex(answer => answer === '');
            if (nextEmptySlotIndex !== -1) {
              this.selectedQuestionIndex = i;
              break;
            }
          }
        }

        if (nextEmptySlotIndex === -1) {
          for (let i = 0; i <= this.selectedQuestionIndex; i++) {
            nextEmptySlotIndex = this.userAnswers[i].findIndex(answer => answer === '');
            if (nextEmptySlotIndex !== -1) {
              this.selectedQuestionIndex = i;
              break;
            }
          }
        }

        if (nextEmptySlotIndex !== -1) {
          this.selectedWordIndex = nextEmptySlotIndex;
        } else {
          this.pairsEnabled = false;
        }
      }
      this.resetResults();
    },
    clearSlot(questionIndex, index) {
      const removedPair = this.userAnswers[questionIndex][index];
      if (removedPair) {
        this.userAnswers[questionIndex][index] = '';
        this.selectedQuestionIndex = questionIndex;
        this.selectedWordIndex = index;
        this.pairsEnabled = true;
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
    
    checkAnswers() {
      this.resetResults();
      let allCorrect = true;

      this.results = this.userAnswers.map((answers, questionIndex) =>
        answers.map((answer, index) => {
          const pairObj = this.data.questions[questionIndex].pairs.find(
            pair => pair.word === this.shuffledWords[questionIndex][index]
          );

          let isCorrect = false;
          if (pairObj && answer) {
            if (Array.isArray(pairObj.pair)) {
              isCorrect = pairObj.pair.includes(answer);
            } else {
              isCorrect = pairObj.pair === answer;
            }
          }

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
      this.results = [];
      this.results = this.data.questions.map(() => Array(this.data.questions[0].pairs.length).fill(undefined));
    },
    
    getCorrectPair(word, questionIndex) {
      const pairObj = this.data.questions[questionIndex].pairs.find(
        pair => pair.word === word
      );
      if (!pairObj) return '';
      if (Array.isArray(pairObj.pair)) {
        return pairObj.pair;
      }
      return pairObj.pair;
    },
    
    getCorrectPairDisplay(word, questionIndex) {
      const correctPairs = this.getCorrectPair(word, questionIndex);
      if (Array.isArray(correctPairs)) {
        return correctPairs.join(', ');
      }
      return correctPairs;
    },
    
    toggleShowHints(show) {
      this.isShowHints = show;
      
      if (show) {
        this.hintForField = this.data.questions.map((question) =>
          Array(question.pairs.length).fill(true)
        );
      } else {
        this.hintForField = this.data.questions.map(() => []);
      }
    }
  },
  created() {
    this.initializeAnswers();
    this.resetResults();
    this.hintForField = this.data.questions.map(() => []);
  }
};
</script>

<style scoped>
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

.pairs-container.fixed-height {
  min-height: 5em;
  align-items: flex-start;
}

@media (max-width: 767.98px) {
  .desktop-bank {
    display: none !important;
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

.word-button.btn-selected {
  background-color: #e9f5ff;
  border-color: #007bff;
}

.word-button.btn-selected:hover {
  background-color: rgba(var(--bs-secondary-rgb)) !important;
}

.pair-slot-container {
  display: flex;
  flex-wrap: nowrap;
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
  flex: 0 0 auto !important;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.input-group-append {
  z-index: 3;
  flex-shrink: 0;
}

.btn-clear {
  z-index: 4;
  position: relative;
  flex-shrink: 0;
  white-space: nowrap;
}

.divider {
  width: 100%;
  text-align: center;
}

.result-icon {
  width: 1.5em;
  top: 50%;
  right: 1.0em;
  transform: translateY(-50%);
  z-index: 5;
}
</style>