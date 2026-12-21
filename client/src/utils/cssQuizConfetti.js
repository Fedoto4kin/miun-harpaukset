const GREEN = 'rgb(47, 158, 68)';
const QUIZ_SELECTOR = '.quiz-container, [class*="quiz-tf-"], [class*="quiz-mc-"]';

function quizRoots(root) {
  return [...root.querySelectorAll(QUIZ_SELECTOR)];
}

function labelFor(input) {
  if (input.closest('label')) {
    return input.closest('label');
  }
  if (!input.id) {
    return null;
  }
  return input.ownerDocument.querySelector(`label[for="${CSS.escape(input.id)}"]`);
}

export function isCssQuizSolved(quiz) {
  const radios = [...quiz.querySelectorAll('input[type="radio"]')];
  if (!radios.length) {
    return false;
  }

  const groups = new Map();
  for (const radio of radios) {
    if (!radio.name) {
      return false;
    }
    if (!groups.has(radio.name)) {
      groups.set(radio.name, []);
    }
    groups.get(radio.name).push(radio);
  }

  for (const group of groups.values()) {
    const checked = group.find((radio) => radio.checked);
    if (!checked) {
      return false;
    }
    const label = labelFor(checked);
    if (!label || getComputedStyle(label).color !== GREEN) {
      return false;
    }
  }

  return groups.size > 0;
}

export function bindCssQuizConfetti(root, onSolved) {
  const cleanups = [];

  for (const quiz of quizRoots(root)) {
    let solved = isCssQuizSolved(quiz);
    const handler = () => {
      requestAnimationFrame(() => {
        const nowSolved = isCssQuizSolved(quiz);
        if (nowSolved && !solved) {
          onSolved();
        }
        solved = nowSolved;
      });
    };
    quiz.addEventListener('change', handler);
    cleanups.push(() => quiz.removeEventListener('change', handler));
  }

  return () => {
    cleanups.forEach((cleanup) => cleanup());
  };
}
