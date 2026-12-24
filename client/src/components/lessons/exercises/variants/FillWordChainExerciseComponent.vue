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
                    <div
                        class="chain-shell"
                        :class="{ 'is-scrollable': isNarrow && canScroll }"
                    >
                        <div
                            class="chain-fade chain-fade-left"
                            v-show="isNarrow && canScrollLeft"
                            aria-hidden="true"
                        >
                            <font-awesome-icon
                                v-show="scrollHintActive"
                                :icon="['fas', 'arrow-left']"
                            />
                        </div>
                        <div
                            class="chain-field"
                            ref="chainField"
                            @scroll="updateScrollHints"
                        >
                            <div class="chain-row">
                                <div
                                    v-for="(cell, index) in cells"
                                    :key="index"
                                    class="cell"
                                    :class="{
                                        selecting: isSelecting(index),
                                        anchor: touchAnchorIndex === index,
                                        hover: hoveredIndex === index
                                    }"
                                    :style="cellStyle"
                                    :data-index="index"
                                    @mouseenter="onMouseEnter(index)"
                                    @mouseleave="onMouseLeave"
                                    @mousedown.prevent="onMouseDown(index)"
                                    @mouseover="onMouseOver(index)"
                                    @mouseup="onMouseUp"
                                >
                                    {{ cell }}
                                </div>
                            </div>
                        </div>
                        <div
                            class="chain-fade chain-fade-right"
                            v-show="isNarrow && canScrollRight"
                            aria-hidden="true"
                        >
                            <font-awesome-icon
                                v-show="scrollHintActive"
                                :icon="['fas', 'arrow-right']"
                            />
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
const TOUCH_MOVE_PX = 12;
const TOUCH_SCROLL_EDGE_PX = 32;
const TOUCH_SCROLL_STEP_PX = 14;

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
            ignoreMouse: false,
            touchGesture: null,
            touchAnchorIndex: null,
            touchStartX: 0,
            touchStartY: 0,
            touchStartIndex: null,
            touchDragged: false,
            touchScrollTimer: null,
            touchClientX: 0,
            animatedWord: null,
            highlightedFoundWord: null,
            highlightTimer: null,
            lastCellCoords: { top: 0, left: 0 },
            isNarrow: false,
            canScroll: false,
            canScrollLeft: false,
            canScrollRight: false,
            scrollHintActive: false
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
        this._onResize = () => {
            this.updateNarrow();
            this.updateScrollHints();
        };
        window.addEventListener('resize', this._onResize);
        this.bindTouchListeners();
        this.$nextTick(() => this.updateScrollHints());
    },
    methods: {
        updateNarrow() {
            this.isNarrow = window.innerWidth <= 767;
        },
        updateScrollHints() {
            const field = this.$refs.chainField;
            if (!field) {
                this.canScroll = false;
                this.canScrollLeft = false;
                this.canScrollRight = false;
                return;
            }
            const maxScroll = field.scrollWidth - field.clientWidth;
            this.canScroll = maxScroll > 2;
            this.canScrollLeft = this.canScroll && field.scrollLeft > 2;
            this.canScrollRight = this.canScroll && field.scrollLeft < maxScroll - 2;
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
        onMouseDown(index) {
            if (this.ignoreMouse) return;
            this.onPointerDown(index);
        },
        onMouseOver(index) {
            if (!this.selecting || this.ignoreMouse) return;
            this.endIndex = index;
        },
        onMouseUp() {
            if (this.ignoreMouse) return;
            this.finishSelection();
        },
        onPointerUp() {
            this.finishSelection();
        },
        finishSelection() {
            if (!this.selecting) return;
            this.selecting = false;
            this.checkSelection();
        },
        bindTouchListeners() {
            const field = this.$refs.chainField;
            if (!field) return;
            this._touchOpts = { passive: false };
            field.addEventListener('touchstart', this.onTouchStart, this._touchOpts);
            field.addEventListener('touchmove', this.onTouchMove, this._touchOpts);
            field.addEventListener('touchend', this.onTouchEnd, this._touchOpts);
            field.addEventListener('touchcancel', this.onTouchCancel, this._touchOpts);
        },
        unbindTouchListeners() {
            const field = this.$refs.chainField;
            if (!field || !this._touchOpts) return;
            field.removeEventListener('touchstart', this.onTouchStart, this._touchOpts);
            field.removeEventListener('touchmove', this.onTouchMove, this._touchOpts);
            field.removeEventListener('touchend', this.onTouchEnd, this._touchOpts);
            field.removeEventListener('touchcancel', this.onTouchCancel, this._touchOpts);
        },
        onTouchStart(event) {
            const touch = event.touches[0];
            if (!touch) return;
            this.isTouching = true;
            this.ignoreMouse = true;
            this.touchDragged = false;
            this.touchStartX = touch.clientX;
            this.touchStartY = touch.clientY;
            this.touchClientX = touch.clientX;
            this.touchStartIndex = this.indexFromTouch(event);
            if (this.touchStartIndex == null) {
                this.touchGesture = 'scroll';
                this.scrollHintActive = true;
                return;
            }
            event.preventDefault();
            this.touchGesture = 'select';
            this.onPointerDown(this.touchStartIndex);
        },
        onTouchMove(event) {
            if (!this.isTouching || this.touchGesture !== 'select') {
                return;
            }
            const touch = event.touches[0];
            if (!touch) return;
            this.touchClientX = touch.clientX;
            event.preventDefault();
            const dx = Math.abs(touch.clientX - this.touchStartX);
            const dy = Math.abs(touch.clientY - this.touchStartY);
            if (dx > TOUCH_MOVE_PX || dy > TOUCH_MOVE_PX) {
                this.touchDragged = true;
            }
            const index = this.indexFromTouch(event);
            if (index != null) {
                this.endIndex = index;
                if (index !== this.startIndex) {
                    this.touchDragged = true;
                }
            }
            this.updateTouchAutoScroll();
        },
        onTouchEnd() {
            this.stopTouchAutoScroll();

            if (this.touchGesture === 'select') {
                if (!this.touchDragged && this.startIndex === this.endIndex) {
                    this.selecting = false;
                    this.startIndex = null;
                    this.endIndex = null;
                    this.handleTouchTap(this.touchStartIndex);
                } else {
                    this.touchAnchorIndex = null;
                    this.finishSelection();
                }
            }

            this.resetTouchGesture();
        },
        onTouchCancel() {
            this.stopTouchAutoScroll();
            if (this.selecting) {
                this.selecting = false;
                this.startIndex = null;
                this.endIndex = null;
            }
            this.resetTouchGesture();
        },
        handleTouchTap(index) {
            if (index == null) return;
            if (this.touchAnchorIndex == null) {
                this.touchAnchorIndex = index;
                return;
            }
            if (this.touchAnchorIndex === index) {
                this.touchAnchorIndex = null;
                return;
            }
            this.startIndex = this.touchAnchorIndex;
            this.endIndex = index;
            this.touchAnchorIndex = null;
            this.checkSelection();
        },
        resetTouchGesture() {
            this.touchGesture = null;
            this.touchStartIndex = null;
            this.touchDragged = false;
            this.isTouching = false;
            this.scrollHintActive = false;
            setTimeout(() => {
                this.ignoreMouse = false;
            }, 400);
        },
        updateTouchAutoScroll() {
            const field = this.$refs.chainField;
            if (!field || this.touchGesture !== 'select') {
                this.stopTouchAutoScroll();
                return;
            }
            const rect = field.getBoundingClientRect();
            const nearEdge = this.touchClientX <= rect.left + TOUCH_SCROLL_EDGE_PX
                || this.touchClientX >= rect.right - TOUCH_SCROLL_EDGE_PX;
            if (!nearEdge) {
                this.stopTouchAutoScroll();
                return;
            }
            if (this.touchScrollTimer) return;
            this.touchScrollTimer = setInterval(() => {
                this.scrollChainTowardFinger();
            }, 16);
        },
        scrollChainTowardFinger() {
            const field = this.$refs.chainField;
            if (!field || this.touchGesture !== 'select') {
                this.stopTouchAutoScroll();
                return;
            }
            const rect = field.getBoundingClientRect();
            if (this.touchClientX >= rect.right - TOUCH_SCROLL_EDGE_PX) {
                field.scrollLeft += TOUCH_SCROLL_STEP_PX;
            } else if (this.touchClientX <= rect.left + TOUCH_SCROLL_EDGE_PX) {
                field.scrollLeft -= TOUCH_SCROLL_STEP_PX;
            } else {
                this.stopTouchAutoScroll();
                return;
            }
            const index = this.indexFromPoint(this.touchClientX, rect.top + rect.height / 2);
            if (index != null) {
                this.endIndex = index;
                this.touchDragged = true;
            }
        },
        stopTouchAutoScroll() {
            if (this.touchScrollTimer) {
                clearInterval(this.touchScrollTimer);
                this.touchScrollTimer = null;
            }
        },
        indexFromPoint(clientX, clientY) {
            const target = document.elementFromPoint(clientX, clientY);
            if (!target || !target.classList.contains('cell')) return null;
            const index = Number(target.dataset.index);
            return Number.isInteger(index) ? index : null;
        },
        indexFromTouch(event) {
            const touch = event.touches[0] || event.changedTouches[0];
            if (!touch) return null;
            return this.indexFromPoint(touch.clientX, touch.clientY);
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
                this.touchAnchorIndex = null;
                this.highlightedFoundWord = null;
                if (this.highlightTimer) {
                    clearTimeout(this.highlightTimer);
                    this.highlightTimer = null;
                }
                this.$nextTick(() => this.updateScrollHints());
            } else {
                console.error('FillWordChain data is not available or has incorrect structure');
            }
        }
    },
    beforeUnmount() {
        if (this.highlightTimer) {
            clearTimeout(this.highlightTimer);
        }
        this.stopTouchAutoScroll();
        this.unbindTouchListeners();
        if (this._onResize) {
            window.removeEventListener('resize', this._onResize);
        }
    }
};
</script>

<style scoped>
.chain-shell {
    position: relative;
}

.chain-field {
    width: 100%;
    user-select: none;
    overflow-x: auto;
    touch-action: pan-x pan-y;
    -webkit-overflow-scrolling: touch;
    box-sizing: border-box;
    padding: 0.875rem 0.85rem 3.5rem;
    background: #f4f6f7;
    border: 1px solid #dee2e6;
    scrollbar-width: thin;
}

.chain-shell.is-scrollable .chain-field {
    padding-left: 1.9rem;
    padding-right: 1.9rem;
}

.chain-row {
    display: flex;
    flex-wrap: nowrap;
    width: max-content;
}

.chain-fade {
    position: absolute;
    top: 1px;
    bottom: 1px;
    width: 2rem;
    z-index: 2;
    pointer-events: none;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #343a40;
    font-size: 1.05rem;
}

.chain-fade-left {
    left: 1px;
    background: linear-gradient(to right, #f4f6f7 55%, rgba(244, 246, 247, 0));
}

.chain-fade-right {
    right: 1px;
    background: linear-gradient(to left, #f4f6f7 55%, rgba(244, 246, 247, 0));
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
    touch-action: none;
}

.cell.hover {
    background-color: #abebff;
}

.cell.selecting {
    background-color: #d4edda;
}

.cell.anchor {
    background-color: #abebff;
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
