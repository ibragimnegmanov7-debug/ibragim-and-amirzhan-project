from django.shortcuts import render
from .models import Order


def index(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'orders/index.html', {
        'orders': orders,
    })
