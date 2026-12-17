from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from menu.models import Dish
from menu.utils import format_money

from .cart import MAX_QTY, Cart
from .forms import CheckoutForm
from .models import Order, OrderItem, Payment


def _is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def _safe_next(request, default):
    target = request.POST.get("next", "")
    if target and url_has_allowed_host_and_scheme(target, {request.get_host()}):
        return target
    return default


# ------------------------------------------------------------------ savat
def cart_detail(request):
    cart = Cart(request)
    items = cart.items()
    return render(request, "orders/cart.html", {"items": items, "total": cart.total(), "max_qty": MAX_QTY})


@require_POST
def cart_add(request, dish_id):
    dish = get_object_or_404(Dish, pk=dish_id, is_available=True)
    try:
        quantity = max(1, int(request.POST.get("quantity", 1)))
    except ValueError:
        quantity = 1
    cart = Cart(request)
    cart.add(dish.pk, quantity)
    message = f"«{dish.name}» savatga qo'shildi."
    if _is_ajax(request):
        return JsonResponse({"ok": True, "message": message, "count": len(cart), "total": format_money(cart.total())})
    messages.success(request, message)
    return redirect(_safe_next(request, "orders:cart"))


@require_POST
def cart_update(request, dish_id):
    cart = Cart(request)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        quantity = 1
    cart.set_quantity(dish_id, quantity)
    if _is_ajax(request):
        removed = quantity <= 0
        return JsonResponse(
            {
                "ok": True,
                "removed": removed,
                "quantity": min(quantity, MAX_QTY),
                "count": len(cart),
                "subtotal": format_money(cart.subtotal_of(dish_id)),
                "total": format_money(cart.total()),
            }
        )
    return redirect("orders:cart")


@require_POST
def cart_remove(request, dish_id):
    cart = Cart(request)
    cart.remove(dish_id)
    if _is_ajax(request):
        return JsonResponse({"ok": True, "removed": True, "count": len(cart), "total": format_money(cart.total())})
    messages.info(request, "Taom savatdan olib tashlandi.")
    return redirect("orders:cart")


# ------------------------------------------------------- buyurtma berish
@login_required
def checkout(request):
    cart = Cart(request)
    items = cart.items()
    if not items:
        messages.warning(request, "Savatingiz bo'sh. Avval menyudan taom tanlang.")
        return redirect("menu:menu_list")

    user = request.user
    initial = {"customer_name": user.get_full_name(), "phone": user.phone, "address": user.address}
    form = CheckoutForm(request.POST or None, initial=initial)

    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        with transaction.atomic():
            order = Order.objects.create(
                user=user,
                customer_name=data["customer_name"],
                phone=data["phone"],
                address=data["address"],
                note=data["note"],
            )
            OrderItem.objects.bulk_create(
                [
                    OrderItem(
                        order=order,
                        dish=row["dish"],
                        dish_name=row["dish"].name,
                        price=row["dish"].price,
                        quantity=row["quantity"],
                    )
                    for row in items
                ]
            )
            total = order.recalc_total()
            Payment.objects.create(order=order, method=data["payment_method"], amount=total)
        cart.clear()
        messages.success(request, f"Buyurtmangiz qabul qilindi! Buyurtma raqami: {order.number}")
        return redirect(order)

    return render(request, "orders/checkout.html", {"form": form, "items": items, "total": cart.total()})


# ----------------------------------------------------- buyurtmalar tarixi
@login_required
def order_list(request):
    status = request.GET.get("status", "")
    orders = Order.objects.filter(user=request.user).select_related("payment").prefetch_related("items")
    if status in dict(Order.Status.choices):
        orders = orders.filter(status=status)
    page_obj = Paginator(orders, 6).get_page(request.GET.get("page"))
    return render(
        request,
        "orders/order_list.html",
        {"page_obj": page_obj, "statuses": Order.Status.choices, "active_status": status},
    )


def _get_own_order(request, pk):
    order = get_object_or_404(Order.objects.select_related("user"), pk=pk)
    if order.user_id != request.user.id and not request.user.is_staff:
        from django.core.exceptions import PermissionDenied

        raise PermissionDenied
    return order


@login_required
def order_detail(request, pk):
    order = _get_own_order(request, pk)
    return render(
        request,
        "orders/order_detail.html",
        {"order": order, "items": order.items.select_related("dish"), "payment": getattr(order, "payment", None)},
    )


@login_required
def order_status(request, pk):
    order = _get_own_order(request, pk)
    return JsonResponse({"status": order.status, "label": order.get_status_display()})


@login_required
@require_POST
def order_cancel(request, pk):
    order = _get_own_order(request, pk)
    if order.can_cancel:
        order.status = Order.Status.CANCELLED
        order.save()
        messages.success(request, f"Buyurtma {order.number} bekor qilindi.")
    else:
        messages.error(request, "Bu buyurtmani endi bekor qilib bo'lmaydi — u allaqachon tayyorlanmoqda.")
    return redirect(order)
