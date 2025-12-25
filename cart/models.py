from django.db import models
from django.conf import settings
import json


class SavedCart(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='savedcart'
    )
    cart_data = models.JSONField(default=dict)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Сохраненная корзина'
        verbose_name_plural = 'Сохраненные корзины'

    def __str__(self):
        return f'Корзина пользователя {self.user.username}'