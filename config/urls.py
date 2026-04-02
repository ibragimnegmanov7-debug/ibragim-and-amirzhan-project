from django.contrib import admin
from django.urls import path, include

from orders import views as orders_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(('catalog.urls', 'catalog'), namespace='catalog')),
    path('media-products/', include('media_products.urls')),
    path('orders/', include('orders.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
    path('register/', orders_views.register, name='register'),
    path('profile/', orders_views.profile, name='profile'),
    path('my-orders/', orders_views.my_orders, name='my_orders'),
    path('checkout/', orders_views.checkout, name='checkout'),
]
