from django.conf import settings


def site(request):
    """Barcha shablonlarda restoran ma'lumotlarini ishlatish uchun."""
    return {"RESTAURANT": settings.RESTAURANT}
