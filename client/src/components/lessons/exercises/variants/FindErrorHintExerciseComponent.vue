<template>
    <div class="find-error-hint-exercise mt-2">
        <p v-if="data.title" class="exercise-title mb-3" v-html="data.title" />
        <div
            class="error-text"
            :class="{
                'hints-on': showHints,
                'error-text-cols': columns.length > 1,
            }"
        >
            <div
                v-for="(col, colIndex) in columns"
                :key="colIndex"
                class="error-col"
            >
                <template v-for="(frag, i) in col.fragments" :key="`${colIndex}-${i}`">
                    <span v-if="frag.type === 'text'" v-html="frag.value"></span>
                    <span
                        v-else
                        class="error-spot"
                        :class="{
                            'is-revealed': showHints,
                            'error-spot--html': isHtmlSurface(frag.surface),
                        }"
                    >
                        <!-- Ширина по max(surface, hint) — раскладка не прыгает -->
                        <span
                            class="error-sizer"
                            aria-hidden="true"
                            v-html="spotSizer(frag)"
                        ></span>
                        <span
                            class="error-surface"
                            v-html="frag.surface"
                        ></span>
                        <span
                            v-if="showHints && frag.hint"
                            class="error-hint-overlay"
                        >{{ frag.hint }}</span>
                    </span>
                </template>
            </div>
        </div>
        <ExerciseActionsBar class="mt-3">
            <div class="btn-group">
                <HintButton @show-hint="onShowHint" />
            </div>
        </ExerciseActionsBar>
    </div>
</template>

<script>
import HintButton from '@/components/ui/HintButtonComponent.vue';
import ExerciseActionsBar from '@/components/ui/ExerciseActionsBar.vue';

export default {
    name: 'FindErrorHintExerciseComponent',
    components: { HintButton, ExerciseActionsBar },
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
            showHints: false,
        };
    },
    computed: {
        columns() {
            const raw = this.data.text || '';
            const errors = Array.isArray(this.data.errors) ? this.data.errors : [];
            const texts = /\*\*\*/.test(raw)
                ? raw.split(/\s*\*\*\*\s*/).map((t) => t.replace(/^\n+|\n+$/g, ''))
                : [raw];

            let errorIdx = 0;
            return texts.map((colText) => {
                const colErrors = [];
                let cursor = 0;
                while (errorIdx < errors.length) {
                    const surface = errors[errorIdx].surface || '';
                    if (!surface) {
                        errorIdx += 1;
                        continue;
                    }
                    const idx = colText.indexOf(surface, cursor);
                    if (idx === -1) {
                        break;
                    }
                    colErrors.push(errors[errorIdx]);
                    cursor = idx + surface.length;
                    errorIdx += 1;
                }
                return { fragments: this.buildFragments(colText, colErrors) };
            });
        },
    },
    methods: {
        buildFragments(text, errors) {
            if (!text || !errors.length) {
                return [{ type: 'text', value: text }];
            }

            const parts = [];
            let cursor = 0;
            for (const err of errors) {
                const surface = err.surface || '';
                if (!surface) {
                    continue;
                }
                const idx = text.indexOf(surface, cursor);
                if (idx === -1) {
                    continue;
                }
                if (idx > cursor) {
                    parts.push({ type: 'text', value: text.slice(cursor, idx) });
                }
                parts.push({
                    type: 'error',
                    surface,
                    hint: err.hint || '',
                });
                cursor = idx + surface.length;
            }
            if (cursor < text.length) {
                parts.push({ type: 'text', value: text.slice(cursor) });
            }
            return parts;
        },
        isHtmlSurface(surface) {
            return /<[a-z][\s\S]*>/i.test(surface || '');
        },
        spotSizer(frag) {
            const surface = frag.surface || '';
            const hint = frag.hint || '';
            // Картинка/HTML задаёт коробку слота; иначе — max(surface, hint) по длине
            if (this.isHtmlSurface(surface)) {
                return surface;
            }
            return hint.length > surface.length ? hint : surface;
        },
        onShowHint(active) {
            this.showHints = !!active;
        },
    },
};
</script>

<style scoped>
.find-error-hint-exercise {
    font-size: 1.12em;
    line-height: 1.55;
}

.error-text :deep(img.rebus-img) {
    display: inline-block;
    vertical-align: middle;
    max-height: 4.5rem;
    width: auto;
    margin: 0;
}

.exercise-title {
    font-size: 1.12em;
}

.error-text {
    white-space: pre-wrap;
}

.error-text-cols {
    display: flex;
    gap: 2rem;
    white-space: normal;
}

.error-text-cols .error-col {
    flex: 1 1 0;
    min-width: 0;
    white-space: pre-wrap;
}

.error-spot {
    position: relative;
    display: inline-block;
    vertical-align: baseline;
}

.error-spot--html {
    vertical-align: middle;
    margin: 0 0.35em;
}

/*
 * Эталон ширины = max(surface, hint) + те же padding/border, что у оверлея.
 * Иначе короткий презенс (on) даёт узкий слот, а «oli» с padding не влезает в жёлтый фон.
 */
.error-sizer {
    visibility: hidden;
    white-space: nowrap;
    pointer-events: none;
    padding: 0 0.2em;
    border: 1px solid transparent;
    box-sizing: border-box;
}

.error-spot--html .error-sizer {
    padding: 0;
    border: none;
    line-height: 0;
}

.error-surface,
.error-hint-overlay {
    position: absolute;
    left: 0;
    right: 0;
    top: 0;
    bottom: 0;
    box-sizing: border-box;
    white-space: nowrap;
    text-align: center;
    padding: 0 0.2em;
    border: 1px solid transparent;
    line-height: inherit;
}

.error-spot--html .error-surface {
    padding: 0;
    border: none;
    display: flex;
    align-items: center;
    justify-content: center;
}

.error-hint-overlay {
    z-index: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    background-color: #fff3cd;
    border-color: #ffeaa7;
    border-radius: 4px;
    color: #856404;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
    pointer-events: none;
}

/* Над картинкой: плашка по тексту, не на весь слот */
.error-spot--html .error-hint-overlay {
    left: 50%;
    right: auto;
    top: 50%;
    bottom: auto;
    width: max-content;
    max-width: calc(100% - 0.4em);
    height: auto;
    transform: translate(-50%, -50%);
    padding: 0.15em 0.45em;
    font-size: 1.05em;
    font-weight: 600;
    white-space: nowrap;
}
</style>
