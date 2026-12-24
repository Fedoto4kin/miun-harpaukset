from django.test import SimpleTestCase
from jsonschema.exceptions import ValidationError

from lessons.exercises.crossword_exercise import CrosswordExercise
from lessons.exercises.fill_blank_dict_exercise import FillBlankDictExercise
from lessons.exercises.fill_from_letters_exercise import FillFromLettersExercise
from lessons.models.exercise import Exercise, ExerciseType


class ExerciseSchemaTests(SimpleTestCase):
    def test_every_exercise_type_has_schema(self):
        for exercise_type in ExerciseType:
            exercise = Exercise(exercise_type=exercise_type.value)
            schema = exercise.get_exercise_schema_instance()
            self.assertIsNotNone(
                schema,
                msg=f"No schema mapped for {exercise_type.value}",
            )

    def test_fill_default_passes_schema_validation(self):
        for exercise_type in ExerciseType:
            exercise = Exercise(exercise_type=exercise_type.value)
            schema = exercise.get_exercise_schema_instance()
            default_data = schema.fill_default()
            try:
                schema.validate(default_data)
            except ValidationError as exc:
                self.fail(
                    f"{exercise_type.value} fill_default() failed schema validation: {exc}"
                )

    def test_unknown_type_has_no_schema(self):
        exercise = Exercise(exercise_type="NotARealType")
        self.assertIsNone(exercise.get_exercise_schema_instance())
        self.assertEqual(exercise.get_default_data(), {})

    def test_fill_blank_dict_accepts_columns_and_cards(self):
        schema = FillBlankDictExercise()
        schema.validate({"columns": ["KARIELAZET", "RISTIKANŽAT"]})
        schema.validate(
            {
                "layout": "cards",
                "pos": ["a."],
                "grid": 2,
                "cards": [
                    {
                        "image": "/media/uploads/2025/12/07/05_01.png",
                        "blanks": ["", ""],
                    }
                ],
            }
        )
        with self.assertRaises(ValidationError):
            schema.validate({"cards": [{"blanks": [""]}]})
        with self.assertRaises(ValidationError):
            schema.validate({"columns": ["KA"], "cards": [{"blanks": [""]}]})

    def test_fill_blank_dict_accepts_grid_rows(self):
        schema = FillBlankDictExercise()
        schema.validate(
            {
                "layout": "grid",
                "rows": ["K.", "K..", "K........."],
            }
        )
        with self.assertRaises(ValidationError):
            schema.validate({"layout": "grid"})
        with self.assertRaises(ValidationError):
            schema.validate({"layout": "grid", "rows": ["K"]})
        with self.assertRaises(ValidationError):
            schema.validate({"rows": ["K.", "K.."]})

    def test_fill_from_letters_accepts_letters_and_words(self):
        schema = FillFromLettersExercise()
        schema.validate(
            {
                "letters": "PRUAZNIEKKAVUATTIET",
                "words": ["pruazniekka", "vuattiet", "a"],
                "target": 2,
            }
        )
        with self.assertRaises(ValidationError):
            schema.validate(
                {
                    "letters": "PRUAZNIEKKAVUATTIET",
                    "words": ["pruazniekka"],
                    "target": 0,
                }
            )
        with self.assertRaises(ValidationError):
            schema.validate({"letters": "PRUAZNIEKKAVUATTIET"})
        with self.assertRaises(ValidationError):
            schema.validate({"words": ["pruazniekka"]})
        with self.assertRaises(ValidationError):
            schema.validate(
                {
                    "letters": "PRUAZNIEKKAVUATTIET",
                    "words": ["pruazniekka", "pruazniekka"],
                }
            )

    def test_crossword_numbered_requires_clue(self):
        schema = CrosswordExercise()
        schema.validate(schema.fill_default())
        with self.assertRaises(ValidationError):
            schema.validate(
                {
                    "field": ["..."],
                    "entries": [
                        {
                            "id": 1,
                            "row": 0,
                            "col": 0,
                            "direction": "across",
                            "answer": "vyö",
                        }
                    ],
                }
            )

    def test_crossword_unnumbered_accepts_hints_without_entry_clues(self):
        schema = CrosswordExercise()
        schema.validate(
            {
                "numbered": False,
                "hints": [
                    {
                        "type": "image",
                        "src": "/media/uploads/2026/12/16/l18_02_13.png",
                        "alt": "vyö",
                    }
                ],
                "field": ["#####...#", "........"],
                "entries": [
                    {
                        "id": 1,
                        "row": 0,
                        "col": 5,
                        "direction": "across",
                        "answer": "vyö",
                    },
                    {
                        "id": 9,
                        "row": 0,
                        "col": 5,
                        "direction": "down",
                        "answer": "vuattiet",
                        "prefilled": True,
                    },
                ],
            }
        )
