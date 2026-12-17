from django import forms

from accounts.validators import phone_validator
from config.forms import BootstrapFormMixin

from .models import Payment


class CheckoutForm(BootstrapFormMixin, forms.Form):
    customer_name = forms.CharField(label="Ism-familiya", max_length=120, min_length=3)
    phone = forms.CharField(
        label="Telefon raqami",
        max_length=20,
        validators=[phone_validator],
        widget=forms.TextInput(attrs={"placeholder": "+998 90 123 45 67", "inputmode": "tel"}),
    )
    address = forms.CharField(
        label="Yetkazib berish manzili",
        max_length=255,
        min_length=6,
        widget=forms.Textarea(attrs={"rows": 2, "placeholder": "Tuman, ko'cha, uy, xonadon"}),
        error_messages={"min_length": "Manzilni to'liqroq kiriting (kamida 6 ta belgi)."},
    )
    note = forms.CharField(
        label="Buyurtmaga izoh (ixtiyoriy)",
        required=False,
        max_length=500,
        widget=forms.Textarea(attrs={"rows": 2, "placeholder": "Masalan: achchiq bo'lmasin, 18:30 ga yetkazing"}),
    )
    payment_method = forms.ChoiceField(
        label="To'lov usuli",
        choices=Payment.Method.choices,
        initial=Payment.Method.CASH,
        widget=forms.RadioSelect,
    )

    def clean_customer_name(self):
        return " ".join(self.cleaned_data["customer_name"].split())
