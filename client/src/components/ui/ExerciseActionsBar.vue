<template>
  <div
    ref="host"
    class="exercise-actions-host"
    :style="hostStyle"
  >
    <Teleport to="body" :disabled="!stuck">
      <div
        ref="bar"
        class="exercise-actions d-flex justify-content-start"
        :class="{ 'is-stuck': stuck }"
        :style="barStyle"
      >
        <slot />
      </div>
    </Teleport>
  </div>
</template>

<script>
const bars = new Set();
let listening = false;
let rafId = 0;
let lookupObserver = null;

function scheduleUpdateAll() {
  if (rafId) return;
  rafId = window.requestAnimationFrame(() => {
    rafId = 0;
    bars.forEach((bar) => bar.updateStuck());
  });
}

function lookupBarHeight() {
  const el = document.querySelector('.word-lookup-bar');
  if (!el) return 0;
  return el.getBoundingClientRect().height;
}

function lessonTopInset() {
  const raw = getComputedStyle(document.documentElement)
    .getPropertyValue('--lesson-sticky-offset')
    .trim();
  const parsed = parseFloat(raw);
  return Number.isFinite(parsed) ? parsed : 0;
}

function bindGlobalListeners() {
  if (listening) return;
  listening = true;
  window.addEventListener('scroll', scheduleUpdateAll, true);
  window.addEventListener('resize', scheduleUpdateAll);
  if (window.visualViewport) {
    window.visualViewport.addEventListener('resize', scheduleUpdateAll);
    window.visualViewport.addEventListener('scroll', scheduleUpdateAll);
  }
  lookupObserver = new MutationObserver(scheduleUpdateAll);
  lookupObserver.observe(document.body, { childList: true, subtree: true });
}

function unbindGlobalListeners() {
  if (!listening || bars.size) return;
  listening = false;
  window.removeEventListener('scroll', scheduleUpdateAll, true);
  window.removeEventListener('resize', scheduleUpdateAll);
  if (window.visualViewport) {
    window.visualViewport.removeEventListener('resize', scheduleUpdateAll);
    window.visualViewport.removeEventListener('scroll', scheduleUpdateAll);
  }
  if (lookupObserver) {
    lookupObserver.disconnect();
    lookupObserver = null;
  }
  if (rafId) {
    window.cancelAnimationFrame(rafId);
    rafId = 0;
  }
}

export default {
  name: 'ExerciseActionsBar',
  data() {
    return {
      stuck: false,
      hostHeight: 0,
      barLeft: 0,
      barWidth: 0,
      barBottom: 0,
    };
  },
  computed: {
    hostStyle() {
      if (!this.stuck || !this.hostHeight) return undefined;
      return { height: `${this.hostHeight}px` };
    },
    barStyle() {
      if (!this.stuck) return undefined;
      return {
        left: `${this.barLeft}px`,
        width: `${this.barWidth}px`,
        bottom: `${this.barBottom}px`,
      };
    },
  },
  mounted() {
    bars.add(this);
    bindGlobalListeners();
    this.resizeObserver = new ResizeObserver(scheduleUpdateAll);
    if (this.$refs.host) this.resizeObserver.observe(this.$refs.host);
    const block = this.$refs.host && this.$refs.host.closest('.exercise-block');
    if (block) this.resizeObserver.observe(block);
    this.$nextTick(() => this.updateStuck());
  },
  beforeUnmount() {
    if (this.resizeObserver) {
      this.resizeObserver.disconnect();
      this.resizeObserver = null;
    }
    bars.delete(this);
    unbindGlobalListeners();
  },
  methods: {
    updateStuck() {
      const host = this.$refs.host;
      const bar = this.$refs.bar;
      if (!host || !bar) return;

      const hostRect = host.getBoundingClientRect();
      if (!hostRect.width && !hostRect.height) {
        this.clearStuck();
        return;
      }

      const viewport = window.visualViewport;
      const viewOffsetTop = viewport ? viewport.offsetTop : 0;
      const viewHeight = viewport ? viewport.height : window.innerHeight;
      const bottomInset = lookupBarHeight();
      const viewBottom = viewOffsetTop + viewHeight - bottomInset;
      const viewTop = viewOffsetTop + lessonTopInset();
      const block = host.closest('.exercise-block') || host.parentElement;
      const blockRect = block.getBoundingClientRect();
      const exerciseVisible = blockRect.bottom > viewTop && blockRect.top < viewBottom;
      // Stick whenever the in-flow row is clipped by the bottom edge, not only
      // when the host top is already past the viewport.
      const clippedBelow = hostRect.bottom > viewBottom + 0.5;
      const nextStuck = Boolean(exerciseVisible && clippedBelow);

      if (!nextStuck) {
        this.clearStuck();
        return;
      }

      const height = bar.offsetHeight || hostRect.height;
      this.applyStuck(height, blockRect.left, blockRect.width, bottomInset);
    },
    applyStuck(height, left, width, bottom) {
      if (
        this.stuck
        && this.hostHeight === height
        && this.barLeft === left
        && this.barWidth === width
        && this.barBottom === bottom
      ) {
        return;
      }
      this.hostHeight = height;
      this.barLeft = left;
      this.barWidth = width;
      this.barBottom = bottom;
      this.stuck = true;
    },
    clearStuck() {
      if (!this.stuck && !this.hostHeight) return;
      this.stuck = false;
      this.hostHeight = 0;
    },
  },
};
</script>

<style scoped>
.exercise-actions-host {
  width: 100%;
}

.exercise-actions.is-stuck {
  position: fixed;
  z-index: 1040;
  margin: 0;
  padding: 0.4rem 0.15rem calc(0.4rem + env(safe-area-inset-bottom, 0px));
  background: transparent;
  pointer-events: none;
}

.exercise-actions.is-stuck :slotted(*) {
  pointer-events: auto;
}

.exercise-actions :deep(.btn-light),
.exercise-actions :deep(.btn-outline-primary) {
  background-color: #fff;
}

.exercise-actions :deep(.btn-outline-primary:hover),
.exercise-actions :deep(.btn-outline-primary:focus-visible),
.exercise-actions :deep(.btn-outline-primary:active) {
  background-color: var(--bs-btn-hover-bg, #0d6efd);
  color: #fff;
}
</style>
