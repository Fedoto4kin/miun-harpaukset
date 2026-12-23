<template>
    <div class="interactive-hint-exercise" :class="rootClass">
        <div v-for="(question, index) in data.questions" :key="index" class="hint-question mb-3">
            <!-- layout=full: лемма + оверлей-полоса + ключ -->
            <div v-if="isFullLayout" class="question-content">
                <div class="hint-lemma-cell">
                    <span class="hint-width-sizer" aria-hidden="true">{{ widestAnswer }}</span>
                    <div class="text-with-hint">
                        <div class="question-text" v-html="question.text"></div>
                    </div>
                    <div
                        v-if="activeHintIndex === index"
                        class="hint-overlay hint-row-overlay"
                    >
                        {{ question.answer }}
                    </div>
                </div>

                <button
                    v-if="question.hint_button !== false"
                    type="button"
                    class="btn border-dark flex-shrink-0 hint-key-btn"
                    :class="activeHintIndex === index ? 'btn-secondary' : 'btn-light'"
                    title="Jiävi otvietat"
                    @click="toggleHint(index)"
                >
                    <font-awesome-icon :icon="['fas', 'key']" />
                </button>
            </div>

            <!-- Ребус/картинка: [img] [🔑] [ответ справа от ключа, без растягивания] -->
            <div v-else-if="hasRebusImage(question)" class="rebus-hint-block">
                <div class="question-text" v-html="question.text"></div>
                <button
                    v-if="question.hint_button !== false"
                    type="button"
                    class="btn border-dark flex-shrink-0 hint-key-btn"
                    :class="activeHintIndex === index ? 'btn-secondary' : 'btn-light'"
                    title="Jiävi otvietat"
                    @click="toggleHint(index)"
                >
                    <font-awesome-icon :icon="['fas', 'key']" />
                </button>
                <div
                    v-if="activeHintIndex === index"
                    class="hint-beside"
                >
                    {{ question.answer }}
                </div>
            </div>

            <!-- Обычные загадки: оверлей поверх текста -->
            <div v-else class="question-content">
                <div class="text-with-hint position-relative d-inline-flex align-items-center">
                    <div class="question-text position-relative">
                        <span v-html="question.text"></span>
                        <div
                            v-if="activeHintIndex === index"
                            class="hint-overlay hint-left"
                        >
                            {{ question.answer }}
                        </div>
                    </div>
                </div>

                <button
                    v-if="question.hint_button !== false"
                    type="button"
                    class="btn border-dark flex-shrink-0 hint-key-btn"
                    :class="activeHintIndex === index ? 'btn-secondary' : 'btn-light'"
                    title="Jiävi otvietat"
                    @click="toggleHint(index)"
                >
                    <font-awesome-icon :icon="['fas', 'key']" />
                </button>
            </div>
        </div>
        <div v-if="data.afterWord" class="after-word mt-3" v-html="data.afterWord"></div>
    </div>
</template>

<script>
export default {
    name: 'InteractiveHintExerciseComponent',
    props: {
        data: {
            type: Object,
            required: true,
        },
        hasCheck: {
            type: Boolean,
            default: false,
        },
    },
    data() {
        return {
            activeHintIndex: null,
            outsideClickListener: null,
            fullLayoutWrap: false,
            resizeListener: null,
        };
    },
    computed: {
        isFullLayout() {
            return !!(this.data && this.data.layout === 'full');
        },
        rootClass() {
            return {
                'hint-layout-full': this.isFullLayout,
                'hint-layout-full-wrap': this.isFullLayout && this.fullLayoutWrap,
            };
        },
        widestAnswer() {
            const questions = (this.data && this.data.questions) || [];
            return questions.reduce((best, q) => {
                const a = (q && q.answer) || '';
                return a.length > best.length ? a : best;
            }, '');
        },
    },
    watch: {
        activeHintIndex(index) {
            if (index === null) {
                this.removeOutsideClickListener();
            } else {
                this.ensureOutsideClickListener();
            }
        },
        data: {
            deep: true,
            handler() {
                this.updateFullLayoutWrap();
            },
        },
    },
    mounted() {
        this.updateFullLayoutWrap();
        this.resizeListener = () => this.updateFullLayoutWrap();
        window.addEventListener('resize', this.resizeListener);
    },
    beforeUnmount() {
        this.removeOutsideClickListener();
        if (this.resizeListener) {
            window.removeEventListener('resize', this.resizeListener);
            this.resizeListener = null;
        }
    },
    methods: {
        hasRebusImage(question) {
            return /<img\b/i.test((question && question.text) || '');
        },
        updateFullLayoutWrap() {
            if (!this.isFullLayout || !this.$el) {
                this.fullLayoutWrap = false;
                return;
            }
            this.$nextTick(() => {
                const root = this.$el;
                const host = root.parentElement || root;
                const avail = host.clientWidth;
                if (!avail) {
                    return;
                }
                const sizer = root.querySelector('.hint-width-sizer');
                const cs = getComputedStyle(sizer || root);
                const probe = document.createElement('span');
                probe.setAttribute('aria-hidden', 'true');
                probe.style.cssText = [
                    'position:absolute',
                    'visibility:hidden',
                    'white-space:nowrap',
                    `font:${cs.font}`,
                    'padding:0 0.5em',
                    'pointer-events:none',
                ].join(';');
                probe.textContent = this.widestAnswer;
                root.appendChild(probe);
                const answerW = probe.getBoundingClientRect().width;
                root.removeChild(probe);
                const key = root.querySelector('.hint-key-btn');
                const keyW = key ? key.getBoundingClientRect().width : 42;
                const question = root.querySelector('.hint-question');
                const qcs = question ? getComputedStyle(question) : null;
                const pad = qcs
                    ? parseFloat(qcs.paddingLeft) + parseFloat(qcs.borderLeftWidth)
                    : 19;
                this.fullLayoutWrap = answerW + keyW + 8 + pad > avail + 1;
            });
        },
        toggleHint(index) {
            this.activeHintIndex = this.activeHintIndex === index ? null : index;
        },
        ensureOutsideClickListener() {
            if (this.outsideClickListener) return;
            setTimeout(() => {
                this.outsideClickListener = (e) => {
                    if (e.target.closest && e.target.closest('.hint-key-btn')) {
                        return;
                    }
                    this.activeHintIndex = null;
                };
                document.addEventListener('click', this.outsideClickListener);
            }, 0);
        },
        removeOutsideClickListener() {
            if (this.outsideClickListener) {
                document.removeEventListener('click', this.outsideClickListener);
                this.outsideClickListener = null;
            }
        },
    },
};
</script>

<style scoped>
.hint-question {
    border-left: 4px solid #6c757d;
    padding-left: 15px;
}

.question-content {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
}

.question-text {
    font-size: 1.1em;
    line-height: 1.6;
    max-width: 100%;
    white-space: pre-wrap;
}

.question-text :deep(img.rebus-img) {
    display: block;
    vertical-align: middle;
    max-height: 4.5rem;
    width: auto;
    margin: 0;
}

.answer-indicator {
    display: inline-block;
    width: 20px;
    height: 20px;
    background-color: #28a745;
    color: white;
    border-radius: 50%;
    text-align: center;
    line-height: 20px;
    font-size: 0.9em;
    margin: 0 2px;
    vertical-align: middle;
}

/*
 * Оверлей на всю высоту строки текста (как 8.12): inset + flex по центру.
 * Для длинного перевода (L12) — перенос, высота по содержимому.
 */
.question-text > .hint-overlay {
    inset: 0;
    right: 0 !important;
    left: 0;
    width: auto;
    height: auto;
    display: flex;
    align-items: center;
    white-space: pre-wrap;
    overflow: visible;
    text-overflow: unset;
    text-align: left;
    padding: 0 0.5em;
    font-size: 1em;
    line-height: 1.6;
    box-sizing: border-box;
}

/* Ребус: [img] [ключ] [ответ справа, компактно] */
.rebus-hint-block {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    max-width: 100%;
    width: fit-content;
}

.rebus-hint-block .question-text {
    flex: 0 1 auto;
    min-width: 0;
    max-width: 100%;
}

.rebus-hint-block .hint-key-btn {
    margin: 0;
}

.hint-beside {
    flex: 0 0 auto;
    display: inline-flex;
    align-items: center;
    min-height: 1.75em;
    padding: 0.2em 0.55em;
    font-size: 1em;
    line-height: 1.4;
    color: #856404;
    background-color: #fff3cd;
    border: 1px solid #ffeaa7;
    border-radius: 4px;
    box-sizing: border-box;
    white-space: nowrap;
}

/*
 * layout=full: у левого края; ширина по самому длинному ключу;
 * лемма слева, кнопка сразу справа от полосы; без центрирования страницы.
 */
.hint-layout-full {
    text-align: left;
}

.hint-layout-full .hint-question {
    width: fit-content;
    max-width: 100%;
    margin-left: 0;
    margin-right: auto;
    box-sizing: border-box;
}

.hint-layout-full .question-content {
    flex-wrap: nowrap;
    justify-content: flex-start;
    align-items: center;
    width: fit-content;
    max-width: 100%;
    gap: 0.5rem;
}

.hint-layout-full .hint-lemma-cell {
    display: grid;
    grid-template-columns: max-content;
    grid-template-rows: auto;
    align-items: center;
    justify-items: start;
    position: relative;
    min-height: 2.375rem;
    box-sizing: border-box;
}

.hint-layout-full .hint-width-sizer {
    grid-area: 1 / 1;
    visibility: hidden;
    white-space: nowrap;
    pointer-events: none;
    font-size: 1em;
    line-height: 1.2;
    padding: 0 0.5em;
}

.hint-layout-full .text-with-hint {
    grid-area: 1 / 1;
    justify-self: start;
    align-self: center;
    z-index: 0;
    padding: 0 0.5em;
}

.hint-layout-full .hint-row-overlay {
    /* absolute внутри .hint-lemma-cell: не участвует в layout, иначе border 1px
       глобального .hint-overlay раздувает родителя на 1–2px */
    position: absolute;
    inset: 0;
    width: auto;
    height: auto;
    z-index: 1;
    display: flex;
    align-items: center;
    justify-content: flex-start;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    text-align: left;
    padding: 0 0.5em; /* как у сайзера */
    font-size: 1em;
    line-height: 1.2;
    box-sizing: border-box;
    background-color: #fff3cd;
    border: 1px solid #ffeaa7;
    box-shadow: none; /* тень тоже может дать overflow у fit-content */
}

.hint-layout-full .hint-key-btn {
    margin: 0;
    position: relative;
    z-index: 2;
}

/*
 * Длинный ключ layout=full не влезает в колонку: перенос, кнопка остаётся справа.
 * Короткие ключи (L15/L20) по-прежнему в одну строку.
 */
.hint-layout-full-wrap .question-content {
    min-width: 0;
}

.hint-layout-full-wrap .hint-lemma-cell {
    grid-template-columns: minmax(0, 1fr);
    min-width: 0;
    max-width: 100%;
    width: max-content;
}

.hint-layout-full-wrap .hint-width-sizer {
    white-space: normal;
    max-width: 100%;
    padding: 0.35em 0.5em;
}

.hint-layout-full-wrap .text-with-hint {
    max-width: 100%;
}

.hint-layout-full-wrap .hint-row-overlay {
    white-space: normal;
    overflow: visible;
    text-overflow: unset;
    align-items: flex-start;
    padding: 0.35em 0.5em;
}
</style>
