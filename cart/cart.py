from decimal import Decimal
from django.conf import settings
from store.models import Product
from .models import SavedCart


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.user = request.user
        cart = self.session.get(settings.CART_SESSION_ID)

        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}

        self.cart = cart

        # Для авторизованных пользователей синхронизируем с базой
        if self.user.is_authenticated:
            self._sync_with_db()

    def _sync_with_db(self):
        """Синхронизирует сессионную корзину с сохраненной в БД"""
        try:
            saved_cart = SavedCart.objects.get(user=self.user)
            db_cart = saved_cart.cart_data

            if not self.cart and db_cart:
                # Если в сессии пусто, но в БД есть данные - восстанавливаем
                self.cart = db_cart
                self.session[settings.CART_SESSION_ID] = db_cart
                self.save()
            elif self.cart and db_cart:
                # Если есть и в сессии и в БД - объединяем
                self._merge_carts(db_cart)
            elif self.cart and not db_cart:
                # Если в сессии есть, но в БД нет - сохраняем в БД
                self._save_to_db()

        except SavedCart.DoesNotExist:
            # Если сохраненной корзины нет, создаем её
            if self.cart:
                self._save_to_db()

    def _merge_carts(self, db_cart):
        """Объединяет корзину из БД с текущей сессионной"""
        merged = db_cart.copy()

        for product_id, item_data in self.cart.items():
            if product_id in merged:
                # Берем максимальное количество из двух корзин
                merged[product_id]['quantity'] = max(
                    merged[product_id]['quantity'],
                    item_data['quantity']
                )
            else:
                merged[product_id] = item_data

        self.cart = merged
        self.session[settings.CART_SESSION_ID] = merged
        self.save()
        self._save_to_db()

    def _save_to_db(self):
        """Сохраняет корзину в базу данных"""
        if self.user.is_authenticated:
            SavedCart.objects.update_or_create(
                user=self.user,
                defaults={'cart_data': self.cart}
            )

    def add(self, product, quantity=1, override_quantity=False):
        product_id = str(product.id)

        if product_id not in self.cart:
            self.cart[product_id] = {
                'quantity': 0,
                'price': str(product.price)
            }

        if override_quantity:
            self.cart[product_id]['quantity'] = quantity
        else:
            self.cart[product_id]['quantity'] += quantity

        self.save()

        # Сохраняем в БД если пользователь авторизован
        if self.user.is_authenticated:
            self._save_to_db()

    def save(self):
        self.session.modified = True

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

            # Обновляем в БД если пользователь авторизован
            if self.user.is_authenticated:
                self._save_to_db()

            return True
        return False

    def clear(self):
        if settings.CART_SESSION_ID in self.session:
            del self.session[settings.CART_SESSION_ID]
            self.save()

        # Очищаем в БД если пользователь авторизован
        if self.user.is_authenticated:
            SavedCart.objects.filter(user=self.user).delete()

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        cart = self.cart.copy()

        for product in products:
            product_id = str(product.id)
            if product_id in cart:
                cart[product_id]['product'] = product

        for item in cart.values():
            if 'product' in item:  # Проверяем что товар существует
                item['price'] = Decimal(item['price'])
                item['total_price'] = item['price'] * item['quantity']
                yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        total = Decimal('0')
        for item in self.cart.values():
            total += Decimal(item['price']) * item['quantity']
        return total