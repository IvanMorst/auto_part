import django_filters
from django import forms
from .models import Product, Category, CarBrand, CarModel


class ProductFilter(django_filters.FilterSet):
    price_min = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='gte',
        label='Минимальная цена',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'От',
            'min': '0'
        })
    )

    price_max = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='lte',
        label='Максимальная цена',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'До',
            'min': '0'
        })
    )

    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.all(),
        label='Категория',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    car_brand = django_filters.ModelChoiceFilter(
        field_name='compatible_cars__brand',
        queryset=CarBrand.objects.all(),
        label='Марка автомобиля',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    car_model = django_filters.ModelChoiceFilter(
        field_name='compatible_cars',
        queryset=CarModel.objects.all(),
        label='Модель автомобиля',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    in_stock = django_filters.BooleanFilter(
        field_name='stock',
        lookup_expr='gt',
        label='Только в наличии',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    class Meta:
        model = Product
        fields = ['category', 'car_brand', 'car_model', 'in_stock']