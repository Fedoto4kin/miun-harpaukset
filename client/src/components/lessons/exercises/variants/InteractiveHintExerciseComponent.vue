<template>
    <div class="interactive-hint-exercise" :class="rootClass">
        <div v-for="(question, index) in data.questions" :key="index" class="hint-question mb-3">
            <div class="question-content">
                <div class="text-with-hint position-relative d-inline-flex align-items-center">
                    <div class="question-text position-relative">
                        {{ question.text }}
                        <!-- обычный layout (загадки 8.12 и т.п.): ключ поверх текста вопроса -->
                        <div
                            v-if="!isFullLayout && activeHintIndex === index"
                            class="hint-overlay hint-left"
                        >
                            {{ question.answer }}
                        </div>
                    </div>
                </div>

                <button
                    v-if="question.hint_button !== false"
                    type="button"
                    class="btn border-dark ms-2 flex-shrink-0 hint-key-btn"
                    :class="activeHintIndex === index ? 'btn-secondary' : 'btn-light'"
                    title="Jiävi otvietat"
                    @click="toggleHint(index)"
                >
                    <font-awesome-icon :icon="['fas', 'key']" />
                </button>
                <!-- layout=full: внутри content (после padding ряда), как отступ у 8.12 -->
                <div
                    v-if="isFullLayout && activeHintIndex === index"
                    class="hint-overlay hint-row-overlay"
                >
                    {{ question.answer }}
                </div>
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
        };
    },
    computed: {
        isFullLayout() {
            return !!(this.data && this.data.layout === 'full');
        },
        rootClass() {
            return {
                'hint-layout-full': this.isFullLayout,
            };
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
    },
    beforeUnmount() {
        this.removeOutsideClickListener();
    },
    methods: {
        toggleHint(index) {
            this.activeHintIndex = this.activeHintIndex === index ? null : index;
        },
        ensureOutsideClickListener() {
            if (this.outsideClickListener) return;
            // после текущего клика по кнопке, иначе сразу закроется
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

/*
 * layout=full: лемма слева, кнопка справа;
 * жёлтый оверлей — на всю полосу до кнопки.
 */
.hint-layout-full .hint-question {
    width: 100%;
    min-height: 2.375rem;
}

.hint-layout-full .question-content {
    position: relative;
    flex-wrap: nowrap;
    align-items: center;
    width: 100%;
    min-height: 2.375rem;
}

.hint-layout-full .text-with-hint {
    flex: 1 1 auto;
    min-width: 0;
}

.hint-layout-full .question-content .hint-key-btn {
    position: relative;
    z-index: 2;
    margin-left: auto;
}

.hint-layout-full .hint-row-overlay {
    position: absolute;
    top: 0;
    bottom: 0;
    left: 0;
    right: 3rem;
    width: auto;
    height: auto;
    min-height: 2.375rem;
    display: flex;
    align-items: center;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    text-align: left;
    padding: 0 0.5em;
    font-size: 1em;
    line-height: 1.2;
    z-index: 1;
    box-sizing: border-box;
    background-color: #fff3cd;
}
</style>
