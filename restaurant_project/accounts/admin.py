from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (("Qo'shimcha ma'lumotlar", {"fields": ("phone", "address")}),)
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        ("Shaxsiy ma'lumotlar", {"fields": ("first_name", "last_name", "email", "phone", "address")}),
    )
    list_display = ("username", "get_full_name", "email", "phone", "is_staff", "is_active", "date_joined")
    list_filter = ("is_staff", "is_superuser", "is_active", "date_joined")
    search_fields = ("username", "first_name", "last_name", "email", "phone")
    ordering = ("-date_joined",)
