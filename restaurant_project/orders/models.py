import random

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import DecimalField, F, Sum
from django.urls import reverse
from django.utils import timezone

from accounts.validators import phone_validator


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Yangi"
        ACCEPTED = "accepted", "Qabul qilindi"
        PREPARING = "preparing", "Tayyorlanmoqda"
        READY = "ready", "Tayyor"
        DELIVERED = "delivered", "Yetkazib berildi"
        CANCELLED = "cancelled", "Bekor qilindi"

    FLOW = ["new", "accepted", "preparing", "ready", "delivered"]

    number = models.CharField("Buyurtma raqami", max_length=24, unique=True, editable=False, blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="Mijoz",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
    )
    customer_name = models.CharField("Mijoz ismi", max_length=120)
    phone = models.CharField("Telefon raqami", max_length=20, validators=[phone_validator])
    address = models.CharField("Yetkazib berish manzili", max_length=255)
    note = models.TextField("Izoh", max_length=500, blank=True)
    status = models.CharField("Holati", max_length=12, choices=Status.choices, default=Status.NEW)
    total = models.DecimalField("Umumiy summa", max_digits=14, decimal_places=2, default=0, editable=False)
    created_at = models.DateTimeField("Yaratilgan vaqti", default=timezone.now, editable=False)
    updated_at = models.DateTimeField("Yangilangan vaqti", auto_now=True)

    class Meta:
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.number}"

    # ---- avtomatik buyurtma raqami -------------------------------------
    def _generate_number(self):
        stamp = (self.created_at or timezone.now()).astimezone(timezone.get_current_timezone())
        prefix = stamp.strftime("%y%m%d")
        while True:
            number = f"RB-{prefix}-{random.randint(1000, 9999)}"
            if not Order.objects.filter(number=number).exists():
                return number

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = self._generate_number()
        super().save(*args, **kwargs)
        self._sync_payment()

    def _sync_payment(self):
        """Buyurtma holatiga qarab to'lov holatini yangilaydi."""
        try:
            payment = self.payment
        except Payment.DoesNotExist:
            return
        if self.status == self.Status.DELIVERED and payment.status == Payment.Status.PENDING:
            payment.status = Payment.Status.PAID
            payment.paid_at = timezone.now()
            payment.amount = self.total
            payment.save()
        elif self.status == self.Status.CANCELLED:
            if payment.status == Payment.Status.PAID:
                payment.status = Payment.Status.REFUNDED
                payment.save()
            elif payment.status == Payment.Status.PENDING:
                payment.status = Payment.Status.CANCELLED
                payment.save()

    # ---- hisob-kitob -----------------------------------------------------
    def recalc_total(self):
        total = self.items.aggregate(
            s=Sum(F("price") * F("quantity"), output_field=DecimalField(max_digits=14, decimal_places=2))
        )["s"] or 0
        self.total = total
        Order.objects.filter(pk=self.pk).update(total=total)
        Payment.objects.filter(order=self, status=Payment.Status.PENDING).update(amount=total)
        return total

    @property
    def items_count(self):
        return sum(item.quantity for item in self.items.all())

    @property
    def can_cancel(self):
        return self.status in (self.Status.NEW, self.Status.ACCEPTED)

    @property
    def timeline(self):
        """Buyurtma holati chizig'i (progress) uchun qadamlar."""
        if self.status == self.Status.CANCELLED:
            return []
        labels = dict(self.Status.choices)
        current = self.FLOW.index(self.status)
        steps = []
        for index, code in enumerate(self.FLOW):
            if index < current or self.status == self.Status.DELIVERED:
                state = "done"
            elif index == current:
                state = "current"
            else:
                state = "todo"
            steps.append({"number": index + 1, "label": labels[code], "state": state})
        return steps

    def get_absolute_url(self):
        return reverse("orders:order_detail", args=[self.pk])


class OrderItem(models.Model):
    order = models.ForeignKey(Order, verbose_name="Buyurtma", on_delete=models.CASCADE, related_name="items")
    dish = models.ForeignKey(
        "menu.Dish",
        verbose_name="Taom",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items",
    )
    dish_name = models.CharField("Taom nomi", max_length=150, blank=True)
    price = models.DecimalField("Narxi", max_digits=10, decimal_places=2, blank=True, default=0)
    quantity = models.PositiveSmallIntegerField(
        "Soni", default=1, validators=[MinValueValidator(1, "Miqdor kamida 1 bo'lishi kerak.")]
    )

    class Meta:
        verbose_name = "Buyurtma elementi"
        verbose_name_plural = "Buyurtma elementlari"

    def __str__(self):
        return f"{self.dish_name} × {self.quantity}"

    def save(self, *args, **kwargs):
        if self.dish_id:
            if not self.price:
                self.price = self.dish.price
            if not self.dish_name:
                self.dish_name = self.dish.name
        super().save(*args, **kwargs)

    @property
    def subtotal(self):
        return self.price * self.quantity


class Payment(models.Model):
    class Method(models.TextChoices):
        CASH = "cash", "Naqd pul"
        CARD = "card", "Karta (kuryerga)"
        CLICK = "click", "Click"
        PAYME = "payme", "Payme"

    class Status(models.TextChoices):
        PENDING = "pending", "Kutilmoqda"
        PAID = "paid", "To'langan"
        REFUNDED = "refunded", "Qaytarilgan"
        CANCELLED = "cancelled", "Bekor qilingan"

    order = models.OneToOneField(Order, verbose_name="Buyurtma", on_delete=models.CASCADE, related_name="payment")
    method = models.CharField("To'lov usuli", max_length=10, choices=Method.choices, default=Method.CASH)
    status = models.CharField("To'lov holati", max_length=10, choices=Status.choices, default=Status.PENDING)
    amount = models.DecimalField("Summa", max_digits=14, decimal_places=2, default=0)
    paid_at = models.DateTimeField("To'langan vaqti", null=True, blank=True)
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)

    class Meta:
        verbose_name = "To'lov"
        verbose_name_plural = "To'lovlar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"To'lov {self.order} — {self.get_status_display()}"
