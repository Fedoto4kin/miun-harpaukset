<template>
  <div
    v-if="anchor"
    ref="palette"
    class="special-chars-near-input btn-group"
    :style="paletteStyle"
    role="toolbar"
    aria-label="Erikoižet bukvat"
    @mousedown.prevent
  >
    <SpecialCharsButtons @diacrt-click="handleDiacrtClick" />
  </div>
</template>

<script>
import SpecialCharsButtons from '@/components/ui/SpecialCharsButtons.vue';

const GAP_PX = 4;
const VIEWPORT_PAD_PX = 8;

export default {
  name: 'SpecialCharsNearInput',
  components: {
    SpecialCharsButtons,
  },
  props: {
    anchor: {
      default: null,
    },
  },
  emits: ['insert'],
  data() {
    return {
      top: 0,
      left: 0,
    };
  },
  computed: {
    paletteStyle() {
      return {
        top: `${this.top}px`,
        left: `${this.left}px`,
      };
    },
  },
  watch: {
    anchor() {
      this.$nextTick(() => {
        this.updatePosition();
        requestAnimationFrame(() => this.updatePosition());
      });
    },
  },
  mounted() {
    this._onReposition = () => this.updatePosition();
    window.addEventListener('scroll', this._onReposition, true);
    window.addEventListener('resize', this._onReposition);
    this.$nextTick(() => {
      this.updatePosition();
      requestAnimationFrame(() => this.updatePosition());
    });
  },
  beforeUnmount() {
    window.removeEventListener('scroll', this._onReposition, true);
    window.removeEventListener('resize', this._onReposition);
  },
  methods: {
    handleDiacrtClick(event) {
      const rawTarget = event.target;
      const target = rawTarget && rawTarget.closest
        ? rawTarget.closest('[data-char]')
        : rawTarget;
      const char = (target && (target.dataset.char || target.textContent) || '').trim();
      if (char) {
        this.$emit('insert', char);
      }
    },
    hostElement() {
      const palette = this.$refs.palette;
      if (palette && palette.offsetParent) {
        return palette.offsetParent;
      }
      return palette && palette.parentElement;
    },
    updatePosition() {
      const anchor = this.anchor;
      const palette = this.$refs.palette;
      const host = this.hostElement();
      if (!anchor || !palette || !host || typeof anchor.getBoundingClientRect !== 'function') {
        return;
      }
      const anchorRect = anchor.getBoundingClientRect();
      const hostRect = host.getBoundingClientRect();
      const paletteWidth = palette.offsetWidth;
      const paletteHeight = palette.offsetHeight;
      const spaceBelow = window.innerHeight - VIEWPORT_PAD_PX - anchorRect.bottom;
      const placeBelow = spaceBelow >= paletteHeight + GAP_PX;

      const top = placeBelow
        ? anchorRect.bottom - hostRect.top + GAP_PX
        : anchorRect.top - hostRect.top - paletteHeight - GAP_PX;

      // Поле ближе к левому краю → больше места справа: панель уходит вправо.
      // Поле ближе к правому краю → больше места слева: панель уходит влево.
      const spaceLeft = anchorRect.left;
      const spaceRight = window.innerWidth - anchorRect.right;
      const shiftRight = spaceRight >= spaceLeft;
      let left = shiftRight
        ? anchorRect.left - hostRect.left
        : anchorRect.right - hostRect.left - paletteWidth;

      const viewportLeft = VIEWPORT_PAD_PX - hostRect.left;
      const viewportRight = window.innerWidth - VIEWPORT_PAD_PX - hostRect.left - paletteWidth;
      left = Math.min(Math.max(left, viewportLeft), Math.max(viewportLeft, viewportRight));

      this.top = top;
      this.left = left;
    },
  },
};
</script>

<style scoped>
.special-chars-near-input {
  position: absolute;
  z-index: 40;
  opacity: 0.75;
  transition: opacity 0.12s ease;
}

.special-chars-near-input:hover,
.special-chars-near-input:focus-within {
  opacity: 1;
}

@media (hover: none), (pointer: coarse) {
  .special-chars-near-input {
    opacity: 1;
  }
}
</style>
