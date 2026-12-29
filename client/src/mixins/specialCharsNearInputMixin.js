const HIDE_DELAY_MS = 160;

function isTextInput(el) {
    if (!el || el.tagName !== 'INPUT') {
        return false;
    }
    const type = (el.getAttribute('type') || 'text').toLowerCase();
    return type === 'text' || type === 'search' || type === '';
}

export const specialCharsNearInputMixin = {
    data() {
        return {
            specialCharsAnchor: null,
        };
    },
    mounted() {
        this._onSpecialCharsFocusIn = (event) => this.handleSpecialCharsFocusIn(event);
        this._onSpecialCharsFocusOut = (event) => this.handleSpecialCharsFocusOut(event);
        this.bindSpecialCharsRoot();
    },
    updated() {
        this.bindSpecialCharsRoot();
    },
    beforeUnmount() {
        this.clearSpecialCharsHideTimer();
        this.unbindSpecialCharsRoot();
    },
    methods: {
        bindSpecialCharsRoot() {
            const el = this.$el;
            if (!el || !el.addEventListener) {
                this.unbindSpecialCharsRoot();
                return;
            }
            if (this._specialCharsRoot === el) {
                return;
            }
            this.unbindSpecialCharsRoot();
            this._specialCharsRoot = el;
            el.addEventListener('focusin', this._onSpecialCharsFocusIn);
            el.addEventListener('focusout', this._onSpecialCharsFocusOut);
        },
        unbindSpecialCharsRoot() {
            if (this._specialCharsRoot && this._specialCharsRoot.removeEventListener) {
                this._specialCharsRoot.removeEventListener('focusin', this._onSpecialCharsFocusIn);
                this._specialCharsRoot.removeEventListener('focusout', this._onSpecialCharsFocusOut);
            }
            this._specialCharsRoot = null;
        },
        handleSpecialCharsFocusIn(event) {
            const target = event.target;
            if (!isTextInput(target) || target.disabled) {
                return;
            }
            this.clearSpecialCharsHideTimer();
            this.specialCharsAnchor = target;
        },
        handleSpecialCharsFocusOut() {
            this.scheduleHideSpecialChars();
        },
        scheduleHideSpecialChars() {
            this.clearSpecialCharsHideTimer();
            this._specialCharsHideTimer = setTimeout(() => {
                this._specialCharsHideTimer = null;
                const root = this.$el;
                const active = document.activeElement;
                if (
                    root
                    && active
                    && root.contains(active)
                    && (isTextInput(active) || active.closest('.special-chars-near-input'))
                ) {
                    if (isTextInput(active)) {
                        this.specialCharsAnchor = active;
                    }
                    return;
                }
                this.specialCharsAnchor = null;
            }, HIDE_DELAY_MS);
        },
        clearSpecialCharsHideTimer() {
            if (this._specialCharsHideTimer) {
                clearTimeout(this._specialCharsHideTimer);
                this._specialCharsHideTimer = null;
            }
        },
        readSpecialCharInsert(char) {
            const input = this.specialCharsAnchor;
            if (!input || input.disabled || input.readOnly) {
                return null;
            }
            const current = input.value || '';
            const start = typeof input.selectionStart === 'number' ? input.selectionStart : current.length;
            const end = typeof input.selectionEnd === 'number' ? input.selectionEnd : start;
            return {
                input,
                value: `${current.slice(0, start)}${char}${current.slice(end)}`,
                caret: start + String(char).length,
            };
        },
        restoreSpecialCharCaret(input, caret) {
            this.$nextTick(() => {
                if (!input) {
                    return;
                }
                input.focus();
                if (typeof caret === 'number') {
                    input.selectionStart = input.selectionEnd = caret;
                }
                this.specialCharsAnchor = input;
            });
        },
    },
};
