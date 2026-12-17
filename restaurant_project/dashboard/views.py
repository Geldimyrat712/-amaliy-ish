import csv
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count, Q, Sum
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from menu.models import Dish
from menu.utils import format_money
from orders.models import Order

from . import services

User = get_user_model()


def staff_required(view):
    return user_passes_test(lambda u: u.is_active and u.is_staff, login_url="accounts:login")(view)


@staff_required
def index(request):
    today = services.today()
    valid = services.valid_orders()
    start = today - timedelta(days=6)
    series = services.daily_series(start, today)
    statuses = services.status_counts()
    top = services.top_dishes(7)
    categories = services.category_revenue()

    total_revenue = valid.aggregate(s=Sum("total"))["s"] or 0
    total_orders = valid.count()
    month_ago = timezone.now() - timedelta(days=30)

    context = {
        "active": "index",
        "today_orders": Order.objects.filter(created_at__date=today).count(),
        "today_revenue": valid.filter(created_at__date=today).aggregate(s=Sum("total"))["s"] or 0,
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "average_check": (total_revenue / total_orders) if total_orders else 0,
        "new_orders": Order.objects.filter(status=Order.Status.NEW).count(),
        "active_customers": User.objects.filter(orders__created_at__gte=month_ago).distinct().count(),
        "total_customers": User.objects.filter(is_staff=False).count(),
        "dish_count": Dish.objects.count(),
        "top_dishes": top[:5],
        "recent_orders": Order.objects.select_related("payment").order_by("-created_at")[:8],
        "statuses": statuses,
        "chart_data": {
            "labels": [row["date"].strftime("%d.%m") for row in series],
            "revenue": [row["revenue"] for row in series],
            "orders": [row["orders"] for row in series],
            "status_labels": [s["label"] for s in statuses],
            "status_values": [s["count"] for s in statuses],
            "top_labels": [row["dish_name"] for row in top],
            "top_values": [row["sold"] for row in top],
            "cat_labels": [c["name"] for c in categories],
            "cat_values": [c["revenue"] for c in categories],
        },
    }
    return render(request, "dashboard/index.html", context)


@staff_required
def orders(request):
    status = request.GET.get("status", "")
    q = request.GET.get("q", "").strip()
    qs = Order.objects.select_related("user", "payment").prefetch_related("items")
    if status in dict(Order.Status.choices):
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(
            Q(number__icontains=q) | Q(customer_name__icontains=q) | Q(phone__icontains=q)
        )
    page_obj = Paginator(qs, 12).get_page(request.GET.get("page"))
    counts = {row["status"]: row["n"] for row in Order.objects.values("status").annotate(n=Count("id"))}
    return render(
        request,
        "dashboard/orders.html",
        {
            "active": "orders",
            "page_obj": page_obj,
            "statuses": [(code, label, counts.get(code, 0)) for code, label in Order.Status.choices],
            "active_status": status,
            "q": q,
        },
    )


@staff_required
@require_POST
def order_set_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get("status")
    if new_status in dict(Order.Status.choices):
        order.status = new_status
        order.save()
        messages.success(request, f"Buyurtma {order.number}: holat «{order.get_status_display()}» ga o'zgartirildi.")
    else:
        messages.error(request, "Noto'g'ri holat tanlandi.")
    next_url = request.POST.get("next") or "dashboard:orders"
    if not next_url.startswith("/"):
        next_url = "dashboard:orders"
    return redirect(next_url)


@staff_required
def customers(request):
    q = request.GET.get("q", "").strip()
    qs = (
        User.objects.filter(is_staff=False)
        .annotate(
            order_count=Count("orders", distinct=True),
            spent=Sum("orders__total", filter=~Q(orders__status=Order.Status.CANCELLED)),
        )
        .order_by("-spent", "-date_joined")
    )
    if q:
        qs = qs.filter(
            Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q) | Q(phone__icontains=q)
        )
    page_obj = Paginator(qs, 12).get_page(request.GET.get("page"))
    return render(request, "dashboard/customers.html", {"active": "customers", "page_obj": page_obj, "q": q})


def _parse_date(value, default):
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return default


def _report_range(request):
    today = services.today()
    end = _parse_date(request.GET.get("end"), today)
    start = _parse_date(request.GET.get("start"), end - timedelta(days=29))
    if start > end:
        start, end = end, start
    return start, end


@staff_required
def reports(request):
    start, end = _report_range(request)
    series = services.daily_series(start, end)
    context = {
        "active": "reports",
        "start": start,
        "end": end,
        "summary": services.period_summary(start, end),
        "series": [row for row in reversed(series)],
        "top_dishes": services.top_dishes(10, start, end),
        "categories": services.category_revenue(start, end),
        "chart_data": {
            "labels": [row["date"].strftime("%d.%m") for row in series],
            "revenue": [row["revenue"] for row in series],
            "orders": [row["orders"] for row in series],
        },
    }
    return render(request, "dashboard/reports.html", context)


@staff_required
def export_csv(request):
    start, end = _report_range(request)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="buyurtmalar_{start}_{end}.csv"'
    response.write("\ufeff")  # Excel UTF-8 ni to'g'ri ochishi uchun
    writer = csv.writer(response, delimiter=";")
    writer.writerow(["Raqam", "Sana", "Mijoz", "Telefon", "Manzil", "Holat", "To'lov", "Summa (so'm)"])
    qs = (
        Order.objects.filter(created_at__date__gte=start, created_at__date__lte=end)
        .select_related("payment")
        .order_by("created_at")
    )
    for order in qs:
        payment = getattr(order, "payment", None)
        writer.writerow(
            [
                order.number,
                timezone.localtime(order.created_at).strftime("%Y-%m-%d %H:%M"),
                order.customer_name,
                order.phone,
                order.address,
                order.get_status_display(),
                payment.get_method_display() if payment else "",
                int(order.total),
            ]
        )
    return response
