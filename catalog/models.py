from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название')
    slug = models.SlugField(unique=True, max_length=200, verbose_name='Slug')
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='children',
        verbose_name='Родительская категория'
    )
    icon = models.ImageField(
        upload_to='category_icons/',
        blank=True,
        null=True,
        verbose_name='Иконка'
    )
    is_active = models.BooleanField(default=True, verbose_name='Активна')
    is_deleted = models.BooleanField(default=False, verbose_name='Удалена')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создана')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлена')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('catalog:category_detail', args=[self.slug])

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название')
    slug = models.SlugField(unique=True, max_length=200, verbose_name='Slug')
    description = models.TextField(verbose_name='Описание')
    short_description = models.CharField(
        max_length=300,
        blank=True,
        verbose_name='Краткое описание'
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name='Категория'
    )
    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True,
        verbose_name='Главное изображение'
    )
    sort_order = models.IntegerField(default=0, verbose_name='Индекс сортировки')
    purchase_count = models.IntegerField(default=0, verbose_name='Количество покупок')
    is_limited = models.BooleanField(default=False, verbose_name='Ограниченный тираж')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    is_deleted = models.BooleanField(default=False, verbose_name='Удалён')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлён')

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['-sort_order', '-purchase_count']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('catalog:product_detail', args=[self.slug])

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class ProductImage(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='Товар'
    )
    image = models.ImageField(upload_to='products/', verbose_name='Изображение')
    is_main = models.BooleanField(default=False, verbose_name='Основное')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')

    class Meta:
        verbose_name = 'Изображение товара'
        verbose_name_plural = 'Изображения товаров'

    def __str__(self):
        return f'Изображение для {self.product.name}'


class ProductAttribute(models.Model):
    ATTR_TYPES = (
        ('text', 'Текст'),
        ('select', 'Выпадающий список'),
        ('checkbox', 'Галочка'),
    )

    name = models.CharField(max_length=100, verbose_name='Название характеристики')
    slug = models.SlugField(max_length=100, verbose_name='Slug')
    type = models.CharField(max_length=20, choices=ATTR_TYPES, default='text', verbose_name='Тип')
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='attributes',
        verbose_name='Товар'
    )
    value = models.CharField(max_length=500, verbose_name='Значение')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создано')

    class Meta:
        verbose_name = 'Характеристика'
        verbose_name_plural = 'Характеристики'
        unique_together = ('product', 'slug')

    def __str__(self):
        return f'{self.name}: {self.value}'