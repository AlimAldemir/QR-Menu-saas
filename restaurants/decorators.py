from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def business_admin_required(view_func):
    """
    BusinessAdmin yetkisi kontrolü için decorator.
    Kullanıcı giriş yapmış ve business tipinde olmalı.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Lütfen giriş yapın.')
            return redirect('admin:login')
        
        if not hasattr(request.user, 'profile') or request.user.profile.user_type != 'business':
            messages.error(request, 'Bu sayfaya erişim yetkiniz yok.')
            return redirect('admin:index')
        
        if not hasattr(request.user, 'restaurant'):
            messages.error(request, 'Restoranınız bulunamadı.')
            return redirect('admin:index')
        
        return view_func(request, *args, **kwargs)
    
    return wrapper
