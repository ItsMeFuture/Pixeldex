from django.contrib import admin

from ..models import Exclusive


@admin.register(Exclusive)
class ExclusiveAdmin(admin.ModelAdmin):
    save_on_top = True
    list_display = ["name", "pk", "emoji", "rarity", "hidden"]
    list_editable = ["rarity", "hidden"]
    search_fields = ["name"]