<template>
  <div v-if="show" class="modal" tabindex="-1" @click.self="closePopup">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <div class="position-relative flex-grow-1 me-2">
            <div
              v-if="specialCharsAnchor"
              class="popup-special-chars btn-group"
              role="toolbar"
              aria-label="Erikoižet bukvat"
              @mousedown.prevent
            >
              <SpecialCharsButtons @diacrt-click="onPopupSpecialChar" />
            </div>
            <div class="input-group">
              <input
                type="text"
                class="form-control"
                placeholder="Löydiä šana šanakniigašta..."
                v-model="searchText"
                ref="searchInput"
                @input="onInput"
                @focus="onSearchFocus"
                @click="onSearchFocus"
                @keydown.up.prevent="moveUp"
                @keydown.down.prevent="moveDown"
                @keydown.enter.prevent="onEnter"
              />
            </div>
            <ul
              class="list-group position-absolute w-100 mt-1"
              v-if="suggestions.length"
            >
              <li
                v-for="(suggestion, index) in suggestions"
                :key="suggestion.word_id || suggestion.word"
                class="list-group-item list-item d-flex justify-content-between align-items-center"
                @click="selectSuggestion(suggestion)"
                @mouseover="hoveredIndex = index"
                @mouseout="hoveredIndex = -1"
                :class="{ 'list-item-hover': hoveredIndex === index || selectedIndex === index }"
              >
                <div class="word-suggestion flex-grow-1">
                  <template v-if="suggestion.matched_form">
                    <div class="suggestion-chain-head">
                      <em>{{ suggestion.matched_form }}</em>
                      <span class="text-muted mx-1">→</span>
                      <em>{{ suggestion.word }}</em>
                    </div>
                    <ul
                      v-if="suggestionLabels(suggestion).length"
                      class="suggestion-labels list-unstyled text-muted mb-0"
                    >
                      <li v-for="(lab, i) in suggestionLabels(suggestion)" :key="i">
                        {{ lab }}
                      </li>
                    </ul>
                  </template>
                  <template v-else>
                    {{ suggestion.word }}
                  </template>
                </div>
                <span v-if="suggestion.pos" class="badge bg-secondary align-self-start">{{ suggestion.pos }}</span>
              </li>
            </ul>
          </div>
          <button
            type="button"
            class="btn-close"
            @click="closePopup"
            aria-label="Close"
          ></button>
        </div>
        <div class="modal-body">
          <div v-if="loading" class="text-muted text-center py-3">…</div>
          <div v-else-if="notFound" class="alert alert-warning mb-0">
            Šanua «{{ notFoundQuery }}» ei löydyny šanakniigašta.
          </div>
          <div v-else-if="selectedWords.length" class="d-flex flex-column gap-3">
            <div
              v-if="compoundPartsLabel"
              class="alert alert-info mb-0 py-2"
              role="status"
            >
              {{ compoundPartsLabel }}
            </div>
            <WordCard
              v-for="w in selectedWords"
              :key="w.id"
              :word="w"
              :show-paradigm-btn="false"
              :show-lexicon-link="true"
            />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
  import { nextTick } from 'vue';
  import { fetchSearchSuggestionsGrouped, fetchWordCard } from '@/services/searchService';
  import { fetchWordsBySearch } from '@/services/lexiconService';
  import SpecialCharsButtons from '@/components/ui/SpecialCharsButtons.vue';
  import WordCard from '@/components/lexicon/WordCard.vue';
  import { specialCharsNearInputMixin } from '@/mixins/specialCharsNearInputMixin.js';

  export default {
    name: 'WordSearchPopupComponent',
    mixins: [specialCharsNearInputMixin],
    components: {
      WordCard,
      SpecialCharsButtons,
    },
    props: {
      show: {
        type: Boolean,
        required: true,
      },
      /** Слово из выделения / внешней команды — сразу ищем */
      query: {
        type: String,
        default: '',
      },
    },
    data() {
      return {
        searchText: '',
        suggestions: [],
        selectedWords: [],
        loading: false,
        notFound: false,
        notFoundQuery: '',
        hoveredIndex: -1,
        selectedIndex: -1,
      };
    },
    computed: {
      compoundPartsLabel() {
        const parts = this.selectedWords?.[0]?.compound_parts;
        if (!Array.isArray(parts) || parts.length < 2) return '';
        return parts.join(' + ');
      },
    },
    watch: {
      show(val) {
        if (val) {
          this.resetResults();
          const q = (this.query || '').trim();
          if (q) {
            this.searchText = q;
            this.runExactSearch(q);
          } else {
            this.searchText = '';
          }
          nextTick(() => {
            if (!q) {
              const input = this.$refs.searchInput;
              input?.focus();
              if (input) {
                this.specialCharsAnchor = input;
              }
            }
          });
        }
      },
      query(val) {
        if (!this.show) return;
        const q = (val || '').trim();
        if (!q) return;
        this.searchText = q;
        this.runExactSearch(q);
      },
    },
    methods: {
      suggestionLabels(s) {
        return Array.isArray(s?.matched_form_labels_krl)
          ? s.matched_form_labels_krl
          : [];
      },
      resetResults() {
        this.suggestions = [];
        this.selectedWords = [];
        this.loading = false;
        this.notFound = false;
        this.notFoundQuery = '';
        this.hoveredIndex = -1;
        this.selectedIndex = -1;
      },
      closePopup() {
        this.$emit('close');
        this.searchText = '';
        this.specialCharsAnchor = null;
        this.resetResults();
      },
      onSearchFocus(event) {
        this.clearSpecialCharsHideTimer();
        this.specialCharsAnchor = event.target;
      },
      onInput() {
        this.notFound = false;
        this.selectedWords = [];
        this.fetchSuggestions();
      },
      async fetchSuggestions() {
        if (this.searchText.length >= 2) {
          try {
            const data = await fetchSearchSuggestionsGrouped(this.searchText);
            this.suggestions = Array.isArray(data) ? data : [];
            this.selectedIndex = -1;
          } catch (error) {
            console.error('Failed to fetch suggestions:', error);
            this.suggestions = [];
          }
        } else {
          this.suggestions = [];
        }
      },
      async runExactSearch(raw) {
        const q = (raw || '').trim();
        if (!q) return;
        this.loading = true;
        this.notFound = false;
        this.notFoundQuery = q;
        this.selectedWords = [];
        this.suggestions = [];
        try {
          const results = await fetchWordsBySearch({ query: q });
          const list = Array.isArray(results) ? results : [];
          if (!list.length) {
            this.notFound = true;
            return;
          }
          this.selectedWords = list;
        } catch (error) {
          console.error('Failed to search word:', error);
          this.notFound = true;
        } finally {
          this.loading = false;
        }
      },
      async selectSuggestion(suggestion) {
        if (!suggestion?.word_id) return;
        // Форма с -go / любая matched_form → exact search (баннер + карточка go).
        const form = (suggestion.matched_form || '').trim();
        if (form) {
          this.searchText = form;
          this.suggestions = [];
          await this.runExactSearch(form);
          return;
        }
        try {
          const wordCard = await fetchWordCard(suggestion.word_id);
          this.selectedWords = [wordCard];
          this.suggestions = [];
          this.notFound = false;
          this.searchText = suggestion.word || this.searchText;
        } catch (error) {
          console.error('Failed to fetch word card:', error);
        }
      },
      moveUp() {
        if (this.selectedIndex > 0) {
          this.selectedIndex--;
        }
      },
      moveDown() {
        if (this.selectedIndex < this.suggestions.length - 1) {
          this.selectedIndex++;
        }
      },
      onEnter() {
        if (this.selectedIndex !== -1 && this.suggestions[this.selectedIndex]) {
          this.selectSuggestion(this.suggestions[this.selectedIndex]);
          return;
        }
        this.runExactSearch(this.searchText);
      },
      onPopupSpecialChar(event) {
        const rawTarget = event.target;
        const target = rawTarget && rawTarget.closest
          ? rawTarget.closest('[data-char]')
          : rawTarget;
        const char = (target && (target.dataset.char || target.textContent) || '').trim();
        if (char) {
          this.handleSpecialCharInsert(char);
        }
      },
      handleSpecialCharInsert(char) {
        if (!this.specialCharsAnchor) {
          this.specialCharsAnchor = this.$refs.searchInput || null;
        }
        const inserted = this.readSpecialCharInsert(char);
        if (!inserted) {
          return;
        }
        this.searchText = inserted.value;
        this.restoreSpecialCharCaret(inserted.input, inserted.caret);
        this.onInput();
      },
    },
  };
</script>

<style scoped>
  .modal {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.5);
    display: flex;
    align-items: center;
    justify-content: center;
    z-index: 99999;
  }

  .modal-dialog {
    width: min(26rem, calc(100vw - 1.5rem));
    min-height: 500px;
    margin: auto;
  }

  .modal-dialog input::placeholder {
    font-size: 0.7em;
  }

  .modal-content {
    background: #fff;
    border-radius: 0.5rem;
    box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
    position: relative;
    min-height: 100px;
    overflow: visible;
  }

  .modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: relative;
    padding: 1rem;
    border-bottom: 1px solid #dee2e6;
    overflow: visible;
  }

  .popup-special-chars {
    position: absolute;
    right: 0;
    bottom: calc(100% + 0.35rem);
    display: inline-flex;
    width: max-content;
    z-index: 2;
  }

  .popup-special-chars :deep(.btn) {
    flex: 0 0 auto;
  }

  .modal-body {
    padding: 1rem;
  }

  .list-group {
    overflow-y: auto;
    z-index: 999;
    max-height: 300px;
  }

  .list-item {
    cursor: pointer;
    padding: 0.5rem 1rem;
  }

  .list-item:hover,
  .list-item-hover {
    cursor: pointer;
    color: var(--bs-list-group-action-active-color);
    background-color: var(--bs-list-group-action-active-bg);
  }

  .word-suggestion {
    font-weight: 500;
    min-width: 0;
  }

  .suggestion-chain-head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    gap: 0.1rem;
  }

  .suggestion-labels {
    margin-top: 0.2rem;
    font-size: 0.85rem;
    line-height: 1.35;
    font-weight: 400;
  }

  .suggestion-labels li {
    margin: 0;
  }

  .list-group-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    min-height: 2.5rem;
  }
</style>
