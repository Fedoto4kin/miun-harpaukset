<template>
    <div class="fill-from-letters-exercise">
        <div
            v-if="animatedWord"
            class="animated-word"
            :style="animatedWordStyle"
        >
            {{ animatedWord }}
        </div>
        <div class="letter-pool" aria-label="Bukvat">
            <span
                v-for="(letter, index) in letterCells"
                :key="'letter-' + index"
                class="letter-cell"
            >
                {{ letter }}
            </span>
        </div>
        <div class="answer-row">
            <span class="blank-field">
                <input
                    ref="answerInput"
                    v-model="answer"
                    class="form-control input-field"
                    :style="inputStyle"
                    autocomplete="off"
                    spellcheck="false"
                    @input="clearResult"
                    @keydown.enter.prevent="checkAnswer"
                />
                <span
                    v-if="result !== undefined"
                    class="result-icon"
                >
                    <font-awesome-icon
                        :icon="result ? ['fas', 'check'] : ['fas', 'xmark']"
                        :class="result ? 'text-success' : 'text-danger'"
                    />
                </span>
            </span>
            <button
                type="button"
                class="btn btn-outline-primary check-btn"
                title="Kuotele otviettua"
                :disabled="checking"
                @click="checkAnswer"
            >
                <font-awesome-icon :icon="['fas', 'check']" />
            </button>
            <div
                v-if="targetCount"
                class="found-progress"
                role="progressbar"
                :aria-valuemin="0"
                :aria-valuemax="targetCount"
                :aria-valuenow="progressValue"
            >
                <div
                    class="found-progress-bar"
                    :style="{ width: progressPercent + '%' }"
                ></div>
            </div>
        </div>
        <div class="found-words">
            <span
                v-for="word in found"
                :key="word"
                class="found-word btn btn-outline-secondary btn-lg"
                :class="{ highlighted: isFoundHighlighted(word) }"
            >
                {{ word }}
                <button
                    type="button"
                    class="dict-link"
                    title="Löydiä šanan šanakniigašta"
                    :aria-label="'Löydiä šanan šanakniigašta: ' + word"
                    @click.stop="openDictionaryPopup(word)"
                >
                    <font-awesome-icon :icon="['fas', 'book']" />
                </button>
            </span>
        </div>
        <div class="d-flex justify-content-between mt-3">
            <div class="btn-group">
                <SpecialCharsButtons @diacrt-click="handleDiacrtButtonClick" />
            </div>
        </div>
    </div>
</template>

<script>
import SpecialCharsButtons from '@/components/ui/SpecialCharsButtons.vue';
import { confettiMixin } from '@/mixins/confettiMixin.js';
import { normalizeExerciseAnswer } from '@/utils/exerciseAnswerNormalize';

const HIGHLIGHT_MS = 2000;
const WORD_ANIMATION_MS = 2000;
const FOUND_REVEAL_MS = 1000;

export default {
    name: 'FillFromLetters',
    components: {
        SpecialCharsButtons
    },
    mixins: [confettiMixin],
    inject: {
        openLessonDictionary: {
            default: null
        }
    },
    props: {
        data: {
            type: Object,
            required: true,
            validator(value) {
                return Boolean(
                    value
                    && typeof value.letters === 'string'
                    && Array.isArray(value.words)
                );
            }
        },
    },
    data() {
        return {
            answer: '',
            result: undefined,
            found: [],
            checking: false,
            highlightedFoundWord: null,
            highlightTimer: null,
            animatedWord: null,
            animatedWordTimer: null,
            pendingFound: [],
            revealTimers: [],
            animationCoords: { top: 0, left: 0 },
            celebrated: false
        };
    },
    computed: {
        letterCells() {
            return String(this.data.letters || '')
                .split('')
                .map((char) => char.toUpperCase());
        },
        animatedWordStyle() {
            return {
                top: `${this.animationCoords.top}px`,
                left: `${this.animationCoords.left}px`
            };
        },
        inputStyle() {
            return {
                color: this.result === undefined ? 'black' : this.result ? 'green' : 'red'
            };
        },
        targetCount() {
            const target = Number(this.data.target);
            const wordCount = (this.data.words || []).length;
            if (!Number.isInteger(target) || target < 1 || wordCount < 1) {
                return 0;
            }
            return Math.min(target, wordCount);
        },
        progressValue() {
            if (!this.targetCount) {
                return 0;
            }
            return Math.min(this.found.length, this.targetCount);
        },
        progressPercent() {
            if (!this.targetCount) {
                return 0;
            }
            return (this.progressValue / this.targetCount) * 100;
        },
        keyByNorm() {
            const map = {};
            (this.data.words || []).forEach((word) => {
                const key = normalizeExerciseAnswer(word);
                if (key && !map[key]) {
                    map[key] = word;
                }
            });
            return map;
        }
    },
    watch: {
        data: {
            immediate: true,
            handler() {
                this.resetGame();
            }
        }
    },
    methods: {
        resetGame() {
            this.answer = '';
            this.result = undefined;
            this.found = [];
            this.checking = false;
            this.highlightedFoundWord = null;
            this.pendingFound = [];
            this.celebrated = false;
            this.clearTimers();
        },
        clearTimers() {
            if (this.highlightTimer) {
                clearTimeout(this.highlightTimer);
                this.highlightTimer = null;
            }
            if (this.animatedWordTimer) {
                clearTimeout(this.animatedWordTimer);
                this.animatedWordTimer = null;
            }
            this.revealTimers.forEach((timer) => clearTimeout(timer));
            this.revealTimers = [];
            this.animatedWord = null;
        },
        clearResult() {
            this.result = undefined;
        },
        matchKey(text) {
            const key = normalizeExerciseAnswer(String(text || '').trim());
            if (!key) {
                return null;
            }
            return this.keyByNorm[key] || null;
        },
        alreadyFound(canonical) {
            const key = normalizeExerciseAnswer(canonical);
            return this.found.concat(this.pendingFound).some(
                (word) => normalizeExerciseAnswer(word) === key
            );
        },
        placeAnimation() {
            const input = this.$refs.answerInput;
            if (!input) {
                return;
            }
            const rect = input.getBoundingClientRect();
            const host = this.$el.getBoundingClientRect();
            this.animationCoords = {
                top: rect.top - host.top + rect.height / 2,
                left: rect.left - host.left + rect.width / 2
            };
        },
        animateWord(word) {
            this.placeAnimation();
            this.animatedWord = String(word || '').toUpperCase();
            if (this.animatedWordTimer) {
                clearTimeout(this.animatedWordTimer);
            }
            this.animatedWordTimer = setTimeout(() => {
                this.animatedWord = null;
                this.animatedWordTimer = null;
            }, WORD_ANIMATION_MS);
        },
        revealFoundWord(canonical) {
            this.pendingFound.push(canonical);
            const timer = setTimeout(() => {
                this.pendingFound = this.pendingFound.filter(
                    (word) => normalizeExerciseAnswer(word) !== normalizeExerciseAnswer(canonical)
                );
                this.found.unshift(canonical);
                this.revealTimers = this.revealTimers.filter((item) => item !== timer);
                this.celebrateIfTargetReached();
            }, FOUND_REVEAL_MS);
            this.revealTimers.push(timer);
        },
        celebrateIfTargetReached() {
            if (!this.targetCount || this.celebrated) {
                return;
            }
            if (this.found.length >= this.targetCount) {
                this.celebrated = true;
                this.launchConfetti();
            }
        },
        isFoundHighlighted(word) {
            return this.highlightedFoundWord
                && normalizeExerciseAnswer(word) === normalizeExerciseAnswer(this.highlightedFoundWord);
        },
        highlightFoundWord(word) {
            this.highlightedFoundWord = word;
            if (this.highlightTimer) {
                clearTimeout(this.highlightTimer);
            }
            this.highlightTimer = setTimeout(() => {
                this.highlightedFoundWord = null;
                this.highlightTimer = null;
            }, HIGHLIGHT_MS);
        },
        focusInput() {
            this.$nextTick(() => {
                const input = this.$refs.answerInput;
                if (input) {
                    input.focus();
                }
            });
        },
        checkAnswer() {
            if (this.checking) {
                return;
            }
            this.checking = true;
            try {
                const canonical = this.matchKey(this.answer);
                if (!canonical) {
                    this.result = false;
                    this.focusInput();
                    return;
                }
                if (this.alreadyFound(canonical)) {
                    this.result = undefined;
                    this.animateWord(canonical);
                    this.highlightFoundWord(canonical);
                    this.answer = '';
                    this.focusInput();
                    return;
                }
                this.animateWord(canonical);
                this.revealFoundWord(canonical);
                this.result = undefined;
                this.answer = '';
                this.focusInput();
            } finally {
                this.checking = false;
            }
        },
        openDictionaryPopup(word) {
            const query = String(word || '').trim();
            if (!query || typeof this.openLessonDictionary !== 'function') {
                return;
            }
            this.openLessonDictionary(query);
        },
        handleDiacrtButtonClick(event) {
            this.clearResult();
            const input = this.$refs.answerInput;
            if (!input) {
                return;
            }
            const char = event.target.dataset.char;
            const position = input.selectionStart == null ? this.answer.length : input.selectionStart;
            this.answer = [
                this.answer.slice(0, position),
                char,
                this.answer.slice(position)
            ].join('');
            this.$nextTick(() => {
                input.focus();
                input.selectionStart = input.selectionEnd = position + 1;
            });
        }
    },
    beforeUnmount() {
        this.clearTimers();
    }
};
</script>

<style scoped>
.fill-from-letters-exercise {
    position: relative;
    font-size: 1.125em;
}

.animated-word {
    position: absolute;
    font-size: 3em;
    font-weight: bold;
    color: #17a2b8;
    opacity: 1;
    animation: wordAnimation 2s ease-out;
    z-index: 99999;
    transform: translate(-50%, -50%);
    pointer-events: none;
}

@keyframes wordAnimation {
    0% {
        font-size: 1em;
        opacity: 0;
    }
    50% {
        font-size: 3em;
        opacity: 1;
    }
    100% {
        font-size: 1em;
        opacity: 0;
    }
}

.letter-pool {
    display: flex;
    flex-wrap: wrap;
    gap: 0.3rem;
    margin-bottom: 1rem;
}

.letter-cell {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 2rem;
    height: 2rem;
    border: 1px solid #ced4da;
    border-radius: 0.25rem;
    font-weight: 600;
    background: #f8f9fa;
}

.answer-row {
    display: flex;
    align-items: center;
    gap: 0.55rem;
    max-width: 32rem;
}

.blank-field {
    position: relative;
    display: inline-block;
    flex: 1 1 10rem;
}

.input-field {
    width: 100%;
    padding-right: 1.75rem;
}

.result-icon {
    position: absolute;
    right: 0.45rem;
    top: 50%;
    transform: translateY(-50%);
    pointer-events: none;
}

.check-btn {
    flex: 0 0 auto;
    width: 2rem;
    height: 2rem;
    padding: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
}

.found-progress {
    flex: 1 1 7rem;
    min-width: 6rem;
    height: 0.7rem;
    border: 1px solid #ced4da;
    border-radius: 999px;
    background: #f8f9fa;
    overflow: hidden;
}

.found-progress-bar {
    height: 100%;
    background: #17a2b8;
    transition: width 0.25s ease;
}

.found-words {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 1rem;
}

.found-word {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
}

.dict-link {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 1.35rem;
    height: 1.35rem;
    padding: 0;
    border: 0;
    background: transparent;
    color: inherit;
    line-height: 1;
    cursor: pointer;
}

.found-words .found-word.highlighted {
    background-color: #abebff;
    border-color: #0aa2c0;
    color: #084c5c;
}

@media (max-width: 767px) {
    .letter-cell {
        width: 1.75rem;
        height: 1.75rem;
    }

    .answer-row {
        max-width: none;
        flex-wrap: wrap;
    }

    .found-progress {
        flex-basis: 100%;
    }
}
</style>
