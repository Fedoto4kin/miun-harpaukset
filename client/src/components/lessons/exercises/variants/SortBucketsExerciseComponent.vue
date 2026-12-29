<template>
  <div
    class="sort-buckets-exercise"
    :class="{ 'layout-menu': isMenuLayout }"
  >
    <p v-if="data.title" class="exercise-title mb-3" v-html="data.title"></p>

    <!-- Обычная сетка (L19 и т.п.) -->
    <div v-if="!isMenuLayout" class="buckets-grid mb-3">
      <div
        v-for="bucket in data.buckets"
        :key="bucket.id"
        class="bucket-card"
        :class="bucketCardClass"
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

    <!-- Меню ресторана: две колонки как в книге -->
    <div v-else class="menu-sheet mb-3">
      <div v-if="menuTitle" class="menu-masthead">
        <div class="menu-ornament" aria-hidden="true">❧</div>
        <div class="menu-title">{{ menuTitle }}</div>
        <div class="menu-subtitle">šyömislista</div>
        <div class="menu-ornament" aria-hidden="true">❧</div>
      </div>

      <div class="menu-columns">
        <div
          v-for="(col, colIndex) in menuColumns"
          :key="'col-' + colIndex"
          class="menu-column"
        >
          <section
            v-for="bucket in col"
            :key="bucket.id"
            class="menu-section"
            :class="bucketCardClass"
            @click="placeInBucket(bucket.id)"
          >
            <h3 class="menu-section-label">{{ bucket.label }}</h3>
            <div class="menu-section-body">
              <button
                v-for="item in itemsInBucket(bucket.id)"
                :key="item.key"
                type="button"
                class="btn btn-sm chip-btn chip-in-bucket menu-dish"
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
              <p
                v-if="!itemsInBucket(bucket.id).length && !hintItemsForBucket(bucket.id).length"
                class="menu-section-empty"
              >…</p>
            </div>
          </section>
        </div>
      </div>
    </div>

    <div class="bank-panel" :class="{ 'bank-panel-menu': isMenuLayout }">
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

    <ExerciseActionsBar v-if="hasCheck" class="mt-3">
      <div class="btn-group">
        <HintButton @show-hint="toggleShowHints" />
        <button
          class="btn btn-outline-primary"
          title="Kuotele otviettua"
          @click="checkAnswers"
        >
          <font-awesome-icon :icon="['fas', 'spell-check']" />
        </button>
      </div>
    </ExerciseActionsBar>
  </div>
</template>

<script>
import HintButton from '@/components/ui/HintButtonComponent.vue';
import ExerciseActionsBar from '@/components/ui/ExerciseActionsBar.vue';
import { confettiMixin } from '@/mixins/confettiMixin.js';

export default {
  name: 'SortBucketsExercise',
  mixins: [confettiMixin],
  components: { HintButton, ExerciseActionsBar },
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
      // без hasCheck: confetti один раз при freeplayComplete
      completionCelebrated: false,
    };
  },
  computed: {
    isMenuLayout() {
      return !!(this.data && this.data.layout === 'menu');
    },
    menuTitle() {
      return (this.data && this.data.menuTitle) || '';
    },
    bucketById() {
      const map = {};
      (this.data.buckets || []).forEach((b) => {
        map[b.id] = b;
      });
      return map;
    },
    menuColumns() {
      const cols = (this.data && this.data.columns) || [];
      if (cols.length) {
        return cols.map((ids) => ids
          .map((id) => this.bucketById[id])
          .filter(Boolean));
      }
      // fallback: две колонки пополам
      const buckets = this.data.buckets || [];
      const mid = Math.ceil(buckets.length / 2);
      return [buckets.slice(0, mid), buckets.slice(mid)];
    },
    bucketCardClass() {
      return {
        'bucket-target': this.selectedKey !== null,
        'bucket-active': this.selectedKey !== null,
      };
    },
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
    allPlaced() {
      return this.items.length > 0 && this.bankItems.length === 0;
    },
    // меню без check: среднее ≥ perBucketAvg (по умолч. 3) на раздел;
    // разброс ок (4 и 2), пустых разделов нет
    menuComplete() {
      if (!this.isMenuLayout || !this.items.length) return false;
      const avgTarget = Number.isFinite(this.data.perBucketAvg)
        ? this.data.perBucketAvg
        : 3;
      const buckets = this.data.buckets || [];
      if (!buckets.length) return false;
      const counts = buckets.map((b) => this.itemsInBucket(b.id).length);
      if (counts.some((n) => n < 1)) return false;
      const total = counts.reduce((sum, n) => sum + n, 0);
      return total / buckets.length >= avgTarget;
    },
    freeplayComplete() {
      if (this.hasCheck) return false;
      return this.isMenuLayout ? this.menuComplete : this.allPlaced;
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
    freeplayComplete(done) {
      if (!done) {
        this.completionCelebrated = false;
        return;
      }
      if (!this.completionCelebrated) {
        this.completionCelebrated = true;
        this.launchConfetti();
      }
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
      this.completionCelebrated = false;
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

/* —— layout=menu: бланк ресторанного меню (две колонки как в книге) —— */
.layout-menu {
  --menu-ink: #1e3a2f;
  --menu-line: #5a7a68;
  --menu-paper: #f3f6f2;
  --menu-panel: #ffffff;
  --menu-accent: #2f5d4a;
}

.menu-sheet {
  position: relative;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.55), rgba(243, 246, 242, 0.9)),
    var(--menu-paper);
  border: 2px solid var(--menu-line);
  box-shadow:
    inset 0 0 0 4px var(--menu-panel),
    inset 0 0 0 6px var(--menu-line);
  padding: 1.1rem 1rem 1.25rem;
  color: var(--menu-ink);
}

.menu-sheet::before,
.menu-sheet::after {
  content: '';
  position: absolute;
  width: 1.1rem;
  height: 1.1rem;
  border: 2px solid var(--menu-accent);
  pointer-events: none;
}

.menu-sheet::before {
  top: 0.45rem;
  left: 0.45rem;
  border-right: none;
  border-bottom: none;
}

.menu-sheet::after {
  top: 0.45rem;
  right: 0.45rem;
  border-left: none;
  border-bottom: none;
}

.menu-masthead {
  text-align: center;
  margin-bottom: 1rem;
  padding-bottom: 0.65rem;
  border-bottom: 1px solid var(--menu-line);
}

.menu-ornament {
  color: var(--menu-accent);
  line-height: 1;
  font-size: 0.95rem;
  opacity: 0.85;
}

.menu-title {
  font-family: Georgia, 'Times New Roman', serif;
  font-size: clamp(1.15rem, 2.4vw, 1.55rem);
  font-weight: 700;
  letter-spacing: 0.02em;
  color: var(--menu-accent);
  margin: 0.15rem 0;
}

.menu-subtitle {
  font-size: 0.85rem;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--menu-line);
}

.menu-columns {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem 1.25rem;
  align-items: start;
}

.menu-column {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  min-width: 0;
}

.menu-section {
  background: var(--menu-panel);
  border: 1px solid rgba(90, 122, 104, 0.35);
  border-radius: 0.2rem;
  min-height: 5.5rem;
  padding: 0.45rem 0.55rem 0.6rem;
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.menu-section.bucket-active {
  border-color: var(--menu-accent);
  box-shadow: 0 0 0 0.12rem rgba(47, 93, 74, 0.28);
}

.menu-section-label {
  margin: 0 0 0.4rem;
  text-align: center;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 1.02rem;
  font-weight: 700;
  color: var(--menu-accent);
  letter-spacing: 0.03em;
}

.menu-section-label::after {
  content: '';
  display: block;
  width: 2.5rem;
  height: 1px;
  margin: 0.3rem auto 0;
  background: var(--menu-line);
}

.menu-section-body {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  align-items: flex-start;
  min-height: 2rem;
}

.menu-section-empty {
  margin: 0;
  width: 100%;
  text-align: center;
  color: rgba(30, 58, 47, 0.35);
  letter-spacing: 0.25em;
  font-size: 0.95rem;
  user-select: none;
}

.menu-dish {
  border-color: rgba(90, 122, 104, 0.45) !important;
  color: var(--menu-ink);
  background: #f7faf7 !important;
  font-size: 0.86rem;
  text-align: left;
  white-space: normal;
}

.bank-panel-menu {
  border-style: solid;
  border-color: rgba(90, 122, 104, 0.35);
  background: #eef3ef;
}

@media (max-width: 700px) {
  .menu-columns {
    grid-template-columns: 1fr;
  }

  .menu-sheet {
    padding: 0.85rem 0.7rem 1rem;
  }
}
</style>
