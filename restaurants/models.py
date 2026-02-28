from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse
import random
import string


class UserProfile(models.Model):
    """Kullanıcı profil modeli - Yetki sistemi için"""
    USER_TYPE_CHOICES = [
        ('superadmin', 'Super Admin'),
        ('business', 'Business Admin'),
        ('customer', 'Customer'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', verbose_name="Kullanıcı")
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='business', verbose_name="Kullanıcı Tipi")
    phone = models.CharField(max_length=20, blank=True, verbose_name="Telefon")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturulma Tarihi")
    
    class Meta:
        verbose_name = "Kullanıcı Profili"
        verbose_name_plural = "Kullanıcı Profilleri"
    
    def __str__(self):
        return f"{self.user.username} ({self.get_user_type_display()})"


class Restaurant(models.Model):
    """Restoran modeli - Her restoran bir kullanıcıya ait"""
    name = models.CharField(max_length=200, verbose_name="Restoran Adı")
    slug = models.SlugField(max_length=200, unique=True, verbose_name="URL Slug")
    description = models.TextField(blank=True, verbose_name="Açıklama")
    owner = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Restoran Sahibi", related_name='restaurant')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_restaurants', verbose_name="Oluşturan (SuperAdmin)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturulma Tarihi")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Güncellenme Tarihi")

    class Meta:
        verbose_name = "Restoran"
        verbose_name_plural = "Restoranlar"
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        # Slug otomatik oluşturma
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('menu', kwargs={'slug': self.slug})


class Table(models.Model):
    """Masa modeli - Her masanın kendine özel QR kodu"""
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='tables', verbose_name="Restoran")
    table_number = models.CharField(max_length=10, verbose_name="Masa Numarası")  # "1", "A1", "Balkon-3" vb.
    qr_code = models.ImageField(upload_to='table_qr_codes/', blank=True, null=True, verbose_name="Masa QR Kodu")
    is_active = models.BooleanField(default=True, verbose_name="Aktif")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturulma Tarihi")

    class Meta:
        verbose_name = "Masa"
        verbose_name_plural = "Masalar"
        unique_together = ['restaurant', 'table_number']
        ordering = ['table_number']

    def __str__(self):
        return f"{self.restaurant.name} - Masa {self.table_number}"

    def get_menu_url(self):
        """Masa için menü URL'i"""
        return f"/menu/{self.restaurant.slug}/table/{self.table_number}/"


class Category(models.Model):
    """Kategori modeli - Örn: İçecekler, Ana Yemekler"""
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='categories', verbose_name="Restoran")
    name = models.CharField(max_length=100, verbose_name="Kategori Adı")
    slug = models.SlugField(max_length=100, verbose_name="URL Slug")
    image = models.ImageField(upload_to='categories/', blank=True, null=True, verbose_name="Kategori Görseli", help_text="Menüde gösterilecek kategori görseli")
    order = models.PositiveIntegerField(default=0, verbose_name="Sıralama")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturulma Tarihi")

    class Meta:
        verbose_name = "Kategori"
        verbose_name_plural = "Kategoriler"
        ordering = ['order', 'name']
        unique_together = [['restaurant', 'name'], ['restaurant', 'slug']]

    def save(self, *args, **kwargs):
        # Slug otomatik oluşturma
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.restaurant.name} - {self.name}"
    
    def get_absolute_url(self):
        return reverse('category_detail', kwargs={'restaurant_slug': self.restaurant.slug, 'category_slug': self.slug})


class Product(models.Model):
    """Ürün modeli - Menüdeki her bir ürün"""
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name="Kategori")
    name = models.CharField(max_length=200, verbose_name="Ürün Adı")
    description = models.TextField(blank=True, verbose_name="Açıklama")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Fiyat")
    image = models.ImageField(upload_to='products/', blank=True, null=True, verbose_name="Görsel")
    is_available = models.BooleanField(default=True, verbose_name="Stokta Var")
    order = models.PositiveIntegerField(default=0, verbose_name="Sıralama")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturulma Tarihi")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Güncellenme Tarihi")

    class Meta:
        verbose_name = "Ürün"
        verbose_name_plural = "Ürünler"
        ordering = ['order', 'name']

    def __str__(self):
        return f"{self.name} - {self.price} ₺"


class Order(models.Model):
    """Sipariş modeli"""
    STATUS_CHOICES = [
        ('pending', 'Bekliyor'),
        ('preparing', 'Hazırlanıyor'),
        ('ready', 'Hazır'),
        ('delivered', 'Teslim Edildi'),
        ('cancelled', 'İptal'),
    ]
    
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='orders', verbose_name="Restoran")
    table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name='orders', verbose_name="Masa")
    order_number = models.CharField(max_length=20, unique=True, verbose_name="Sipariş Numarası")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Durum")
    customer_name = models.CharField(max_length=100, blank=True, verbose_name="Müşteri Adı")
    notes = models.TextField(blank=True, verbose_name="Notlar")
    total_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Toplam Fiyat")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Sipariş Zamanı")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Güncellenme Zamanı")

    class Meta:
        verbose_name = "Sipariş"
        verbose_name_plural = "Siparişler"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order_number} - {self.restaurant.name} - Masa {self.table.table_number}"

    def save(self, *args, **kwargs):
        # Otomatik sipariş numarası oluştur
        if not self.order_number:
            from datetime import datetime
            date_str = datetime.now().strftime('%Y%m%d')
            random_str = ''.join(random.choices(string.digits, k=4))
            self.order_number = f"ORD-{date_str}-{random_str}"
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    """Sipariş kalemi modeli"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name="Sipariş")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Ürün")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Adet")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Birim Fiyat")  # Sipariş anındaki fiyat
    notes = models.CharField(max_length=200, blank=True, verbose_name="Notlar")  # "Az acılı", "Soğansız" vb.

    class Meta:
        verbose_name = "Sipariş Kalemi"
        verbose_name_plural = "Sipariş Kalemleri"

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"

    def get_total_price(self):
        """Kaleme ait toplam fiyat"""
        return self.price * self.quantity
