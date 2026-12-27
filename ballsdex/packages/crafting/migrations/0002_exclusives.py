import django.db.models.deletion
from django.db import migrations, models


def move_shiny(apps, schema_editor):
    Exclusive = apps.get_model("bd_models", "Exclusive")
    for model, old, new in (("craftingrecipe", "output_special", "output_exclusive"), ("craftingingredient", "special", "exclusive")):
        rows = apps.get_model("crafting", model).objects
        for exclusive in Exclusive.objects.filter(name__iexact="shiny"):
            rows.filter(**{f"{old}__name__iexact": "shiny"}).update(**{new: exclusive, old: None})


def restore_shiny(apps, schema_editor):
    Special = apps.get_model("bd_models", "Special")
    for model, old, new in (("craftingrecipe", "output_special", "output_exclusive"), ("craftingingredient", "special", "exclusive")):
        rows = apps.get_model("crafting", model).objects
        for row in rows.filter(**{f"{new}__isnull": False}):
            exclusive = getattr(row, new)
            if exclusive.name.lower() != "shiny" or getattr(row, f"{old}_id"):
                raise RuntimeError(f"Rollback refused: {model} {row.pk} can't be restored")
            special = Special.objects.filter(name__iexact="shiny").first()
            if special is None:
                special = Special.objects.create(
                    name=exclusive.name, rarity=exclusive.rarity, emoji=exclusive.emoji,
                    background=exclusive.background, catch_phrase=exclusive.catch_phrase,
                )
            rows.filter(pk=row.pk).update(**{old: special, new: None})
    # run deferred FK checks now, or Postgres refuses to drop the column afterwards
    schema_editor.execute("SET CONSTRAINTS ALL IMMEDIATE")


class Migration(migrations.Migration):
    dependencies = [("crafting", "0001_initial"), ("bd_models", "0015_exclusive")]

    operations = [
        migrations.AddField(
            model_name="craftingrecipe",
            name="output_exclusive",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="bd_models.exclusive"),
        ),
        migrations.AddField(
            model_name="craftingingredient",
            name="exclusive",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="bd_models.exclusive"),
        ),
        migrations.RunPython(move_shiny, restore_shiny),
    ]