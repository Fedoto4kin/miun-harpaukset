<template>
  <div class="fill-blank-text-exercise">
    <p v-if="data.title" class="exercise-title mb-3" v-html="data.title"></p>
    <div v-if="parsedExample.length" class="example-section">
      <div class="example-text">
        <div v-for="(sentence, sentenceIndex) in parsedExample" :key="'ex-' + sentenceIndex"
          class="sentence-row" :class="sentenceRowClass(sentence)">
          <div v-for="(part, partIndex) in sentence" :key="partIndex" class="part position-relative"
            :class="part.type === 'text' ? 'part-text' : 'part-blank'">
            <span v-if="part.type === 'text'" v-html="part.value"></span>
            <template v-else>
              <span class="form-control input-field" disabled
                :style="inlineBlankStyle(sentence, part)">{{ part.correctAnswers.join('|') }}</span>
              <span v-if="part.trailing" class="blank-trailing">{{ part.trailing }}</span>
            </template>
          </div>
        </div>
      </div>
    </div>
    <div
      v-for="(textObj, textIndex) in parsedTexts"
      :key="textIndex"
      class="text-section"
      :class="{ 'text-section--spaced': textObj.example.length || textObj.exampleAfter.length }"
    >
      <div v-if="textObj.example.length" class="example-section">
        <div class="example-text">
          <div v-for="(sentence, sentenceIndex) in textObj.example" :key="'gex-' + textIndex + '-' + sentenceIndex"
            class="sentence-row" :class="sentenceRowClass(sentence)">
            <div v-for="(part, partIndex) in sentence" :key="partIndex" class="part position-relative"
              :class="part.type === 'text' ? 'part-text' : 'part-blank'">
              <span v-if="part.type === 'text'" v-html="part.value"></span>
              <template v-else>
                <span class="form-control input-field" disabled
                  :style="inlineBlankStyle(sentence, part)">{{ part.correctAnswers.join('|') }}</span>
                <span v-if="part.trailing" class="blank-trailing">{{ part.trailing }}</span>
              </template>
            </div>
          </div>
        </div>
      </div>
      <div v-for="(sentence, sentenceIndex) in textObj.text" :key="sentenceIndex"
        class="sentence-row" :class="sentenceRowClass(sentence)">
        <div v-for="(part, partIndex) in sentence" :key="partIndex"
          class="part position-relative input-wrapper"
          :class="part.type === 'text' ? 'part-text' : 'part-blank'">
          <span v-if="part.type === 'text'" v-html="part.value"></span>
          <template v-else-if="part.isExample">
            <span class="form-control input-field input-field--example" disabled
              :style="inlineBlankStyle(sentence, part)">{{ part.correctAnswers.join('|') }}</span>
            <span v-if="part.trailing" class="blank-trailing">{{ part.trailing }}</span>
          </template>
          <template v-else>
            <span
              class="blank-field"
              :class="{ 'blank-field--with-note': part.prefillNote }"
              :style="inlineBlankStyle(sentence, part)"
            >
              <input v-model="userAnswers[textIndex][sentenceIndex][partIndex]"
                :ref="'inputField' + textIndex + '-' + sentenceIndex + '-' + partIndex" :style="{
                  color: results[textIndex][sentenceIndex][partIndex] === undefined ? 'black' : results[textIndex][sentenceIndex][partIndex] ? 'green' : 'red'
                }" class="form-control input-field" @input="handleInputChange"
                @focus="handleFocus(textIndex, sentenceIndex, partIndex)"
                @blur="handleBlur(textIndex, sentenceIndex, partIndex)" />

              <!-- Подсказка ровно по боксу input (не по всей part) -->
              <div
                v-if="isShowHints && hintForField[textIndex]?.[sentenceIndex]?.[partIndex]"
                class="hint-overlay"
              >
                {{ part.correctAnswers.join(', ') }}
              </div>

              <span
                v-if="results[textIndex][sentenceIndex][partIndex] !== undefined"
                class="result-icon"
                :class="part.prefillNote ? 'result-icon--before-note' : 'position-absolute'"
              >
                <font-awesome-icon
                  :icon="results[textIndex][sentenceIndex][partIndex] ? ['fas', 'check'] : ['fas', 'xmark']"
                  :class="results[textIndex][sentenceIndex][partIndex] ? 'text-success' : 'text-danger'" />
              </span>
              <span
                v-if="part.prefillNote"
                class="blank-prefill-note text-muted"
              ><em>({{ part.prefillNote }})</em></span>
            </span>
            <span v-if="part.trailing" class="blank-trailing">{{ part.trailing }}</span>
          </template>
        </div>
      </div>
      <div v-if="textObj.exampleAfter.length" class="example-section example-section--after">
        <div class="example-text">
          <div v-for="(sentence, sentenceIndex) in textObj.exampleAfter" :key="'gexa-' + textIndex + '-' + sentenceIndex"
            class="sentence-row" :class="sentenceRowClass(sentence)">
            <div v-for="(part, partIndex) in sentence" :key="partIndex" class="part position-relative"
              :class="part.type === 'text' ? 'part-text' : 'part-blank'">
              <span v-if="part.type === 'text'" v-html="part.value"></span>
              <template v-else>
                <span class="form-control input-field" disabled
                  :style="inlineBlankStyle(sentence, part)">{{ part.correctAnswers.join('|') }}</span>
                <span v-if="part.trailing" class="blank-trailing">{{ part.trailing }}</span>
              </template>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div v-if="parsedAterWord" class="afterwords-section">
      <div v-html="parsedAterWord"></div>
    </div>

    <div class="d-flex justify-content-between mt-3">
      <div class="btn-group">
        <SpecialCharsButtons @diacrt-click="handleDiacrtButtonClick" />
      </div>
      <div v-if="hasCheck" class="btn-group">
        <HintButton @show-hint="toggleShowHints" />
        <button class="btn btn-outline-primary" @click="checkAnswers" title="Kuotele otviettua">
          <font-awesome-icon :icon="['fas', 'spell-check']" />
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import SpecialCharsButtons from '@/components/ui/SpecialCharsButtons.vue';
import HintButton from '@/components/ui/HintButtonComponent.vue';
import { confettiMixin } from '@/mixins/confettiMixin.js';
import { answersMatch } from '@/utils/exerciseAnswerNormalize';

export default {
  name: 'FillBlankTextExercise',
  mixins: [confettiMixin],
  components: {
    SpecialCharsButtons,
    HintButton,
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
      userAnswers: [],
      results: [],
      isShowHints: false,
      activeTextIndex: null,
      activeSentenceIndex: null,
      activePartIndex: null,
      hintForField: [],
      focusedFields: []
    };
  },
  computed: {
    parsedExample() {
      return this.data.example ? this.parseText([this.data.example]) : [];
    },
    parsedAterWord() {
      return this.data.afterWord ?? null;
    },
    parsedTexts() {
      if (!this.data.texts) {
        return [];
      }
      return this.data.texts.map((textObj) => {
        const toLines = (raw) => {
          if (Array.isArray(raw)) return raw.filter(Boolean);
          return raw ? [raw] : [];
        };
        const exampleLines = toLines(textObj.example);
        const exampleAfterLines = toLines(textObj.exampleAfter);
        return {
          hint: textObj.hint,
          example: exampleLines.length ? this.parseText(exampleLines) : [],
          exampleAfter: exampleAfterLines.length ? this.parseText(exampleAfterLines) : [],
          text: this.parseText(this.normalizeTextLines(textObj.text)),
        };
      });
    },
  },
  methods: {
    /**
     * text[] items:
     * - string — целая строка (как раньше; всегда свой ряд)
     * - { content|text, newLine? } — блок; newLine:true начинает новый ряд
     */
    normalizeTextLines(items) {
      if (!items || !items.length) return [];
      const lines = [];
      let buf = [];
      const flush = () => {
        if (!buf.length) return;
        lines.push(buf.join(' '));
        buf = [];
      };
      items.forEach((item, index) => {
        if (typeof item === 'string') {
          flush();
          if (item) lines.push(item);
          return;
        }
        if (!item || typeof item !== 'object') return;
        const content = item.content ?? item.text ?? '';
        if (!content) return;
        if (index === 0 || !buf.length) {
          buf = [content];
          return;
        }
        if (item.newLine) {
          flush();
          buf = [content];
        } else {
          buf.push(content);
        }
      });
      flush();
      return lines;
    },
    // Только «[вопрос] слова [ответ]» (как /lessons/3/55) — иначе обычный inline.
    // Prefill/note — обычные пропуски рассказа, не парный ряд.
    isPairSentence(sentence) {
      if (!sentence || sentence.length !== 3) return false;
      const first = sentence[0];
      const last = sentence[2];
      if (first.type !== 'blank' || sentence[1].type !== 'text' || last.type !== 'blank') {
        return false;
      }
      return !(
        first.prefilledValue
        || first.prefillNote
        || last.prefilledValue
        || last.prefillNote
      );
    },
    sentenceRowClass(sentence) {
      return this.isPairSentence(sentence) ? 'sentence-row--pair' : 'sentence-row--inline';
    },
    inlineBlankStyle(sentence, part) {
      if (this.isPairSentence(sentence)) return {};
      let units = part.placeholderLength;
      if (part.prefillNote) {
        // место под « (note)» внутри того же бокса
        units += String(part.prefillNote).length + 3;
      }
      return { width: `${units * 0.6}em` };
    },
    parseText(textArray) {
      const regex = /\[(\d+)\*:([^\]{]+)({[^}]+})?\]/g;
      return textArray.map((sentence) => {
        const parts = [];
        let lastIndex = 0;
        let match;
        while ((match = regex.exec(sentence)) !== null) {
          if (match.index > lastIndex) {
            parts.push({
              type: 'text',
              value: sentence.slice(lastIndex, match.index),
            });
          }
          const prefilledRaw = match[3] ? match[3].slice(1, -1) : '';
          const isExample = prefilledRaw === 'ex';
          // {prefill|note} — note рисуется muted italic в боксе поля, в value не входит
          let prefilledValue = isExample ? '' : prefilledRaw;
          let prefillNote = '';
          if (!isExample && prefilledRaw.includes('|')) {
            const pipe = prefilledRaw.indexOf('|');
            prefilledValue = prefilledRaw.slice(0, pipe);
            prefillNote = prefilledRaw.slice(pipe + 1);
          }
          parts.push({
            type: 'blank',
            id: match[1],
            placeholderLength: Number(match[1]) + 2,
            correctAnswers: match[2].split('|'),
            prefilledValue,
            prefillNote,
            isExample,
            trailing: '',
          });
          lastIndex = match.index + match[0].length;
        }
        if (lastIndex < sentence.length) {
          parts.push({
            type: 'text',
            value: sentence.slice(lastIndex),
          });
        }
        return this.glueTrailingPunctuation(parts);
      });
    },
    // Запятая/точка после input — отдельный flex-item и уезжает на новую строку; клеим к blank.
    glueTrailingPunctuation(parts) {
      const glued = [];
      const punctRe = /^([,.;:!?…]+)(\s*)/;
      for (const part of parts) {
        if (
          part.type === 'text'
          && glued.length
          && glued[glued.length - 1].type === 'blank'
        ) {
          const m = part.value.match(punctRe);
          if (m) {
            const prev = glued[glued.length - 1];
            prev.trailing = (prev.trailing || '') + m[1] + m[2];
            const rest = part.value.slice(m[0].length);
            if (rest) {
              glued.push({ type: 'text', value: rest });
            }
            continue;
          }
        }
        glued.push(part);
      }
      return glued;
    },
    parseData() {
      this.userAnswers = this.parsedTexts.map((textObj) =>
        textObj.text.map((sentence) =>
          sentence.map((part) => (
            part.type === 'blank' && !part.isExample ? part.prefilledValue : ''
          ))
        )
      );
      this.results = this.parsedTexts.map((textObj) =>
        textObj.text.map((sentence) =>
          sentence.map(() => undefined)
        )
      );
      this.hintForField = this.parsedTexts.map((textObj) =>
        textObj.text.map((sentence) =>
          sentence.map(() => false)
        )
      );
      this.focusedFields = this.parsedTexts.map((textObj) =>
        textObj.text.map((sentence) =>
          sentence.map(() => false)
        )
      );
    },
    clearResult() {
      this.results = this.parsedTexts.map((textObj) =>
        textObj.text.map((sentence) =>
          sentence.map(() => undefined)
        )
      );
    },
    toggleShowHints(show) {
      this.isShowHints = show;
      document.querySelectorAll('.input-field').forEach(input => {
        input.blur();
      });

      if (show) {
        this.hintForField = this.parsedTexts.map((textObj) =>
          textObj.text.map((sentence) =>
            sentence.map((part) =>
              part.type === 'blank' && !part.isExample
            )
          )
        );
      } else {
        this.hintForField = this.parsedTexts.map((textObj) =>
          textObj.text.map((sentence) =>
            sentence.map(() => false)
          )
        );
      }
    },
    checkAnswers() {
      this.clearResult();
      let allCorrect = true;
      this.parsedTexts.forEach((textObj, textIndex) => {
        textObj.text.forEach((sentence, sentenceIndex) => {
          sentence.forEach((part, partIndex) => {
            if (part.type === 'blank' && !part.isExample) {
              const isCorrect = answersMatch(
                this.userAnswers[textIndex][sentenceIndex][partIndex],
                part.correctAnswers
              );
              this.results[textIndex][sentenceIndex][partIndex] = isCorrect;
              if (!isCorrect) {
                allCorrect = false;
              }
            }
          });
        });
      });
      if (allCorrect) {
        this.launchConfetti();
      }
    },
    handleFocus(textIndex, sentenceIndex, partIndex) {
      this.activeTextIndex = textIndex;
      this.activeSentenceIndex = sentenceIndex;
      this.activePartIndex = partIndex;

      if (!this.focusedFields[textIndex]) {
        this.focusedFields[textIndex] = [];
      }
      if (!this.focusedFields[textIndex][sentenceIndex]) {
        this.focusedFields[textIndex][sentenceIndex] = [];
      }
      this.focusedFields[textIndex][sentenceIndex][partIndex] = true;

      if (this.isShowHints) {
        if (!this.hintForField[textIndex]) {
          this.hintForField[textIndex] = [];
        }
        if (!this.hintForField[textIndex][sentenceIndex]) {
          this.hintForField[textIndex][sentenceIndex] = [];
        }
        this.hintForField[textIndex][sentenceIndex][partIndex] = true;
      }
    },
    handleBlur(textIndex, sentenceIndex, partIndex) {
      if (this.focusedFields[textIndex] && this.focusedFields[textIndex][sentenceIndex]) {
        this.focusedFields[textIndex][sentenceIndex][partIndex] = false;
      }

      if (this.isShowHints) {
        if (this.hintForField[textIndex] && this.hintForField[textIndex][sentenceIndex]) {
          this.hintForField[textIndex][sentenceIndex][partIndex] = false;
        }
      }
    },
    handleInputChange() {
      this.clearResult();
    },
    handleDiacrtButtonClick(event) {
      this.clearResult();
      if (this.activeTextIndex === null || this.activeSentenceIndex === null || this.activePartIndex === null) {
        console.error('No active input field.');
        return;
      }
      const char = event.target.dataset.char;
      const activeElement = this.$refs[`inputField${this.activeTextIndex}-${this.activeSentenceIndex}-${this.activePartIndex}`][0];
      if (activeElement) {
        const position = activeElement.selectionStart;
        const updatedText = [
          activeElement.value.slice(0, position),
          char,
          activeElement.value.slice(position),
        ].join('');
        this.userAnswers[this.activeTextIndex][this.activeSentenceIndex][this.activePartIndex] = updatedText;
        this.$nextTick(() => {
          activeElement.focus();
          activeElement.selectionStart = activeElement.selectionEnd = position + 1;
        });
      }
    },
  },
  created() {
    this.parseData();
  },
};
</script>

<style scoped>
.exercise-title {
  color: #2c3e50;
  font-weight: 600;
}

.fill-blank-text-exercise {
  font-size: 1.125em;
  overflow-x: clip;
}

/* Курсив справа выступает за бокс; overflow-x: clip иначе срезает хвост букв */
.afterwords-section {
  padding-right: 0.3em;
  padding-bottom: 0.15em;
}

.text-section--spaced {
  margin-bottom: 1.25rem;
}

.example-section {
  margin-bottom: 0.35rem;
}

.example-section .input-field:disabled,
.input-field--example:disabled {
  background: transparent;
  opacity: 1;
  color: #2c3e50;
  font-weight: 600;
  cursor: default;
}

.sentence-row--inline {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  margin-bottom: 0.5rem;
  padding-right: 0.5rem;
  width: 100%;
}

.sentence-row--inline .part-blank {
  display: inline-flex;
  flex-wrap: nowrap;
  align-items: center;
  white-space: nowrap;
  max-width: 100%;
}

.sentence-row--inline .blank-field {
  margin: 0 0.15em 0 0.2em;
  min-width: 40px;
}

.sentence-row--inline .input-field {
  display: block;
  width: 100%;
  min-width: 0;
  margin: 0;
}

.blank-trailing {
  flex: 0 0 auto;
  white-space: pre;
}

.sentence-row--pair {
  display: flex;
  flex-wrap: nowrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem 0.75rem;
  margin-bottom: 0.65rem;
  min-width: 0;
}

.sentence-row--pair .part-blank {
  flex: 1 1 0;
  min-width: 0;
}

.sentence-row--pair .part-text {
  flex: 0 1 auto;
  text-align: center;
  min-width: 0;
}

.sentence-row--pair .blank-field {
  display: block;
  width: 100%;
  min-width: 0;
}

.sentence-row--pair .input-field {
  display: block;
  width: 100%;
  min-width: 0;
}

.blank-field {
  position: relative;
  display: inline-block;
  vertical-align: baseline;
  max-width: 100%;
}

.blank-field--with-note {
  display: inline-flex;
  align-items: baseline;
  gap: 0.2em;
  border-bottom: 1px solid #ccc;
  padding: 0.15rem 0.35rem;
  box-sizing: border-box;
}

.blank-field--with-note .input-field {
  border-bottom: none;
  padding: 0;
  flex: 1 1 auto;
  min-width: 2.5em;
  text-align: center;
}

.blank-prefill-note {
  flex: 0 0 auto;
  white-space: nowrap;
  pointer-events: none;
  line-height: 1.5;
  font-size: 1em;
}

.input-field {
  border: none;
  border-bottom: 1px solid #ccc;
  outline: none;
  box-shadow: none;
  padding: 0.15rem 0.35rem;
  font-size: 1em;
  line-height: 1.5;
  position: relative;
  z-index: 1;
  text-align: center;
}

.hint-overlay {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  pointer-events: none;
  /* z-index: глобально в hint-styles.css (выше ✓/✗) */
  box-sizing: border-box;
  padding: 0.15rem 0.35rem;
  font-size: 1em;
  line-height: 1.5;
  font-family: inherit;
  font-weight: inherit;
  letter-spacing: inherit;
  text-align: center;
  color: #6c757d;
}

.result-icon {
  top: 50%;
  transform: translateY(-50%);
  right: 0.1em;
  /* z-index: глобально в hint-styles.css */
}

/* С (kieldo): ✓/✗ сразу после ввода, до пометки */
.result-icon--before-note {
  position: static;
  top: auto;
  right: auto;
  transform: none;
  flex: 0 0 auto;
  line-height: 1;
  margin: 0 0.05em;
}

/* Парные строки на мобилке: вопрос → слова → ответ в одной карточке */
@media (max-width: 767.98px) {
  .sentence-row--pair {
    flex-direction: column;
    align-items: stretch;
    justify-content: flex-start;
    gap: 0.35rem;
    margin-bottom: 1rem;
    padding: 0.65rem 0.75rem;
    border: 1px solid #e9ecef;
    border-radius: 0.5rem;
    background: #fafbfc;
  }

  .sentence-row--pair .part-blank,
  .sentence-row--pair .part-text {
    flex: 0 0 auto;
    width: 100%;
  }

  .sentence-row--pair .part-text {
    font-size: 0.95em;
    color: #495057;
    padding: 0.15rem 0;
  }

  .sentence-row--pair .input-field {
    text-align: left;
  }
}
</style>