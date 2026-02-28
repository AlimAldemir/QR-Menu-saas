from django.contrib import admin
from django.utils.html import format_html
from .models import Restaurant, Table, Order, OrderItem
from .utils import generate_table_qr_code


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    """SuperAdmin - Restoran Yönetimi"""
    list_display = ['name', 'owner', 'owner_email', 'table_count', 'created_by', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'owner__username', 'owner__email']
    readonly_fields = ['slug', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Temel Bilgiler', {
            'fields': ('name', 'slug', 'description', 'owner')
        }),
        ('Yönetim', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def owner_email(self, obj):
        return obj.owner.email
    owner_email.short_description = 'Sahip E-posta'
    
    def table_count(self, obj):
        return obj.tables.count()
    table_count.short_description = 'Masa Sayısı'
    
    def has_module_permission(self, request):
        return request.user.is_superuser
    
    def save_model(self, request, obj, form, change):
        if not change:  # Yeni kayıt
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    """SuperAdmin - Masa Yönetimi"""
    list_display = ['table_number', 'restaurant', 'is_active', 'qr_code_preview', 'created_at']
    list_filter = ['restaurant', 'is_active', 'created_at']
    search_fields = ['table_number', 'restaurant__name']
    list_editable = ['is_active']
    readonly_fields = ['qr_code_preview', 'created_at']
    actions = ['generate_qr_codes']
    
    fieldsets = (
        ('Masa Bilgileri', {
            'fields': ('restaurant', 'table_number', 'is_active')
        }),
        ('QR Kod', {
            'fields': ('qr_code', 'qr_code_preview'),
        }),
        ('Tarihler', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def qr_code_preview(self, obj):
        if obj.qr_code:
            return format_html(
                '<img src="{}" width="150" height="150" /><br/>'
                '<a href="{}" target="_blank">QR Kodu İndir</a><br/>'
                '<small>URL: {}</small>',
                obj.qr_code.url,
                obj.qr_code.url,
                obj.get_menu_url()
            )
        return "QR kod henüz oluşturulmadı"
    qr_code_preview.short_description = 'QR Kod Önizleme'
    
    def generate_qr_codes(self, request, queryset):
        """Seçili masalar için QR kod oluştur"""
        count = 0
        for table in queryset:
            generate_table_qr_code(table)
            table.save()
            count += 1
        self.message_user(request, f'{count} masa için QR kod oluşturuldu.')
    generate_qr_codes.short_description = 'Seçili masalar için QR kod oluştur'
    
    def has_module_permission(self, request):
        return request.user.is_superuser
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # QR kod yoksa oluştur
        if not obj.qr_code:
            generate_table_qr_code(obj)
            obj.save()


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """SuperAdmin - Sipariş Görüntüleme (Sadece Okuma)"""
    list_display = ['order_number', 'restaurant', 'table', 'status', 'total_price', 'created_at']
    list_filter = ['status', 'restaurant', 'created_at']
    search_fields = ['order_number', 'customer_name', 'table__table_number']
    readonly_fields = ['order_number', 'restaurant', 'table', 'customer_name', 'notes', 'total_price', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Sipariş Bilgileri', {
            'fields': ('order_number', 'restaurant', 'table', 'status')
        }),
        ('Müşteri Bilgileri', {
            'fields': ('customer_name', 'notes')
        }),
        ('Fiyat', {
            'fields': ('total_price',)
        }),
        ('Tarihler', {
            'fields': ('created_at', 'updated_at'),
        }),
    )
    
    inlines = []  # OrderItem inline eklenebilir
    
    def has_module_permission(self, request):
        return request.user.is_superuser
    
    def has_add_permission(self, request):
        return False  # Siparişler müşteriler tarafından oluşturulur
    
    def has_delete_permission(self, request, obj=None):
        return False  # Siparişler silinemez


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'price', 'notes', 'get_total_price']
    can_delete = False
    
    def get_total_price(self, obj):
        return f"{obj.get_total_price()} ₺"
    get_total_price.short_description = 'Toplam'
    
    def has_add_permission(self, request, obj=None):
        return False


# OrderItemInline'ı Order admin'e ekle
OrderAdmin.inlines = [OrderItemInline]


# Admin site özelleştirmeleri
admin.site.site_header = "QR Menü - SuperAdmin Paneli"
admin.site.site_title = "QR Menü SuperAdmin"
admin.site.index_title = "Restoran ve Masa Yönetimi"
