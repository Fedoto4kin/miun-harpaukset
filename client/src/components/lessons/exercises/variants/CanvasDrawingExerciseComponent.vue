<template>
  <div class="canvas-drawing-exercise">
    <div class="canvas-grid">
      <div
        v-for="(item, index) in data.items"
        :key="index"
        class="canvas-item"
      >
        <canvas
          :ref="(el) => setCanvasRef(el, index)"
          class="drawing-canvas"
          @pointerdown="onPointerDown($event, index)"
          @pointermove="onPointerMove($event, index)"
          @pointerup="onPointerUp($event, index)"
          @pointercancel="onPointerUp($event, index)"
          @pointerleave="onPointerUp($event, index)"
        />
        <p class="canvas-caption">{{ item.caption }}</p>
        <button
          type="button"
          class="btn btn-outline-secondary btn-sm"
          title="poista kaikki"
          @click="clearCanvas(index)"
        >
          <font-awesome-icon :icon="['fas', 'eraser']" class="me-1" />
          poista
        </button>
      </div>
    </div>
  </div>
</template>

<script>
const CANVAS_SIZE = 280;
const STROKE_WIDTH = 7;
const STROKE_COLOR = '#1565c0';

export default {
  name: 'CanvasDrawingExerciseComponent',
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
      canvasEls: [],
      backgrounds: [],
      drawing: {},
    };
  },
  mounted() {
    this.$nextTick(() => {
      (this.data.items || []).forEach((item, index) => {
        this.initCanvas(index, item.image);
      });
    });
  },
  methods: {
    setCanvasRef(el, index) {
      if (el) {
        this.canvasEls[index] = el;
      }
    },
    initCanvas(index, imageUrl) {
      const canvas = this.canvasEls[index];
      if (!canvas) return;

      canvas.width = CANVAS_SIZE;
      canvas.height = CANVAS_SIZE;
      canvas.style.touchAction = 'none';

      const img = new Image();
      img.onload = () => {
        this.backgrounds[index] = img;
        this.redrawBackground(index);
      };
      img.src = imageUrl;
    },
    getContext(index) {
      const canvas = this.canvasEls[index];
      return canvas ? canvas.getContext('2d') : null;
    },
    redrawBackground(index) {
      const canvas = this.canvasEls[index];
      const ctx = this.getContext(index);
      const img = this.backgrounds[index];
      if (!canvas || !ctx || !img) return;

      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    },
    clearCanvas(index) {
      this.drawing[index] = false;
      this.redrawBackground(index);
    },
    pointerPos(event, index) {
      const canvas = this.canvasEls[index];
      const rect = canvas.getBoundingClientRect();
      const scaleX = canvas.width / rect.width;
      const scaleY = canvas.height / rect.height;
      return {
        x: (event.clientX - rect.left) * scaleX,
        y: (event.clientY - rect.top) * scaleY,
      };
    },
    onPointerDown(event, index) {
      const ctx = this.getContext(index);
      if (!ctx) return;

      event.preventDefault();
      this.canvasEls[index].setPointerCapture(event.pointerId);
      this.drawing[index] = true;

      const { x, y } = this.pointerPos(event, index);
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.lineWidth = STROKE_WIDTH;
      ctx.strokeStyle = STROKE_COLOR;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
    },
    onPointerMove(event, index) {
      if (!this.drawing[index]) return;
      const ctx = this.getContext(index);
      if (!ctx) return;

      event.preventDefault();
      const { x, y } = this.pointerPos(event, index);
      ctx.lineTo(x, y);
      ctx.stroke();
    },
    onPointerUp(event, index) {
      if (!this.drawing[index]) return;
      this.drawing[index] = false;
      try {
        this.canvasEls[index].releasePointerCapture(event.pointerId);
      } catch (e) {
        /* already released */
      }
    },
  },
};
</script>

<style scoped>
.canvas-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1.25rem 1.5rem;
  max-width: 640px;
}

.canvas-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.drawing-canvas {
  width: 100%;
  max-width: 280px;
  height: auto;
  aspect-ratio: 1;
  border: 1px solid #dee2e6;
  border-radius: 0.25rem;
  background: #fff;
  cursor: url('@/assets/img/cursor-pen.svg') 3 21, crosshair;
  touch-action: none;
}

.canvas-caption {
  margin: 0.5rem 0 0.35rem;
  font-size: 1.12em;
  line-height: 1.3;
}

@media (max-width: 575.98px) {
  .canvas-grid {
    grid-template-columns: 1fr;
    max-width: 300px;
    margin-inline: auto;
  }
}
</style>
