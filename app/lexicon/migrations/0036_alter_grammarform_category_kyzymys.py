# Generated manually for interrogative (-go) search-only category

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("lexicon", "0035_normalize_definition_lcase_yo"),
    ]

    operations = [
        migrations.AlterField(
            model_name="grammarform",
            name="category",
            field=models.CharField(
                choices=[
                    ("noun", "Nimišana"),
                    ("verb", "Aziešana"),
                    ("pron", "Nimenšijalline"),
                    ("diminutive", "Pieniskö"),
                    ("possessive", "Omistuš"),
                    ("comparative", "Komparativa"),
                    ("interrogative", "Kyžymyš"),
                ],
                default="noun",
                max_length=16,
            ),
        ),
    ]
