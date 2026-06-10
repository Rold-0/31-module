from django import forms
from django.contrib.auth.models import User
from .models import Ad, AdImage, Reply, Newsletter
try:
    from ckeditor.widgets import CKEditorWidget
except Exception:
    CKEditorWidget = forms.Textarea

class RegistrationForm(forms.Form):
    email = forms.EmailField()
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Пользователь с таким e-mail уже существует')
        return email

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password1') != cleaned.get('password2'):
            raise forms.ValidationError('Пароли не совпадают')
        return cleaned

class AdForm(forms.ModelForm):
    content = forms.CharField(widget=CKEditorWidget())
    class Meta:
        model = Ad
        fields = ['title', 'content', 'category']

class AdImageForm(forms.ModelForm):
    class Meta:
        model = AdImage
        fields = ['image', 'caption']

class ReplyForm(forms.ModelForm):
    class Meta:
        model = Reply
        fields = ['text']

class NewsletterForm(forms.ModelForm):
    class Meta:
        model = Newsletter
        fields = ['subject', 'body']
