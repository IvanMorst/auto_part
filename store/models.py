from django.db import models
from django.urls import reverse
from django.core.validators import MinValueValidator
from django.contrib.auth.models import User


class CarBrand(models.Model):
    name = models.CharField(max_length=100, verbose_name='Марка автомобиля', unique=True)

    class Meta:
        verbose_name = 'Марка автомобиля'
        verbose_name_plural = 'Марки автомобилей'
        ordering = ['name']

    def __str__(self):
        return self.name


class CarModel(models.Model):
    brand = models.ForeignKey(CarBrand, on_delete=models.CASCADE, verbose_name='Марка', related_name='models')
    name = models.CharField(max_length=100, verbose_name='Модель')
    production_years = models.CharField(max_length=50, verbose_name='Годы производства')
    generation = models.CharField(max_length=100, blank=True, verbose_name='Поколение')
    engine_type = models.CharField(max_length=50, blank=True, verbose_name='Тип двигателя')

    class Meta:
        verbose_name = 'Модель автомобиля'
        verbose_name_plural = 'Модели автомобилей'
        ordering = ['brand', 'name']
        unique_together = ['brand', 'name', 'production_years']

    def __str__(self):
        return f"{self.brand} {self.name} ({self.production_years})"


class Category(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название категории')
    slug = models.SlugField(max_length=200, unique=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                               related_name='children', verbose_name='Родительская категория')
    description = models.TextField(blank=True, verbose_name='Описание категории')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('store:product_list_by_category', args=[self.slug])


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE,
                                 related_name='products', verbose_name='Категория')
    name = models.CharField(max_length=200, verbose_name='Название')
    slug = models.SlugField(max_length=200)
    article = models.CharField(max_length=100, unique=True, verbose_name='Артикул')
    description = models.TextField(blank=True, verbose_name='Описание')
    price = models.DecimalField(max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0)], verbose_name='Цена')
    stock = models.PositiveIntegerField(verbose_name='Количество на складе')
    available = models.BooleanField(default=True, verbose_name='Доступен')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    updated = models.DateTimeField(auto_now=True, verbose_name='Дата обновления')

    # Связь с автомобилями (многие-ко-многим)
    compatible_cars = models.ManyToManyField(CarModel, related_name='products',
                                             blank=True, verbose_name='Совместимые автомобили')

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['name']
        indexes = [
            models.Index(fields=['id', 'slug']),
            models.Index(fields=['name']),
            models.Index(fields=['article']),
            models.Index(fields=['-created']),
            models.Index(fields=['price']),
        ]

    def __str__(self):
        return f"{self.name} ({self.article})"

    def get_absolute_url(self):
        return reverse('store:product_detail', args=[self.id, self.slug])

    @property
    def main_image(self):
        """Возвращает главное изображение товара или заглушку"""
        main_img = self.images.filter(is_main=True).first()
        if main_img:
            return main_img.image
        else:
            # Возвращаем первое изображение или None
            first_img = self.images.first()
            return first_img.image if first_img else None

    def get_image_url(self):
        """Возвращает URL изображения или заглушку"""
        image = self.main_image
        if image:
            return image.url
        else:
            return '/static/images/no-image.jpg'  # Заглушка


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='images', verbose_name='Товар')
    image = models.ImageField(upload_to='products/%Y/%m/%d/', verbose_name='Изображение')
    alt_text = models.CharField(max_length=200, blank=True, verbose_name='Альтернативный текст')
    is_main = models.BooleanField(default=False, verbose_name='Главное изображение')
    order = models.PositiveIntegerField(default=0, verbose_name='Порядок')

    class Meta:
        verbose_name = 'Изображение товара'
        verbose_name_plural = 'Изображения товаров'
        ordering = ['order', 'id']

    def __str__(self):
        return f"Изображение для {self.product.name}"

    def save(self, *args, **kwargs):
        if self.is_main:
            # Снимаем флаг главного изображения у других изображений этого товара
            ProductImage.objects.filter(product=self.product, is_main=True).update(is_main=False)
        super().save(*args, **kwargs)