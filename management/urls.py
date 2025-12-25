from django.urls import path
from . import views

app_name = 'management'

urlpatterns = [
    path('', views.manager_dashboard, name='dashboard'),
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('products/', views.product_list, name='product_list'),
    path('products/<int:product_id>/', views.product_detail, name='product_detail'),
    path('statistics/', views.sales_statistics, name='sales_statistics'),
    path('statistics/customers/', views.customer_statistics, name='customer_statistics'),
]