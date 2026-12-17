<template>
  <div class="sort-buckets-exercise">
    <p v-if="data.title" class="exercise-title mb-3" v-html="data.title"></p>

    <div class="buckets-grid mb-3">
      <div
        v-for="bucket in data.buckets"
        :key="bucket.id"
        class="bucket-card"
        :class="{
          'bucket-target': selectedKey !== null,
          'bucket-active': selectedKey !== null,
        }"
        @click="placeInBucket(bucket.id)"
      >
        <div class="bucket-label">{{ bucket.label }}</div>
        <div class="bucket-body">
          <button
            v-for="item in itemsInBucket(bucket.id)"
            :key="item.key"
            type="button"
            class="btn btn-sm chip-btn chip-in-bucket"
            :class="chipResultClass(item)"
            @click.stop="returnToBank(item.key)"
          >
            {{ item.text }}
            <font-awesome-icon
              v-if="results[item.key] !== undefined"
              class="chip-result-icon"
              :icon="results[item.key] ? ['fas', 'check'] : ['fas', 'xmark']"
              :class="results[item.key] ? 'text-success' : 'text-danger'"
            />
          </button>
          <span
            v-for="item in hintItemsForBucket(bucket.id)"
            :key="'hint-' + item.key"
            class="chip-hint-ghost"
          >{{ item.text }}</span>
        </div>
      </div>
    </div>

    <div class="bank-panel">
      <div class="bank-chips">
        <button
          v-for="item in bankItems"
          :key="item.key"
          type="button"
          class="btn btn-sm btn-outline-secondary chip-btn"
          :class="[
            { 'chip-selected': selectedKey === item.key },
            chipResultClass(item),
          ]"
          @click="selectFromBank(item.key)"
        >
          {{ item.text }}
          <font-awesome-icon
            v-if="results[item.key] !== undefined"
            class="chip-result-icon"
            :icon="results[item.key] ? ['fas', 'check'] : ['fas', 'xmark']"
            :class="results[item.key] ? 'text-success' : 'text-danger'"
          />
        </button>
      </div>
      <p v-if="!bankItems.length" class="bank-empty text-muted mb-0">—</p>
    </div>

    <div v-if="data.afterWord" class="afterwords-section mt-3" v-html="data.afterWord"></div>

    <div class="d-flex justify-content-end mt-3">
      <div v-if="hasCheck" class="btn-group">
        <HintButton @show-hint="toggleShowHints" />
        <button
          class="btn btn-outline-primary"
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
import HintButton from '@/components/ui/HintButtonComponent.vue';
import { confettiMixin } from '@/mixins/confettiMixin.js';

export default {
  name: 'SortBucketsExercise',
  mixins: [confettiMixin],
  components: { HintButton },
  props: {
    data: {
      type: Object,
      required: true,
    },
    hasCheck: {
      type: Boolean,
      default: true,
    },
  },
  data() {
    return {
      // key -> bucketId | null (bank)
      placement: {},
      selectedKey: null,
      isShowHints: false,
      results: {},
      itemOrder: [],
    };
  },
  computed: {
    items() {
      return (this.data.items || []).map((item, index) => ({
        key: `${index}:${item.text}`,
        text: item.text,
        bucket: item.bucket,
        order: index,
      }));
    },
    bankItems() {
      return this.itemOrder
        .map((key) => this.items.find((i) => i.key === key))
        .filter((item) => item && this.placement[item.key] == null);
    },
  },
  created() {
    this.resetPlacement();
  },
  watch: {
    data: {
      deep: true,
      handler() {
        this.resetPlacement();
      },
    },
  },
  methods: {
    resetPlacement() {
      const placement = {};
      const order = [];
      this.items.forEach((item) => {
        placement[item.key] = null;
        order.push(item.key);
      });
      this.placement = placement;
      this.itemOrder = this.shuffleArray(order);
      this.selectedKey = null;
      this.results = {};
      this.isShowHints = false;
    },
    shuffleArray(array) {
      const shuffled = array.slice();
      for (let i = shuffled.length - 1; i > 0; i -= 1) {
        const j = Math.floor(Math.random() * (i + 1));
        [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
      }
      return shuffled;
    },
    itemsInBucket(bucketId) {
      return this.items.filter((item) => this.placement[item.key] === bucketId);
    },
    hintItemsForBucket(bucketId) {
      if (!this.isShowHints) return [];
      return this.items.filter(
        (item) => item.bucket === bucketId && this.placement[item.key] !== bucketId,
      );
    },
    selectFromBank(key) {
      this.selectedKey = this.selectedKey === key ? null : key;
      this.results = {};
    },
    placeInBucket(bucketId) {
      if (this.selectedKey == null) return;
      this.placement = {
        ...this.placement,
        [this.selectedKey]: bucketId,
      };
      this.selectedKey = null;
      this.results = {};
    },
    returnToBank(key) {
      this.placement = {
        ...this.placement,
        [key]: null,
      };
      this.selectedKey = key;
      this.results = {};
    },
    chipResultClass(item) {
      const result = this.results[item.key];
      if (result === undefined) return {};
      return {
        'chip-ok': result,
        'chip-bad': !result,
      };
    },
    toggleShowHints(show) {
      this.isShowHints = !!show;
    },
    checkAnswers() {
      const results = {};
      let allPlaced = true;
      let allCorrect = true;
      this.items.forEach((item) => {
        const placed = this.placement[item.key];
        if (placed == null) {
          allPlaced = false;
          allCorrect = false;
          results[item.key] = false;
          return;
        }
        const ok = placed === item.bucket;
        results[item.key] = ok;
        if (!ok) allCorrect = false;
      });
      this.results = results;
      if (allPlaced && allCorrect) {
        this.launchConfetti();
      }
    },
  },
};
</script>

<style scoped>
.exercise-title {
  font-size: 1.12em;
}

.bank-panel {
  padding: 0.65rem 0.75rem;
  border: 1px dashed #ced4da;
  border-radius: 0.375rem;
  background: #f8f9fa;
  min-height: 3rem;
}

.bank-chips,
.bucket-body {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  align-items: flex-start;
}

.bank-empty {
  font-size: 0.9em;
}

.buckets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(11rem, 1fr));
  gap: 0.75rem;
}

.bucket-card {
  border: 1px solid #dee2e6;
  border-radius: 0.375rem;
  background: #fff;
  min-height: 8rem;
  display: flex;
  flex-direction: column;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.bucket-target {
  cursor: pointer;
}

.bucket-active {
  border-color: #0d6efd;
  box-shadow: 0 0 0 0.15rem rgba(13, 110, 253, 0.2);
}

.bucket-label {
  font-weight: 600;
  font-size: 1.05em;
  text-align: center;
  padding: 0.45rem 0.5rem;
  background: var(--bs-info-bg-subtle, #cff4fc);
  border-bottom: 1px solid #dee2e6;
  border-radius: 0.375rem 0.375rem 0 0;
}

.bucket-body {
  flex: 1;
  padding: 0.55rem;
  align-content: flex-start;
}

.chip-btn {
  position: relative;
  line-height: 1.3;
}

.chip-selected {
  outline: 2px solid #0d6efd;
  outline-offset: 1px;
}

.chip-in-bucket {
  background: #fff;
}

.chip-ok {
  border-color: #198754 !important;
  color: #198754;
}

.chip-bad {
  border-color: #dc3545 !important;
  color: #dc3545;
}

.chip-hint-ghost {
  display: inline-block;
  line-height: 1.3;
  font-size: 0.875em;
  font-weight: 500;
  color: #856404;
  background: #fff3cd;
  border: 1px dashed #ffeaa7;
  border-radius: 0.25rem;
  padding: 0.25rem 0.5rem;
  opacity: 0.9;
  pointer-events: none;
  user-select: none;
}

.chip-result-icon {
  margin-left: 0.25em;
}

.afterwords-section {
  font-size: 1em;
}
</style>
