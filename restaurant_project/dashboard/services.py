"""Dashboard uchun hisob-kitob funksiyalari."""
from datetime import timedelta

from django.db.models import Count, DecimalField, F, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from orders.models import Order, OrderItem

LINE_TOTAL = Sum(F("price") * F("quantity"), output_field=DecimalField(max_digits=16, decimal_places=2))


def valid_orders():
    """Bekor qilinmagan buyurtmalar — daromad shulardan hisoblanadi."""
    return Order.objects.exclude(status=Order.Status.CANCELLED)


def _num(value):
    return float(value or 0)


def daily_series(start, end):
    """[start, end] oralig'idagi har bir kun uchun tushum va buyurtmalar soni."""
    rows = (
        valid_orders()
        .filter(created_at__date__gte=start, created_at__date__lte=end)
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(revenue=Sum("total"), orders=Count("id"))
        .order_by("day")
    )
    by_day = {row["day"]: row for row in rows}
    result = []
    day = start
    while day <= end:
        row = by_day.get(day)
        result.append(
            {
                "date": day,
                "revenue": _num(row["revenue"]) if row else 0,
                "orders": row["orders"] if row else 0,
            }
        )
        day += timedelta(days=1)
    return result


def top_dishes(limit=5, start=None, end=None):
    items = OrderItem.objects.exclude(order__status=Order.Status.CANCELLED)
    if start:
        items = items.filter(order__created_at__date__gte=start)
    if end:
        items = items.filter(order__created_at__date__lte=end)
    rows = (
        items.values("dish_name", "dish__image")
        .annotate(sold=Sum("quantity"), revenue=LINE_TOTAL)
        .order_by("-sold", "dish_name")[:limit]
    )
    return list(rows)


def status_counts():
    counts = {row["status"]: row["n"] for row in Order.objects.values("status").annotate(n=Count("id"))}
    return [
        {"code": code, "label": label, "count": counts.get(code, 0)} for code, label in Order.Status.choices
    ]


def category_revenue(start=None, end=None):
    items = OrderItem.objects.exclude(order__status=Order.Status.CANCELLED)
    if start:
        items = items.filter(order__created_at__date__gte=start)
    if end:
        items = items.filter(order__created_at__date__lte=end)
    rows = (
        items.values("dish__category__name")
        .annotate(revenue=LINE_TOTAL, sold=Sum("quantity"))
        .order_by("-revenue")
    )
    return [
        {"name": row["dish__category__name"] or "Boshqa", "revenue": _num(row["revenue"]), "sold": row["sold"]}
        for row in rows
    ]


def period_summary(start, end):
    qs = valid_orders().filter(created_at__date__gte=start, created_at__date__lte=end)
    agg = qs.aggregate(revenue=Sum("total"), orders=Count("id"))
    revenue = agg["revenue"] or 0
    orders = agg["orders"] or 0
    return {
        "revenue": revenue,
        "orders": orders,
        "average": (revenue / orders) if orders else 0,
        "cancelled": Order.objects.filter(
            status=Order.Status.CANCELLED, created_at__date__gte=start, created_at__date__lte=end
        ).count(),
    }


def today():
    return timezone.localdate()
