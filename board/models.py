from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Category(models.TextChoices):
    TANK = 'TANK', 'Танки'
    HEAL = 'HEAL', 'Хилы'
    DD = 'DD', 'ДД'
    MERCHANT = 'MERCHANT', 'Торговцы'
    GUILDMASTER = 'GUILDMASTER', 'Гилдмастеры'
    QUESTGIVER = 'QUESTGIVER', 'Квестгиверы'
    BLACKSMITH = 'BLACKSMITH', 'Кузнецы'
    LEATHERWORKER = 'LEATHERWORKER', 'Кожевники'
    ALCHEMIST = 'ALCHEMIST', 'Зельевары'
    SPELLCRAFT = 'SPELLCRAFT', 'Мастера заклинаний'

class Ad(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ads')
    title = models.CharField(max_length=255)
    content = models.TextField()
    category = models.CharField(max_length=32, choices=Category.choices)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class AdImage(models.Model):
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='ads/')
    caption = models.CharField(max_length=255, blank=True)

class Reply(models.Model):
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name='replies')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_replies')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_accepted = models.BooleanField(default=False)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f'Reply by {self.sender} to {self.ad}'

class EmailVerification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='verifications')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def expired(self):
        return (timezone.now() - self.created_at).total_seconds() > 60*60*24

class Newsletter(models.Model):
    subject = models.CharField(max_length=255)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.subject
