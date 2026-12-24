<template>
  <Teleport to="body">
    <div
      v-if="show"
      class="slot-choice-sheet"
      role="dialog"
      aria-modal="true"
      :aria-label="title || 'Valliče'"
      @keydown.esc.stop.prevent="close"
    >
      <div class="slot-choice-sheet__backdrop" @click="close"></div>
      <div class="slot-choice-sheet__panel" ref="panel" tabindex="-1">
        <div class="slot-choice-sheet__header">
          <span class="slot-choice-sheet__title">{{ title || 'Valliče' }}</span>
          <button
            type="button"
            class="btn-close"
            aria-label="Close"
            @click="close"
          ></button>
        </div>
        <div class="slot-choice-sheet__body">
          <button
            v-for="(option, index) in options"
            :key="`${index}-${option}`"
            type="button"
            class="btn btn-outline-secondary btn-sm slot-choice-sheet__option"
            @click="select(option)"
          >
            {{ option }}
          </button>
          <button
            v-if="showClear"
            type="button"
            class="btn btn-outline-danger btn-sm slot-choice-sheet__option slot-choice-sheet__clear"
            aria-label="ota poisʼ"
            @click="clear"
          >
            <font-awesome-icon :icon="['fas', 'delete-left']" />
            <span>ota poisʼ</span>
          </button>
          <p v-if="!options.length && !showClear" class="text-muted mb-0 small">—</p>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script>
export default {
  name: 'SlotChoiceSheet',
  props: {
    show: {
      type: Boolean,
      default: false,
    },
    options: {
      type: Array,
      default: () => [],
    },
    title: {
      type: String,
      default: '',
    },
    /** Show a clear/remove action below the options (mobile filled-slot UX). */
    showClear: {
      type: Boolean,
      default: false,
    },
  },
  emits: ['select', 'clear', 'close'],
  watch: {
    show(next) {
      if (next) {
        document.body.classList.add('slot-choice-sheet-open');
        this.$nextTick(() => this.$refs.panel?.focus?.());
      } else {
        document.body.classList.remove('slot-choice-sheet-open');
      }
    },
  },
  beforeUnmount() {
    document.body.classList.remove('slot-choice-sheet-open');
  },
  methods: {
    select(option) {
      this.$emit('select', option);
    },
    clear() {
      this.$emit('clear');
    },
    close() {
      this.$emit('close');
    },
  },
};
</script>

<style scoped>
.slot-choice-sheet {
  position: fixed;
  inset: 0;
  z-index: 56000;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
}

.slot-choice-sheet__backdrop {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.35);
}

.slot-choice-sheet__panel {
  position: relative;
  z-index: 1;
  max-height: min(70vh, 28rem);
  display: flex;
  flex-direction: column;
  background: var(--bs-body-bg, #fff);
  border-radius: 0.75rem 0.75rem 0 0;
  box-shadow: 0 -8px 24px rgba(0, 0, 0, 0.18);
  padding: 0.75rem 0.85rem calc(0.85rem + env(safe-area-inset-bottom, 0px));
  outline: none;
}

.slot-choice-sheet__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  margin-bottom: 0.65rem;
}

.slot-choice-sheet__title {
  font-weight: 600;
  font-size: 1rem;
}

.slot-choice-sheet__body {
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.slot-choice-sheet__option {
  text-align: left;
  white-space: pre-line;
  width: 100%;
}

.slot-choice-sheet__clear {
  margin-top: 0.15rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.4rem;
  text-align: center;
}
</style>

<style>
body.slot-choice-sheet-open {
  overflow: hidden;
}
</style>
