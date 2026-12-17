from django.contrib import admin

from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("dish", "user", "rating", "short_comment", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("dish__name", "user__username", "comment")
    autocomplete_fields = ()

    @admin.display(description="Izoh")
    def short_comment(self, obj):
        return (obj.comment[:60] + "…") if len(obj.comment) > 60 else obj.comment
