from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

from .models import Order

User = get_user_model()


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer_name', 'email']
        widgets = {
            'customer_name': forms.TextInput(attrs={'placeholder': 'Ваше имя'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if self.user and self.user.is_authenticated:
            if not self.initial.get('customer_name'):
                self.initial['customer_name'] = self.user.username
            if not self.initial.get('email'):
                self.initial['email'] = self.user.email


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['email']
        widgets = {
            'email': forms.EmailInput(attrs={'placeholder': 'Email'}),
        }


class RegisterForm(UserCreationForm):
    pass
