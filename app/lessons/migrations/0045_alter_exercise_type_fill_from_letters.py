from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("lessons", "0044_alter_exercise_type_fill_blank_dict"),
    ]

    operations = [
        migrations.AlterField(
            model_name="exercise",
            name="exercise_type",
            field=models.CharField(
                choices=[
                    ("InteractiveHint", "Interactive Hints"),
                    ("FillBlank", "Fill in the Blank Words"),
                    ("SyllableAssembly", "Syllable Assembly"),
                    ("FillBlankText", "Fill in the Blank Text"),
                    ("SentenceAssembly", "Sentence Assembly"),
                    ("SentenceAssemblyPrefilled", "Sentence Assembly with Prefill"),
                    ("MatchPair", "Match the Pair"),
                    ("MatchPairMultiple", "Match the Pair (Multiple)"),
                    ("FillBlankTable", "Fill in the Blank Table"),
                    (
                        "FillBlankTableSlots",
                        "Fill Blank Table with Slots (word bank)",
                    ),
                    (
                        "MatchPairSentenceSlot",
                        "Match the Pair with slots for sentantions",
                    ),
                    ("FillGapWithChoice", "Fill Gap with Choice"),
                    ("FillTextSlots", "Fill Text Slots (word bank)"),
                    ("FillWord", "Fillword Game"),
                    ("FillWordChain", "Fillword Chain"),
                    ("FillBlankDict", "Fill Blank Dict"),
                    ("FillFromLetters", "Fill From Letters"),
                    ("CanvasDrawing", "Canvas Drawing"),
                    ("FindErrorHint", "Find Errors (key hints)"),
                    ("SortBuckets", "Sort into Buckets"),
                    ("Crossword", "Crossword"),
                ],
                max_length=50,
            ),
        ),
    ]
