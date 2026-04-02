from django.contrib import admin
from .models import MediaProduct


@admin.register(MediaProduct)
class MediaProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'uploaded_at')
    search_fields = ('title', 'description')
