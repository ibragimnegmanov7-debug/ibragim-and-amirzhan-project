from django.shortcuts import render
from .models import MediaProduct


def index(request):
    items = MediaProduct.objects.all()
    return render(request, 'media_products/index.html', {
        'items': items,
    })
