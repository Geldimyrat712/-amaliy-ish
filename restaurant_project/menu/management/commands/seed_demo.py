"""Demo ma'lumotlar bilan to'ldirish:  python manage.py seed_demo  [--reset]"""
import random
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from menu.demo_data import CATEGORIES, DEMO_COMMENTS, DEMO_CUSTOMERS, DISHES
from menu.image_gen import make_dish_image
from menu.models import Category, Dish
from menu.utils import unique_slug
from orders.models import Order, OrderItem, Payment
from reviews.models import Review

User = get_user_model()

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin12345"
CUSTOMER_PASSWORD = "demo12345"


class Command(BaseCommand):
    help = "Bazani demo kategoriyalar, taomlar, mijozlar, buyurtmalar va izohlar bilan to'ldiradi."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Avval barcha buyurtma/taom/kategoriyalarni o'chiradi.")

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            Review.objects.all().delete()
            Payment.objects.all().delete()
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            Dish.objects.all().delete()
            Category.objects.all().delete()
            self.stdout.write("Eski ma'lumotlar o'chirildi.")

        rnd = random.Random(2024)
        self._users()
        dishes = self._menu()
        if Order.objects.exists():
            self.stdout.write(self.style.WARNING("Buyurtmalar allaqachon mavjud — demo buyurtmalar qo'shilmadi."))
        else:
            self._orders(rnd, dishes)
            self._reviews(rnd, dishes)
        self.stdout.write(self.style.SUCCESS("Demo ma'lumotlar tayyor!"))
        self.stdout.write(f"  Admin:  login={ADMIN_USERNAME}  parol={ADMIN_PASSWORD}")
        self.stdout.write(f"  Mijoz:  login=aziz (yoki malika, jasur...)  parol={CUSTOMER_PASSWORD}")

    # ------------------------------------------------------------------
    def _users(self):
        admin, created = User.objects.get_or_create(
            username=ADMIN_USERNAME,
            defaults={
                "first_name": "Administrator",
                "email": "admin@example.com",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password(ADMIN_PASSWORD)
            admin.save()
        for username, first, last, email, phone, address in DEMO_CUSTOMERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"first_name": first, "last_name": last, "email": email, "phone": phone, "address": address},
            )
            if created:
                user.set_password(CUSTOMER_PASSWORD)
                user.save()

    def _menu(self):
        categories = {}
        for slug, name, icon, description, order in CATEGORIES:
            category, _ = Category.objects.get_or_create(
                slug=slug, defaults={"name": name, "icon": icon, "description": description, "order": order}
            )
            categories[slug] = category

        media_dir = settings.MEDIA_ROOT / "dishes"
        media_dir.mkdir(parents=True, exist_ok=True)
        dishes = []
        for index, (cat_slug, name, description, price, kind, colors, featured, prep) in enumerate(DISHES):
            dish = Dish.objects.filter(name=name).first()
            if dish is None:
                dish = Dish(
                    category=categories[cat_slug],
                    name=name,
                    description=description,
                    price=Decimal(price),
                    is_featured=featured,
                    prep_time=prep,
                )
                dish.slug = unique_slug(dish, name)
            file_name = f"{dish.slug}.jpg"
            file_path = media_dir / file_name
            if not file_path.exists():
                make_dish_image(file_path, name, kind, colors, seed=index + 1)
            if not dish.image:
                dish.image = f"dishes/{file_name}"
            dish.save()
            dishes.append(dish)
        self.stdout.write(f"Kategoriyalar: {len(categories)}, taomlar: {len(dishes)}")
        return dishes

    def _orders(self, rnd, dishes):
        customers = list(User.objects.filter(is_staff=False))
        now = timezone.now()
        created = 0
        for days_ago in range(13, -1, -1):
            for _ in range(rnd.randint(2, 5)):
                customer = rnd.choice(customers)
                moment = now - timedelta(days=days_ago, hours=rnd.randint(0, 9), minutes=rnd.randint(0, 59))
                if days_ago == 0:
                    moment = now - timedelta(minutes=rnd.randint(5, 600))
                if days_ago >= 2:
                    status = rnd.choices(["delivered", "cancelled"], weights=[9, 1])[0]
                elif days_ago == 1:
                    status = rnd.choices(["delivered", "ready", "cancelled"], weights=[7, 1, 1])[0]
                else:
                    status = rnd.choice(["new", "new", "accepted", "preparing", "ready", "delivered"])
                order = Order.objects.create(
                    user=customer,
                    customer_name=customer.get_full_name(),
                    phone=customer.phone,
                    address=customer.address,
                    note=rnd.choice(["", "", "Achchiq bo'lmasin", "Yetkazishdan oldin qo'ng'iroq qiling"]),
                    created_at=moment,
                )
                chosen = rnd.sample(dishes, rnd.randint(1, 4))
                OrderItem.objects.bulk_create(
                    [
                        OrderItem(order=order, dish=d, dish_name=d.name, price=d.price, quantity=rnd.randint(1, 3))
                        for d in chosen
                    ]
                )
                total = order.recalc_total()
                Payment.objects.create(
                    order=order,
                    method=rnd.choice([m for m, _ in Payment.Method.choices]),
                    amount=total,
                )
                order.status = status
                order.save()  # to'lov holati ham avtomatik yangilanadi
                created += 1
        self.stdout.write(f"Demo buyurtmalar: {created}")

    def _reviews(self, rnd, dishes):
        customers = list(User.objects.filter(is_staff=False))
        count = 0
        for dish in rnd.sample(dishes, min(len(dishes), 18)):
            for customer in rnd.sample(customers, rnd.randint(1, 3)):
                _, made = Review.objects.get_or_create(
                    user=customer,
                    dish=dish,
                    defaults={
                        "rating": rnd.choices([3, 4, 5], weights=[1, 3, 6])[0],
                        "comment": rnd.choice(DEMO_COMMENTS),
                    },
                )
                count += made
        self.stdout.write(f"Demo izohlar: {count}")
