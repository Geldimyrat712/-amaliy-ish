from decimal import Decimal, InvalidOperation

from django.utils.text import slugify


def format_money(value):
    """12500 -> "12 500 so'm"."""
    try:
        number = int(Decimal(value).quantize(Decimal("1")))
    except (InvalidOperation, TypeError, ValueError):
        number = 0
    return f"{number:,}".replace(",", " ") + " so'm"


def unique_slug(instance, value, max_length=170):
    """Model uchun takrorlanmas slug yaratadi."""
    base = slugify(value)[:max_length] or "item"
    slug = base
    model = instance.__class__
    counter = 2
    while model.objects.filter(slug=slug).exclude(pk=instance.pk).exists():
        slug = f"{base}-{counter}"
        counter += 1
    return slug
