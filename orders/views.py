from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from .models import Order, OrderItem
from store.models import Product
from cart.cart import Cart


@login_required
def order_create(request):
    cart = Cart(request)

    if not cart:
        messages.error(request, 'Ваша корзина пуста')
        return redirect('cart:cart_detail')

    if request.method == 'POST':
        # Создаем заказ
        order = Order.objects.create(
            user=request.user,
            first_name=request.POST.get('first_name'),
            last_name=request.POST.get('last_name'),
            email=request.POST.get('email'),
            phone=request.POST.get('phone'),
            address=request.POST.get('address'),
            city=request.POST.get('city'),
            postal_code=request.POST.get('postal_code'),
            notes=request.POST.get('notes', '')
        )

        # Создаем элементы заказа
        for item in cart:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                price=item['price'],
                quantity=item['quantity']
            )

            # Обновляем количество товара на складе
            product = item['product']
            product.stock -= item['quantity']
            product.save()

        # Очищаем корзину
        cart.clear()

        messages.success(request, f'Заказ #{order.id} успешно создан!')
        return redirect('orders:order_detail', order_id=order.id)

    return render(request, 'orders/create.html', {'cart': cart})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'orders/detail.html', {'order': order})


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created')
    return render(request, 'orders/list.html', {'orders': orders})