from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Review(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name="Mijoz", on_delete=models.CASCADE, related_name="reviews"
    )
    dish = models.ForeignKey(
        "menu.Dish", verbose_name="Taom", on_delete=models.CASCADE, related_name="reviews"
    )
    rating = models.PositiveSmallIntegerField(
        "Baho (1–5)",
        validators=[MinValueValidator(1, "Baho 1 dan kam bo'lmasligi kerak."),
                    MaxValueValidator(5, "Baho 5 dan oshmasligi kerak.")],
    )
    comment = models.TextField("Izoh", max_length=500, blank=True)
    created_at = models.DateTimeField("Sana", auto_now_add=True)

    class Meta:
        verbose_name = "Baho va izoh"
        verbose_name_plural = "Baholar va izohlar"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["user", "dish"], name="unique_review_per_user_dish"),
        ]

    def __str__(self):
        return f"{self.dish} — {self.rating}★ ({self.user})"
