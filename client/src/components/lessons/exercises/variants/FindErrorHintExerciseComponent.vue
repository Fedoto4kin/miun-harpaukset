<template>
    <div class="find-error-hint-exercise mt-2">
        <p v-if="data.title" class="exercise-title mb-3" v-html="data.title" />
        <div class="error-text" :class="{ 'hints-on': showHints }">
            <template v-for="(frag, i) in fragments" :key="i">
                <span v-if="frag.type === 'text'">{{ frag.value }}</span>
                <span
                    v-else
                    class="error-spot"
                    :class="{ 'is-revealed': showHints }"
                >
                    <template v-if="!showHints">{{ frag.surface }}</template>
                    <span v-else class="error-hint-overlay">{{ frag.hint }}</span>
                </span>
            </template>
        </div>
        <div class="d-flex justify-content-end mt-3">
            <div class="btn-group">
                <HintButton @show-hint="onShowHint" />
            </div>
        </div>
    </div>
</template>

<script>
import HintButton from '@/components/ui/HintButtonComponent.vue';

export default {
    name: 'FindErrorHintExerciseComponent',
    components: { HintButton },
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
        fragments() {
            const text = this.data.text || '';
            const errors = Array.isArray(this.data.errors) ? this.data.errors : [];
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
    },
    methods: {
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

.exercise-title {
    font-size: 1.12em;
}

.error-text {
    white-space: pre-wrap;
}

.error-spot {
    display: inline;
}

/* Подсказка в потоке текста (не absolute) — соседние не перекрываются */
.error-hint-overlay {
    display: inline;
    background-color: #fff3cd;
    border: 1px solid #ffeaa7;
    border-radius: 4px;
    padding: 0 0.2em;
    margin: 0 0.05em;
    line-height: 1.35;
    color: #856404;
    white-space: nowrap;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
}
</style>
