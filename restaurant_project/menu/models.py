from django.apps import apps
from django.db import models
from django.db.models import Avg, Count, IntegerField, OuterRef, Q, Subquery, Sum
from django.db.models.functions import Coalesce
from django.templatetags.static import static
from django.urls import reverse

from .utils import unique_slug


class Category(models.Model):
    name = models.CharField("Nomi", max_length=100, unique=True)
    slug = models.SlugField("Slug", max_length=120, unique=True, blank=True)
    icon = models.CharField("Belgi (emoji)", max_length=8, default="🍽️", blank=True)
    description = models.CharField("Qisqacha tavsif", max_length=200, blank=True)
    order = models.PositiveSmallIntegerField("Tartib raqami", default=0)

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)


class DishQuerySet(models.QuerySet):
    def available(self):
        return self.filter(is_available=True)

    def cards(self):
        """Kategoriya, o'rtacha baho va baholar sonini bitta so'rovda oladi."""
        return self.select_related("category").annotate(
            avg_rating=Avg("reviews__rating"),
            num_reviews=Count("reviews", distinct=True),
        )

    def with_sold(self):
        """Har bir taom necha marta sotilganini (bekor qilinmagan buyurtmalar) hisoblaydi."""
        OrderItem = apps.get_model("orders", "OrderItem")
        sold = (
            OrderItem.objects.filter(dish=OuterRef("pk"))
            .exclude(order__status="cancelled")
            .values("dish")
            .annotate(total=Sum("quantity"))
            .values("total")
        )
        return self.annotate(sold=Coalesce(Subquery(sold, output_field=IntegerField()), 0))

    def search(self, term):
        term = (term or "").strip()
        if not term:
            return self
        return self.filter(
            Q(name__icontains=term) | Q(description__icontains=term) | Q(category__name__icontains=term)
        )


class Dish(models.Model):
    category = models.ForeignKey(
        Category, verbose_name="Kategoriya", on_delete=models.PROTECT, related_name="dishes"
    )
    name = models.CharField("Nomi", max_length=150)
    slug = models.SlugField("Slug", max_length=170, unique=True, blank=True)
    description = models.TextField("Tavsif", blank=True)
    price = models.DecimalField("Narxi (so'm)", max_digits=10, decimal_places=2)
    image = models.ImageField("Rasm", upload_to="dishes/", blank=True, null=True)
    prep_time = models.PositiveSmallIntegerField("Tayyorlanish vaqti (daqiqa)", default=15)
    is_available = models.BooleanField("Mavjud", default=True)
    is_featured = models.BooleanField("Tavsiya etiladi", default=False)
    created_at = models.DateTimeField("Qo'shilgan sana", auto_now_add=True)

    objects = DishQuerySet.as_manager()

    class Meta:
        verbose_name = "Taom"
        verbose_name_plural = "Taomlar"
        ordering = ["category__order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("menu:dish_detail", args=[self.slug])

    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return static("images/dish-placeholder.svg")
