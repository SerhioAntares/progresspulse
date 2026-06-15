from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import UserCreationForm

class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['email']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            return email
        users_with_same_email = User.objects.filter(email=email)
        if self.instance and self.instance.id:
            users_with_same_email = users_with_same_email.exclude(pk=self.instance.id)
        if users_with_same_email.exists():
            raise ValidationError('Пользователь с таким email уже существует')
        return email
        
class RegistrationForm(UserCreationForm):
    password1 = forms.CharField(
    label='Пароль',
    widget=forms.PasswordInput,
    help_text='Придумайте надежный пароль (минимум 8 символов).'
)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email:
            return email
        users_with_same_email = User.objects.filter(email=email)
        if self.instance and self.instance.id:
            users_with_same_email = users_with_same_email.exclude(id=self.instance.id)
        if users_with_same_email.exists():
            raise ValidationError('Пользователь с таким email уже существует')
        return email