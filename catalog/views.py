from django.shortcuts import get_object_or_404, redirect, render
from .models import Category, Product


def _get_cart(request):
    return request.session.get('cart', {})


def _save_cart(request, cart):
    request.session['cart'] = cart
    request.session.modified = True


def _cart_items(request):
    cart = _get_cart(request)
    if not cart:
        return [], 0, 0

    product_ids = [int(pk) for pk in cart.keys()]
    products = Product.objects.filter(id__in=product_ids, available=True)
    items = []
    total_quantity = 0
    total_price = 0

    for product in products:
        quantity = cart.get(str(product.id), 0)
        amount = product.price * quantity
        items.append({
            'product': product,
            'quantity': quantity,
            'amount': amount,
        })
        total_quantity += quantity
        total_price += amount

    return items, total_quantity, total_price


def index(request):
    categories = Category.objects.all()
    products = Product.objects.filter(available=True)
    cart = _get_cart(request)
    cart_quantity = sum(cart.values()) if cart else 0
    return render(request, 'catalog/index.html', {
        'categories': categories,
        'products': products,
        'cart_quantity': cart_quantity,
    })


def cart_index(request):
    items, total_quantity, total_price = _cart_items(request)
    return render(request, 'catalog/cart.html', {
        'cart_items': items,
        'cart_quantity': total_quantity,
        'cart_total': total_price,
    })


def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, available=True)
    cart = _get_cart(request)
    product_key = str(product.id)
    cart[product_key] = cart.get(product_key, 0) + 1
    _save_cart(request, cart)
    return redirect('cart_index')


def cart_remove(request, product_id):
    cart = _get_cart(request)
    product_key = str(product_id)
    if product_key in cart:
        cart.pop(product_key)
        _save_cart(request, cart)
    return redirect('cart_index')


def cart_clear(request):
    _save_cart(request, {})
    return redirect('cart_index')
