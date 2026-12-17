from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Avg, Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse

from reviews.forms import ReviewForm
from reviews.models import Review

from .models import Category, Dish
from .utils import format_money

SORT_OPTIONS = {
    "popular": "Ommabop",
    "rating": "Baho bo'yicha",
    "price_asc": "Narx: arzondan qimmatga",
    "price_desc": "Narx: qimmatdan arzonga",
    "new": "Yangilari",
}


def home(request):
    from orders.models import Order

    categories = Category.objects.annotate(
        dish_count=Count("dishes", filter=Q(dishes__is_available=True))
    )
    featured = Dish.objects.available().cards().filter(is_featured=True)[:6]
    if not featured:
        featured = Dish.objects.available().cards()[:6]
    hero_dishes = list(featured)[:3]
    latest_reviews = Review.objects.select_related("user", "dish").exclude(comment="")[:3]
    context = {
        "categories": categories,
        "featured": featured,
        "hero_dishes": hero_dishes,
        "latest_reviews": latest_reviews,
        "stats": {
            "dishes": Dish.objects.available().count(),
            "orders": Order.objects.exclude(status="cancelled").count(),
            "rating": Review.objects.aggregate(a=Avg("rating"))["a"],
        },
    }
    return render(request, "menu/home.html", context)


def menu_list(request):
    q = request.GET.get("q", "").strip()
    cat_slug = request.GET.get("cat", "").strip()
    sort = request.GET.get("sort", "popular")
    if sort not in SORT_OPTIONS:
        sort = "popular"

    dishes = Dish.objects.available().cards().search(q)
    active_category = None
    if cat_slug:
        active_category = Category.objects.filter(slug=cat_slug).first()
        if active_category:
            dishes = dishes.filter(category=active_category)

    if sort == "price_asc":
        dishes = dishes.order_by("price", "name")
    elif sort == "price_desc":
        dishes = dishes.order_by("-price", "name")
    elif sort == "rating":
        dishes = dishes.order_by("-avg_rating", "-num_reviews", "name")
    elif sort == "new":
        dishes = dishes.order_by("-created_at")
    else:
        dishes = dishes.with_sold().order_by("-sold", "name")

    page_obj = Paginator(dishes, 9).get_page(request.GET.get("page"))
    context = {
        "page_obj": page_obj,
        "categories": Category.objects.annotate(
            dish_count=Count("dishes", filter=Q(dishes__is_available=True))
        ),
        "active_category": active_category,
        "q": q,
        "sort": sort,
        "sort_options": SORT_OPTIONS,
        "total_found": page_obj.paginator.count,
    }
    return render(request, "menu/menu_list.html", context)


def dish_detail(request, slug):
    dish = get_object_or_404(Dish.objects.cards(), slug=slug)
    reviews = dish.reviews.select_related("user")
    my_review = None
    if request.user.is_authenticated:
        my_review = reviews.filter(user=request.user).first()
    related = (
        Dish.objects.available()
        .cards()
        .filter(category=dish.category)
        .exclude(pk=dish.pk)[:3]
    )
    context = {
        "dish": dish,
        "reviews": reviews,
        "my_review": my_review,
        "review_form": ReviewForm(instance=my_review),
        "related": related,
    }
    return render(request, "menu/dish_detail.html", context)


# ---------------------------------------------------------------------------
# Onlayn yordamchi (qoidalarga asoslangan chat-bot)
# ---------------------------------------------------------------------------
def _normalize(text):
    for ch in ("’", "‘", "ʻ", "ʼ", "`", "´"):
        text = text.replace(ch, "'")
    return text.lower().strip()


def _has(text, *words):
    return any(w in text for w in words)


def assistant(request):
    """Mijoz savoliga qisqa javob qaytaradi: GET /assistant/?q=..."""
    raw = request.GET.get("q", "")
    text = _normalize(raw)
    info = settings.RESTAURANT
    links = []
    suggestions = ["Eng mashhur taomlar", "Yetkazib berish", "To'lov usullari", "Ish vaqti"]

    if not text:
        reply = "Assalomu alaykum! Men onlayn yordamchiman. Menyu, buyurtma, to'lov yoki yetkazib berish haqida so'rang."
    elif _has(text, "salom", "assalom", "hello", "yaxshimisiz"):
        reply = (
            f"Assalomu alaykum! {info['name']} onlayn yordamchisiga xush kelibsiz. "
            "Sizga qanday yordam bera olaman?"
        )
    elif _has(text, "mashhur", "tavsiya", "eng yaxshi", "eng ko'p", "nima yeyish"):
        top = Dish.objects.available().with_sold().order_by("-sold", "name")[:4]
        names = ", ".join(f"{d.name} ({format_money(d.price)})" for d in top)
        reply = f"Mijozlarimiz eng ko'p tanlagan taomlar: {names}."
        links.append({"label": "Menyuni ochish", "url": reverse("menu:menu_list")})
    elif _has(text, "bekor", "otmen", "qaytar"):
        reply = (
            "Buyurtmani faqat «Yangi» yoki «Qabul qilindi» holatida bekor qilish mumkin. "
            "«Buyurtmalarim» sahifasida kerakli buyurtmani oching va «Bekor qilish» tugmasini bosing."
        )
        links.append({"label": "Buyurtmalarim", "url": reverse("orders:order_list")})
    elif _has(text, "holat", "kuzat", "qayerda", "qachon keladi", "status", "buyurtmam"):
        reply = (
            "Buyurtma holatini «Buyurtmalarim» bo'limida ko'rasiz: Yangi → Qabul qilindi → "
            "Tayyorlanmoqda → Tayyor → Yetkazib berildi. Holat o'zgarganda sahifa avtomatik yangilanadi."
        )
        links.append({"label": "Buyurtmalarim", "url": reverse("orders:order_list")})
    elif _has(text, "buyurtma", "zakaz", "qanday ber", "savat"):
        reply = (
            "Buyurtma berish oson: 1) menyudan taom tanlab «Savatga» tugmasini bosing, "
            "2) savatda sonini sozlang, 3) «Buyurtma berish» orqali telefon va manzilni kiriting."
        )
        links.append({"label": "Savatni ochish", "url": reverse("orders:cart")})
    elif _has(text, "yetkaz", "dostavka", "kuryer", "olib kel"):
        reply = (
            "Yetkazib berish shahar bo'ylab amalga oshiriladi, o'rtacha 30–45 daqiqa. "
            "Buyurtma berishda aniq manzil va telefon raqamingizni kiriting."
        )
    elif _has(text, "to'lov", "tolov", "pul", "karta", "click", "payme", "naqd"):
        reply = "To'lov usullari: naqd pul, kuryerga karta orqali, Click va Payme. To'lov usulini buyurtma berishda tanlaysiz."
    elif _has(text, "vaqt", "soat", "ochiq", "ishlay", "grafik"):
        reply = f"Ish vaqti: {info['hours']}."
    elif _has(text, "manzil", "adres", "qayerda joylash", "lokatsiya", "telefon", "raqam", "aloqa", "bog'lan"):
        reply = f"Manzil: {info['address']}. Telefon: {info['phone']}. Pochta: {info['email']}."
    elif _has(text, "narx", "qancha", "arzon", "qimmat", "necha pul"):
        cheap = Dish.objects.available().order_by("price").first()
        pricey = Dish.objects.available().order_by("-price").first()
        if cheap and pricey:
            reply = (
                f"Narxlar {format_money(cheap.price)} ({cheap.name}) dan "
                f"{format_money(pricey.price)} ({pricey.name}) gacha. Aniq narxlar menyuda ko'rsatilgan."
            )
        else:
            reply = "Narxlar menyuda har bir taom yonida ko'rsatilgan."
        links.append({"label": "Menyuni ochish", "url": reverse("menu:menu_list")})
    elif _has(text, "baho", "izoh", "sharh", "fikr", "reyting"):
        reply = "Taom sahifasida yulduzchalar orqali baho berishingiz va izoh qoldirishingiz mumkin (tizimga kirgan bo'lishingiz kerak)."
    elif _has(text, "ro'yxat", "royxat", "registrat", "kirish", "login", "akkaunt", "parol"):
        reply = "Ro'yxatdan o'tish uchun yuqoridagi «Ro'yxatdan o'tish» tugmasini bosing. Kirish uchun login va parolni kiriting."
        links.append({"label": "Ro'yxatdan o'tish", "url": reverse("accounts:register")})
    elif _has(text, "rahmat", "tashakkur", "sag' bo'l"):
        reply = "Marhamat! Yana savolingiz bo'lsa, bemalol yozing. 😊"
    else:
        # Taom nomi bo'yicha qidirish
        words = [w for w in text.replace("?", " ").replace(",", " ").split() if len(w) >= 3]
        found = []
        for word in words:
            for dish in Dish.objects.available().filter(name__icontains=word)[:3]:
                if dish not in found:
                    found.append(dish)
        if found:
            reply = "Mana, topilgan taomlar: " + "; ".join(f"{d.name} — {format_money(d.price)}" for d in found[:4]) + "."
            links = [{"label": d.name, "url": d.get_absolute_url()} for d in found[:3]]
        else:
            reply = (
                "Kechirasiz, savolingizni to'liq tushunmadim. Menyu, narx, buyurtma, to'lov, "
                "yetkazib berish yoki ish vaqti haqida so'rab ko'ring."
            )
    return JsonResponse({"reply": reply, "links": links, "suggestions": suggestions})


def page_not_found(request, exception=None):
    return render(request, "404.html", status=404)
