from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('catalog.urls')),
    path('media-products/', include('media_products.urls')),
    path('orders/', include('orders.urls')),
]
