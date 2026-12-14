<template>
    <div class="fill-blank-table-exercise mt-2" :class="{ 'multi-tables': tableBlocks.length > 1 }">
        <div
            v-for="(block, tableIndex) in tableBlocks"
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
                            :colspan="cell.colspan || 1"
                            :rowspan="cell.rowspan || 1"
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
        };
    },
    computed: {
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
    },
    methods: {
        calculateExampleStringField(exampleString) {
            return exampleString.replace(/<\/?[^>]+(>|$)/g, '').length * 0.7;
        },

        parseContent(content) {
            if (!content) {
                return [];
            }

            const fragments = [];
            let remainingContent = content;
            const regex = /\[(\d+)\*:([^\]{]+)({[^}]+})?\]|\{([^}]+)\}/g;
            let match;

            while ((match = regex.exec(remainingContent)) !== null) {
                const textBefore = remainingContent.slice(0, match.index);
                if (textBefore.length > 0) {
                    fragments.push({ type: 'text', value: textBefore });
                }

                if (match[1]) {
                    const prefilledValue = match[3] ? match[3].slice(1, -1) : '';
                    fragments.push({
                        type: 'blank',
                        id: match[1],
                        placeholderLength: Number(match[1]) + 2,
                        correctAnswers: match[2].split('|'),
                        prefilledValue: prefilledValue,
                        value: match[0],
                    });
                } else if (match[4]) {
                    fragments.push({ type: 'span', value: match[4] });
                }

                remainingContent = remainingContent.slice(match.index + match[0].length);
            }

            if (remainingContent.length > 0) {
                fragments.push({ type: 'text', value: remainingContent });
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
                    fragments.map((fragment) => fragment.type === 'blank')
                );
            } else {
                this.hintForField = this.mapTables((fragments) => fragments.map(() => false));
            }
        },

        checkAnswers() {
            this.clearResult();
            let allCorrect = true;

            this.tableBlocks.forEach((block, tableIndex) => {
                block.table.forEach((row, rowIndex) => {
                    row.forEach((cell, colIndex) => {
                        const fragments = this.parseContent(cell.content);
                        fragments.forEach((fragment, fragmentIndex) => {
                            if (fragment.type === 'blank') {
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

            if (allCorrect) {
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
                if (!this.hintForField[tableIndex]) this.hintForField[tableIndex] = [];
                if (!this.hintForField[tableIndex][rowIndex]) this.hintForField[tableIndex][rowIndex] = [];
                if (!this.hintForField[tableIndex][rowIndex][colIndex]) {
                    this.hintForField[tableIndex][rowIndex][colIndex] = [];
                }
                this.hintForField[tableIndex][rowIndex][colIndex][fragmentIndex] = true;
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
    },
    created() {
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

.fill-blank-table-exercise.multi-tables table {
    min-width: 0;
    max-width: 480px;
    width: 100%;
    margin-bottom: 0;
}

.table-block + .table-block {
    margin-top: 2rem;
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
    display: inline-block;
    margin: 0.15rem auto 0;
    vertical-align: top;
}

td.text-center .input-field.mx-1 {
    margin-left: 0 !important;
    margin-right: 0 !important;
}

td.text-center .result-icon {
    right: -1.1em;
}

.result-icon {
    top: 50%;
    transform: translateY(-50%);
    right: -2px;
    z-index: 3;
}
</style>
