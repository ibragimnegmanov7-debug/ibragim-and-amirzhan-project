from django.urls import path
from . import views

app_name = 'catalog'

urlpatterns = [
    path('', views.index, name='catalog_index'),
    path('category/<path:slug>/', views.product_list_by_category, name='product_list_by_category'),
    path('product/<path:slug>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart_index, name='cart_index'),
    path('cart/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('cart/clear/', views.cart_clear, name='cart_clear'),
]
