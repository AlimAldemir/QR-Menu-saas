from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from decimal import Decimal
from .models import Restaurant, Category, UserProfile, Product, Table, Order, OrderItem
from .utils import generate_table_qr_code


def menu_view(request, slug):
    """Müşteri menü sayfası - Ana kategori listesi"""
    restaurant = get_object_or_404(Restaurant, slug=slug)
    categories = restaurant.categories.prefetch_related('products').all()
    
    context = {
        'restaurant': restaurant,
        'categories': categories,
    }
    
    return render(request, 'restaurants/menu.html', context)


def menu_with_table(request, restaurant_slug, table_number):
    """Masa bazlı menü - QR kod taratıldığında buraya yönlenir"""
    restaurant = get_object_or_404(Restaurant, slug=restaurant_slug)
    table = get_object_or_404(Table, restaurant=restaurant, table_number=table_number, is_active=True)
    
    # Session'a masa bilgisini kaydet
    request.session['current_table_id'] = table.id
    request.session['current_restaurant_id'] = restaurant.id
    
    categories = restaurant.categories.prefetch_related('products').filter(products__is_available=True).distinct()
    
    # Sepet bilgisi
    cart = request.session.get('cart', {})
    cart_count = sum(item['quantity'] for item in cart.values())
    
    context = {
        'restaurant': restaurant,
        'table': table,
        'categories': categories,
        'cart_count': cart_count,
    }
    
    return render(request, 'restaurants/menu_table.html', context)


def category_detail(request, restaurant_slug, category_slug):
    """Kategori detay sayfası - Kategoriye ait ürünleri göster"""
    restaurant = get_object_or_404(Restaurant, slug=restaurant_slug)
    category = get_object_or_404(Category, restaurant=restaurant, slug=category_slug)
    products = category.products.filter(is_available=True)
    
    # Masa bilgisi varsa al
    table_id = request.session.get('current_table_id')
    table = None
    if table_id:
        try:
            table = Table.objects.get(id=table_id, restaurant=restaurant)
        except Table.DoesNotExist:
            pass
    
    # Sepet bilgisi
    cart = request.session.get('cart', {})
    cart_count = sum(item['quantity'] for item in cart.values())
    
    context = {
        'restaurant': restaurant,
        'category': category,
        'products': products,
        'table': table,
        'cart_count': cart_count,
    }
    
    return render(request, 'restaurants/category_detail.html', context)


@require_POST
def add_to_cart(request):
    """Sepete ürün ekle (AJAX)"""
    product_id = request.POST.get('product_id')
    quantity = int(request.POST.get('quantity', 1))
    notes = request.POST.get('notes', '')
    
    try:
        product = Product.objects.get(id=product_id, is_available=True)
        
        # Session'dan sepeti al
        cart = request.session.get('cart', {})
        
        # Ürünü sepete ekle veya güncelle
        cart_key = str(product_id)
        if cart_key in cart:
            cart[cart_key]['quantity'] += quantity
            if notes:
                cart[cart_key]['notes'] = notes
        else:
            cart[cart_key] = {
                'product_id': product_id,
                'name': product.name,
                'price': str(product.price),
                'quantity': quantity,
                'notes': notes,
            }
        
        # Session'ı güncelle
        request.session['cart'] = cart
        request.session.modified = True
        
        cart_count = sum(item['quantity'] for item in cart.values())
        
        return JsonResponse({
            'success': True,
            'cart_count': cart_count,
            'message': f'{product.name} sepete eklendi'
        })
    except Product.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Ürün bulunamadı'})


def view_cart(request):
    """Sepeti görüntüle"""
    restaurant_id = request.session.get('current_restaurant_id')
    table_id = request.session.get('current_table_id')
    
    if not restaurant_id or not table_id:
        messages.error(request, 'Lütfen QR kodu taratarak menüye giriş yapın.')
        return redirect('/')
    
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    table = get_object_or_404(Table, id=table_id)
    
    cart = request.session.get('cart', {})
    cart_items = []
    total = Decimal('0.00')
    
    for item_data in cart.values():
        product = Product.objects.get(id=item_data['product_id'])
        item_total = Decimal(item_data['price']) * item_data['quantity']
        cart_items.append({
            'product': product,
            'quantity': item_data['quantity'],
            'notes': item_data['notes'],
            'item_total': item_total,
        })
        total += item_total
    
    context = {
        'restaurant': restaurant,
        'table': table,
        'cart_items': cart_items,
        'total': total,
    }
    
    return render(request, 'restaurants/cart.html', context)


@require_POST
def remove_from_cart(request, product_id):
    """Sepetten ürün çıkar"""
    cart = request.session.get('cart', {})
    cart_key = str(product_id)
    
    if cart_key in cart:
        del cart[cart_key]
        request.session['cart'] = cart
        request.session.modified = True
        messages.success(request, 'Ürün sepetten çıkarıldı.')
    
    return redirect('view_cart')


@require_POST
def place_order(request):
    """Siparişi oluştur"""
    restaurant_id = request.session.get('current_restaurant_id')
    table_id = request.session.get('current_table_id')
    
    if not restaurant_id or not table_id:
        messages.error(request, 'Lütfen QR kodu taratarak menüye giriş yapın.')
        return redirect('/')
    
    restaurant = get_object_or_404(Restaurant, id=restaurant_id)
    table = get_object_or_404(Table, id=table_id)
    cart = request.session.get('cart', {})
    
    if not cart:
        messages.error(request, 'Sepetiniz boş.')
        return redirect('view_cart')
    
    # Sipariş oluştur
    customer_name = request.POST.get('customer_name', '')
    order_notes = request.POST.get('notes', '')
    
    total_price = Decimal('0.00')
    order_items_data = []
    
    for item_data in cart.values():
        product = Product.objects.get(id=item_data['product_id'])
        item_total = Decimal(item_data['price']) * item_data['quantity']
        total_price += item_total
        order_items_data.append({
            'product': product,
            'quantity': item_data['quantity'],
            'price': Decimal(item_data['price']),
            'notes': item_data['notes'],
        })
    
    # Order oluştur
    order = Order.objects.create(
        restaurant=restaurant,
        table=table,
        customer_name=customer_name,
        notes=order_notes,
        total_price=total_price,
        status='pending'
    )
    
    # OrderItem'ları oluştur
    for item_data in order_items_data:
        OrderItem.objects.create(
            order=order,
            product=item_data['product'],
            quantity=item_data['quantity'],
            price=item_data['price'],
            notes=item_data['notes']
        )
    
    # Sepeti temizle
    request.session['cart'] = {}
    request.session.modified = True
    
    return redirect('order_success', order_number=order.order_number)


def order_success(request, order_number):
    """Sipariş başarılı sayfası"""
    order = get_object_or_404(Order, order_number=order_number)
    
    context = {
        'order': order,
    }
    
    return render(request, 'restaurants/order_success.html', context)


# Eski view'ler (artık kullanılmıyor ama tutalım)
@login_required
def reset_qr_code(request):
    """BusinessAdmin için QR kod sıfırlama - ARTIK KULLANILMIYOR (masaların QR'ı var)"""
    messages.info(request, 'QR kodlar artık masalara özel. Masa yönetimi sayfasından QR kodları yönetebilirsiniz.')
    return redirect('business_dashboard')


@login_required
def superadmin_dashboard(request):
    """SuperAdmin için özel dashboard"""
    if not request.user.is_superuser:
        messages.error(request, 'Bu sayfaya erişim yetkiniz yok.')
        return redirect('admin:index')
    
    # İstatistikler
    total_restaurants = Restaurant.objects.count()
    total_business_admins = UserProfile.objects.filter(user_type='business').count()
    total_categories = Category.objects.count()
    total_products = Product.objects.count()
    
    # Son eklenen işletmeler
    recent_restaurants = Restaurant.objects.select_related('owner').order_by('-created_at')[:10]
    
    context = {
        'total_restaurants': total_restaurants,
        'total_business_admins': total_business_admins,
        'total_categories': total_categories,
        'total_products': total_products,
        'recent_restaurants': recent_restaurants,
    }
    
    return render(request, 'restaurants/superadmin/dashboard.html', context)


@login_required
def create_business_admin(request):
    """SuperAdmin - Yeni işletme sahibi oluştur"""
    if not request.user.is_superuser:
        messages.error(request, 'Bu sayfaya erişim yetkiniz yok.')
        return redirect('admin:index')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        restaurant_name = request.POST.get('restaurant_name')
        phone = request.POST.get('phone', '')
        
        # Validasyon
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Bu kullanıcı adı zaten kullanılıyor.')
        else:
            try:
                # Kullanıcı oluştur
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )
                
                # Profile oluştur
                profile = UserProfile.objects.create(
                    user=user,
                    user_type='business',
                    phone=phone
                )
                
                # Restoran oluştur
                restaurant = Restaurant.objects.create(
                    name=restaurant_name,
                    owner=user,
                    created_by=request.user,
                    description=f"{restaurant_name} dijital menü sistemi"
                )
                
                messages.success(request, f'İşletme sahibi "{username}" başarıyla oluşturuldu!')
                return redirect('superadmin_dashboard')
            except Exception as e:
                messages.error(request, f'Hata oluştu: {str(e)}')
    
    return render(request, 'restaurants/superadmin/create_business.html')
