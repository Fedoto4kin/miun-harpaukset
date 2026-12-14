from .contracts import ExerciseSchema


class CanvasDrawingExercise(ExerciseSchema):
    @property
    def schema(self):
        """
        Schema for freehand drawing on image backgrounds (e.g. clock faces).
        """
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "items": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "image": {"type": "string"},
                            "caption": {"type": "string"},
                        },
                        "required": ["image", "caption"],
                    },
                    "minItems": 1,
                }
            },
            "required": ["items"],
        }

    def fill_default(self):
        """
        Returns the default data for the Canvas Drawing exercise.
        """
        return {
            "items": [
                {
                    "image": "/media/uploads/2026/12/14/resized_01_4.png",
                    "caption": "puoliyhekšän",
                }
            ]
        }
