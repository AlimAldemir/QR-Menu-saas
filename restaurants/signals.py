from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Restaurant, UserProfile


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Yeni kullanıcı oluşturulduğunda otomatik olarak profile oluştur.
    Superuser'lar için profile oluşturulmaz.
    """
    if created and not instance.is_superuser:
        # Business admin olarak profile oluştur
        UserProfile.objects.create(
            user=instance,
            user_type='business'
        )


@receiver(post_save, sender=UserProfile)
def create_restaurant_on_profile_creation(sender, instance, created, **kwargs):
    """
    Profile oluşturulduğunda, eğer business admin ise restoran oluştur.
    """
    if created and instance.user_type == 'business':
        # Eğer restoranı yoksa oluştur
        if not Restaurant.objects.filter(owner=instance.user).exists():
            Restaurant.objects.create(
                name=f"{instance.user.username}'in Restoranı",
                owner=instance.user,
                description="Hoş geldiniz! Lütfen restoran bilgilerinizi güncelleyin."
            )
