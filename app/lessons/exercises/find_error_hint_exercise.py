from .contracts import ExerciseSchema


class FindErrorHintExercise(ExerciseSchema):
    """Plain text with hidden error spots; key button reveals corrections as overlays."""

    @property
    def schema(self):
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "description": """
                Continuous text without input fields. Words listed in "errors" look like
                normal text until the key button is pressed; then a yellow overlay shows
                the correct form over each erroneous surface (find-the-mistakes tasks).
                has_answers_check should be false (no check button).
            """,
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Optional HTML title above the text",
                },
                "text": {
                    "type": "string",
                    "description": "Full exercise text including the erroneous word forms",
                },
                "errors": {
                    "type": "array",
                    "description": "Erroneous surfaces in reading order (first match each)",
                    "items": {
                        "type": "object",
                        "properties": {
                            "surface": {
                                "type": "string",
                                "description": "Exact erroneous spelling as in text",
                            },
                            "hint": {
                                "type": "string",
                                "description": "Correct form shown on key press",
                            },
                        },
                        "required": ["surface", "hint"],
                    },
                    "minItems": 1,
                },
            },
            "required": ["text", "errors"],
        }

    def fill_default(self):
        return {
            "text": (
                "Lapšet čurissah šukšiloilla gorašša. " "Muamo tuou einehet ogordašša."
            ),
            "errors": [
                {"surface": "gorašša", "hint": "goralda"},
                {"surface": "ogordašša", "hint": "ogordašta"},
            ],
        }
