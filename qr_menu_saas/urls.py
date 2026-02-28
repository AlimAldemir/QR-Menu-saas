from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('business/', include('restaurants.business_urls')),  # BusinessAdmin Panel
    path('', include('restaurants.urls')),  # Müşteri menü ve diğer URL'ler
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
