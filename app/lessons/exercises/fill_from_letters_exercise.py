from .contracts import ExerciseSchema


class FillFromLettersExercise(ExerciseSchema):
    @property
    def schema(self):
        """
        Build dictionary lemmas from a closed letter pool.

        Each word is checked against the stored lemma list. Letters may be
        reused across words; within one word each source letter is used at
        most as often as it appears in ``letters``.

        Example:
        {
            "letters": "PRUAZNIEKKAVUATTIET",
            "words": ["pruazniekka", "vuattiet", "a"],
            "target": 2
        }
        """
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "letters": {
                    "type": "string",
                    "minLength": 1,
                    "examples": ["PRUAZNIEKKAVUATTIET"],
                },
                "words": {
                    "type": "array",
                    "items": {"type": "string", "minLength": 1},
                    "minItems": 1,
                    "uniqueItems": True,
                    "examples": ["pruazniekka", "vuattiet", "a"],
                },
                "target": {
                    "type": "integer",
                    "minimum": 1,
                    "examples": [2],
                },
            },
            "required": ["letters", "words"],
            "additionalProperties": False,
        }

    def fill_default(self):
        return {
            "letters": "PRUAZNIEKKAVUATTIET",
            "words": ["pruazniekka", "vuattiet", "a"],
            "target": 2,
        }
