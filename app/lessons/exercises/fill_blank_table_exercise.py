import json

from .contracts import ExerciseSchema


class FillBlankTableExercise(ExerciseSchema):
    @property
    def schema(self):
        return {
            "$schema": "http://json-schema.org/draft-07/schema#",
            "type": "object",
            "description": """
                Schema for 'Fill in the blank' exercises.
    
            Explanation of the "table" format:
            - "rows": number of rows in the table.
            - "cols": number of columns in the table.
            - "class": (optional) CSS classes for the table.
            - "table": represents the content of the table as an array of rows, where each row is an array of cells.
            - "tables": (optional) array of {rows, cols, class?, table} — several tables in one exercise;
              if set, top-level "table"/"rows"/"cols" are ignored.
            - "cycle": (optional) radial place selector (radios around person images). When set,
              "tables" is required; each place.table is a 0-based index into "tables".
              UI shows one table at a time; check validates the active table only.
              Shape: { people: [{ id, name, image?, defaultPlace?, places: [{ id, label, angle, table }] }] }.
            - Each cell is an object with the following properties:
                - "class": (optional) an array of CSS classes for the cell.
                - "content": the content of the cell, which may include patterns like [n*:ANSWERS{PREFILLED}] or {TEXT}.
            - The patterns used in the "content":
                - Allow html tags
                - [n*:ANSWERS{PREFILLED}] is used to indicate fill-in-the-blank content, where:
                    - n* - represents the placeholder for the missing part.
                    - ANSWERS - possible answers separated by the '|' symbol.
                    - {PREFILLED} - (optional) a prefilled value for the blank.
                - {TEXT} is used to indicate span content where:
                    - TEXT - represents text that will be displayed inside a span element with a specific class.
                    """,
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
                    "description": "Array of rows in the table",
                    "items": {
                        "type": "array",
                        "description": "Array of cells in a row",
                        "items": {
                            "type": "object",
                            "properties": {
                                "class": {
                                    "type": "array",
                                    "description": "CSS classes for the cell",
                                    "items": {"type": "string"},
                                },
                                "content": {
                                    "type": "string",
                                    "description": "Content of the cell, may include fill-in-the-blank patterns with optional prefilled values",
                                },
                                "colspan": {"type": "integer"},
                                "rowspan": {"type": "integer"},
                            },
                            "required": ["content"],
                        },
                    },
                },
                "tables": {
                    "type": "array",
                    "description": "Several tables in one exercise (alternative to single table)",
                    "items": {
                        "type": "object",
                        "properties": {
                            "rows": {"type": "integer"},
                            "cols": {"type": "integer"},
                            "class": {
                                "oneOf": [
                                    {"type": "string"},
                                    {"type": "array", "items": {"type": "string"}},
                                ]
                            },
                            "table": {"type": "array"},
                        },
                        "required": ["table"],
                    },
                },
                "afterWord": {
                    "type": "string",
                    "description": "Optional HTML under the table (e.g. infinitive bank)",
                },
                "cycle": {
                    "type": "object",
                    "description": "Optional radial radios that switch visible tables",
                    "properties": {
                        "people": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "string"},
                                    "name": {"type": "string"},
                                    "image": {"type": "string"},
                                    "defaultPlace": {"type": "string"},
                                    "places": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "properties": {
                                                "id": {"type": "string"},
                                                "label": {"type": "string"},
                                                "angle": {
                                                    "oneOf": [
                                                        {"type": "string"},
                                                        {"type": "number"},
                                                    ]
                                                },
                                                "table": {"type": "integer"},
                                                "dx": {
                                                    "type": "number",
                                                    "description": "Screen-space nudge right (px)",
                                                },
                                                "dy": {
                                                    "type": "number",
                                                    "description": "Screen-space nudge down (px)",
                                                },
                                            },
                                            "required": [
                                                "id",
                                                "label",
                                                "angle",
                                                "table",
                                            ],
                                        },
                                    },
                                },
                                "required": ["id", "name", "places"],
                            },
                        }
                    },
                    "required": ["people"],
                },
            },
            "anyOf": [
                {"required": ["rows", "cols", "table"]},
                {"required": ["tables"]},
            ],
        }

    def fill_default(self):
        """
        Returns the default data for 'Fill in the Blank Table'
        """
        return {
            "cols": 2,
            "rows": 2,
            "class": "table-borderless",
            "table": [
                [
                    {"class": ["table-info", "fw-bold"], "content": "Yks. nom."},
                    {"class": ["table-info", "fw-bold"], "content": "Mon. nom."},
                ],
                [
                    {
                        "class": [
                            "table-warning",
                        ],
                        "content": "Yksi {lämmin alane}.",
                    },
                    {"content": "Äjän [10*:lämbimät alazet{lämmin alane}]."},
                ],
            ],
        }
