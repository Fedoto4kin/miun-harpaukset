from .contracts import ExerciseSchema


class MatchPairExercise(ExerciseSchema):
    @property
    def schema(self):
        """
        Schema for 'Match Pair' exercises.

        Explanation of the data format:
        - "title" (optional): Title of the exercise
        - "layout" (optional): "rows" — each pair on its own left-aligned row;
          desktop answer bank sits on the right, like FillTextSlots
        - "stack" (optional): true — the answer slot sits under the prompt
        - "word" / "pair" may contain newline characters to keep verse lines
        - The "questions" array contains objects with "pairs".
        - Each "pair" object includes a "pair" and its corresponding "word".
        - Optional "example": true — slot is prefilled with "pair", locked, and
          that answer is omitted from the bank (book-style worked example).
        """
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "layout": {"type": "string", "enum": ["rows"]},
                "stack": {"type": "boolean"},
                "questions": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "pairs": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "pair": {"type": "string"},
                                        "word": {"type": "string"},
                                        "example": {
                                            "type": "boolean",
                                            "description": (
                                                "If true, prefill and lock this "
                                                "pair as a worked example"
                                            ),
                                        },
                                    },
                                    "required": ["pair", "word"],
                                },
                            }
                        },
                        "required": ["pairs"],
                    },
                },
            },
            "required": ["questions"],
        }

    def fill_default(self):
        """
        Returns the default data for 'Match the Pair'
        """
        return {
            "title": "Antonimat",
            "questions": [
                {
                    "pairs": [
                        {"pair": "paha", "word": "hyvä"},
                        {"pair": "levie", "word": "kaida"},
                    ]
                }
            ],
        }
