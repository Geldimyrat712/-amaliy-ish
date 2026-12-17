from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Order, OrderItem


@receiver([post_save, post_delete], sender=OrderItem)
def update_order_total(sender, instance, **kwargs):
    """Buyurtma elementi o'zgarganda umumiy summani avtomatik qayta hisoblaydi."""
    try:
        instance.order.recalc_total()
    except Order.DoesNotExist:
        pass
