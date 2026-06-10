from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from .models import Reply

@receiver(post_save, sender=Reply)
def notify_author_on_reply(sender, instance, created, **kwargs):
    if created:
        subject = f'Новый отклик на ваше объявление: {instance.ad.title}'
        message = f'Пользователь {instance.sender.email} оставил отклик:\n\n{instance.text}'
        send_mail(subject, message, None, [instance.ad.author.email])
