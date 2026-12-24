from .contracts import ExerciseSchema

_CONTENT_POS = ["s.", "a.", "v.", "v. negat.", "pron.", "adv.", "num."]

_POS_PROPERTY = {
    "type": "array",
    "items": {"type": "string", "enum": _CONTENT_POS},
    "minItems": 1,
    "uniqueItems": True,
}


class FillBlankDictExercise(ExerciseSchema):
    @property
    def schema(self):
        """
        Free blanks checked against dictionary lemmas, not a fixed key.

        Columns layout (L25): first letters prefilled.
        Cards layout (L9.3): optional image + blank prefixes (empty = free field).
        Grid layout (L25 #13/#14): rows of cells; first letter + exact length.
        """
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "oneOf": [
                {
                    "type": "object",
                    "properties": {
                        "layout": {"type": "string", "enum": ["columns"]},
                        "pos": _POS_PROPERTY,
                        "columns": {
                            "type": "array",
                            "items": {"type": "string", "minLength": 1},
                            "minItems": 1,
                            "examples": ["KA", "RI"],
                        },
                    },
                    "required": ["columns"],
                    "additionalProperties": False,
                },
                {
                    "type": "object",
                    "properties": {
                        "layout": {"type": "string", "enum": ["cards"]},
                        "pos": _POS_PROPERTY,
                        "grid": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 4,
                        },
                        "cards": {
                            "type": "array",
                            "minItems": 1,
                            "items": {
                                "type": "object",
                                "properties": {
                                    "image": {"type": "string", "minLength": 1},
                                    "blanks": {
                                        "type": "array",
                                        "minItems": 1,
                                        "items": {"type": "string"},
                                    },
                                },
                                "required": ["blanks"],
                                "additionalProperties": False,
                            },
                        },
                    },
                    "required": ["layout", "cards"],
                    "additionalProperties": False,
                },
                {
                    "type": "object",
                    "properties": {
                        "layout": {"type": "string", "enum": ["grid"]},
                        "pos": _POS_PROPERTY,
                        "rows": {
                            "type": "array",
                            "minItems": 1,
                            "items": {
                                "type": "string",
                                "minLength": 2,
                                "pattern": r"^\S{2,}$",
                            },
                        },
                    },
                    "required": ["layout", "rows"],
                    "additionalProperties": False,
                },
            ],
        }

    def fill_default(self):
        return {
            "layout": "columns",
            "columns": ["KA", "RI"],
        }
