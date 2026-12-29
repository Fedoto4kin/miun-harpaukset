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
    positionTarget: {
      default: null,
    },
    placement: {
      type: String,
      default: 'near-field',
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
      this.schedulePositionUpdate();
    },
    positionTarget() {
      this.schedulePositionUpdate();
    },
    placement() {
      this.schedulePositionUpdate();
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
    schedulePositionUpdate() {
      this.$nextTick(() => {
        this.updatePosition();
        requestAnimationFrame(() => this.updatePosition());
      });
    },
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
    positionElement() {
      const target = this.positionTarget;
      if (target && typeof target.getBoundingClientRect === 'function') {
        return target;
      }
      if (this.placement === 'below-end') {
        return null;
      }
      return this.anchor;
    },
    clampLeft(left, hostRect, paletteWidth) {
      const viewportLeft = VIEWPORT_PAD_PX - hostRect.left;
      const viewportRight = window.innerWidth - VIEWPORT_PAD_PX - hostRect.left - paletteWidth;
      return Math.min(Math.max(left, viewportLeft), Math.max(viewportLeft, viewportRight));
    },
    updatePosition() {
      const anchor = this.anchor;
      const palette = this.$refs.palette;
      const host = this.hostElement();
      const positionEl = this.positionElement();
      if (
        !anchor
        || !palette
        || !host
        || !positionEl
        || typeof positionEl.getBoundingClientRect !== 'function'
      ) {
        return;
      }
      const hostRect = host.getBoundingClientRect();
      const paletteWidth = palette.offsetWidth;
      const paletteHeight = palette.offsetHeight;

      if (this.placement === 'below-end') {
        const targetRect = positionEl.getBoundingClientRect();
        this.top = targetRect.bottom - hostRect.top + GAP_PX;
        this.left = this.clampLeft(
          targetRect.right - hostRect.left - paletteWidth,
          hostRect,
          paletteWidth,
        );
        return;
      }

      const anchorRect = anchor.getBoundingClientRect();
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

      this.top = top;
      this.left = this.clampLeft(left, hostRect, paletteWidth);
    },
  },
};
</script>

<style scoped>
.special-chars-near-input {
  position: absolute;
  z-index: 1001;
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
