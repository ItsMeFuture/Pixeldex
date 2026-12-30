from typing import TYPE_CHECKING, Any

from django.contrib import admin
from django.forms import Textarea
from django.utils.safestring import mark_safe

from ..models import Exclusive

if TYPE_CHECKING:
    from django.db.models import Field
    from django.http import HttpRequest


@admin.register(Exclusive)
class ExclusiveAdmin(admin.ModelAdmin):
    save_on_top = True
    fieldsets = [
        (
            None,
            {
                "fields": [
                    "name",
                    "enabled",
                    "catch_phrase",
                    "rarity",
                    "emoji",
                    "background",
                    "credits",
                ],
            },
        ),
        (
            "Layers",
            {
                "fields": ["layer_under", "layer_over"],
                "description": "Optional overlay images. 'Layer under' appears between the "
                "background and text. 'Layer over' appears on top of everything.",
            },
        ),
        (
            "Advanced",
            {
                "fields": ["tradeable", "hidden"],
                "classes": ["collapse"],
            },
        ),
    ]

    list_display = ["name", "pk", "emoji_display", "rarity", "enabled", "hidden"]
    list_editable = ["enabled", "hidden", "rarity"]
    list_filter = ["enabled", "hidden", "tradeable"]

    search_fields = ["name", "catch_phrase", "pk"]

    @admin.display(description="Emoji")
    def emoji_display(self, obj: Exclusive):
        return (
            mark_safe(
                f'<img src="https://cdn.discordapp.com/emojis/{obj.emoji}.png?size=40" '
                f'title="ID: {obj.emoji}" />'
            )
            if obj.emoji and obj.emoji.isdigit()
            else obj.emoji
        )

    def formfield_for_dbfield(
        self, db_field: "Field[Any, Any]", request: "HttpRequest | None", **kwargs: Any
    ) -> "Field[Any, Any] | None":
        if db_field.name == "catch_phrase":
            kwargs["widget"] = Textarea()
        return super().formfield_for_dbfield(db_field, request, **kwargs)  # type: ignore