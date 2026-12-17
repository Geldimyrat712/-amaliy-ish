import os
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from menu.models import Category, Dish


class Command(BaseCommand):
    help = "Admin foydalanuvchi va boshlang'ich menyuni yaratadi"

    def handle(self, *args, **options):
        # 1. Admin foydalanuvchi yaratish yoki yangilash
        User = get_user_model()
        username = os.environ.get("ADMIN_USERNAME", "admin")
        email = os.environ.get("ADMIN_EMAIL", "admin@zarrin-dasturxon.uz")
        password = os.environ.get("ADMIN_PASSWORD", "Admin12345!")

        user, created = User.objects.get_or_create(
            username=username,
            defaults={"email": email, "is_staff": True, "is_superuser": True},
        )
        user.email = email
        user.is_staff = True
        user.is_superuser = True
        user.set_password(password)
        user.save()

        action = "yaratildi" if created else "yangilandi"
        self.stdout.write(self.style.SUCCESS(f"Admin {action}: {username}"))

        # 2. Kategoriyalar yaratish
        categories_data = [
            {"name": "Milliy taomlar", "icon": "🍚", "order": 1, "description": "An'anaviy o'zbek taomlari"},
            {"name": "Sho'rvalar", "icon": "🍲", "order": 2, "description": "Issiq va mazali sho'rvalar"},
            {"name": "Kabob va grill", "icon": "🍢", "order": 3, "description": "Ko'mirda pishirilgan kaboblar"},
            {"name": "Ichimliklar", "icon": "🍵", "order": 4, "description": "Issiq va salqin ichimliklar"},
        ]

        categories = {}
        for item in categories_data:
            cat, _ = Category.objects.get_or_create(
                name=item["name"],
                defaults={
                    "icon": item["icon"],
                    "order": item["order"],
                    "description": item["description"],
                },
            )
            categories[item["name"]] = cat

        # 3. Taomlar yaratish (agar bazada yo'q bo'lsa)
        dishes_data = [
            {
                "category": "Milliy taomlar",
                "name": "Samarqand oshi",
                "description": "Sarxil guruch, yumshoq mol go'shti, sariq sabzi va no'xat bilan.",
                "price": 45000,
                "prep_time": 20,
                "is_featured": True,
            },
            {
                "category": "Milliy taomlar",
                "name": "Toshkent manti",
                "description": "Yupqa xamir, mayda to'g'ralgan go'sht va piyoz bilan bug'da pishirilgan.",
                "price": 38000,
                "prep_time": 25,
                "is_featured": True,
            },
            {
                "category": "Sho'rvalar",
                "name": "Mastava",
                "description": "Guruchli, go'shtli va sabzavotli quyuq sho'rva.",
                "price": 30000,
                "prep_time": 15,
                "is_featured": True,
            },
            {
                "category": "Kabob va grill",
                "name": "Qiyma kabob",
                "description": "Ziravorlar bilan tayyorlangan suvli mol go'shti kabobi.",
                "price": 28000,
                "prep_time": 15,
                "is_featured": False,
            },
            {
                "category": "Ichimliklar",
                "name": "Qora choy",
                "description": "Limon bilan taklif etiladigan qora choy.",
                "price": 8000,
                "prep_time": 5,
                "is_featured": False,
            },
        ]

        for d in dishes_data:
            Dish.objects.get_or_create(
                name=d["name"],
                defaults={
                    "category": categories[d["category"]],
                    "description": d["description"],
                    "price": d["price"],
                    "prep_time": d["prep_time"],
                    "is_available": True,
                    "is_featured": d["is_featured"],
                },
            )

        self.stdout.write(self.style.SUCCESS("Boshlang'ich kategoriya va taomlar muvaffaqiyatli qo'shildi!"))