from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("lexicon", "0036_alter_grammarform_category_kyzymys"),
    ]

    operations = [
        migrations.AddField(
            model_name="word",
            name="government",
            field=models.CharField(
                blank=True,
                default=None,
                help_text=(
                    "Case government from the printed glossary "
                    "(e.g., 'gen.', 'trans. / ill. / adess.')"
                ),
                max_length=64,
                null=True,
                verbose_name="Government",
            ),
        ),
    ]
