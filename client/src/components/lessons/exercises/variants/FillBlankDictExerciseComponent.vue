<template>
    <div
        class="fill-blank-dict-exercise"
        :aria-busy="checking ? 'true' : 'false'"
    >
        <div
            class="dict-fields"
            :class="{ 'is-checking': checking }"
        >
        <div
            v-if="layout === 'cards'"
            class="dict-cards"
            :style="{ '--dict-grid': gridCols }"
        >
            <div
                v-for="(group, groupIndex) in groups"
                :key="'card-' + groupIndex"
                class="dict-card"
            >
                <img
                    v-if="group.image"
                    class="dict-card-image"
                    :src="group.image"
                    alt=""
                />
                <div class="dict-card-blanks">
                    <div
                        v-for="(prefix, blankIndex) in group.prefixes"
                        :key="'card-blank-' + groupIndex + '-' + blankIndex"
                        class="dict-row"
                    >
                        <span class="blank-field">
                            <input
                                v-model="userAnswers[groupIndex][blankIndex]"
                                :ref="'inputField' + groupIndex + '-' + blankIndex"
                                class="form-control input-field"
                                :style="inputStyle(groupIndex, blankIndex)"
                                :readonly="checking"
                                autocomplete="off"
                                spellcheck="false"
                                @input="handleInputChange"
                                @focus="handleFocus(groupIndex, blankIndex)"
                            />
                            <span
                                v-if="results[groupIndex][blankIndex] !== undefined"
                                class="result-icon"
                            >
                                <font-awesome-icon
                                    :icon="results[groupIndex][blankIndex] ? ['fas', 'check'] : ['fas', 'xmark']"
                                    :class="results[groupIndex][blankIndex] ? 'text-success' : 'text-danger'"
                                />
                            </span>
                        </span>
                        <button
                            v-if="dictHits[groupIndex][blankIndex]"
                            type="button"
                            class="btn btn-outline-secondary btn-sm dict-link"
                            title="Löydiä šanan šanakniigašta"
                            :aria-label="'Löydiä šanan šanakniigašta: ' + dictLinkLabel(groupIndex, blankIndex)"
                            @click="openDictionaryPopup(groupIndex, blankIndex)"
                        >
                            <font-awesome-icon :icon="['fas', 'book']" />
                        </button>
                    </div>
                </div>
            </div>
        </div>
        <div
            v-else-if="layout === 'grid'"
            ref="gridWrap"
            class="dict-letter-grid"
        >
            <div class="dict-grid-rows">
            <div
                v-for="(prefix, blankIndex) in groups[0].prefixes"
                :key="'grid-row-' + blankIndex"
                :ref="'gridRow' + blankIndex"
                class="dict-grid-row"
                :class="{
                    'is-active': activeGridRow === blankIndex,
                    'is-last': blankIndex === groups[0].prefixes.length - 1
                }"
            >
                <div
                    class="dict-grid-cells"
                    @click="openGridRow(blankIndex)"
                >
                    <span
                        v-for="(cell, cellIndex) in gridDisplayCells(blankIndex)"
                        :key="'grid-cell-' + blankIndex + '-' + cellIndex"
                        class="dict-grid-cell"
                        :class="[
                            gridCellResultClass(0, blankIndex),
                            { 'is-prefix': cellIndex === 0, 'is-active': activeGridRow === blankIndex }
                        ]"
                    >{{ cell }}</span>
                </div>
                <div class="dict-grid-status">
                    <span
                        v-if="results[0] && results[0][blankIndex] !== undefined"
                        class="result-icon dict-grid-result"
                    >
                        <font-awesome-icon
                            :icon="results[0][blankIndex] ? ['fas', 'check'] : ['fas', 'xmark']"
                            :class="results[0][blankIndex] ? 'text-success' : 'text-danger'"
                        />
                    </span>
                    <button
                        v-if="dictHits[0] && dictHits[0][blankIndex]"
                        type="button"
                        class="btn btn-outline-secondary btn-sm dict-link"
                        title="Löydiä šanan šanakniigašta"
                        :aria-label="'Löydiä šanan šanakniigašta: ' + dictLinkLabel(0, blankIndex)"
                        @click.stop="openDictionaryPopup(0, blankIndex)"
                    >
                        <font-awesome-icon :icon="['fas', 'book']" />
                    </button>
                </div>
            </div>
            </div>
            <div
                v-if="activeGridRow !== null"
                class="dict-grid-popover"
                :class="{ 'dict-grid-popover--docked': isMobile }"
                :style="isMobile ? undefined : gridPopoverStyle"
            >
                <div class="input-group">
                    <input
                        ref="gridAnswerInput"
                        type="text"
                        class="form-control"
                        :class="{ 'is-invalid': gridDraftInvalid }"
                        :value="draftAnswer"
                        :maxlength="gridRowLength(activeGridRow) * 2"
                        :readonly="checking"
                        autocomplete="off"
                        spellcheck="false"
                        @input="handleGridDraftInput"
                        @keydown.enter.prevent="commitGridRow"
                        @keydown.escape.prevent="closeGridRow"
                    />
                    <button
                        type="button"
                        class="btn btn-outline-primary"
                        title="Hyväksy"
                        :disabled="!gridDraftCanCommit"
                        @click="commitGridRow"
                    >
                        <font-awesome-icon :icon="['fas', 'check']" />
                    </button>
                </div>
            </div>
        </div>
        <div v-else class="dict-columns">
            <div
                v-for="(group, groupIndex) in groups"
                :key="'col-' + groupIndex"
                class="dict-column"
            >
                <div
                    v-for="(prefix, blankIndex) in group.prefixes"
                    :key="'col-blank-' + groupIndex + '-' + blankIndex"
                    class="dict-row"
                >
                    <span class="blank-field">
                        <input
                            v-model="userAnswers[groupIndex][blankIndex]"
                            :ref="'inputField' + groupIndex + '-' + blankIndex"
                            class="form-control input-field"
                            :style="inputStyle(groupIndex, blankIndex)"
                            :readonly="checking"
                            autocomplete="off"
                            spellcheck="false"
                            @input="handleInputChange"
                            @focus="handleFocus(groupIndex, blankIndex)"
                        />
                        <span
                            v-if="results[groupIndex][blankIndex] !== undefined"
                            class="result-icon"
                        >
                            <font-awesome-icon
                                :icon="results[groupIndex][blankIndex] ? ['fas', 'check'] : ['fas', 'xmark']"
                                :class="results[groupIndex][blankIndex] ? 'text-success' : 'text-danger'"
                            />
                        </span>
                    </span>
                    <button
                        v-if="dictHits[groupIndex][blankIndex]"
                        type="button"
                        class="btn btn-outline-secondary btn-sm dict-link"
                        title="Löydiä šanan šanakniigašta"
                        :aria-label="'Löydiä šanan šanakniigašta: ' + dictLinkLabel(groupIndex, blankIndex)"
                        @click="openDictionaryPopup(groupIndex, blankIndex)"
                    >
                        <font-awesome-icon :icon="['fas', 'book']" />
                    </button>
                </div>
            </div>
        </div>
        <div
            v-if="checking"
            class="dict-check-overlay"
            role="status"
            aria-live="polite"
        >
            <font-awesome-icon :icon="['fas', 'spinner']" spin />
        </div>
        </div>
        <div class="d-flex justify-content-between mt-3">
            <div class="btn-group dict-special-chars">
                <SpecialCharsButtons @diacrt-click="handleDiacrtButtonClick" />
            </div>
            <div v-if="hasCheck" class="btn-group">
                <button
                    class="btn btn-outline-primary"
                    :disabled="checking"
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
import { fetchWordsBySearch } from '@/services/lexiconService';
import { normalizeExerciseAnswer } from '@/utils/exerciseAnswerNormalize';

// Знаменательные части речи — тот же набор, что в generate_interrogatives._CONTENT_POS.
const CONTENT_POS = ['s.', 'a.', 'v.', 'v. negat.', 'pron.', 'adv.', 'num.'];
const SOFT_SIGN_RE = /[\u02BC\u2019\u02B9']/;

function lemmaKey(word) {
    return normalizeExerciseAnswer(String(word || '').replace('|', ''));
}

function displayLemma(word) {
    return String(word || '').replace('|', '');
}

function matchesPrefix(answer, prefix) {
    const normalizedAnswer = normalizeExerciseAnswer(answer);
    if (!normalizedAnswer) {
        return false;
    }
    const normalizedPrefix = normalizeExerciseAnswer(prefix);
    if (!normalizedPrefix) {
        return true;
    }
    return normalizedAnswer.startsWith(normalizedPrefix);
}

function matchesLength(answer, length) {
    if (!length) {
        return true;
    }
    return lemmaKey(answer).length === length;
}

function gridRowSpec(row) {
    const text = String(row || '');
    const letters = text.replace(/\./g, '');
    const dots = (text.match(/\./g) || []).length;
    return {
        prefix: letters.slice(0, 1).toUpperCase(),
        length: lemmaKey(letters).length + dots
    };
}

function splitLetterCells(text) {
    const cells = [];
    for (const char of String(text || '')) {
        if (SOFT_SIGN_RE.test(char) && cells.length) {
            cells[cells.length - 1] += char;
        } else if (!SOFT_SIGN_RE.test(char)) {
            cells.push(char);
        }
    }
    return cells;
}

function matchingDictionaryHits(results, query, allowedPos) {
    const list = Array.isArray(results) ? results : [];
    const queryKey = lemmaKey(query);
    if (!queryKey) {
        return [];
    }
    return list.filter((item) => {
        if (item.compound_of) {
            return false;
        }
        if (allowedPos && !allowedPos.has(String(item.pos || '').trim())) {
            return false;
        }
        return lemmaKey(item.word) === queryKey;
    });
}

export default {
    name: 'FillBlankDict',
    mixins: [confettiMixin],
    components: {
        SpecialCharsButtons
    },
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
                    && (
                        Array.isArray(value.columns)
                        || Array.isArray(value.cards)
                        || Array.isArray(value.rows)
                    )
                );
            }
        },
        hasCheck: {
            type: Boolean,
            required: false,
            default: true
        }
    },
    data() {
        return {
            userAnswers: [],
            results: [],
            dictHits: [],
            activeGroupIndex: null,
            activeBlankIndex: null,
            activeGridRow: null,
            draftAnswer: '',
            gridEditBackup: '',
            gridPopoverPos: { top: 0, left: 0 },
            isMobile: false,
            checking: false,
            dictCache: {}
        };
    },
    computed: {
        layout() {
            if (this.data.layout === 'cards' || Array.isArray(this.data.cards)) {
                return 'cards';
            }
            if (this.data.layout === 'grid' || Array.isArray(this.data.rows)) {
                return 'grid';
            }
            return 'columns';
        },
        gridCols() {
            const grid = Number(this.data.grid);
            if (Number.isInteger(grid) && grid >= 1 && grid <= 4) {
                return grid;
            }
            return 2;
        },
        allowedPos() {
            const list = Array.isArray(this.data.pos) && this.data.pos.length
                ? this.data.pos
                : null;
            if (list) {
                return new Set(list.map((item) => String(item || '').trim()).filter(Boolean));
            }
            if (this.layout === 'grid') {
                return null;
            }
            return new Set(CONTENT_POS);
        },
        groups() {
            if (this.layout === 'cards') {
                return (this.data.cards || []).map((card) => ({
                    image: card && card.image ? String(card.image) : '',
                    prefixes: ((card && card.blanks) || ['']).map((blank) => String(blank || '')),
                    lengths: ((card && card.blanks) || ['']).map(() => 0)
                }));
            }
            if (this.layout === 'grid') {
                const rows = (this.data.rows || []).map((row) => gridRowSpec(row));
                return [{
                    image: '',
                    prefixes: rows.map((row) => row.prefix),
                    lengths: rows.map((row) => row.length)
                }];
            }
            return (this.data.columns || []).map((column) => ({
                image: '',
                prefixes: String(column).split(''),
                lengths: String(column).split('').map(() => 0)
            }));
        },
        gridDraftInvalid() {
            if (this.activeGridRow === null) {
                return false;
            }
            const draft = (this.draftAnswer || '').trim();
            const prefix = this.groups[0].prefixes[this.activeGridRow];
            if (!draft || lemmaKey(draft) === lemmaKey(prefix)) {
                return false;
            }
            const length = this.gridRowLength(this.activeGridRow);
            return !this.answerIsReady(draft, prefix, length);
        },
        gridDraftCanCommit() {
            if (this.activeGridRow === null) {
                return false;
            }
            const draft = (this.draftAnswer || '').trim();
            const prefix = this.groups[0].prefixes[this.activeGridRow];
            if (!draft || lemmaKey(draft) === lemmaKey(prefix)) {
                return true;
            }
            return this.answerIsReady(draft, prefix, this.gridRowLength(this.activeGridRow));
        },
        gridPopoverStyle() {
            return {
                top: `${this.gridPopoverPos.top}px`,
                left: `${this.gridPopoverPos.left}px`
            };
        }
    },
    mounted() {
        this.mediaQuery = window.matchMedia('(max-width: 767px), (pointer: coarse)');
        this.isMobile = this.mediaQuery.matches;
        this.onMediaChange = (event) => {
            this.isMobile = event.matches;
        };
        this.mediaQuery.addEventListener('change', this.onMediaChange);
        document.addEventListener('click', this.onDocClick);
    },
    beforeUnmount() {
        if (this.mediaQuery && this.onMediaChange) {
            this.mediaQuery.removeEventListener('change', this.onMediaChange);
        }
        document.removeEventListener('click', this.onDocClick);
    },
    watch: {
        data: {
            immediate: true,
            handler() {
                this.parseData();
            }
        }
    },
    methods: {
        emptyGrid(fill) {
            return this.groups.map((group) =>
                group.prefixes.map(() => fill)
            );
        },
        parseData() {
            this.userAnswers = this.groups.map((group) =>
                group.prefixes.map((prefix) => (prefix ? prefix.toUpperCase() : ''))
            );
            this.results = this.emptyGrid(undefined);
            this.dictHits = this.emptyGrid(null);
            this.activeGroupIndex = null;
            this.activeBlankIndex = null;
            this.activeGridRow = null;
            this.draftAnswer = '';
            this.gridEditBackup = '';
            this.checking = false;
            this.dictCache = {};
        },
        inputStyle(groupIndex, blankIndex) {
            const value = this.results[groupIndex] && this.results[groupIndex][blankIndex];
            return {
                color: value === undefined ? 'black' : value ? 'green' : 'red'
            };
        },
        gridCellResultClass(groupIndex, blankIndex) {
            const value = this.results[groupIndex] && this.results[groupIndex][blankIndex];
            if (value === undefined) {
                return '';
            }
            return value ? 'is-correct' : 'is-wrong';
        },
        gridRowLength(blankIndex) {
            return (this.groups[0] && this.groups[0].lengths[blankIndex]) || 0;
        },
        gridCells(blankIndex) {
            const answer = (this.userAnswers[0] && this.userAnswers[0][blankIndex]) || '';
            const cells = splitLetterCells(answer);
            const length = this.gridRowLength(blankIndex);
            while (cells.length < length) {
                cells.push('');
            }
            return cells.slice(0, length);
        },
        gridDisplayCells(blankIndex) {
            if (this.activeGridRow !== blankIndex) {
                return this.gridCells(blankIndex);
            }
            const cells = splitLetterCells(this.draftAnswer);
            const length = this.gridRowLength(blankIndex);
            const prefix = this.groups[0].prefixes[blankIndex] || '';
            if (!cells.length) {
                cells.push(prefix);
            }
            while (cells.length < length) {
                cells.push('');
            }
            return cells.slice(0, length);
        },
        gridRowEl(blankIndex) {
            const ref = this.$refs[`gridRow${blankIndex}`];
            return Array.isArray(ref) ? ref[0] : ref;
        },
        placeGridPopover(blankIndex) {
            if (this.isMobile) {
                return;
            }
            const wrap = this.$refs.gridWrap;
            const rowEl = this.gridRowEl(blankIndex);
            if (!wrap || !rowEl) {
                this.gridPopoverPos = { top: 8, left: 8 };
                return;
            }
            const wrapRect = wrap.getBoundingClientRect();
            const rowRect = rowEl.getBoundingClientRect();
            const cellsEl = rowEl.querySelector('.dict-grid-cells');
            const cellsRect = cellsEl ? cellsEl.getBoundingClientRect() : rowRect;
            const panelW = 220;
            const gap = 8;
            const leftRight = cellsRect.right - wrapRect.left + gap;
            const spaceRight = window.innerWidth - cellsRect.right - gap;
            if (spaceRight >= panelW) {
                this.gridPopoverPos = {
                    top: Math.max(0, cellsRect.top - wrapRect.top),
                    left: leftRight
                };
                return;
            }
            this.gridPopoverPos = {
                top: cellsRect.bottom - wrapRect.top + gap,
                left: Math.max(0, cellsRect.left - wrapRect.left)
            };
        },
        openGridRow(blankIndex) {
            if (this.checking) {
                return;
            }
            if (this.activeGridRow === blankIndex) {
                this.$nextTick(() => {
                    this.placeGridPopover(blankIndex);
                    this.focusGridDraftEnd();
                });
                return;
            }
            this.closeGridRow();
            this.clearResult();
            this.activeGridRow = blankIndex;
            this.activeGroupIndex = 0;
            this.activeBlankIndex = blankIndex;
            const current = (this.userAnswers[0] && this.userAnswers[0][blankIndex]) || '';
            const prefix = this.groups[0].prefixes[blankIndex] || '';
            this.gridEditBackup = current;
            this.draftAnswer = lemmaKey(current).length > 1 ? current : prefix;
            this.$nextTick(() => {
                this.placeGridPopover(blankIndex);
                this.focusGridDraftEnd();
            });
        },
        focusGridDraftEnd() {
            const input = this.$refs.gridAnswerInput;
            if (!input) {
                return;
            }
            input.focus({ preventScroll: true });
            const end = String(this.draftAnswer || '').length;
            input.setSelectionRange(end, end);
        },
        handleGridDraftInput(event) {
            this.clearResult();
            this.draftAnswer = String(event.target.value || '').replace(/\s+/g, '');
        },
        commitGridRow() {
            if (this.activeGridRow === null) {
                return;
            }
            const blankIndex = this.activeGridRow;
            const prefix = this.groups[0].prefixes[blankIndex] || '';
            const draft = (this.draftAnswer || '').trim();
            if (!draft || lemmaKey(draft) === lemmaKey(prefix)) {
                this.userAnswers[0][blankIndex] = prefix;
                this.activeGridRow = null;
                this.draftAnswer = '';
                this.gridEditBackup = '';
                this.clearResult();
                return;
            }
            if (!this.answerIsReady(draft, prefix, this.gridRowLength(blankIndex))) {
                return;
            }
            this.userAnswers[0][blankIndex] = draft;
            this.activeGridRow = null;
            this.draftAnswer = '';
            this.gridEditBackup = '';
            this.clearResult();
        },
        closeGridRow() {
            if (this.activeGridRow === null) {
                return;
            }
            this.userAnswers[0][this.activeGridRow] = this.gridEditBackup;
            this.activeGridRow = null;
            this.draftAnswer = '';
            this.gridEditBackup = '';
        },
        onDocClick(event) {
            if (this.activeGridRow === null) {
                return;
            }
            if (event.target.closest('.dict-grid-popover, .dict-grid-cells, .dict-special-chars, .dict-link')) {
                return;
            }
            this.closeGridRow();
        },
        clearResult() {
            this.results = this.emptyGrid(undefined);
            this.dictHits = this.emptyGrid(null);
        },
        handleInputChange() {
            this.clearResult();
        },
        handleFocus(groupIndex, blankIndex) {
            this.activeGroupIndex = groupIndex;
            this.activeBlankIndex = blankIndex;
        },
        openDictionaryPopup(groupIndex, blankIndex) {
            const hit = this.dictHits[groupIndex] && this.dictHits[groupIndex][blankIndex];
            const query = ((hit && hit.query) || this.dictLinkLabel(groupIndex, blankIndex) || '').trim();
            if (!query || typeof this.openLessonDictionary !== 'function') {
                return;
            }
            this.openLessonDictionary(query);
        },
        dictLinkLabel(groupIndex, blankIndex) {
            const hit = this.dictHits[groupIndex] && this.dictHits[groupIndex][blankIndex];
            const lemmas = [];
            const seen = new Set();
            ((hit && hit.hits) || []).forEach((item) => {
                const lemma = displayLemma(item.word);
                const key = lemmaKey(lemma);
                if (!lemma || seen.has(key)) {
                    return;
                }
                seen.add(key);
                lemmas.push(lemma);
            });
            return lemmas.join(', ') || 'Šanakniiga';
        },
        async lookupDictionaryHits(query) {
            const key = lemmaKey(query);
            if (Object.prototype.hasOwnProperty.call(this.dictCache, key)) {
                return this.dictCache[key];
            }
            try {
                const searchHits = await fetchWordsBySearch({ query });
                const matched = matchingDictionaryHits(searchHits, query, this.allowedPos);
                this.dictCache[key] = matched.length ? matched : null;
                return this.dictCache[key];
            } catch (error) {
                return null;
            }
        },
        answerIsReady(answer, prefix, length) {
            return matchesPrefix(answer, prefix) && matchesLength(answer, length);
        },
        async checkAnswers() {
            if (this.checking) {
                return;
            }
            this.checking = true;
            this.closeGridRow();
            this.clearResult();
            let allCorrect = true;
            try {
                const pending = [];
                for (let groupIndex = 0; groupIndex < this.groups.length; groupIndex += 1) {
                    const group = this.groups[groupIndex];
                    for (let blankIndex = 0; blankIndex < group.prefixes.length; blankIndex += 1) {
                        const prefix = group.prefixes[blankIndex];
                        const length = group.lengths[blankIndex] || 0;
                        const answer = (this.userAnswers[groupIndex][blankIndex] || '').trim();
                        if (this.answerIsReady(answer, prefix, length)) {
                            pending.push(this.lookupDictionaryHits(answer));
                        }
                    }
                }
                await Promise.all(pending);

                for (let groupIndex = 0; groupIndex < this.groups.length; groupIndex += 1) {
                    const group = this.groups[groupIndex];
                    for (let blankIndex = 0; blankIndex < group.prefixes.length; blankIndex += 1) {
                        const prefix = group.prefixes[blankIndex];
                        const length = group.lengths[blankIndex] || 0;
                        const answer = (this.userAnswers[groupIndex][blankIndex] || '').trim();
                        let hits = null;
                        if (this.answerIsReady(answer, prefix, length)) {
                            hits = await this.lookupDictionaryHits(answer);
                        }
                        const isCorrect = Boolean(hits && hits.length);
                        this.results[groupIndex][blankIndex] = isCorrect;
                        this.dictHits[groupIndex][blankIndex] = isCorrect
                            ? { query: answer, hits }
                            : null;
                        if (!isCorrect) {
                            allCorrect = false;
                        }
                    }
                }
                if (allCorrect) {
                    this.launchConfetti();
                }
            } finally {
                this.checking = false;
            }
        },
        handleDiacrtButtonClick(event) {
            if (this.checking) {
                return;
            }
            this.clearResult();
            if (this.activeGroupIndex === null || this.activeBlankIndex === null) {
                return;
            }
            const char = event.target.dataset.char;
            if (this.layout === 'grid') {
                if (this.activeGridRow === null) {
                    return;
                }
                const input = this.$refs.gridAnswerInput;
                const current = this.draftAnswer || '';
                const position = input && typeof input.selectionStart === 'number'
                    ? input.selectionStart
                    : current.length;
                this.draftAnswer = [
                    current.slice(0, position),
                    char,
                    current.slice(position)
                ].join('');
                this.$nextTick(() => {
                    if (input) {
                        input.focus();
                        input.selectionStart = input.selectionEnd = position + 1;
                    }
                });
                return;
            }
            const ref = this.$refs[`inputField${this.activeGroupIndex}-${this.activeBlankIndex}`];
            const activeElement = Array.isArray(ref) ? ref[0] : ref;
            if (!activeElement) {
                return;
            }
            const position = activeElement.selectionStart;
            const current = this.userAnswers[this.activeGroupIndex][this.activeBlankIndex] || '';
            const updatedText = [
                current.slice(0, position),
                char,
                current.slice(position)
            ].join('');
            this.userAnswers[this.activeGroupIndex][this.activeBlankIndex] = updatedText;
            this.$nextTick(() => {
                activeElement.focus();
                activeElement.selectionStart = activeElement.selectionEnd = position + 1;
            });
        }
    }
};
</script>

<style scoped>
.fill-blank-dict-exercise {
    font-size: 1.125em;
}

.dict-fields {
    position: relative;
}

.dict-fields.is-checking .input-field,
.dict-fields.is-checking .dict-grid-cell,
.dict-fields.is-checking .result-icon,
.dict-fields.is-checking .dict-link {
    opacity: 0.45;
}

.dict-fields.is-checking .dict-cards,
.dict-fields.is-checking .dict-columns,
.dict-fields.is-checking .dict-letter-grid {
    pointer-events: none;
}

.dict-check-overlay {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 2;
    pointer-events: none;
}

.dict-check-overlay .svg-inline--fa {
    font-size: 2rem;
    color: #495057;
}

.dict-columns {
    display: flex;
    flex-wrap: wrap;
    gap: 1.5rem 2.5rem;
}

.dict-column {
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
    min-width: 12rem;
    flex: 1 1 12rem;
}

.dict-cards {
    display: grid;
    grid-template-columns: repeat(var(--dict-grid, 2), minmax(0, 1fr));
    gap: 1rem 1.25rem;
}

.dict-card {
    display: flex;
    flex-direction: column;
    gap: 0.55rem;
    min-width: 0;
    padding: 0.65rem;
    border: 1px solid #dee2e6;
    border-radius: 0.4rem;
}

.dict-card-image {
    display: block;
    width: 100%;
    max-height: 16rem;
    object-fit: contain;
}

.dict-card-blanks {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(7.5rem, 1fr));
    gap: 0.45rem;
}

.dict-row {
    display: flex;
    align-items: center;
    gap: 0.55rem;
}

.blank-field {
    position: relative;
    display: inline-block;
    width: 100%;
    max-width: 16rem;
    flex: 1 1 10rem;
}

.dict-card .blank-field {
    max-width: none;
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

.dict-link {
    flex: 0 0 auto;
    width: 2rem;
    height: 2rem;
    padding: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
}

.dict-letter-grid {
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    gap: 0;
    width: max-content;
    max-width: 100%;
    margin-left: auto;
    margin-right: auto;
}

.dict-grid-rows {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
}

.dict-grid-row {
    display: flex;
    align-items: center;
    gap: 0.45rem;
}

.dict-grid-cells {
    display: flex;
    cursor: pointer;
}

.dict-grid-cell {
    width: 2.15rem;
    height: 2.15rem;
    box-sizing: border-box;
    border: 1px solid #212529;
    border-right: none;
    border-bottom: none;
    background: #fff;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font: inherit;
    padding: 0;
    text-transform: lowercase;
    user-select: none;
}

.dict-grid-cell.is-active {
    background: #fff3cd;
}

.dict-grid-row.is-last .dict-grid-cell {
    border-bottom: 1px solid #212529;
}

.dict-grid-cell:last-child {
    border-right: 1px solid #212529;
}

.dict-grid-cell.is-prefix {
    background: #e9ecef;
    font-weight: 600;
    text-transform: uppercase;
}

.dict-grid-popover {
    position: absolute;
    z-index: 5;
    min-width: 10rem;
    padding: 0.4rem;
    background: #fff;
    border: 1px solid #ced4da;
    border-radius: 0.375rem;
    box-shadow: 0 0.35rem 1rem rgba(0, 0, 0, 0.12);
}

.dict-grid-popover--docked {
    position: static;
    width: 100%;
    margin-top: 0.65rem;
}

.dict-grid-cell.is-correct {
    color: #198754;
}

.dict-grid-cell.is-wrong {
    color: #dc3545;
}

.dict-grid-result {
    position: static;
    transform: none;
}

.dict-grid-status {
    display: flex;
    align-items: center;
    gap: 0.35rem;
    flex: 0 0 3.7rem;
    width: 3.7rem;
    min-height: 2.15rem;
}

@media (max-width: 767px) {
    .dict-columns,
    .dict-cards {
        grid-template-columns: 1fr;
        flex-direction: column;
        gap: 1.25rem;
    }

    .blank-field {
        max-width: none;
    }

    .dict-grid-cell {
        width: 1.85rem;
        height: 1.85rem;
    }

    .dict-grid-status {
        min-height: 1.85rem;
    }
}
</style>
