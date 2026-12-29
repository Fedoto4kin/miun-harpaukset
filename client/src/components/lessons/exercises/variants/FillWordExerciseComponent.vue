<template>
    <div>
        <!-- Контейнер для анимации слова -->
        <div v-if="animatedWord" class="animated-word" :style="animatedWordStyle">
            {{ animatedWord }}
        </div>
        <div id="scene" class="position-relative" @mouseleave="onMouseUp">
            <div class="row">
                <div class="col-12">&nbsp;</div>
            </div>
            <div class="row fillword-layout">
                <div class="col-12 col-md-8">
                    <div class="field" :style="fieldStyle">
                        <div v-for="(row, rowIndex) in scene" :key="rowIndex" class="field-row">
                            <div class="cell"
                                :class="{ active: cell.active, hover: isHovered(rowIndex, cellIndex), prefilled: cell.prefilled }"
                                :data-row="rowIndex" :data-cell="cellIndex" @mouseover="onMouseOver"
                                @mouseenter="onMouseEnter" @mouseleave="onMouseLeave" @mousedown="onMouseDown"
                                @mouseup="onMouseUp" @touchstart="onTouchStart" @touchmove="onTouchMove"
                                @touchend="onTouchEnd" v-for="(cell, cellIndex) in row" :key="cellIndex">
                                {{ cell.char }}
                            </div>
                        </div>
                    </div>
                </div>
                <div class="col-12 col-md-4">
                    <div class="found-words align-items-center d-flex gap-2">
                        <span class="found-word btn btn-outline-secondary btn-lg hover no-pointer"
                            v-for="(word, index) in found" :key="index">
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

export default {
    name: 'FillWord',
    mixins: [confettiMixin],
    props: {
        data: {
            type: Object,
            required: true,
            validator(value) {
                return value && Array.isArray(value.field) && Array.isArray(value.words);
            }
        }
    },
    data() {
        return {
            scene: [],
            words: [],
            prefilledWords: [],
            found: [],
            line: [],
            word: [],
            draw: false,
            hoveredCell: null,
            isTouching: false,
            animatedWord: null,
            lastCellCoords: { top: 0, left: 0 }
        };
    },
    computed: {
        foundCount() {
            return this.found.length;
        },
        fieldStyle() {
            const cols = this.scene[0] ? this.scene[0].length : 11;
            return { '--fillword-cols': String(cols) };
        },
        animatedWordStyle() {
            return {
                top: `${this.lastCellCoords.top}px`,
                left: `${this.lastCellCoords.left}px`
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
    methods: {
        // Обработка событий мыши
        onMouseEnter({ target }) {
            let row = +target.dataset.row;
            let cell = +target.dataset.cell;
            this.hoveredCell = { row, cell };
        },
        onMouseLeave() {
            this.hoveredCell = null;
        },
        onMouseDown({ target }) {
            if (target.classList.contains('prefilled')) return;

            this.draw = true;
            let row = +target.dataset.row;
            let cell = +target.dataset.cell;

            if (this.isActive(row, cell)) return;

            this.activate(row, cell);
            this.$forceUpdate();
        },
        onMouseUp() {
            this.draw = false;
            this.checkWord();
        },
        onMouseOver({ target }) {
            if (!this.draw || target.classList.contains('prefilled')) return;

            let row = +target.dataset.row;
            let cell = +target.dataset.cell;

            if (!this.isActive(row, cell) && this.lastCellLengthEqualOneCell(row, cell)) {
                this.activate(row, cell);
            } else if (this.isPrevCell(row, cell)) {
                this.deactivate(this.lastCell().row, this.lastCell().cell);
                this.removeLastMoveInTimeline();
            }

            this.$forceUpdate();
        },

        onTouchStart(event) {
            event.preventDefault();
            this.isTouching = true;

            const touch = event.touches[0];
            const target = document.elementFromPoint(touch.clientX, touch.clientY);

            if (target && target.classList.contains('cell')) {
                this.onMouseDown({ target });
            }
        },
        onTouchMove(event) {
            if (!this.isTouching) return;

            const touch = event.touches[0];
            const target = document.elementFromPoint(touch.clientX, touch.clientY);

            if (target && target.classList.contains('cell')) {
                this.onMouseOver({ target });
            }
        },
        onTouchEnd() {
            this.isTouching = false;
            this.onMouseUp();
        },

        // Общие методы
        isHovered(row, cell) {
            return this.hoveredCell && this.hoveredCell.row === row && this.hoveredCell.cell === cell;
        },
        isActive(row, cell) {
            return this.scene[row] && this.scene[row][cell] && this.scene[row][cell].active;
        },
        activate(row, cell) {
            if (this.scene[row] && this.scene[row][cell]) {
                this.scene[row][cell].active = true;
                this.addTimeline(row, cell);
                this.addChar(this.scene[row][cell].char);
            }
        },
        deactivate(row, cell) {
            if (this.scene[row] && this.scene[row][cell]) {
                this.scene[row][cell].active = false;
                this.removeLastChar();
            }
        },
        deactivateTimeline() {
            this.line.forEach(item => {
                if (this.scene[item.row] && this.scene[item.row][item.cell]) {
                    this.scene[item.row][item.cell].active = false;
                }
            });

            this.line = [];
        },
        addTimeline(row, cell) {
            this.line.push({ row, cell });
        },
        removeLastMoveInTimeline() {
            this.line.splice(this.line.length - 1, 1);
        },
        prevCell() {
            return this.line[this.line.length - 2];
        },
        lastCell() {
            return this.line[this.line.length - 1];
        },
        isPrevCell(row, cell) {
            if (!this.prevCell()) return false;

            return this.prevCell().row === row && this.prevCell().cell === cell;
        },
        lastCellLengthEqualOneCell(row, cell) {
            let lastRow = this.lastCell().row;
            let lastCell = this.lastCell().cell;

            return (
                ((lastRow === row - 1 || lastRow === row + 1) && lastCell === cell) ||
                ((lastCell === cell - 1 || lastCell === cell + 1) && lastRow === row)
            );
        },
        addChar(char) {
            this.word.push(char);
        },
        removeLastChar() {
            this.word.splice(this.word.length - 1, 1);
        },
        clearWord() {
            this.word = [];
        },
        checkWord() {
            let word = this.hasWord();

            if (word) {
                // Канон из списка words (с ʼ), не сырой join ячеек
                const foundWord = word;

                // Получаем последнюю ячейку
                const lastCell = this.lastCell();
                if (lastCell) {
                    const cellElement = document.querySelector(
                        `.cell[data-row="${lastCell.row}"][data-cell="${lastCell.cell}"]`
                    );

                    if (cellElement) {
                        const rect = cellElement.getBoundingClientRect();
                        this.lastCellCoords = {
                            top: rect.top + window.scrollY,
                            left: rect.left + window.scrollX
                        };
                    }
                }

                // Запуск анимации
                this.animateWord(foundWord);

                // Очистка выделения и слова
                this.line = [];
                this.clearWord();

                // После завершения анимации добавляем слово в список
                setTimeout(() => {
                    this.found.unshift(foundWord);
                    const foundNorm = normalizeExerciseAnswer(foundWord);
                    this.words = this.words.filter(
                        (w) => normalizeExerciseAnswer(w) !== foundNorm
                    );

                    if (this.isEndGame()) {
                        this.launchConfetti();
                    }
                }, 1000);
            } else {
                this.deactivateTimeline();
            }

            this.clearWord();
            this.$forceUpdate();
        },
        hasWord() {
            const selected = normalizeExerciseAnswer(this.word.join(''));
            return this.words.find(
                (word) => normalizeExerciseAnswer(word) === selected
            );
        },
        isEndGame() {
            return this.words.length === 0;
        },
        makeEmptyScene() {
            this.scene = [];
            for (let row = 0; row < 11; row++) {
                let line = [];

                for (let cell = 0; cell < 11; cell++) {
                    line.push({ char: null, active: false, prefilled: false });
                }

                this.scene.push(line);
            }
        },
        markPrefilledCells() {
            if (this.data.prefilledWords) {
                this.found = [];

                Object.entries(this.data.prefilledWords).forEach(([word, coordinates]) => {
                    if (!this.found.includes(word)) {
                        this.found.push(word);
                    }
                    coordinates.forEach(coord => {
                        const [x, y] = coord.split(':').map(Number);
                        const row = x - 1;
                        const cell = y - 1;

                        if (this.scene[row] && this.scene[row][cell]) {
                            this.scene[row][cell].active = true;
                            this.scene[row][cell].prefilled = true;
                        }
                    });
                });
            }
        },
        newGame() {
            if (this.data && this.data.words && this.data.field) {
                this.words = this.data.words;
                this.prefilledWords = this.data.prefilledWords || [];
                this.scene = this.data.field.map(row => row.split('').map(char => ({ char: char.toUpperCase(), active: false, prefilled: false })));

                this.markPrefilledCells();
            } else {
                console.error("Data is not available or has incorrect structure");
            }
        },
        animateWord(word) {
            this.animatedWord = word.toUpperCase();
            setTimeout(() => {
                this.animatedWord = null;
            }, 1500);
        }
    },
    created() {
        this.makeEmptyScene();
        if (this.data) {
            this.newGame();
        }
    }
};
</script>

<style scoped>
#scene {
    display: grid;
    gap: 0;
}

.container {
    display: flex;
    align-items: flex-start;
}

.field-row {
    display: grid;
    grid-template-columns: repeat(var(--fillword-cols, 11), 40px);
    padding-left: 1em;
    user-select: none;
}

.cell {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    border: 1px solid #000;
    text-align: center;
    font-size: 1.5em;
    cursor: pointer;
}

.cell.hover {
    background-color: #abebff;
}

.cell.active {
    background-color: #d4edda;
}

.cell.prefilled {
    background-color: #d3d3d3;
    pointer-events: none;
}

.no-pointer {
    pointer-events: none;
}

.found-words {
    display: flex;
    gap: 0.5rem;
    flex-wrap: wrap;
}

.field {
    position: relative;
}

@media (max-width: 767.98px) {
    .fillword-layout > [class*='col-'] {
        min-width: 0;
    }

    .field-row {
        grid-template-columns: repeat(var(--fillword-cols, 11), minmax(0, 1fr));
        padding-left: 0;
        width: min(100%, calc(var(--fillword-cols, 11) * 40px));
    }

    .cell {
        width: auto;
        height: auto;
        aspect-ratio: 1 / 1;
        font-size: min(1.5em, 5.2vw);
    }

    .found-words {
        margin-top: 1rem;
    }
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