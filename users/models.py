# Кастомная модель пользователя для интернет-магазина.
# Вход выполняется по email вместо username.

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


# ============================================================
# 1. МЕНЕДЖЕР ПОЛЬЗОВАТЕЛЕЙ (UserManager)
#    Переопределяем стандартный менеджер, чтобы он работал с email,
#    а не с username.
# ============================================================
class UserManager(BaseUserManager):
    """
    Кастомный менеджер для модели User.
    Использует email как основной идентификатор вместо username.
    """

    def create_user(self, email, password=None, **extra_fields):
        """
        Создаёт и возвращает обычного пользователя.
        - email: обязательное поле
        - password: пароль (можно None для неактивных пользователей)
        - extra_fields: дополнительные поля (first_name, last_name, phone, avatar...)
        """
        # Проверяем, что email передан
        if not email:
            raise ValueError('Email обязателен для регистрации')

        # Нормализуем email (приводим к нижнему регистру доменную часть)
        email = self.normalize_email(email)

        # Создаём объект пользователя (пока без сохранения в БД)
        user = self.model(email=email, **extra_fields)

        # Хешируем пароль и сохраняем пользователя
        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Создаёт и возвращает суперпользователя (администратора).
        Автоматически устанавливает флаги is_staff и is_superuser в True.
        """
        # Устанавливаем права администратора
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        # Если флаги почему-то установлены в False — выбрасываем ошибку
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Суперпользователь должен иметь is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Суперпользователь должен иметь is_superuser=True.')

        # Используем общий метод create_user для создания
        return self.create_user(email, password, **extra_fields)


# ============================================================
# 2. МОДЕЛЬ ПОЛЬЗОВАТЕЛЯ (User)
#    Наследуемся от AbstractUser, чтобы сохранить всю стандартную
#    функциональность Django (права, группы, сессии и т.д.),
#    но заменяем username на email.
# ============================================================
class User(AbstractUser):
    """
    Кастомная модель пользователя.
    Вход выполняется по email, поле username удалено.
    """

    # Удаляем поле username (оно нам не нужно)
    username = None

    # Поле email — обязательное и уникальное (будет использоваться для входа)
    email = models.EmailField(
        unique=True,
        verbose_name='Email',
        help_text='Введите ваш email. Он будет использоваться для входа.'
    )

    # Указываем, что поле для входа — это email
    USERNAME_FIELD = 'email'

    # Поля, которые обязательно нужно заполнить при создании пользователя
    # (через createsuperuser или форму регистрации)
    REQUIRED_FIELDS = ['first_name', 'last_name']

    # Дополнительные поля для профиля
    phone = models.CharField(
        max_length=20,
        blank=True,  # может быть пустым в форме
        null=True,   # может быть NULL в БД
        verbose_name='Телефон'
    )

    avatar = models.ImageField(
        upload_to='avatars/',   # папка для загрузки (media/avatars/)
        blank=True,
        null=True,
        verbose_name='Аватар'
    )

    # Подключаем наш кастомный менеджер
    objects = UserManager()

    def __str__(self):
        """
        Строковое представление пользователя (для админки и логов).
        Возвращаем email, чтобы было понятно, о ком идёт речь.
        """
        return self.email