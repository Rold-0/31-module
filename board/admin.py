from django.contrib import admin
from .models import Ad, AdImage, Reply, EmailVerification, Newsletter

class AdImageInline(admin.TabularInline):
    model = AdImage
    extra = 1

@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'created_at')
    inlines = [AdImageInline]

@admin.register(Reply)
class ReplyAdmin(admin.ModelAdmin):
    list_display = ('ad', 'sender', 'created_at', 'is_accepted')

admin.site.register(EmailVerification)
admin.site.register(Newsletter)
