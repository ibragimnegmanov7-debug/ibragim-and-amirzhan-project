from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render

from catalog.models import Product
from .forms import OrderForm, ProfileForm
from .models import Order, OrderItem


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
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'orders/index.html', {
        'orders': orders,
    })


def register(request):
    if request.user.is_authenticated:
        return redirect('catalog:catalog_index')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно.')
            return redirect('catalog:catalog_index')
    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {
        'form': form,
    })


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные профиля обновлены.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)

    return render(request, 'profile.html', {
        'profile_form': form,
    })


@login_required
def my_orders(request):
    orders = request.user.orders.order_by('-created_at').prefetch_related('items')
    return render(request, 'orders/my_orders.html', {
        'orders': orders,
    })


def checkout(request):
    cart = _get_cart(request)
    items, total_quantity, total_price = _cart_items(request)

    if not items:
        messages.warning(request, 'Ваша корзина пуста. Добавьте товары, чтобы оформить заказ.')
        return redirect('catalog:cart_index')

    for item in items:
        product = item['product']
        if item['quantity'] > product.stock:
            messages.error(request, f'Недостаточно товара "{product.name}" в наличии.')
            return redirect('catalog:cart_index')

    if request.method == 'POST':
        form = OrderForm(request.POST, user=request.user)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
                if not order.customer_name:
                    order.customer_name = request.user.username
                if not order.email:
                    order.email = request.user.email
            order.save()
            for item in items:
                product = item['product']
                OrderItem.objects.create(
                    order=order,
                    name=product.name,
                    quantity=item['quantity'],
                    price=product.price,
                )
                if product.stock >= item['quantity']:
                    product.stock -= item['quantity']
                    product.save(update_fields=['stock'])
            _save_cart(request, {})
            messages.success(request, 'Заказ оформлен успешно.')
            return render(request, 'orders/checkout_success.html', {
                'order': order,
            })
    else:
        initial = {}
        if request.user.is_authenticated:
            initial['customer_name'] = request.user.username
            initial['email'] = request.user.email
        form = OrderForm(user=request.user, initial=initial)

    return render(request, 'orders/checkout.html', {
        'cart_items': items,
        'total_price': total_price,
        'form': form,
    })
