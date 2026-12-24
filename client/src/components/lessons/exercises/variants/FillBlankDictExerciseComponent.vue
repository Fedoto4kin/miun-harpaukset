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
            <div class="btn-group">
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
        if (!allowedPos.has(String(item.pos || '').trim())) {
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
                    && (Array.isArray(value.columns) || Array.isArray(value.cards))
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
            checking: false,
            dictCache: {}
        };
    },
    computed: {
        layout() {
            if (this.data.layout === 'cards' || Array.isArray(this.data.cards)) {
                return 'cards';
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
                : CONTENT_POS;
            return new Set(list.map((item) => String(item || '').trim()).filter(Boolean));
        },
        groups() {
            if (this.layout === 'cards') {
                return (this.data.cards || []).map((card) => ({
                    image: card && card.image ? String(card.image) : '',
                    prefixes: ((card && card.blanks) || ['']).map((blank) => String(blank || ''))
                }));
            }
            return (this.data.columns || []).map((column) => ({
                image: '',
                prefixes: String(column).split('')
            }));
        }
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
            this.checking = false;
            this.dictCache = {};
        },
        inputStyle(groupIndex, blankIndex) {
            const value = this.results[groupIndex] && this.results[groupIndex][blankIndex];
            return {
                color: value === undefined ? 'black' : value ? 'green' : 'red'
            };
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
        async checkAnswers() {
            if (this.checking) {
                return;
            }
            this.checking = true;
            this.clearResult();
            let allCorrect = true;
            try {
                const pending = [];
                for (let groupIndex = 0; groupIndex < this.groups.length; groupIndex += 1) {
                    const group = this.groups[groupIndex];
                    for (let blankIndex = 0; blankIndex < group.prefixes.length; blankIndex += 1) {
                        const prefix = group.prefixes[blankIndex];
                        const answer = (this.userAnswers[groupIndex][blankIndex] || '').trim();
                        if (matchesPrefix(answer, prefix)) {
                            pending.push(this.lookupDictionaryHits(answer));
                        }
                    }
                }
                await Promise.all(pending);

                for (let groupIndex = 0; groupIndex < this.groups.length; groupIndex += 1) {
                    const group = this.groups[groupIndex];
                    for (let blankIndex = 0; blankIndex < group.prefixes.length; blankIndex += 1) {
                        const prefix = group.prefixes[blankIndex];
                        const answer = (this.userAnswers[groupIndex][blankIndex] || '').trim();
                        let hits = null;
                        if (matchesPrefix(answer, prefix)) {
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
.dict-fields.is-checking .result-icon,
.dict-fields.is-checking .dict-link {
    opacity: 0.45;
}

.dict-fields.is-checking .dict-cards,
.dict-fields.is-checking .dict-columns {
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
}
</style>
