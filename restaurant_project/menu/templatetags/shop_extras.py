from django import template
from django.utils.html import format_html

from menu.utils import format_money

register = template.Library()


@register.filter
def money(value):
    return format_money(value)


@register.filter
def status_class(status):
    return f"status-{status}"


@register.filter
def mul(a, b):
    try:
        return a * b
    except TypeError:
        return 0


@register.simple_tag
def stars(value):
    """O'rtacha bahoni yulduzchalar ko'rinishida chiqaradi."""
    try:
        full = int(round(float(value)))
    except (TypeError, ValueError):
        full = 0
    full = max(0, min(5, full))
    return format_html(
        '<span class="stars" aria-hidden="true">{}<span class="off">{}</span></span>',
        "★" * full,
        "★" * (5 - full),
    )


@register.simple_tag(takes_context=True)
def url_replace(context, **kwargs):
    """Joriy GET parametrlarini saqlagan holda bittasini almashtiradi (sahifalash uchun)."""
    query = context["request"].GET.copy()
    for key, value in kwargs.items():
        query[key] = value
    return query.urlencode()
