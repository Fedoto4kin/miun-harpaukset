from .contracts import ExerciseSchema


class CrosswordExercise(ExerciseSchema):
    @property
    def schema(self):
        """
        Classic crossword: field geometry + numbered entries with image/text clues.

        field[] — equal-length rows; '#' block, '.' empty white cell.
        entries[] — id (clue number), row/col 0-based start, direction
        across|down, answer (ʼ canon), clue {type:image|text, ...}.
        numbered=false — no digits; hints[] are unbound picture/text clues;
        playable entries may omit clue.
        """
        clue_image = {
            "type": "object",
            "properties": {
                "type": {"type": "string", "const": "image"},
                "src": {"type": "string", "minLength": 1},
                "alt": {"type": "string"},
            },
            "required": ["type", "src"],
            "additionalProperties": False,
        }
        clue_text = {
            "type": "object",
            "properties": {
                "type": {"type": "string", "const": "text"},
                "text": {"type": "string", "minLength": 1},
            },
            "required": ["type", "text"],
            "additionalProperties": False,
        }
        clue = {"oneOf": [clue_image, clue_text]}
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "numbered": {"type": "boolean"},
                "hints": {
                    "type": "array",
                    "items": clue,
                },
                "field": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "string",
                        "minLength": 1,
                        "pattern": r"^[.#]+$",
                    },
                },
                "entries": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "integer", "minimum": 1},
                            "row": {"type": "integer", "minimum": 0},
                            "col": {"type": "integer", "minimum": 0},
                            "direction": {
                                "type": "string",
                                "enum": ["across", "down"],
                            },
                            "answer": {"type": "string", "minLength": 1},
                            "clue": clue,
                            "prefilled": {"type": "boolean"},
                        },
                        "required": [
                            "id",
                            "row",
                            "col",
                            "direction",
                            "answer",
                        ],
                        "additionalProperties": False,
                    },
                },
                "afterWord": {"type": "string"},
            },
            "required": ["field", "entries"],
            "additionalProperties": False,
            "if": {
                "not": {
                    "properties": {"numbered": {"const": False}},
                    "required": ["numbered"],
                }
            },
            "then": {
                "properties": {
                    "entries": {
                        "items": {"required": ["clue"]},
                    }
                }
            },
        }

    def fill_default(self):
        return {
            "field": [
                ".....",
                ".#.#.",
                ".....",
                ".#.#.",
                ".....",
            ],
            "entries": [
                {
                    "id": 1,
                    "row": 0,
                    "col": 0,
                    "direction": "across",
                    "answer": "kala",
                    "clue": {"type": "text", "text": "Uiččou veješšä"},
                },
                {
                    "id": 2,
                    "row": 0,
                    "col": 0,
                    "direction": "down",
                    "answer": "kana",
                    "clue": {
                        "type": "image",
                        "src": "/media/uploads/example.png",
                        "alt": "2",
                    },
                },
            ],
        }
