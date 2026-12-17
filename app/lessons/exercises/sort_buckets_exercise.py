from .contracts import ExerciseSchema


class SortBucketsExercise(ExerciseSchema):
    @property
    def schema(self):
        """
        Sort word chips into labeled buckets (variable count per bucket).

        buckets[].id — stable key; label — UI title.
        items[].text — chip; items[].bucket — correct buckets[].id.
        Optional layout=menu: restaurant sheet; columns[] = bucket id groups
        (book two-pane); menuTitle — masthead.
        Without check, menu confetti when every bucket has ≥1 item and
        average items/bucket ≥ perBucketAvg (default 3); bank may stay
        non-empty (e.g. 4 in one section and 2 in another is fine).
        """
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "layout": {"type": "string", "enum": ["menu"]},
                "menuTitle": {"type": "string"},
                "perBucketAvg": {"type": "number", "minimum": 1},
                "columns": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "array",
                        "minItems": 1,
                        "items": {"type": "string", "minLength": 1},
                    },
                },
                "buckets": {
                    "type": "array",
                    "minItems": 2,
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string", "minLength": 1},
                            "label": {"type": "string", "minLength": 1},
                        },
                        "required": ["id", "label"],
                        "additionalProperties": False,
                    },
                },
                "items": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "properties": {
                            "text": {"type": "string", "minLength": 1},
                            "bucket": {"type": "string", "minLength": 1},
                        },
                        "required": ["text", "bucket"],
                        "additionalProperties": False,
                    },
                },
                "afterWord": {"type": "string"},
            },
            "required": ["buckets", "items"],
            "additionalProperties": False,
        }

    def fill_default(self):
        return {
            "buckets": [
                {"id": "kalat", "label": "Kalat"},
                {"id": "gribat", "label": "Gribat"},
                {"id": "marjat", "label": "Marjat"},
            ],
            "items": [
                {"text": "ahven", "bucket": "kalat"},
                {"text": "haugi", "bucket": "kalat"},
                {"text": "lisička", "bucket": "gribat"},
                {"text": "mussikka", "bucket": "marjat"},
            ],
        }
