from .models import Catalog


def cart_context(request):
    cart = request.session.get('cart', {})
    return {
        'cart_quantity': sum(cart.values()) if cart else 0,
        'header_categories': Catalog.objects.all(),
    }
