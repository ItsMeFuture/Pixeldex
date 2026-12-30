from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("bd_models", "0015_exclusive")]

    operations = [
        migrations.AddField(
            model_name="exclusive",
            name="enabled",
            field=models.BooleanField(
                default=True,
                help_text="If unchecked, it no longer appears on randomly rolled catches",
            ),
        ),
    ]