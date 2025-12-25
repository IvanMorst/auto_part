from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from store.models import Product
from .cart import Cart
from .forms import CartAddProductForm


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    form = CartAddProductForm(request.POST)

    if form.is_valid():
        cd = form.cleaned_data
        # Используем override_quantity=False для добавления, а не замены
        cart.add(
            product=product,
            quantity=cd['quantity'],
            override_quantity=cd['override']
        )

    # Возвращаем на страницу, откуда пришел запрос
    redirect_url = request.META.get('HTTP_REFERER', 'cart:cart_detail')
    return redirect(redirect_url)


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)

    removed = cart.remove(product)

    if removed:
        messages.success(request, f'Товар "{product.name}" удален из корзины')
    else:
        messages.error(request, 'Не удалось удалить товар из корзины')

    return redirect('cart:cart_detail')


def cart_detail(request):
    cart = Cart(request)

    # Создаем формы для обновления количества для каждого товара
    for item in cart:
        item['update_quantity_form'] = CartAddProductForm(initial={
            'quantity': item['quantity'],
            'override': True
        })

    return render(request, 'cart/detail.html', {'cart': cart})