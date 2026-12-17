from django.contrib import admin, messages

from menu.utils import format_money

from .models import Order, OrderItem, Payment


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ("dish", "dish_name", "price", "quantity", "line_total")
    readonly_fields = ("line_total",)

    @admin.display(description="Jami")
    def line_total(self, obj):
        return format_money(obj.subtotal) if obj.pk else "—"


class PaymentInline(admin.StackedInline):
    model = Payment
    extra = 0
    max_num = 1
    fields = ("method", "status", "amount", "paid_at")


def _set_status(status, label):
    def action(modeladmin, request, queryset):
        count = 0
        for order in queryset:  # save() chaqiriladi — to'lov holati ham yangilanadi
            order.status = status
            order.save()
            count += 1
        modeladmin.message_user(request, f"{count} ta buyurtma «{label}» holatiga o'tkazildi.", messages.SUCCESS)

    action.short_description = f"Holatni «{label}» ga o'zgartirish"
    action.__name__ = f"mark_{status}"
    return action


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("number", "customer_name", "phone", "status", "total_display", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "created_at")
    search_fields = ("number", "customer_name", "phone", "user__username")
    date_hierarchy = "created_at"
    readonly_fields = ("number", "total_display", "created_at", "updated_at")
    inlines = [OrderItemInline, PaymentInline]
    list_per_page = 25
    actions = [
        _set_status(Order.Status.ACCEPTED, "Qabul qilindi"),
        _set_status(Order.Status.PREPARING, "Tayyorlanmoqda"),
        _set_status(Order.Status.READY, "Tayyor"),
        _set_status(Order.Status.DELIVERED, "Yetkazib berildi"),
        _set_status(Order.Status.CANCELLED, "Bekor qilindi"),
    ]
    fieldsets = (
        ("Buyurtma", {"fields": ("number", "user", "status", "total_display", "created_at", "updated_at")}),
        ("Mijoz ma'lumotlari", {"fields": ("customer_name", "phone", "address", "note")}),
    )

    @admin.display(description="Umumiy summa", ordering="total")
    def total_display(self, obj):
        return format_money(obj.total)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("order", "method", "status", "amount", "paid_at")
    list_filter = ("method", "status")
    search_fields = ("order__number", "order__customer_name")
