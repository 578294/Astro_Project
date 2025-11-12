# horoscope/models.py - ИСПРАВЛЕННАЯ ВЕРСИЯ
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')

    birth_date = models.DateField(null=True, blank=True, verbose_name="Дата рождения")
    birth_time = models.TimeField(null=True, blank=True, verbose_name="Время рождения")
    birth_place = models.CharField(max_length=100, blank=True, verbose_name="Место рождения")
    city = models.CharField(max_length=100, blank=True, verbose_name="Город")
    country = models.CharField(max_length=100, blank=True, verbose_name="Страна")

    sun_sign = models.CharField(max_length=20, blank=True, verbose_name='Солнечный знак')
    moon_sign = models.CharField(max_length=20, blank=True, verbose_name='Лунный знак')
    rising_sign = models.CharField(max_length=20, blank=True, verbose_name='Восходящий знак')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Профиль пользователя"
        verbose_name_plural = "Профили пользователей"

    def __str__(self):
        return f"Профиль {self.user.username}"

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()


class HoroscopeRequest(models.Model):
    PERIOD_CHOICES = [
        ('today', 'Сегодня'),
        ('tomorrow', 'Завтра'),
        ('week', 'Неделя'),
        ('month', 'Месяц'),
        ('year', 'Год'),
    ]

    ZODIAC_CHOICES = [
        ('aries', 'Овен'),
        ('taurus', 'Телец'),
        ('gemini', 'Близнецы'),
        ('cancer', 'Рак'),
        ('leo', 'Лев'),
        ('virgo', 'Дева'),
        ('libra', 'Весы'),
        ('scorpio', 'Скорпион'),
        ('sagittarius', 'Стрелец'),
        ('capricorn', 'Козерог'),
        ('aquarius', 'Водолей'),
        ('pisces', 'Рыбы'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='horoscope_requests')
    zodiac_sign = models.CharField(max_length=20, choices=ZODIAC_CHOICES)
    period = models.CharField(max_length=20, choices=PERIOD_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Запрос гороскопа"
        verbose_name_plural = "Запросы гороскопов"

    def __str__(self):
        user_info = self.user.username if self.user else "Аноним"
        return f"{self.get_zodiac_sign_display()} - {self.get_period_display()} ({user_info})"

    def get_zodiac_emoji(self):
        """Получить эмодзи для знака зодиака"""
        emoji_map = {
            'aries': '♈', 'taurus': '♉', 'gemini': '♊', 'cancer': '♋',
            'leo': '♌', 'virgo': '♍', 'libra': '♎', 'scorpio': '♏',
            'sagittarius': '♐', 'capricorn': '♑', 'aquarius': '♒', 'pisces': '♓'
        }
        return emoji_map.get(self.zodiac_sign, '')