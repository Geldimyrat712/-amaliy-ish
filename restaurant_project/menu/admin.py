from django.contrib import admin
from django.utils.html import format_html

from .models import Category, Dish


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("icon", "name", "slug", "order", "dish_count")
    list_display_links = ("name",)
    list_editable = ("order",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Taomlar soni")
    def dish_count(self, obj):
        return obj.dishes.count()


@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ("preview", "name", "category", "price", "is_available", "is_featured", "created_at")
    list_display_links = ("preview", "name")
    list_editable = ("price", "is_available", "is_featured")
    list_filter = ("category", "is_available", "is_featured")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("preview_large",)
    list_per_page = 25
    fieldsets = (
        ("Asosiy ma'lumotlar", {"fields": ("name", "slug", "category", "description")}),
        ("Narx va holat", {"fields": ("price", "prep_time", "is_available", "is_featured")}),
        ("Rasm", {"fields": ("image", "preview_large")}),
    )

    @admin.display(description="Rasm")
    def preview(self, obj):
        return format_html(
            '<img src="{}" style="width:56px;height:42px;object-fit:cover;border-radius:6px">', obj.image_url
        )

    @admin.display(description="Ko'rinishi")
    def preview_large(self, obj):
        if not obj.pk:
            return "—"
        return format_html(
            '<img src="{}" style="max-width:280px;border-radius:10px">', obj.image_url
        )
