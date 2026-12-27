import django.db.models.deletion
from django.db import migrations, models

COPIED = ("name", "catch_phrase", "rarity", "emoji", "background", "tradeable",
          "credits", "layer_under", "layer_over")


def move_shiny(apps, schema_editor):
    Special = apps.get_model("bd_models", "Special")
    Exclusive = apps.get_model("bd_models", "Exclusive")
    BallInstance = apps.get_model("bd_models", "BallInstance")
    for special in Special.objects.filter(name__iexact="shiny"):
        exclusive = Exclusive.objects.create(
            hidden=special.hidden, **{f: getattr(special, f) for f in COPIED}
        )
        # _base_manager also covers soft-deleted instances
        moved = BallInstance._base_manager.filter(special=special).update(
            exclusive=exclusive, special=None
        )
        # Kept until shop/crafting references have moved; it can no longer spawn
        special.rarity = 0
        special.hidden = True
        special.save(update_fields=["rarity", "hidden"])
        print(f" Moved {moved} instances from special {special.name!r} to exclusives")


def restore_shiny(apps, schema_editor):
    """Rollback. Refuses to run if the old layout can't hold the current data."""
    Special = apps.get_model("bd_models", "Special")
    Exclusive = apps.get_model("bd_models", "Exclusive")
    BallInstance = apps.get_model("bd_models", "BallInstance")
    owned = BallInstance._base_manager.filter(exclusive__isnull=False)
    if owned.exclude(exclusive__name__iexact="shiny").exists():
        raise RuntimeError("Rollback refused: balls have non-Shiny exclusives")
    if owned.filter(special__isnull=False).exists():
        raise RuntimeError("Rollback refused: balls have both a special and Shiny")
    for exclusive in Exclusive.objects.filter(name__iexact="shiny"):
        special = Special.objects.filter(name__iexact=exclusive.name).first() or Special(
            **{f: getattr(exclusive, f) for f in COPIED}
        )
        special.rarity, special.hidden = exclusive.rarity, exclusive.hidden
        special.save()
        owned.filter(exclusive=exclusive).update(special=special, exclusive=None)
    # run deferred FK checks now, or Postgres refuses to drop the column afterwards
    schema_editor.execute("SET CONSTRAINTS ALL IMMEDIATE")


class Migration(migrations.Migration):
    dependencies = [("bd_models", "0014_guildconfig_shopadmin_command_synced")]

    operations = [
        migrations.CreateModel(
            name="Exclusive",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=64)),
                ("catch_phrase", models.CharField(blank=True, max_length=128, null=True)),
                ("rarity", models.FloatField(help_text="Value between 0 and 1, chance on each catch.")),
                ("emoji", models.CharField(blank=True, help_text="Unicode character or discord emoji ID", max_length=20, null=True)),
                ("background", models.ImageField(blank=True, help_text="1428x2000 PNG image", max_length=200, null=True, upload_to="")),
                ("tradeable", models.BooleanField(default=True)),
                ("hidden", models.BooleanField(default=False, help_text="Hides it from user commands")),
                ("credits", models.CharField(blank=True, max_length=64, null=True)),
                ("layer_under", models.ImageField(blank=True, max_length=200, null=True, upload_to="")),
                ("layer_over", models.ImageField(blank=True, max_length=200, null=True, upload_to="")),
            ],
            options={"db_table": "exclusive", "managed": True},
        ),
        migrations.AddField(
            model_name="ballinstance",
            name="exclusive",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, to="bd_models.exclusive"),
        ),
        migrations.RunPython(move_shiny, restore_shiny),
    ]