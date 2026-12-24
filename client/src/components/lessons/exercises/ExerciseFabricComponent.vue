<template>
  <component :is="getComponent(exercise.exercise_type)" :data="exercise.data" :hasCheck="exercise.has_answers_check"
    v-if="getComponent(exercise.exercise_type)" />
</template>

<script>
import FillBlankExercise from './variants/FillBlankExerciseComponent.vue';
import SyllableAssemblyExercise from './variants/SyllableAssemblyExerciseComponent.vue';
import FillBlankTextExercise from './variants/FillBlankTextExerciseComponent.vue';
import SentenceAssemblyExercise from './variants/SentenceAssemblyExerciseComponent.vue';
import SentenceAssemblyPrefilledExercise from './variants/SentenceAssemblyPrefilledComponent.vue';
import MatchPairExercise from './variants/MatchPairExerciseComponent.vue';
import FillBlankTableExercise from './variants/FillBlankTableExerciseComponent.vue';
import FillBlankTableSlotsExercise from './variants/FillBlankTableSlotsExerciseComponent.vue';
import FillGapWithChoiceExercise from './variants/FillGapWithChoiceExerciseComponent.vue';
import FillTextSlotsExercise from './variants/FillTextSlotsExerciseComponent.vue';
import MatchPairSentenceSlotExercise from './variants/MatchPairSentenceSlotExerciseComponent.vue';
import FillWordExercise from './variants/FillWordExerciseComponent.vue';
import FillWordChainExercise from './variants/FillWordChainExerciseComponent.vue';
import FillBlankDictExercise from './variants/FillBlankDictExerciseComponent.vue';
import FillFromLettersExercise from './variants/FillFromLettersExerciseComponent.vue';
import MatchPairMultiplyExercise from './variants/MatchPairMultiplyExerciseComponent.vue';
import InteractiveHintExercise from'./variants/InteractiveHintExerciseComponent.vue';
import CanvasDrawingExercise from './variants/CanvasDrawingExerciseComponent.vue';
import FindErrorHintExercise from './variants/FindErrorHintExerciseComponent.vue';
import SortBucketsExercise from './variants/SortBucketsExerciseComponent.vue';
import CrosswordExercise from './variants/CrosswordExerciseComponent.vue';

export default {
  name: 'ExerciseFactory',
  props: {
    exercise: {
      type: Object,
      required: true,
    },
  },
  methods: {
    getComponent(type) {
      switch (type) {
        case 'InteractiveHint':
          return InteractiveHintExercise;
        case 'FillBlank':
          return FillBlankExercise;
        case 'SyllableAssembly':
          return SyllableAssemblyExercise;
        case 'FillBlankText':
          return FillBlankTextExercise;
        case 'SentenceAssembly':
          return SentenceAssemblyExercise;
        case 'SentenceAssemblyPrefilled':
          return SentenceAssemblyPrefilledExercise;
        case 'MatchPair':
          return MatchPairExercise;
        case 'MatchPairMultiple':
          return MatchPairMultiplyExercise;
        case 'FillBlankTable':
          return FillBlankTableExercise;
        case 'FillBlankTableSlots':
          return FillBlankTableSlotsExercise;
        case 'MatchPairSentenceSlot':
          return MatchPairSentenceSlotExercise;
        case 'FillGapWithChoice':
          return FillGapWithChoiceExercise;
        case 'FillTextSlots':
          return FillTextSlotsExercise;
        case 'FillWord':
          return FillWordExercise;
        case 'FillWordChain':
          return FillWordChainExercise;
        case 'FillBlankDict':
          return FillBlankDictExercise;
        case 'FillFromLetters':
          return FillFromLettersExercise;
        case 'CanvasDrawing':
          return CanvasDrawingExercise;
        case 'FindErrorHint':
          return FindErrorHintExercise;
        case 'SortBuckets':
          return SortBucketsExercise;
        case 'Crossword':
          return CrosswordExercise;
        default:
          return null;
      }
    },
  },
};
</script>
