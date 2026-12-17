from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    regex=r"^\+?\d[\d\s\-()]{8,18}$",
    message="Telefon raqami noto'g'ri. Namuna: +998 90 123 45 67",
)
