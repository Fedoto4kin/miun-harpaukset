from .contracts import ExerciseSchema


class FillTextSlotsExercise(ExerciseSchema):
    @property
    def schema(self):
        """
        Continuous text with MatchPair-style slots filled from a shared word bank.

        Marker in text: [*n:ANSWERS] — n ≈ slot width, ANSWERS separated by '|'.
        Optional afterWord — HTML between the passage and the bank (e.g. source line).
        Optional reuseVariants — chips stay in the bank so the same word can fill
        several slots (default: one-shot consume).
        """
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "text": {
                    "type": "string",
                    "pattern": r"\[\*\d+:[^]]+\]",
                    "examples": [
                        "Nouzi kova [*6:tuuli]. Kekšimättä [*8:pimeni].",
                    ],
                },
                "variants": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 1,
                },
                "afterWord": {"type": "string"},
                "reuseVariants": {
                    "type": "boolean",
                    "description": (
                        "If true, chips stay in the bank and the same word "
                        "may fill several slots. Default false: one-shot consume."
                    ),
                },
            },
            "required": ["text", "variants"],
            "additionalProperties": False,
        }

    def fill_default(self):
        return {
            "text": "Nouzi kova [*6:tuuli]. Kekšimättä [*8:pimeni].",
            "variants": ["tuuli", "pimeni", "vihmuu"],
            "afterWord": (
                '<p style="text-align: right; margin-bottom: 0;">'
                '<em><span style="font-size:1em;">Armaš šana -kniigašta</span></em></p>'
            ),
        }
