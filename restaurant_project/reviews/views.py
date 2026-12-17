from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from menu.models import Dish

from .forms import ReviewForm
from .models import Review


@login_required
@require_POST
def add_review(request, dish_id):
    dish = get_object_or_404(Dish, pk=dish_id)
    existing = Review.objects.filter(user=request.user, dish=dish).first()
    form = ReviewForm(request.POST, instance=existing)
    if form.is_valid():
        review = form.save(commit=False)
        review.user = request.user
        review.dish = dish
        review.save()
        messages.success(request, "Bahoyingiz va izohingiz uchun rahmat!")
    else:
        for errors in form.errors.values():
            for error in errors:
                messages.error(request, error)
    return redirect(f"{dish.get_absolute_url()}#reviews")


@login_required
@require_POST
def delete_review(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if review.user_id != request.user.id and not request.user.is_staff:
        messages.error(request, "Bu izohni o'chirishga ruxsatingiz yo'q.")
    else:
        slug = review.dish.get_absolute_url()
        review.delete()
        messages.success(request, "Izoh o'chirildi.")
        return redirect(f"{slug}#reviews")
    return redirect(review.dish.get_absolute_url())
