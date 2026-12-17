<template>
    <div
        class="fill-blank-table-exercise mt-2"
        :class="{
            'multi-tables': tableBlocks.length > 1,
            'cycle-mode': hasCycle,
        }"
    >
        <div v-if="hasCycle" class="cycle-fill">
            <div class="cycle-pair">
                <div
                    v-for="person in cyclePeople"
                    :key="person.id"
                    class="cycle-diagram"
                >
                    <div class="cycle-ring">
                        <svg class="cycle-arrows" viewBox="0 0 100 100" aria-hidden="true">
                            <defs>
                                <marker
                                    :id="`cycle-arr-${person.id}`"
                                    markerWidth="5"
                                    markerHeight="5"
                                    refX="4"
                                    refY="2.5"
                                    orient="auto"
                                >
                                    <path d="M0,0 L5,2.5 L0,5 Z" fill="currentColor" />
                                </marker>
                            </defs>
                            <path
                                d="M50,14 A36,36 0 0 1 84.2,38.9"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="1.4"
                                :marker-end="`url(#cycle-arr-${person.id})`"
                            />
                            <path
                                d="M84.2,38.9 A36,36 0 0 1 71.2,78.1"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="1.4"
                                :marker-end="`url(#cycle-arr-${person.id})`"
                            />
                            <path
                                d="M71.2,78.1 A36,36 0 0 1 28.8,78.1"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="1.4"
                                :marker-end="`url(#cycle-arr-${person.id})`"
                            />
                            <path
                                d="M28.8,78.1 A36,36 0 0 1 15.8,38.9"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="1.4"
                                :marker-end="`url(#cycle-arr-${person.id})`"
                            />
                            <path
                                d="M15.8,38.9 A36,36 0 0 1 50,14"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="1.4"
                                :marker-end="`url(#cycle-arr-${person.id})`"
                            />
                        </svg>
                        <div class="cycle-center">
                            <img
                                v-if="person.image"
                                class="img-fluid"
                                :src="person.image"
                                :alt="person.name"
                            />
                            <div class="cycle-name">{{ person.name }}</div>
                        </div>
                        <div
                            v-for="place in person.places"
                            :key="place.id"
                            class="cycle-node"
                            :style="cycleNodeStyle(place)"
                        >
                            <input
                                :id="`cycle-${person.id}-${place.id}`"
                                v-model="selectedCycleKey"
                                class="cycle-radio"
                                type="radio"
                                name="cycle-fill-place"
                                :value="cycleKey(person.id, place.id)"
                            />
                            <label
                                class="cycle-pill"
                                :for="`cycle-${person.id}-${place.id}`"
                            >{{ place.label }}</label>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div
            v-for="(block, tableIndex) in tableBlocks"
            v-show="!hasCycle || tableIndex === activeCycleTableIndex"
            :key="tableIndex"
            class="table-responsive table-block"
        >
            <table
                class="table table-sm align-bottom"
                :class="block.class ? block.class : (data.class ? data.class : 'table-bordered')"
            >
                <tbody>
                    <tr v-for="(row, rowIndex) in block.table" :key="rowIndex">
                        <td
                            v-for="(cell, colIndex) in row"
                            :key="colIndex"
                            :class="cell.class"
                            :colspan="cell.colspan > 1 ? cell.colspan : undefined"
                            :rowspan="cell.rowspan > 1 ? cell.rowspan : undefined"
                        >
                            <template v-for="(fragment, fragmentIndex) in parseContent(cell.content)" :key="fragmentIndex">
                                <span v-if="fragment.type === 'text'" v-html="fragment.value" />
                                <span
                                    v-else-if="fragment.type === 'span'"
                                    class="form-control mx-1 input-field text-wrap"
                                    :style="{ width: `${calculateExampleStringField(fragment.value ?? '')}em` }"
                                    v-html="fragment.value ?? '&nbsp;'"
                                />
                                <span v-else class="position-relative input-wrapper">
                                    <input
                                        v-model="userAnswers[tableIndex][rowIndex][colIndex][fragmentIndex]"
                                        :ref="'inputField' + tableIndex + '-' + rowIndex + '-' + colIndex + '-' + fragmentIndex"
                                        :style="{
                                            width: `${fragment.placeholderLength}em`,
                                            color: results[tableIndex][rowIndex][colIndex][fragmentIndex] === undefined
                                                ? 'black'
                                                : results[tableIndex][rowIndex][colIndex][fragmentIndex]
                                                    ? 'green'
                                                    : 'red'
                                        }"
                                        class="form-control mx-1 input-field"
                                        @input="handleInputChange"
                                        @focus="handleFocus(tableIndex, rowIndex, colIndex, fragmentIndex)"
                                        @blur="handleBlur(tableIndex, rowIndex, colIndex, fragmentIndex)"
                                    />

                                    <div
                                        v-if="isShowHints && hintForField[tableIndex]?.[rowIndex]?.[colIndex]?.[fragmentIndex]"
                                        class="hint-overlay"
                                        :style="{ width: `${fragment.placeholderLength * 1.1}em` }"
                                    >
                                        {{ fragment.correctAnswers.join(', ') }}
                                    </div>

                                    <span
                                        v-if="results[tableIndex][rowIndex][colIndex][fragmentIndex] !== undefined"
                                        class="position-absolute result-icon"
                                    >
                                        <font-awesome-icon
                                            :icon="results[tableIndex][rowIndex][colIndex][fragmentIndex] ? ['fas', 'check'] : ['fas', 'xmark']"
                                            :class="results[tableIndex][rowIndex][colIndex][fragmentIndex] ? 'text-success' : 'text-danger'"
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
    name: 'FillBlankTableExerciseComponent',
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
            activeTableIndex: null,
            activeRowIndex: null,
            activeColIndex: null,
            activeFragmentIndex: null,
            hintForField: [],
            focusedFields: [],
            selectedCycleKey: null,
        };
    },
    computed: {
        afterWordHtml() {
            return this.data.afterWord || null;
        },
        /** Один table (legacy) или массив tables — единый список блоков. */
        tableBlocks() {
            if (Array.isArray(this.data.tables) && this.data.tables.length) {
                return this.data.tables.map((block) => ({
                    class: block.class ?? this.data.class,
                    table: block.table,
                    rows: block.rows,
                    cols: block.cols,
                }));
            }
            return [
                {
                    class: this.data.class,
                    table: this.data.table || [],
                    rows: this.data.rows,
                    cols: this.data.cols,
                },
            ];
        },
        hasCycle() {
            return Array.isArray(this.data.cycle?.people) && this.data.cycle.people.length > 0;
        },
        cyclePeople() {
            return this.data.cycle?.people || [];
        },
        activeCycleTableIndex() {
            if (!this.hasCycle || !this.selectedCycleKey) {
                return 0;
            }
            for (const person of this.cyclePeople) {
                for (const place of person.places || []) {
                    if (this.cycleKey(person.id, place.id) === this.selectedCycleKey) {
                        return place.table;
                    }
                }
            }
            return 0;
        },
    },
    watch: {
        selectedCycleKey() {
            if (this.hasCycle) {
                this.clearResult();
            }
        },
    },
    methods: {
        cycleKey(personId, placeId) {
            return `${personId}:${placeId}`;
        },

        cycleNodeStyle(place) {
            const dx = place.dx != null ? place.dx : 0;
            const dy = place.dy != null ? place.dy : 0;
            return {
                '--a': place.angle,
                '--dx': `${dx}px`,
                '--dy': `${dy}px`,
            };
        },

        calculateExampleStringField(exampleString) {
            return exampleString.replace(/<\/?[^>]+(>|$)/g, '').length * 0.7;
        },

        parseContent(content) {
            if (!content) {
                return [];
            }

            // Walk the original string; do not slice + reuse lastIndex (skips later {…} / [n*:…]).
            const fragments = [];
            const regex = /\[(\d+)\*:([^\]{]+)({[^}]+})?\]|\{([^}]+)\}/g;
            let lastIndex = 0;
            let match;

            while ((match = regex.exec(content)) !== null) {
                if (match.index > lastIndex) {
                    fragments.push({ type: 'text', value: content.slice(lastIndex, match.index) });
                }

                if (match[1]) {
                    const prefilledValue = match[3] ? match[3].slice(1, -1) : '';
                    const correctAnswers = match[2].split('|');
                    fragments.push({
                        type: 'blank',
                        id: match[1],
                        placeholderLength: Number(match[1]) + 2,
                        correctAnswers,
                        // [N*:-] — свободный слот: ввод есть, ключ/подсказка не проверяют
                        unchecked: correctAnswers.length === 1 && correctAnswers[0] === '-',
                        prefilledValue: prefilledValue,
                        value: match[0],
                    });
                } else if (match[4]) {
                    fragments.push({ type: 'span', value: match[4] });
                }

                lastIndex = match.index + match[0].length;
            }

            if (lastIndex < content.length) {
                fragments.push({ type: 'text', value: content.slice(lastIndex) });
            }

            return fragments;
        },

        mapTables(cellMapper) {
            return this.tableBlocks.map((block) =>
                block.table.map((row) =>
                    row.map((cell) => {
                        const fragments = this.parseContent(cell.content);
                        return cellMapper(fragments);
                    })
                )
            );
        },

        parseData() {
            this.userAnswers = this.mapTables((fragments) =>
                fragments.map((fragment) => {
                    if (fragment.type === 'blank') {
                        return fragment.prefilledValue || '';
                    }
                    if (fragment.type === 'span') {
                        return fragment.value;
                    }
                    return '';
                })
            );

            this.results = this.mapTables((fragments) => fragments.map(() => undefined));
            this.hintForField = this.mapTables((fragments) => fragments.map(() => false));
            this.focusedFields = this.mapTables((fragments) => fragments.map(() => false));
        },

        clearResult() {
            this.results = this.mapTables((fragments) => fragments.map(() => undefined));
        },

        toggleShowHints(show) {
            this.isShowHints = show;
            document.querySelectorAll('.input-field').forEach((input) => {
                input.blur();
            });

            if (show) {
                this.hintForField = this.mapTables((fragments) =>
                    fragments.map((fragment) => fragment.type === 'blank' && !fragment.unchecked)
                );
            } else {
                this.hintForField = this.mapTables((fragments) => fragments.map(() => false));
            }
        },

        checkAnswers() {
            this.clearResult();
            let allCorrect = true;
            let checkedCount = 0;
            const activeOnly = this.hasCycle ? this.activeCycleTableIndex : null;

            this.tableBlocks.forEach((block, tableIndex) => {
                if (activeOnly !== null && tableIndex !== activeOnly) {
                    return;
                }
                block.table.forEach((row, rowIndex) => {
                    row.forEach((cell, colIndex) => {
                        const fragments = this.parseContent(cell.content);
                        fragments.forEach((fragment, fragmentIndex) => {
                            if (fragment.type === 'blank' && !fragment.unchecked) {
                                checkedCount += 1;
                                const isCorrect = answersMatch(
                                    this.userAnswers[tableIndex][rowIndex][colIndex][fragmentIndex],
                                    fragment.correctAnswers
                                );
                                this.results[tableIndex][rowIndex][colIndex][fragmentIndex] = isCorrect;
                                if (!isCorrect) {
                                    allCorrect = false;
                                }
                            }
                        });
                    });
                });
            });

            if (checkedCount > 0 && allCorrect) {
                this.launchConfetti();
            }
        },

        handleFocus(tableIndex, rowIndex, colIndex, fragmentIndex) {
            this.activeTableIndex = tableIndex;
            this.activeRowIndex = rowIndex;
            this.activeColIndex = colIndex;
            this.activeFragmentIndex = fragmentIndex;

            if (!this.focusedFields[tableIndex]) this.focusedFields[tableIndex] = [];
            if (!this.focusedFields[tableIndex][rowIndex]) this.focusedFields[tableIndex][rowIndex] = [];
            if (!this.focusedFields[tableIndex][rowIndex][colIndex]) {
                this.focusedFields[tableIndex][rowIndex][colIndex] = [];
            }
            this.focusedFields[tableIndex][rowIndex][colIndex][fragmentIndex] = true;

            if (this.isShowHints) {
                const fragments = this.parseContent(
                    this.tableBlocks[tableIndex]?.table?.[rowIndex]?.[colIndex]?.content
                );
                const fragment = fragments[fragmentIndex];
                if (fragment?.type === 'blank' && !fragment.unchecked) {
                    if (!this.hintForField[tableIndex]) this.hintForField[tableIndex] = [];
                    if (!this.hintForField[tableIndex][rowIndex]) this.hintForField[tableIndex][rowIndex] = [];
                    if (!this.hintForField[tableIndex][rowIndex][colIndex]) {
                        this.hintForField[tableIndex][rowIndex][colIndex] = [];
                    }
                    this.hintForField[tableIndex][rowIndex][colIndex][fragmentIndex] = true;
                }
            }
        },

        handleBlur(tableIndex, rowIndex, colIndex, fragmentIndex) {
            if (this.focusedFields[tableIndex]?.[rowIndex]?.[colIndex]) {
                this.focusedFields[tableIndex][rowIndex][colIndex][fragmentIndex] = false;
            }
            if (this.isShowHints && this.hintForField[tableIndex]?.[rowIndex]?.[colIndex]) {
                this.hintForField[tableIndex][rowIndex][colIndex][fragmentIndex] = false;
            }
        },

        handleInputChange() {
            this.clearResult();
        },

        handleDiacrtButtonClick(event) {
            this.clearResult();
            if (
                this.activeTableIndex === null ||
                this.activeRowIndex === null ||
                this.activeColIndex === null ||
                this.activeFragmentIndex === null
            ) {
                console.error('No active input field.');
                return;
            }
            const char = event.target.dataset.char;
            const refKey = `inputField${this.activeTableIndex}-${this.activeRowIndex}-${this.activeColIndex}-${this.activeFragmentIndex}`;
            const activeElement = this.$refs[refKey]?.[0];
            if (activeElement) {
                const position = activeElement.selectionStart;
                const updatedText = [
                    activeElement.value.slice(0, position),
                    char,
                    activeElement.value.slice(position),
                ].join('');
                this.userAnswers[this.activeTableIndex][this.activeRowIndex][this.activeColIndex][
                    this.activeFragmentIndex
                ] = updatedText;
                this.$nextTick(() => {
                    activeElement.focus();
                    activeElement.selectionStart = activeElement.selectionEnd = position + 1;
                });
            }
        },

        initCycleSelection() {
            if (!this.hasCycle) {
                return;
            }
            for (const person of this.cyclePeople) {
                if (person.defaultPlace) {
                    this.selectedCycleKey = this.cycleKey(person.id, person.defaultPlace);
                    return;
                }
            }
            const first = this.cyclePeople[0];
            const firstPlace = first?.places?.[0];
            if (first && firstPlace) {
                this.selectedCycleKey = this.cycleKey(first.id, firstPlace.id);
            }
        },
    },
    created() {
        this.initCycleSelection();
        this.parseData();
    },
};
</script>

<style scoped>
.fill-blank-table-exercise {
    font-size: 1.1em;
}

.fill-blank-table-exercise table {
    min-width: 800px;
}

/* Opt-in: content-sized table (cancels default min-width: 800px). */
.fill-blank-table-exercise table.table-fit {
    min-width: 0;
    width: auto;
}

.fill-blank-table-exercise.multi-tables table {
    min-width: 0;
    max-width: 480px;
    width: 100%;
    margin-bottom: 0;
}

.fill-blank-table-exercise.cycle-mode table {
    min-width: 0;
    max-width: none;
    width: auto;
    margin-bottom: 0;
}

.fill-blank-table-exercise.cycle-mode td {
    white-space: nowrap;
    vertical-align: bottom;
}

.fill-blank-table-exercise.cycle-mode .input-wrapper {
    display: inline-block;
    vertical-align: bottom;
}

.table-block + .table-block {
    margin-top: 2rem;
}

.cycle-mode .table-block {
    margin-top: 0.75rem;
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

td.text-center {
    text-align: center;
    vertical-align: top;
}

td.text-center .input-wrapper {
    /* block so stacked blanks (čaška / blʼučča) keep underline and don't break rowspan */
    display: block;
    width: fit-content;
    margin: 0.15rem auto 0;
    vertical-align: top;
}

td.text-center .input-field.mx-1 {
    margin-left: 0 !important;
    margin-right: 0 !important;
}

/* ✓/✗ поверх правого края поля — без padding/выноса наружу (не раздвигает и не даёт скролл) */
td.text-center .result-icon {
    right: 0.15em;
    pointer-events: none;
}

.result-icon {
    top: 50%;
    transform: translateY(-50%);
    right: -2px;
    z-index: 3;
}

.cycle-fill {
    /* smaller boxes; pills sit on the ring (inset by ~½ pill width) */
    --cycle-size: min(300px, 90vw);
    --cycle-r: 118px;
    margin: 0.25rem 0 0.75rem;
    overflow: visible;
}

.cycle-pair {
    display: flex;
    flex-wrap: wrap;
    gap: 1.25rem 1.5rem;
    justify-content: flex-start;
    align-items: flex-start;
    overflow: visible;
}

.cycle-diagram {
    position: relative;
    width: var(--cycle-size);
    max-width: 100%;
    padding: 0;
    overflow: visible;
}

.cycle-ring {
    position: relative;
    width: var(--cycle-size);
    aspect-ratio: 1;
    margin: 0;
    overflow: visible;
}

.cycle-arrows {
    position: absolute;
    inset: 8%;
    width: 84%;
    height: 84%;
    transform: scale(1.15);
    transform-origin: center;
    pointer-events: none;
    z-index: 0;
    color: var(--bs-info);
}

.cycle-center {
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    text-align: center;
    z-index: 1;
    width: 42%;
}

.cycle-center img {
    width: 100%;
    max-width: 96px;
    height: auto;
    display: block;
    margin: 0 auto;
}

.cycle-name {
    font-weight: 700;
    font-size: 1.05em;
    margin-top: 0.15rem;
}

.cycle-node {
    position: absolute;
    left: 50%;
    top: calc(50% - 16px);
    z-index: 2;
    /* radial place, then optional screen-space nudge (--dx / --dy) */
    transform:
        rotate(var(--a))
        translateY(calc(-1 * var(--cycle-r)))
        rotate(calc(-1 * var(--a)))
        translate(var(--dx, 0px), var(--dy, 0px));
}

.cycle-radio {
    position: absolute;
    opacity: 0;
    pointer-events: none;
    width: 0;
    height: 0;
}

.cycle-pill {
    display: inline-block;
    transform: translateX(-50%);
    cursor: pointer;
    user-select: none;
    background: #e9ecef;
    border: 1px solid #adb5bd;
    border-radius: 999px;
    padding: 0.22rem 0.65rem;
    font-size: 1em;
    line-height: 1.2;
    white-space: nowrap;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.06);
    transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease;
}

.cycle-pill:hover {
    background: #dee2e6;
}

.cycle-radio:checked + .cycle-pill {
    background: var(--bs-info);
    border-color: var(--bs-info);
    color: #fff;
    font-weight: 600;
}

@media (max-width: 420px) {
    .cycle-fill {
        --cycle-size: min(280px, 92vw);
        --cycle-r: 108px;
    }

    .cycle-pill {
        font-size: 0.95em;
        padding: 0.2rem 0.5rem;
    }
}
</style>
