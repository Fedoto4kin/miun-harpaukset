<template>
  <div class="fill-text-slots-exercise">
    <div class="slots-workarea">
      <div class="passage-col">
        <div v-if="data.title" class="exercise-title mb-3" v-html="data.title"></div>
        <div class="passage question-text">
          <template v-for="(part, partIndex) in textParts" :key="partIndex">
            <span v-if="!part.isGap" v-html="part.text"></span>
            <span
              v-else
              class="inline-slot-wrap position-relative input-wrapper"
              @click="selectGap(part.gapIndex)"
            >
              <span
                class="slot-box position-relative"
                :style="slotBoxStyle(part)"
              >
                <span
                  class="pair-slot bg-light form-control"
                  :class="{ 'slot-active': selectedGapIndex === part.gapIndex }"
                  :style="{ color: slotColor(part.gapIndex) }"
                >
                  {{ displayGapAnswer(part.gapIndex) }}
                </span>
                <div
                  v-if="isShowHints && hintForField[part.gapIndex]"
                  class="hint-overlay"
                >
                  {{ displayCorrectAnswers(part.gapIndex) }}
                </div>
              </span>
              <button
                v-if="!isMobile"
                class="btn btn-link btn-clear btn-sm"
                :class="{
                  'text-black': !!gapAnswers[part.gapIndex],
                  'text-secondary': !gapAnswers[part.gapIndex]
                }"
                :disabled="!gapAnswers[part.gapIndex]"
                @click.stop="clearSlot(part.gapIndex)"
              >
                <font-awesome-icon :icon="['fas', 'delete-left']" />
              </button>
              <span
                v-if="results[part.gapIndex] !== undefined"
                class="position-absolute result-icon"
                aria-hidden="true"
              >
                <font-awesome-icon
                  :icon="results[part.gapIndex] ? ['fas', 'check'] : ['fas', 'xmark']"
                  :class="results[part.gapIndex] ? 'text-success' : 'text-danger'"
                />
              </span>
            </span>
          </template>
        </div>

        <div v-if="afterWordHtml" class="afterwords-section">
          <div v-html="afterWordHtml"></div>
        </div>

        <ExerciseActionsBar v-if="hasCheck" class="mt-2">
          <div class="btn-group">
            <HintButton @show-hint="toggleShowHints" />
            <button class="btn btn-outline-primary" @click="checkAnswers" title="Kuotele otviettua">
              <font-awesome-icon :icon="['fas', 'spell-check']" />
            </button>
          </div>
        </ExerciseActionsBar>
      </div>

      <aside v-show="!isMobile" class="bank-sticky">
        <div class="pairs-container">
          <button
            v-for="(variant, index) in shuffledVariants"
            :key="index"
            class="btn btn-outline-secondary btn-sm pair-button"
            :disabled="isVariantUsed(variant)"
            @click="selectVariant(variant)"
          >
            {{ variant }}
          </button>
        </div>
      </aside>
    </div>

    <SlotChoiceSheet
      :show="sheetOpen"
      :options="availableVariants"
      title="Valliče"
      :show-clear="sheetShowClear"
      @select="onSheetSelect"
      @clear="onSheetClear"
      @close="closeSheet"
    />
  </div>
</template>

<script>
import HintButton from '@/components/ui/HintButtonComponent.vue';
import ExerciseActionsBar from '@/components/ui/ExerciseActionsBar.vue';
import SlotChoiceSheet from '@/components/ui/SlotChoiceSheet.vue';
import { confettiMixin } from '@/mixins/confettiMixin.js';

const GAP_SPLIT_RE = /(\[\*\d+:[^\]]+\])/;
const GAP_PARSE_RE = /\[\*(\d+):([^\]]+)\]/;
const MOBILE_MQ = '(max-width: 767.98px)';

export default {
  name: 'FillTextSlotsExercise',
  mixins: [confettiMixin],
  components: { HintButton, ExerciseActionsBar, SlotChoiceSheet },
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
    const gapCount = (this.data.text.match(/\[\*\d+:[^\]]+\]/g) || []).length;
    return {
      selectedGapIndex: 0,
      gapAnswers: Array(gapCount).fill(''),
      shuffledVariants: [],
      results: [],
      isShowHints: false,
      hintForField: [],
      isMobile: false,
      sheetOpen: false,
      mediaQuery: null,
    };
  },
  computed: {
    afterWordHtml() {
      return this.data.afterWord || null;
    },
    reuseVariants() {
      return !!this.data.reuseVariants;
    },
    textParts() {
      const parts = this.data.text.split(GAP_SPLIT_RE).filter(Boolean);
      let gapIndex = 0;
      return parts.map((part) => {
        const match = part.match(GAP_PARSE_RE);
        if (match) {
          const item = {
            isGap: true,
            gapIndex,
            width: parseInt(match[1], 10) || 4,
            text: part,
          };
          gapIndex += 1;
          return item;
        }
        return { isGap: false, text: part };
      });
    },
    correctAnswers() {
      const answers = [];
      const re = /\[\*\d+:([^\]]+)\]/g;
      let match;
      while ((match = re.exec(this.data.text)) !== null) {
        answers.push(match[1].split('|'));
      }
      return answers;
    },
    availableVariants() {
      return this.shuffledVariants.filter((v) => !this.isVariantUsed(v));
    },
    sheetShowClear() {
      if (!this.isMobile) return false;
      return !!this.gapAnswers[this.selectedGapIndex];
    },
  },
  created() {
    this.shuffledVariants = this.shuffleArray([...(this.data.variants || [])]);
    this.hintForField = Array(this.correctAnswers.length).fill(false);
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
    shuffleArray(array) {
      const shuffled = array.slice();
      for (let i = shuffled.length - 1; i > 0; i -= 1) {
        const j = Math.floor(Math.random() * (i + 1));
        [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
      }
      return shuffled;
    },
    slotColor(gapIndex) {
      if (this.results[gapIndex] === undefined) return 'black';
      return this.results[gapIndex] ? 'green' : 'red';
    },
    stripHtml(html) {
      return String(html || '').replace(/<[^>]+>/g, '');
    },
    isSentenceStartGap(gapIndex) {
      let before = '';
      for (const part of this.textParts) {
        if (part.isGap && part.gapIndex === gapIndex) break;
        if (part.isGap) {
          before += this.gapAnswers[part.gapIndex] || 'x';
        } else {
          before += this.stripHtml(part.text);
        }
      }
      const trimmed = before.replace(/\s+$/u, '');
      if (!trimmed) return true;
      return /[.!?]["»”']?$/u.test(trimmed);
    },
    formatSlotWord(gapIndex, word) {
      if (!word) return word;
      if (!this.isSentenceStartGap(gapIndex)) return word;
      return word.charAt(0).toLocaleUpperCase() + word.slice(1);
    },
    displayGapAnswer(gapIndex) {
      const raw = this.gapAnswers[gapIndex];
      if (!raw) return '\u00a0';
      return this.formatSlotWord(gapIndex, raw);
    },
    uniqueCorrectLabels(gapIndex) {
      const shown = [];
      for (const answer of this.correctAnswers[gapIndex] || []) {
        const formatted = this.formatSlotWord(gapIndex, answer);
        if (formatted && !shown.includes(formatted)) shown.push(formatted);
      }
      return shown;
    },
    displayCorrectAnswers(gapIndex) {
      return this.uniqueCorrectLabels(gapIndex).join(' / ');
    },
    slotBoxStyle(part) {
      const labels = this.uniqueCorrectLabels(part.gapIndex);
      const longest = Math.max(
        3,
        part.width || 0,
        ...labels.map((label) => label.length),
      );
      // Hint is 0.9em with side padding; keep nowrap text from ellipsis.
      return { minWidth: `${(longest * 0.72 + 1.1).toFixed(2)}em` };
    },
    selectGap(gapIndex) {
      this.selectedGapIndex = gapIndex;
      this.resetResults();
      if (this.isMobile) this.sheetOpen = true;
    },
    clearSlot(gapIndex) {
      const next = this.gapAnswers.slice();
      next[gapIndex] = '';
      this.gapAnswers = next;
      this.selectedGapIndex = gapIndex;
      this.resetResults();
    },
    isVariantUsed(variant) {
      if (this.reuseVariants) return false;
      const idx = this.gapAnswers.indexOf(variant);
      return idx !== -1 && idx !== this.selectedGapIndex;
    },
    selectVariant(variant) {
      if (this.selectedGapIndex === null || this.selectedGapIndex === undefined) return;
      if (this.isVariantUsed(variant)) return;
      const next = this.gapAnswers.slice();
      next[this.selectedGapIndex] = variant;
      this.gapAnswers = next;
      this.resetResults();

      let nextEmpty = next.findIndex((a, i) => i > this.selectedGapIndex && a === '');
      if (nextEmpty === -1) nextEmpty = next.findIndex((a) => a === '');
      if (nextEmpty !== -1) this.selectedGapIndex = nextEmpty;
    },
    onSheetSelect(variant) {
      this.selectVariant(variant);
      this.closeSheet();
    },
    onSheetClear() {
      if (this.selectedGapIndex === null || this.selectedGapIndex === undefined) return;
      this.clearSlot(this.selectedGapIndex);
      // Keep sheet open so learner can pick a new variant for the emptied slot
    },
    closeSheet() {
      this.sheetOpen = false;
    },
    resetResults() {
      this.results = [];
    },
    toggleShowHints(show) {
      this.isShowHints = show;
      this.hintForField = Array(this.correctAnswers.length).fill(!!show);
    },
    checkAnswers() {
      this.results = this.correctAnswers.map((correct, index) =>
        correct.includes(this.gapAnswers[index])
      );
      if (this.results.length && this.results.every(Boolean)) {
        this.launchConfetti();
      }
    },
  },
};
</script>

<style scoped>
.slots-workarea {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(10rem, 1fr);
  gap: 1rem 1.25rem;
  align-items: start;
}

.passage-col {
  min-width: 0;
}

.question-text {
  font-size: 1.125em;
  line-height: 2;
  white-space: pre-wrap;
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

.inline-slot-wrap {
  display: inline-flex;
  align-items: center;
  vertical-align: middle;
  margin: 0 0.35em 0 0.15em;
  position: relative;
}

.slot-box {
  display: inline-block;
  vertical-align: middle;
  margin-right: 0.9em;
}

.pair-slot {
  border: 1px dashed #ddd !important;
  padding: 0.15rem 0.45rem;
  text-align: center;
  display: block;
  width: 100%;
  min-height: 1.75em;
  line-height: 1.4;
  cursor: pointer;
  position: relative;
  z-index: 1;
}

.slot-active {
  border-color: #007bff !important;
  background-color: #e9f5ff !important;
}

.btn-clear {
  padding: 0 0.15rem;
  line-height: 1;
  flex-shrink: 0;
}

.pairs-container {
  display: flex;
  flex-direction: column;
  flex-wrap: nowrap;
  gap: 0.4rem;
  align-items: stretch;
}

.pair-button {
  text-align: left;
  white-space: normal;
  width: 100%;
}

.result-icon {
  width: 1em;
  top: 50%;
  right: 1.2em;
  transform: translateY(-50%);
  z-index: 3;
  line-height: 1;
  pointer-events: none;
}

.slot-box .hint-overlay {
  top: 0;
  left: 0;
  right: 0;
  width: 100%;
  height: calc(100% - 2px);
  line-height: 1.6;
  z-index: 10;
}

@media (max-width: 767.98px) {
  .slots-workarea {
    display: block;
  }

  .slot-box {
    margin-right: 0;
  }

  .result-icon {
    right: 0.35em;
  }
}
</style>
