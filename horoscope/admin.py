from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import HoroscopeRequest, UserProfile

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Профили'

class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)

@admin.register(HoroscopeRequest)
class HoroscopeRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'zodiac_sign', 'period', 'created_at', 'ip_address']
    list_filter = ['zodiac_sign', 'period', 'created_at']
    search_fields = ['user__username', 'ip_address']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'birth_date', 'birth_place', 'sun_sign', 'created_at']
    list_filter = ['sun_sign', 'created_at']
    search_fields = ['user__username', 'birth_place']
    readonly_fields = ['created_at', 'updated_at']

# Перерегистрируем UserAdmin
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)