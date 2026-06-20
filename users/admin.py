from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


class CustomUserAdmin(UserAdmin):
    """
    Кастомная админка для модели User.
    Отображаем только нужные поля.
    """
    # Поля, которые видны в списке пользователей
    list_display = ('id', 'email', 'first_name', 'last_name', 'phone', 'is_staff')

    # Поля, по которым можно искать
    search_fields = ('email', 'first_name', 'last_name', 'phone')

    # Фильтры в правой панели
    list_filter = ('is_staff', 'is_superuser', 'is_active')

    # Порядок сортировки по умолчанию
    ordering = ('email',)

    # Поля, которые отображаются при редактировании пользователя
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Личная информация', {'fields': ('first_name', 'last_name', 'phone', 'avatar')}),
        ('Права доступа', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Важные даты', {'fields': ('last_login', 'date_joined')}),
    )

    # Поля, которые отображаются при создании нового пользователя
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'first_name', 'last_name', 'phone', 'password1', 'password2'),
        }),
    )


# Регистрируем модель User с нашей кастомной админкой
admin.site.register(User, CustomUserAdmin)