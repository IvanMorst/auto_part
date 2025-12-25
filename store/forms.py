from django import forms
from django.core.validators import MinValueValidator, MaxValueValidator
from .models import Product


class SearchForm(forms.Form):
    query = forms.CharField(
        max_length=100,
        required=False,
        label='Поиск',
        widget=forms.TextInput(attrs={
            'placeholder': 'Поиск товаров...',
            'class': 'form-control'
        })
    )


class PriceFilterForm(forms.Form):
    price_min = forms.DecimalField(
        required=False,
        min_value=0,
        max_value=1000000,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'От',
            'min': '0'
        }),
        label='Минимальная цена'
    )

    price_max = forms.DecimalField(
        required=False,
        min_value=0,
        max_value=1000000,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'До',
            'min': '0'
        }),
        label='Максимальная цена'
    )

    def clean(self):
        cleaned_data = super().clean()
        price_min = cleaned_data.get('price_min')
        price_max = cleaned_data.get('price_max')

        if price_min and price_max and price_min > price_max:
            raise forms.ValidationError("Минимальная цена не может быть больше максимальной")

        return cleaned_data