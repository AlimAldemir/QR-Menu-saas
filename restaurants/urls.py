from django.urls import path
from . import views

urlpatterns = [
    # Customer menu - Table based
    path('menu/<slug:restaurant_slug>/table/<str:table_number>/', views.menu_with_table, name='menu_table'),
    path('menu/<slug:restaurant_slug>/category/<slug:category_slug>/', views.category_detail, name='category_detail'),
    
    # Cart & Order
    path('cart/add/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('order/place/', views.place_order, name='place_order'),
    path('order/success/<str:order_number>/', views.order_success, name='order_success'),
    
    # Old URLs (kept for compatibility)
    path('menu/<slug:slug>/', views.menu_view, name='menu'),
    
    # SuperAdmin (kept from old system)
    path('superadmin/', views.superadmin_dashboard, name='superadmin_dashboard'),
    path('superadmin/create-business/', views.create_business_admin, name='create_business_admin'),
]
