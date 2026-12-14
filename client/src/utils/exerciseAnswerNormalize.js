/**
 * Нормализация ответа ученика для сравнения с ключом.
 * Мягкий знак / палаталиация не учитывается: alasʼtʼa ≈ alas't'a ≈ alasta.
 * Варианты как в lexicon.ortho: U+02BC ʼ, U+2019 ’, U+02B9 ʹ, ASCII '.
 */

const SOFT_SIGN_RE = /[\u02BC\u2019\u02B9']/g;

export function normalizeExerciseAnswer(text) {
  if (text == null) return '';
  return String(text).toLowerCase().replace(SOFT_SIGN_RE, '');
}

export function answersMatch(userAnswer, correctAnswers) {
  const normalizedUser = normalizeExerciseAnswer(userAnswer);
  return (correctAnswers || []).some(
    (ans) => normalizeExerciseAnswer(ans) === normalizedUser
  );
}
