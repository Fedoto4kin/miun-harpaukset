<template>
  <div>    
    <div class="lesson-content" v-if="html_content">
      <div class="content-container">
        <div class="table-responsive" v-html="html_content"></div>
        <div v-if="exercises && exercises.length > 0" class="exercise-container mt-2">
          <div
            v-for="(exercise, index) in exercises"
            :key="index"
            class="exercise-block"
          >
            <ExerciseFactory :exercise="exercise" />
          </div>
        </div>
        <GrammarCommentsComponent 
          v-if="grammar_comment"
          :comment="grammar_comment"
        />
      </div>
    </div>
    <div class="lesson-content" v-else>
      ...tulošša piäh
    </div>
  </div>
</template>

<script>
import ExerciseFactory from '@/components/lessons/exercises/ExerciseFabricComponent.vue';
import GrammarCommentsComponent from '@/components/lessons/GrammarCommentsComponent.vue';
import { confettiMixin } from '@/mixins/confettiMixin.js';
import { bindCssQuizConfetti } from '@/utils/cssQuizConfetti.js';

export default {
  name: 'ModuleContentComponent',
  mixins: [confettiMixin],
  components: {
    ExerciseFactory,
    GrammarCommentsComponent,
  },
  props: {
    html_content: String,
    speech: String,
    exercises: Array,
    grammar_comment: Object,
  },
  data() {
    return {
      unbindCssQuiz: null,
    };
  },
  watch: {
    html_content() {
      this.$nextTick(() => this.setupCssQuizConfetti());
    },
  },
  mounted() {
    this.setupCssQuizConfetti();
  },
  beforeUnmount() {
    this.teardownCssQuizConfetti();
  },
  methods: {
    setupCssQuizConfetti() {
      this.teardownCssQuizConfetti();
      const root = this.$el && this.$el.querySelector('.table-responsive');
      if (!root) {
        return;
      }
      this.unbindCssQuiz = bindCssQuizConfetti(root, () => this.launchConfetti());
    },
    teardownCssQuizConfetti() {
      if (this.unbindCssQuiz) {
        this.unbindCssQuiz();
        this.unbindCssQuiz = null;
      }
    },
  },
};
</script>

<style scoped>

/* No overflow here: it breaks position:sticky in exercises (FillTextSlots bank).
   Wide tables already scroll via Bootstrap .table-responsive on html_content. */
.lesson-content {
  overflow: visible;
}

.content-container {
  display: flex;
  flex-direction: column;
}

.exercise-container {
  width: 97%;
  max-width: 100%;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

@media (max-width: 600px) {
  .module-navigation button {
    font-size: 0.8rem;
  }
}
</style>