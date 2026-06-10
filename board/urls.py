from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('confirm-email/', views.confirm_email, name='confirm_email'),
    path('login/', auth_views.LoginView.as_view(template_name='board/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    path('ads/', views.ad_list, name='ad_list'),
    path('ads/create/', views.ad_create, name='ad_create'),
    path('ads/<int:pk>/', views.ad_detail, name='ad_detail'),
    path('ads/<int:pk>/edit/', views.ad_edit, name='ad_edit'),
    path('ads/<int:pk>/reply/', views.send_reply, name='send_reply'),

    path('my/replies/', views.private_replies, name='private_replies'),
    path('replies/<int:reply_id>/accept/', views.accept_reply, name='accept_reply'),
    path('replies/<int:reply_id>/delete/', views.delete_reply, name='delete_reply'),

    path('newsletter/send/', views.send_newsletter, name='send_newsletter'),
]
