from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from config.forms import BootstrapFormMixin

from .models import User


class RegisterForm(BootstrapFormMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone", "address")
        labels = {
            "username": "Foydalanuvchi nomi (login)",
            "first_name": "Ism",
            "last_name": "Familiya",
            "email": "Elektron pochta",
            "phone": "Telefon raqami",
            "address": "Manzil (ixtiyoriy)",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Parol"
        self.fields["password2"].label = "Parolni tasdiqlang"
        self.fields["password2"].help_text = "Tasdiqlash uchun parolni qayta kiriting."
        for name in ("first_name", "email", "phone"):
            self.fields[name].required = True
        self.fields["phone"].widget.attrs["placeholder"] = "+998 90 123 45 67"

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Bu elektron pochta allaqachon ro'yxatdan o'tgan.")
        return email


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Foydalanuvchi nomi"
        self.fields["password"].label = "Parol"
        self.error_messages = {**self.error_messages, "invalid_login": "Login yoki parol noto'g'ri. Qaytadan urinib ko'ring."}


class ProfileForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone", "address")
        labels = {
            "first_name": "Ism",
            "last_name": "Familiya",
            "email": "Elektron pochta",
            "phone": "Telefon raqami",
            "address": "Manzil",
        }

    def clean_email(self):
        email = self.cleaned_data["email"].strip()
        if email and User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Bu elektron pochta boshqa foydalanuvchiga tegishli.")
        return email
