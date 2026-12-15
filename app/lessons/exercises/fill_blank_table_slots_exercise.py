from .contracts import ExerciseSchema


class FillBlankTableSlotsExercise(ExerciseSchema):
    """
    Hybrid: FillBlankTable typed blanks + FillTextSlots-style parking slots
    with a reusable word bank.

    Cell markers:
    - [*n:-] — parking slot (click + chip); check = non-empty only (any word OK)
    - [n*:ANSWERS{PREFILLED}] — typed blank; checked against ANSWERS
    - {TEXT} — read-only span

    ``variants`` — reusable chip bank (click fills the selected slot; chips are
    never consumed, so the same word can fill several slots).
    """

    @property
    def schema(self):
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "description": (
                "Table with typed fill-in blanks and MatchPair-style parking slots "
                "filled from a reusable word bank. Key checks [n*:…] against answers; "
                "[*n:-] slots only require non-empty. Chips are not consumed."
            ),
            "properties": {
                "rows": {
                    "type": "integer",
                    "description": "Number of rows in the table",
                },
                "cols": {
                    "type": "integer",
                    "description": "Number of columns in the table",
                },
                "class": {
                    "oneOf": [
                        {"type": "string"},
                        {"type": "array", "items": {"type": "string"}},
                    ],
                    "description": "CSS classes for the table",
                },
                "table": {
                    "type": "array",
                    "description": "Array of rows; each row is an array of cells",
                    "items": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "class": {
                                    "type": "array",
                                    "items": {"type": "string"},
                                },
                                "content": {"type": "string"},
                                "colspan": {"type": "integer"},
                                "rowspan": {"type": "integer"},
                            },
                            "required": ["content"],
                        },
                    },
                    "minItems": 1,
                },
                "variants": {
                    "type": "array",
                    "description": (
                        "Reusable chip bank for parking slots [*n:-] "
                        "(not one-shot consume like FillTextSlots)"
                    ),
                    "items": {"type": "string"},
                    "minItems": 1,
                },
                "afterWord": {
                    "type": "string",
                    "description": "Optional HTML between the table and the bank",
                },
            },
            "required": ["rows", "cols", "table", "variants"],
        }

    def fill_default(self):
        return {
            "cols": 4,
            "rows": 3,
            "class": ["table-bordered", "text-center", "align-middle"],
            "table": [
                [
                    {
                        "class": ["table-info", "text-center"],
                        "content": "<strong>Ken?</strong>",
                    },
                    {
                        "class": ["table-info", "text-center"],
                        "content": "<strong>eläy</strong>",
                    },
                    {
                        "class": ["table-info", "text-center"],
                        "content": "<strong>tulou</strong>",
                    },
                    {
                        "class": ["table-info", "text-center"],
                        "content": "<strong>mänöy</strong>",
                    },
                ],
                [
                    {"content": "[*8:-]"},
                    {"content": "[6*:muašša{mua}]"},
                    {"content": "[6*:muašta{mua}]"},
                    {"content": "[4*:muah{mua}]"},
                ],
                [
                    {"content": "[*8:-]"},
                    {"content": "[7*:mečäššä{meččä}]"},
                    {"content": "[7*:mečäštä{meččä}]"},
                    {"content": "[6*:meččäh{meččä}]"},
                ],
            ],
            "variants": ["kondie", "čiili", "lindu"],
        }
