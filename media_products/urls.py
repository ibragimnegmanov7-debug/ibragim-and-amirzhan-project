from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='media_products_index'),
]
