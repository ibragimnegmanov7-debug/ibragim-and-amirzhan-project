from decimal import Decimal, InvalidOperation

from django.core.paginator import Paginator
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Catalog, Product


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
    products = Product.objects.filter(id__in=product_ids, is_active=True)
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
    categories = Catalog.objects.all()
    products = Product.objects.filter(is_active=True)

    q = request.GET.get('q', '').strip()
    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q))

    cart = _get_cart(request)
    cart_quantity = sum(cart.values()) if cart else 0
    return render(request, 'catalog/index.html', {
        'categories': categories,
        'products': products,
        'cart_quantity': cart_quantity,
    })


def product_list_by_category(request, slug):
    catalog_obj = get_object_or_404(Catalog, slug=slug)
    qs = Product.objects.filter(catalog=catalog_obj, is_active=True)
    qs = qs.select_related('catalog').prefetch_related('images')

    q = request.GET.get('q', '').strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))

    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()

    try:
        if min_price:
            qs = qs.filter(price__gte=Decimal(min_price))
        if max_price:
            qs = qs.filter(price__lte=Decimal(max_price))
    except (InvalidOperation, ValueError):
        pass

    if request.GET.get('in_stock') == '1':
        qs = qs.filter(stock__gt=0)

    sort = request.GET.get('sort', '')
    if sort == 'price_asc':
        qs = qs.order_by('price')
    elif sort == 'price_desc':
        qs = qs.order_by('-price')
    elif sort == 'new':
        qs = qs.order_by('-id')
    else:
        qs = qs.order_by('name')

    paginator = Paginator(qs, 8)
    page_obj = paginator.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)
    qs_params = params.urlencode()

    return render(request, 'catalog/product_list.html', {
        'catalog': catalog_obj,
        'page_obj': page_obj,
        'qs_params': qs_params,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, 'catalog/product_detail.html', {
        'product': product,
    })


def cart_index(request):
    items, total_quantity, total_price = _cart_items(request)
    return render(request, 'catalog/cart.html', {
        'cart_items': items,
        'cart_quantity': total_quantity,
        'cart_total': total_price,
    })


def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = _get_cart(request)
    product_key = str(product.id)
    current_quantity = cart.get(product_key, 0)

    if product.stock == 0:
        messages.warning(request, f'Товар "{product.name}" отсутствует на складе.')
        return redirect('catalog:cart_index')

    if current_quantity >= product.stock:
        messages.warning(request, f'Нельзя добавить больше {product.stock} шт. товара "{product.name}".')
        return redirect('catalog:cart_index')

    cart[product_key] = current_quantity + 1
    _save_cart(request, cart)
    return redirect('catalog:cart_index')


def cart_remove(request, product_id):
    cart = _get_cart(request)
    product_key = str(product_id)
    if product_key in cart:
        cart.pop(product_key)
        _save_cart(request, cart)
    return redirect('catalog:cart_index')


def cart_clear(request):
    _save_cart(request, {})
    return redirect('catalog:cart_index')
