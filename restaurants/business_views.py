from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, Count
from django.views.decorators.http import require_POST
from decimal import Decimal
from .models import Restaurant, Category, Product, Table, Order, OrderItem
from .decorators import business_admin_required
from .utils import generate_table_qr_code


@business_admin_required
def business_dashboard(request):
    """BusinessAdmin Dashboard - İstatistikler ve Genel Bakış"""
    restaurant = request.user.restaurant
    
    # İstatistikler
    total_categories = restaurant.categories.count()
    total_products = Product.objects.filter(category__restaurant=restaurant).count()
    total_tables = restaurant.tables.count()
    
    # Bugünkü siparişler
    from datetime import date
    today_orders = restaurant.orders.filter(created_at__date=date.today())
    pending_orders_count = today_orders.filter(status='pending').count()
    
    # Bugünkü gelir
    today_revenue = today_orders.filter(status__in=['delivered']).aggregate(
        total=Sum('total_price')
    )['total'] or Decimal('0.00')
    
    # Son siparişler
    recent_orders = restaurant.orders.order_by('-created_at')[:10]
    
    context = {
        'restaurant': restaurant,
        'total_categories': total_categories,
        'total_products': total_products,
        'total_tables': total_tables,
        'pending_orders_count': pending_orders_count,
        'today_revenue': today_revenue,
        'recent_orders': recent_orders,
    }
    
    return render(request, 'business/dashboard.html', context)


@business_admin_required
def category_list(request):
    """Kategori Listesi ve Yönetimi"""
    restaurant = request.user.restaurant
    categories = restaurant.categories.annotate(product_count=Count('products')).order_by('order', 'name')
    
    context = {
        'restaurant': restaurant,
        'categories': categories,
    }
    
    return render(request, 'business/categories.html', context)


@business_admin_required
def category_create(request):
    """Yeni Kategori Oluştur"""
    if request.method == 'POST':
        name = request.POST.get('name')
        order = request.POST.get('order', 0)
        image = request.FILES.get('image')
        
        if name:
            category = Category.objects.create(
                restaurant=request.user.restaurant,
                name=name,
                order=order,
                image=image
            )
            messages.success(request, f'"{category.name}" kategorisi oluşturuldu.')
            return redirect('business_categories')
        else:
            messages.error(request, 'Kategori adı gereklidir.')
    
    return redirect('business_categories')


@business_admin_required
def category_edit(request, pk):
    """Kategori Düzenle"""
    restaurant = request.user.restaurant
    category = get_object_or_404(Category, pk=pk, restaurant=restaurant)
    
    if request.method == 'POST':
        category.name = request.POST.get('name', category.name)
        category.order = request.POST.get('order', category.order)
        
        if 'image' in request.FILES:
            category.image = request.FILES['image']
        
        category.save()
        messages.success(request, f'"{category.name}" güncellendi.')
        return redirect('business_categories')
    
    return redirect('business_categories')


@business_admin_required
@require_POST
def category_delete(request, pk):
    """Kategori Sil"""
    restaurant = request.user.restaurant
    category = get_object_or_404(Category, pk=pk, restaurant=restaurant)
    name = category.name
    category.delete()
    messages.success(request, f'"{name}" kategorisi silindi.')
    return redirect('business_categories')


@business_admin_required
def product_list(request):
    """Ürün Listesi"""
    restaurant = request.user.restaurant
    products = Product.objects.filter(category__restaurant=restaurant).select_related('category').order_by('category__order', 'order', 'name')
    categories = restaurant.categories.all()
    
    context = {
        'restaurant': restaurant,
        'products': products,
        'categories': categories,
    }
    
    return render(request, 'business/products.html', context)


@business_admin_required
def product_create(request):
    """Yeni Ürün Oluştur"""
    if request.method == 'POST':
        category_id = request.POST.get('category')
        name = request.POST.get('name')
        description = request.POST.get('description', '')
        price = request.POST.get('price')
        order = request.POST.get('order', 0)
        is_available = request.POST.get('is_available') == 'on'
        image = request.FILES.get('image')
        
        if category_id and name and price:
            try:
                category = Category.objects.get(pk=category_id, restaurant=request.user.restaurant)
                product = Product.objects.create(
                    category=category,
                    name=name,
                    description=description,
                    price=price,
                    order=order,
                    is_available=is_available,
                    image=image
                )
                messages.success(request, f'"{product.name}" ürünü oluşturuldu.')
            except Category.DoesNotExist:
                messages.error(request, 'Geçersiz kategori.')
        else:
            messages.error(request, 'Tüm gerekli alanları doldurun.')
    
    return redirect('business_products')


@business_admin_required
def product_edit(request, pk):
    """Ürün Düzenle"""
    restaurant = request.user.restaurant
    product = get_object_or_404(Product, pk=pk, category__restaurant=restaurant)
    
    if request.method == 'POST':
        category_id = request.POST.get('category')
        
        if category_id:
            try:
                category = Category.objects.get(pk=category_id, restaurant=restaurant)
                product.category = category
            except Category.DoesNotExist:
                messages.error(request, 'Geçersiz kategori.')
                return redirect('business_products')
        
        product.name = request.POST.get('name', product.name)
        product.description = request.POST.get('description', product.description)
        product.price = request.POST.get('price', product.price)
        product.order = request.POST.get('order', product.order)
        product.is_available = request.POST.get('is_available') == 'on'
        
        if 'image' in request.FILES:
            product.image = request.FILES['image']
        
        product.save()
        messages.success(request, f'"{product.name}" güncellendi.')
    
    return redirect('business_products')


@business_admin_required
@require_POST
def product_delete(request, pk):
    """Ürün Sil"""
    restaurant = request.user.restaurant
    product = get_object_or_404(Product, pk=pk, category__restaurant=restaurant)
    name = product.name
    product.delete()
    messages.success(request, f'"{name}" ürünü silindi.')
    return redirect('business_products')


@business_admin_required
def table_list(request):
    """Masa Listesi ve QR Kodları"""
    restaurant = request.user.restaurant
    tables = restaurant.tables.order_by('table_number')
    
    context = {
        'restaurant': restaurant,
        'tables': tables,
    }
    
    return render(request, 'business/tables.html', context)


@business_admin_required
def table_create(request):
    """Yeni Masa Oluştur"""
    if request.method == 'POST':
        table_number = request.POST.get('table_number')
        
        if table_number:
            if Table.objects.filter(restaurant=request.user.restaurant, table_number=table_number).exists():
                messages.error(request, f'Masa {table_number} zaten mevcut.')
            else:
                table = Table.objects.create(
                    restaurant=request.user.restaurant,
                    table_number=table_number
                )
                # QR kod oluştur
                generate_table_qr_code(table)
                table.save()
                messages.success(request, f'Masa {table_number} oluşturuldu.')
        else:
            messages.error(request, 'Masa numarası gereklidir.')
    
    return redirect('business:tables')


@business_admin_required
@require_POST
def table_delete(request, pk):
    """Masa Sil"""
    restaurant = request.user.restaurant
    table = get_object_or_404(Table, pk=pk, restaurant=restaurant)
    number = table.table_number
    table.delete()
    messages.success(request, f'Masa {number} silindi.')
    return redirect('business_tables')


@business_admin_required
def order_list(request):
    """Sipariş Listesi"""
    restaurant = request.user.restaurant
    
    # Filtre
    status_filter = request.GET.get('status', 'all')
    
    orders = restaurant.orders.select_related('table').prefetch_related('items__product').order_by('-created_at')
    
    if status_filter != 'all':
        orders = orders.filter(status=status_filter)
    
    context = {
        'restaurant': restaurant,
        'orders': orders,
        'status_filter': status_filter,
    }
    
    return render(request, 'business/orders.html', context)


@business_admin_required
def order_detail(request, pk):
    """Sipariş Detayı"""
    restaurant = request.user.restaurant
    order = get_object_or_404(Order, pk=pk, restaurant=restaurant)
    
    context = {
        'restaurant': restaurant,
        'order': order,
    }
    
    return render(request, 'business/order_detail.html', context)


@business_admin_required
@require_POST
def order_update_status(request, pk):
    """Sipariş Durumu Güncelle (AJAX)"""
    restaurant = request.user.restaurant
    order = get_object_or_404(Order, pk=pk, restaurant=restaurant)
    
    new_status = request.POST.get('status')
    
    if new_status in dict(Order.STATUS_CHOICES).keys():
        order.status = new_status
        order.save()
        return JsonResponse({'success': True, 'status': order.get_status_display()})
    
    return JsonResponse({'success': False, 'error': 'Geçersiz durum'})
