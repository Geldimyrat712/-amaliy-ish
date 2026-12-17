from django import forms

from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "comment")
        widgets = {
            "comment": forms.Textarea(
                attrs={"class": "form-control", "rows": 3, "placeholder": "Fikringizni yozing (ixtiyoriy)..."}
            ),
        }
        error_messages = {
            "rating": {"required": "Iltimos, yulduzchalar orqali baho bering."},
        }
