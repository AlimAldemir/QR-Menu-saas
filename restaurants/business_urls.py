from django.urls import path
from . import business_views

app_name = 'business'

urlpatterns = [
    # Dashboard
    path('', business_views.business_dashboard, name='dashboard'),
    
    # Categories
    path('categories/', business_views.category_list, name='categories'),
    path('categories/create/', business_views.category_create, name='category_create'),
    path('categories/<int:pk>/edit/', business_views.category_edit, name='category_edit'),
    path('categories/<int:pk>/delete/', business_views.category_delete, name='category_delete'),
    
    # Products
    path('products/', business_views.product_list, name='products'),
    path('products/create/', business_views.product_create, name='product_create'),
    path('products/<int:pk>/edit/', business_views.product_edit, name='product_edit'),
    path('products/<int:pk>/delete/', business_views.product_delete, name='product_delete'),
    
    # Tables
    path('tables/', business_views.table_list, name='tables'),
    path('tables/create/', business_views.table_create, name='table_create'),
    path('tables/<int:pk>/delete/', business_views.table_delete, name='table_delete'),
    
    # Orders
    path('orders/', business_views.order_list, name='orders'),
    path('orders/<int:pk>/', business_views.order_detail, name='order_detail'),
    path('orders/<int:pk>/update-status/', business_views.order_update_status, name='order_update_status'),
]
