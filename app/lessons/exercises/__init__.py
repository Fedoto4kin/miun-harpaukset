# exercises/__init__.py
from .canvas_drawing_exercise import CanvasDrawingExercise
from .contracts import ExerciseSchema
from .crossword_exercise import CrosswordExercise
from .fill_blank_dict_exercise import FillBlankDictExercise
from .fill_blank_exercise import FillBlankExercise
from .fill_blank_table_exercise import FillBlankTableExercise
from .fill_blank_table_slots_exercise import FillBlankTableSlotsExercise
from .fill_blank_text_exercise import FillBlankTextExercise
from .fill_from_letters_exercise import FillFromLettersExercise
from .fill_gap_with_choice_exercise import FillGapWithChoiceExercise
from .fill_text_slots_exercise import FillTextSlotsExercise
from .fill_word_chain_exercise import FillWordChainExercise
from .fill_word_exercise import FillWordExercise
from .find_error_hint_exercise import FindErrorHintExercise
from .interactive_hint_exercise import InteractiveHintExercise
from .match_pair_exercise import MatchPairExercise
from .match_pair_multiple_exercise import MatchPairMultipleExercise
from .match_pair_slots_exercise import MatchPairSlotsExercise
from .sentence_assembly_prefilled_exercise import SentenceAssemblyPrefilledExercise
from .sentence_assembly_simple_exercise import SentenceAssemblySimpleExercise
from .sort_buckets_exercise import SortBucketsExercise
from .syllable_assembly_exercise import SyllableAssemblyExercise

__all__ = [
    "CanvasDrawingExercise",
    "CrosswordExercise",
    "ExerciseSchema",
    "FillBlankDictExercise",
    "FillBlankExercise",
    "FillBlankTableExercise",
    "FillBlankTableSlotsExercise",
    "FillBlankTextExercise",
    "FillFromLettersExercise",
    "FillGapWithChoiceExercise",
    "FillTextSlotsExercise",
    "FillWordChainExercise",
    "FillWordExercise",
    "FindErrorHintExercise",
    "InteractiveHintExercise",
    "MatchPairExercise",
    "MatchPairMultipleExercise",
    "MatchPairSlotsExercise",
    "SentenceAssemblyPrefilledExercise",
    "SentenceAssemblySimpleExercise",
    "SortBucketsExercise",
    "SyllableAssemblyExercise",
]
