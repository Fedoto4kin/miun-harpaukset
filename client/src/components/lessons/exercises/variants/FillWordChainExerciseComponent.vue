<template>
    <div>
        <div v-if="animatedWord" class="animated-word" :style="animatedWordStyle">
            {{ animatedWord }}
        </div>
        <div
            id="chain-scene"
            ref="scene"
            class="position-relative"
            @mouseleave="onPointerUp"
        >
            <div class="row">
                <div class="col-12">&nbsp;</div>
            </div>
            <div class="row">
                <div class="col-12">
                    <div class="chain-field">
                        <div class="chain-row">
                            <div
                                v-for="(cell, index) in cells"
                                :key="index"
                                class="cell"
                                :class="{
                                    selecting: isSelecting(index),
                                    hover: hoveredIndex === index
                                }"
                                :style="cellStyle"
                                :data-index="index"
                                @mouseenter="onMouseEnter(index)"
                                @mouseleave="onMouseLeave"
                                @mousedown.prevent="onPointerDown(index)"
                                @mouseover="onMouseOver(index)"
                                @mouseup="onPointerUp"
                                @touchstart.prevent="onTouchStart"
                                @touchmove.prevent="onTouchMove"
                                @touchend="onPointerUp"
                            >
                                {{ cell }}
                            </div>
                        </div>
                    </div>
                    <div class="found-words align-items-center d-flex gap-2">
                        <span
                            class="found-word btn btn-outline-secondary btn-lg hover no-pointer"
                            :class="{ highlighted: isFoundHighlighted(word) }"
                            v-for="(word, index) in found"
                            :key="index"
                        >
                            {{ word }}
                        </span>
                    </div>
                </div>
            </div>
            <div class="row">
                <div class="col-12">&nbsp;</div>
            </div>
        </div>
    </div>
</template>

<script>
import { confettiMixin } from '@/mixins/confettiMixin.js';
import { normalizeExerciseAnswer } from '@/utils/exerciseAnswerNormalize';

const WORD_ANIMATION_MS = 2000;

export default {
    name: 'FillWordChain',
    mixins: [confettiMixin],
    props: {
        data: {
            type: Object,
            required: true,
            validator(value) {
                return value
                    && typeof value.chain === 'string'
                    && Array.isArray(value.words);
            }
        }
    },
    data() {
        return {
            cells: [],
            remaining: [],
            found: [],
            selecting: false,
            startIndex: null,
            endIndex: null,
            hoveredIndex: null,
            isTouching: false,
            animatedWord: null,
            highlightedFoundWord: null,
            highlightTimer: null,
            lastCellCoords: { top: 0, left: 0 },
            isNarrow: false
        };
    },
    computed: {
        animatedWordStyle() {
            return {
                top: `${this.lastCellCoords.top}px`,
                left: `${this.lastCellCoords.left}px`
            };
        },
        selectionBounds() {
            if (this.startIndex == null || this.endIndex == null) {
                return null;
            }
            return {
                from: Math.min(this.startIndex, this.endIndex),
                to: Math.max(this.startIndex, this.endIndex)
            };
        },
        cellSize() {
            return this.isNarrow ? 28 : 32;
        },
        cellStyle() {
            const size = `${this.cellSize}px`;
            return {
                width: size,
                height: size,
                fontSize: `${Math.max(13, Math.round(this.cellSize * 0.62))}px`
            };
        }
    },
    watch: {
        data: {
            immediate: true,
            handler(newData) {
                if (newData) {
                    this.newGame();
                }
            }
        }
    },
    mounted() {
        this.updateNarrow();
        this._onResize = () => this.updateNarrow();
        window.addEventListener('resize', this._onResize);
    },
    methods: {
        updateNarrow() {
            this.isNarrow = window.innerWidth <= 767;
        },
        isSelecting(index) {
            const bounds = this.selectionBounds;
            return Boolean(
                this.selecting
                && bounds
                && index >= bounds.from
                && index <= bounds.to
            );
        },
        onMouseEnter(index) {
            this.hoveredIndex = index;
        },
        onMouseLeave() {
            this.hoveredIndex = null;
        },
        onPointerDown(index) {
            this.selecting = true;
            this.startIndex = index;
            this.endIndex = index;
        },
        onMouseOver(index) {
            if (!this.selecting) return;
            this.endIndex = index;
        },
        onPointerUp() {
            if (!this.selecting) return;
            this.selecting = false;
            this.checkSelection();
        },
        onTouchStart(event) {
            this.isTouching = true;
            const index = this.indexFromTouch(event);
            if (index != null) {
                this.onPointerDown(index);
            }
        },
        onTouchMove(event) {
            if (!this.isTouching) return;
            const index = this.indexFromTouch(event);
            if (index != null) {
                this.onMouseOver(index);
            }
        },
        indexFromTouch(event) {
            const touch = event.touches[0] || event.changedTouches[0];
            if (!touch) return null;
            const target = document.elementFromPoint(touch.clientX, touch.clientY);
            if (!target || !target.classList.contains('cell')) return null;
            const index = Number(target.dataset.index);
            return Number.isInteger(index) ? index : null;
        },
        selectedText() {
            const bounds = this.selectionBounds;
            if (!bounds) return '';
            return this.cells.slice(bounds.from, bounds.to + 1).join('');
        },
        matchWord(selected, pool) {
            const selectedNorm = normalizeExerciseAnswer(selected);
            return pool.find(
                (word) => normalizeExerciseAnswer(word) === selectedNorm
            );
        },
        isFoundHighlighted(word) {
            return Boolean(
                this.highlightedFoundWord
                && normalizeExerciseAnswer(word) === normalizeExerciseAnswer(this.highlightedFoundWord)
            );
        },
        highlightFoundWord(word) {
            this.highlightedFoundWord = word;
            if (this.highlightTimer) {
                clearTimeout(this.highlightTimer);
            }
            this.highlightTimer = setTimeout(() => {
                this.highlightedFoundWord = null;
                this.highlightTimer = null;
            }, WORD_ANIMATION_MS);
        },
        placeAnimation(bounds) {
            const cellElement = this.$refs.scene
                && this.$refs.scene.querySelector(`.cell[data-index="${bounds.to}"]`);
            if (cellElement) {
                const rect = cellElement.getBoundingClientRect();
                this.lastCellCoords = {
                    top: rect.top + window.scrollY,
                    left: rect.left + window.scrollX
                };
            }
        },
        checkSelection() {
            const bounds = this.selectionBounds;
            const selected = this.selectedText();
            const newWord = this.matchWord(selected, this.remaining);
            const alreadyFound = this.matchWord(selected, this.found);
            this.startIndex = null;
            this.endIndex = null;

            if (!bounds) {
                return;
            }

            if (alreadyFound) {
                this.placeAnimation(bounds);
                this.animateWord(alreadyFound);
                this.highlightFoundWord(alreadyFound);
                return;
            }

            if (!newWord) {
                return;
            }

            this.placeAnimation(bounds);
            this.animateWord(newWord);
            setTimeout(() => {
                this.found.unshift(newWord);
                const foundNorm = normalizeExerciseAnswer(newWord);
                this.remaining = this.remaining.filter(
                    (item) => normalizeExerciseAnswer(item) !== foundNorm
                );
                if (this.remaining.length === 0) {
                    this.launchConfetti();
                }
            }, 1000);
        },
        animateWord(word) {
            this.animatedWord = word.toUpperCase();
            setTimeout(() => {
                this.animatedWord = null;
            }, WORD_ANIMATION_MS);
        },
        newGame() {
            if (this.data && this.data.chain && this.data.words) {
                this.cells = this.data.chain.split('').map((char) => char.toUpperCase());
                this.remaining = [...this.data.words];
                this.found = [];
                this.selecting = false;
                this.startIndex = null;
                this.endIndex = null;
                this.highlightedFoundWord = null;
                if (this.highlightTimer) {
                    clearTimeout(this.highlightTimer);
                    this.highlightTimer = null;
                }
            } else {
                console.error('FillWordChain data is not available or has incorrect structure');
            }
        }
    },
    beforeUnmount() {
        if (this.highlightTimer) {
            clearTimeout(this.highlightTimer);
        }
        if (this._onResize) {
            window.removeEventListener('resize', this._onResize);
        }
    }
};
</script>

<style scoped>
.chain-field {
    width: 100%;
    user-select: none;
    overflow-x: auto;
}

.chain-row {
    display: flex;
    flex-wrap: nowrap;
    width: max-content;
}

.cell {
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid #000;
    text-align: center;
    line-height: 1;
    cursor: pointer;
    box-sizing: border-box;
    flex: 0 0 auto;
}

.cell.hover {
    background-color: #abebff;
}

.cell.selecting {
    background-color: #d4edda;
}

.no-pointer {
    pointer-events: none;
}

.found-words {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
    margin-top: 1rem;
}

.found-words .found-word.highlighted {
    background-color: #abebff;
    border-color: #0aa2c0;
    color: #084c5c;
}

.animated-word {
    position: absolute;
    font-size: 3em;
    font-weight: bold;
    color: #17a2b8;
    opacity: 1;
    animation: wordAnimation 2s ease-out;
    z-index: 99999;
    transform: translate(-50%, -50%);
}

@keyframes wordAnimation {
    0% {
        font-size: 1em;
        opacity: 0;
    }
    50% {
        font-size: 3em;
        opacity: 1;
    }
    100% {
        font-size: 1em;
        opacity: 0;
    }
}

</style>
