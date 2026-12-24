from .contracts import ExerciseSchema


class FillWordChainExercise(ExerciseSchema):
    @property
    def schema(self):
        """
        Letter-chain word search: one string of letters, overlapping words allowed.

        Example:
        {
            "chain": "puužiivatta",
            "words": ["puu", "žiivatta"]
        }
        """
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "chain": {
                    "type": "string",
                    "minLength": 1,
                    "examples": ["puužiivatta"],
                },
                "words": {
                    "type": "array",
                    "items": {"type": "string", "minLength": 1},
                    "minItems": 1,
                    "examples": ["puu", "žiivatta"],
                },
            },
            "required": ["chain", "words"],
            "additionalProperties": False,
        }

    def fill_default(self):
        return {
            "chain": "puužiivatta",
            "words": ["puu", "žiivatta"],
        }
