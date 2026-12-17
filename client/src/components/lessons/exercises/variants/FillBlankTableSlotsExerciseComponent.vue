<template>
    <div class="fill-blank-table-slots-exercise mt-2">
        <div class="table-responsive table-block">
            <table
                class="table table-sm align-bottom"
                :class="data.class ? data.class : 'table-bordered'"
            >
                <tbody>
                    <tr v-for="(row, rowIndex) in parsedTable" :key="rowIndex">
                        <td
                            v-for="(cell, colIndex) in row"
                            :key="colIndex"
                            :class="cell.class"
                            :colspan="cell.colspan || 1"
                            :rowspan="cell.rowspan || 1"
                        >
                            <template
                                v-for="(fragment, fragmentIndex) in cell.fragments"
                                :key="fragmentIndex"
                            >
                                <span
                                    v-if="fragment.type === 'text'"
                                    v-html="fragment.value"
                                />
                                <span
                                    v-else-if="fragment.type === 'span'"
                                    class="form-control mx-1 input-field text-wrap"
                                    :style="{ width: `${spanWidth(fragment.value)}em` }"
                                    v-html="fragment.value ?? '&nbsp;'"
                                />
                                <span
                                    v-else-if="fragment.type === 'slot'"
                                    class="inline-slot-wrap position-relative input-wrapper"
                                    @click="selectSlot(fragment.slotIndex)"
                                >
                                    <span
                                        class="slot-box position-relative"
                                        :style="{ minWidth: `${Math.max(fragment.placeholderLength, 4)}ch` }"
                                    >
                                        <span
                                            class="pair-slot bg-light form-control"
                                            :class="{
                                                'slot-active': selectedSlotIndex === fragment.slotIndex,
                                                'slot-ok': slotResults[fragment.slotIndex] === true,
                                                'slot-bad': slotResults[fragment.slotIndex] === false,
                                            }"
                                            :style="{ color: slotResultColor(fragment.slotIndex) }"
                                        >
                                            {{ slotAnswers[fragment.slotIndex] || '\u00a0' }}
                                        </span>
                                    </span>
                                    <button
                                        type="button"
                                        class="btn btn-link btn-clear btn-sm"
                                        :class="{
                                            'text-black': !!slotAnswers[fragment.slotIndex],
                                            'text-secondary': !slotAnswers[fragment.slotIndex],
                                        }"
                                        :disabled="!slotAnswers[fragment.slotIndex]"
                                        @click.stop="clearSlot(fragment.slotIndex)"
                                    >
                                        <font-awesome-icon :icon="['fas', 'delete-left']" />
                                    </button>
                                    <span
                                        v-if="slotResults[fragment.slotIndex] !== undefined"
                                        class="position-absolute result-icon slot-result-icon"
                                    >
                                        <font-awesome-icon
                                            :icon="slotResults[fragment.slotIndex] ? ['fas', 'check'] : ['fas', 'xmark']"
                                            :class="slotResults[fragment.slotIndex] ? 'text-success' : 'text-danger'"
                                        />
                                    </span>
                                </span>
                                <span
                                    v-else
                                    class="position-relative input-wrapper"
                                >
                                    <input
                                        v-model="blankAnswers[fragment.blankIndex]"
                                        :ref="'blankField' + fragment.blankIndex"
                                        :style="{
                                            width: `${fragment.placeholderLength}ch`,
                                            color: blankResultColor(fragment.blankIndex),
                                        }"
                                        class="form-control mx-1 input-field"
                                        @input="clearCheckResults"
                                        @focus="handleBlankFocus(fragment.blankIndex)"
                                        @blur="handleBlankBlur(fragment.blankIndex)"
                                    />
                                    <div
                                        v-if="isShowHints && hintForBlank[fragment.blankIndex]"
                                        class="hint-overlay"
                                        :style="{ width: `${fragment.placeholderLength}ch` }"
                                    >
                                        {{ fragment.correctAnswers.join(', ') }}
                                    </div>
                                    <span
                                        v-if="blankResults[fragment.blankIndex] !== undefined"
                                        class="position-absolute result-icon"
                                    >
                                        <font-awesome-icon
                                            :icon="blankResults[fragment.blankIndex] ? ['fas', 'check'] : ['fas', 'xmark']"
                                            :class="blankResults[fragment.blankIndex] ? 'text-success' : 'text-danger'"
                                        />
                                    </span>
                                </span>
                            </template>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div v-if="afterWordHtml" class="afterwords-section mt-2">
            <div v-html="afterWordHtml"></div>
        </div>

        <div v-if="shuffledVariants.length" class="divider mt-1">
            <hr />
        </div>

        <div v-if="shuffledVariants.length" class="pairs-container fixed-height mt-3">
            <button
                v-for="(variant, index) in shuffledVariants"
                :key="index"
                type="button"
                class="btn btn-outline-secondary btn-sm pair-button"
                :disabled="isVariantUsed(variant)"
                @click="selectVariant(variant)"
            >
                {{ variant }}
            </button>
        </div>

        <div class="d-flex justify-content-between mt-3">
            <div class="btn-group">
                <SpecialCharsButtons @diacrt-click="handleDiacrtButtonClick" />
            </div>
            <div v-if="hasCheck" class="btn-group">
                <HintButton @show-hint="toggleShowHints" />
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
import HintButton from '@/components/ui/HintButtonComponent.vue';
import { confettiMixin } from '@/mixins/confettiMixin.js';
import { answersMatch } from '@/utils/exerciseAnswerNormalize';

// [*n:ANSWERS] parking slot (free if '-') | [n*:ANSWERS{PREFILLED}] blank | {TEXT} span
const FRAGMENT_RE = /\[\*(\d+):([^\]{]+)\]|\[(\d+)\*:([^\]{]+)({[^}]+})?\]|\{([^}]+)\}/g;

function parseFragments(content, counters) {
    if (!content) {
        return [];
    }
    const fragments = [];
    let lastIndex = 0;
    const re = new RegExp(FRAGMENT_RE.source, 'g');
    let match;

    while ((match = re.exec(content)) !== null) {
        if (match.index > lastIndex) {
            fragments.push({ type: 'text', value: content.slice(lastIndex, match.index) });
        }

        if (match[1] !== undefined) {
            const widthHint = Number(match[1]) || 4;
            fragments.push({
                type: 'slot',
                slotIndex: counters.slot,
                // slot holds a bank word; marker n ≈ animal length, +2 for padding
                placeholderLength: widthHint + 2,
                correctAnswers: match[2].split('|'),
            });
            counters.slot += 1;
        } else if (match[3] !== undefined) {
            const prefilledValue = match[5] ? match[5].slice(1, -1) : '';
            const correctAnswers = match[4].split('|');
            const markerWidth = Number(match[3]) || 0;
            const contentWidth = Math.max(
                markerWidth,
                prefilledValue.length,
                ...correctAnswers.map((ans) => ans.length)
            );
            fragments.push({
                type: 'blank',
                blankIndex: counters.blank,
                // fit longest key/prefill; +3 covers form-control padding + 1 char spare
                placeholderLength: contentWidth + 3,
                correctAnswers,
                prefilledValue,
            });
            counters.blank += 1;
        } else if (match[6] !== undefined) {
            fragments.push({ type: 'span', value: match[6] });
        }

        lastIndex = match.index + match[0].length;
    }

    if (lastIndex < content.length) {
        fragments.push({ type: 'text', value: content.slice(lastIndex) });
    }

    return fragments;
}

export default {
    name: 'FillBlankTableSlotsExerciseComponent',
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
            default: true,
        },
    },
    data() {
        return {
            slotAnswers: [],
            slotResults: [],
            slotMeta: [],
            blankAnswers: [],
            blankMeta: [],
            blankResults: [],
            hintForBlank: [],
            selectedSlotIndex: 0,
            activeBlankIndex: null,
            shuffledVariants: [],
            isShowHints: false,
        };
    },
    computed: {
        afterWordHtml() {
            return this.data.afterWord || null;
        },
        // Free Ken?-style slots ([*n:-]) keep chips reusable; keyed slots consume chips.
        slotsConsumeVariants() {
            return this.slotMeta.some(
                (meta) => !(meta.correctAnswers.length === 1 && meta.correctAnswers[0] === '-')
            );
        },
        parsedTable() {
            const counters = { slot: 0, blank: 0 };
            return (this.data.table || []).map((row) =>
                row.map((cell) => ({
                    class: cell.class,
                    colspan: cell.colspan,
                    rowspan: cell.rowspan,
                    fragments: parseFragments(cell.content, counters),
                }))
            );
        },
    },
    created() {
        this.initState();
    },
    methods: {
        spanWidth(exampleString) {
            return String(exampleString || '').replace(/<\/?[^>]+(>|$)/g, '').length * 0.7;
        },

        isFreeSlotMeta(meta) {
            return meta.correctAnswers.length === 1 && meta.correctAnswers[0] === '-';
        },

        isVariantUsed(variant) {
            if (!this.slotsConsumeVariants) {
                return false;
            }
            return this.slotAnswers.some((ans) => ans === variant);
        },

        initState() {
            const counters = { slot: 0, blank: 0 };
            const blanks = [];
            const slots = [];
            (this.data.table || []).forEach((row) => {
                row.forEach((cell) => {
                    parseFragments(cell.content, counters).forEach((fragment) => {
                        if (fragment.type === 'slot') {
                            slots.push(fragment);
                        } else if (fragment.type === 'blank') {
                            blanks.push(fragment);
                        }
                    });
                });
            });
            this.slotMeta = slots;
            this.slotAnswers = Array(slots.length).fill('');
            this.slotResults = Array(slots.length).fill(undefined);
            this.blankMeta = blanks;
            this.blankAnswers = blanks.map((b) => b.prefilledValue || '');
            this.blankResults = blanks.map(() => undefined);
            this.hintForBlank = blanks.map(() => false);
            this.selectedSlotIndex = slots.length ? 0 : null;
            this.shuffledVariants = this.shuffleArray([...(this.data.variants || [])]);
        },

        shuffleArray(array) {
            const shuffled = array.slice();
            for (let i = shuffled.length - 1; i > 0; i -= 1) {
                const j = Math.floor(Math.random() * (i + 1));
                [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
            }
            return shuffled;
        },

        selectSlot(slotIndex) {
            this.selectedSlotIndex = slotIndex;
        },

        clearSlot(slotIndex) {
            const next = this.slotAnswers.slice();
            next[slotIndex] = '';
            this.slotAnswers = next;
            this.selectedSlotIndex = slotIndex;
            this.clearCheckResults();
        },

        selectVariant(variant) {
            if (this.selectedSlotIndex === null || this.selectedSlotIndex === undefined) {
                return;
            }
            // Reusable chips: never consume; same animal may fill many slots
            const next = this.slotAnswers.slice();
            next[this.selectedSlotIndex] = variant;
            this.slotAnswers = next;
            this.clearCheckResults();

            let nextEmpty = next.findIndex((a, i) => i > this.selectedSlotIndex && a === '');
            if (nextEmpty === -1) {
                nextEmpty = next.findIndex((a) => a === '');
            }
            if (nextEmpty !== -1) {
                this.selectedSlotIndex = nextEmpty;
            }
        },

        isSlotFilled(slotIndex) {
            return String(this.slotAnswers[slotIndex] || '').trim().length > 0;
        },

        slotResultColor(slotIndex) {
            if (this.slotResults[slotIndex] === undefined) {
                return 'black';
            }
            return this.slotResults[slotIndex] ? 'green' : 'red';
        },

        blankResultColor(blankIndex) {
            if (this.blankResults[blankIndex] === undefined) {
                return 'black';
            }
            return this.blankResults[blankIndex] ? 'green' : 'red';
        },

        clearBlankResults() {
            this.blankResults = this.blankMeta.map(() => undefined);
        },

        clearCheckResults() {
            this.clearBlankResults();
            this.slotResults = this.slotAnswers.map(() => undefined);
        },

        toggleShowHints(show) {
            this.isShowHints = show;
            document.querySelectorAll('.input-field').forEach((input) => {
                input.blur();
            });
            this.hintForBlank = this.blankMeta.map(() => !!show);
        },

        checkAnswers() {
            this.clearCheckResults();
            let allCorrect = true;
            let checkedCount = 0;

            // [*n:-] → any non-empty; [*n:ANSWERS] → match key (normalize soft sign)
            this.slotResults = this.slotAnswers.map((answer, index) => {
                checkedCount += 1;
                const meta = this.slotMeta[index];
                const ok = this.isFreeSlotMeta(meta)
                    ? this.isSlotFilled(index)
                    : answersMatch(answer, meta.correctAnswers);
                if (!ok) {
                    allCorrect = false;
                }
                return ok;
            });

            const results = this.blankMeta.map((meta, index) => {
                checkedCount += 1;
                const ok = answersMatch(this.blankAnswers[index], meta.correctAnswers);
                if (!ok) {
                    allCorrect = false;
                }
                return ok;
            });
            this.blankResults = results;
            if (checkedCount > 0 && allCorrect) {
                this.launchConfetti();
            }
        },

        handleBlankFocus(blankIndex) {
            this.activeBlankIndex = blankIndex;
            if (this.isShowHints) {
                const next = this.hintForBlank.slice();
                next[blankIndex] = true;
                this.hintForBlank = next;
            }
        },

        handleBlankBlur(blankIndex) {
            if (this.isShowHints) {
                const next = this.hintForBlank.slice();
                next[blankIndex] = false;
                this.hintForBlank = next;
            }
        },

        handleDiacrtButtonClick(event) {
            this.clearCheckResults();
            if (this.activeBlankIndex === null) {
                return;
            }
            const char = event.target.dataset.char;
            const refKey = `blankField${this.activeBlankIndex}`;
            const activeElement = this.$refs[refKey]?.[0];
            if (!activeElement) {
                return;
            }
            const position = activeElement.selectionStart;
            const current = this.blankAnswers[this.activeBlankIndex] || '';
            const updatedText = [
                current.slice(0, position),
                char,
                current.slice(position),
            ].join('');
            const next = this.blankAnswers.slice();
            next[this.activeBlankIndex] = updatedText;
            this.blankAnswers = next;
            this.$nextTick(() => {
                activeElement.focus();
                activeElement.selectionStart = activeElement.selectionEnd = position + 1;
            });
        },
    },
};
</script>

<style scoped>
.fill-blank-table-slots-exercise {
    font-size: 1.1em;
}

.fill-blank-table-slots-exercise table {
    width: max-content;
    max-width: 100%;
}

.input-field {
    display: inline-block;
    width: auto;
    min-width: 40px;
    border: none;
    border-bottom: 1px solid #ccc;
    outline: none;
    box-shadow: none;
    padding: 0 5px 0 0.3em;
    font-size: 1em;
    margin: 0 0.2em;
    text-align: center;
    position: relative;
    z-index: 1;
}

.inline-slot-wrap {
    display: inline-flex;
    align-items: center;
    vertical-align: middle;
    margin: 0.15rem auto 0;
    position: relative;
}

.slot-box {
    display: inline-block;
    vertical-align: middle;
    margin-right: 0.5em;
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

.slot-ok {
    border-color: #198754 !important;
}

.slot-bad {
    border-color: #dc3545 !important;
}

.slot-result-icon {
    /* sit past the clear button without widening the table */
    right: 0.15em;
}

.btn-clear {
    padding: 0 0.15rem;
    line-height: 1;
    flex-shrink: 0;
}

.pairs-container {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    justify-content: center;
}

.pairs-container.fixed-height {
    min-height: 2.5em;
    align-items: flex-start;
}

.pair-button {
    text-align: left;
    white-space: nowrap;
}

.divider {
    width: 100%;
}

.result-icon {
    top: 50%;
    transform: translateY(-50%);
    right: 0;
    z-index: 3;
}

td.text-center .inline-slot-wrap {
    display: inline-flex;
}

td.text-center .input-wrapper {
    display: inline-block;
    margin: 0.15rem auto 0;
    vertical-align: top;
    /* reserve space for ✓/✗ so check does not widen the table / parent scroll */
    padding-right: 1.15em;
}

td.text-center .input-field.mx-1 {
    margin-left: 0 !important;
    margin-right: 0 !important;
}
</style>
