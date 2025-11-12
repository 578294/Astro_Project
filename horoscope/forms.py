from django import forms
from django.contrib.auth.models import User
from .models import UserProfile


class SimpleRegistrationForm(forms.Form):
    """Простая форма регистрации"""
    username = forms.CharField(max_length=150, required=True, label='Имя пользователя')
    password = forms.CharField(widget=forms.PasswordInput, required=True, label='Пароль')

    def save(self):
        username = self.cleaned_data['username']
        password = self.cleaned_data['password']

        user = User.objects.create_user(
            username=username,
            password=password
        )
        return user


class UserProfileForm(forms.ModelForm):
    """Форма профиля"""

    class Meta:
        model = UserProfile
        fields = ['birth_date', 'birth_place']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'birth_place': forms.TextInput(attrs={'placeholder': 'Город, страна'}),
        }


class UserUpdateForm(forms.ModelForm):
    """Форма обновления пользователя"""

    class Meta:
        model = User
        fields = ['first_name']