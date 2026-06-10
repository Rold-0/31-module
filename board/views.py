from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.mail import send_mail
from django.http import HttpResponseForbidden
from django.utils import timezone
from .models import Ad, Reply, EmailVerification, Newsletter
from .forms import RegistrationForm, AdForm, ReplyForm, NewsletterForm
from .tokens import generate_code

def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password1']
            username = email.split('@')[0]
            base_username = username
            i = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{i}"
                i += 1
            user = User.objects.create_user(username=username, email=email, password=password, is_active=False)
            code = generate_code()
            EmailVerification.objects.create(user=user, code=code)
            send_mail('Код подтверждения регистрации', f'Ваш код подтверждения: {code}', None, [email])
            return redirect('confirm_email')
    else:
        form = RegistrationForm()
    return render(request, 'board/register.html', {'form': form})

def confirm_email(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        code = request.POST.get('code')
        try:
            user = User.objects.get(email=email)
            ver = EmailVerification.objects.filter(user=user, code=code, is_used=False).first()
            if ver and not ver.expired():
                user.is_active = True
                user.save()
                ver.is_used = True
                ver.save()
                login(request, user)
                return redirect('ad_list')
            else:
                return render(request, 'board/confirm_email.html', {'error': 'Неверный или просроченный код'})
        except User.DoesNotExist:
            return render(request, 'board/confirm_email.html', {'error': 'Пользователь не найден'})
    return render(request, 'board/confirm_email.html')

def ad_list(request):
    ads = Ad.objects.all().order_by('-created_at')
    return render(request, 'board/ad_list.html', {'ads': ads})

def ad_detail(request, pk):
    ad = get_object_or_404(Ad, pk=pk)
    reply_form = ReplyForm()
    return render(request, 'board/ad_detail.html', {'ad': ad, 'reply_form': reply_form})

@login_required
def ad_create(request):
    if request.method == 'POST':
        form = AdForm(request.POST, request.FILES)
        if form.is_valid():
            ad = form.save(commit=False)
            ad.author = request.user
            ad.save()
            return redirect('ad_detail', pk=ad.pk)
    else:
        form = AdForm()
    return render(request, 'board/ad_form.html', {'form': form, 'title': 'Создать объявление'})

@login_required
def ad_edit(request, pk):
    ad = get_object_or_404(Ad, pk=pk, author=request.user)
    if request.method == 'POST':
        form = AdForm(request.POST, instance=ad)
        if form.is_valid():
            form.save()
            return redirect('ad_detail', pk=ad.pk)
    else:
        form = AdForm(instance=ad)
    return render(request, 'board/ad_form.html', {'form': form, 'title': 'Редактировать объявление'})

@login_required
def send_reply(request, pk):
    ad = get_object_or_404(Ad, pk=pk)
    if ad.author == request.user:
        return HttpResponseForbidden('Нельзя откликаться на своё объявление.')

    if request.method == 'POST':
        form = ReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.ad = ad
            reply.sender = request.user
            reply.save()
            return redirect('ad_detail', pk=pk)
    return redirect('ad_detail', pk=pk)

@login_required
def private_replies(request):
    ads = Ad.objects.filter(author=request.user)
    selected_ad_id = request.GET.get('ad')
    replies = Reply.objects.filter(ad__in=ads)
    if selected_ad_id:
        replies = replies.filter(ad__id=selected_ad_id)
    return render(request, 'board/replies_private.html', {'ads': ads, 'replies': replies, 'selected_ad_id': selected_ad_id})

@login_required
def accept_reply(request, reply_id):
    reply = get_object_or_404(Reply, id=reply_id, ad__author=request.user)
    reply.is_accepted = True
    reply.save()
    send_mail('Ваш отклик принят!', f'Ваш отклик на объявление "{reply.ad.title}" был принят.', None, [reply.sender.email])
    return redirect('private_replies')

@login_required
def delete_reply(request, reply_id):
    reply = get_object_or_404(Reply, id=reply_id, ad__author=request.user)
    reply.delete()
    return redirect('private_replies')

@user_passes_test(lambda u: u.is_superuser)
def send_newsletter(request):
    if request.method == 'POST':
        form = NewsletterForm(request.POST)
        if form.is_valid():
            newsletter = form.save()
            users = User.objects.filter(is_active=True)
            emails = [u.email for u in users if u.email]
            if emails:
                send_mail(newsletter.subject, newsletter.body, None, emails)
            newsletter.sent_at = timezone.now()
            newsletter.save()
            return redirect('ad_list')
    else:
        form = NewsletterForm()
    return render(request, 'board/newsletter_form.html', {'form': form})
