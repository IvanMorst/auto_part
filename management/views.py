from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta
from users.decorators import manager_required
from orders.models import Order, OrderItem
from store.models import Product, Category
from django.contrib.auth.models import User
from orders.models import Order


@manager_required
def manager_dashboard(request):
    """Панель управления менеджера"""

    # Статистика за сегодня
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

    # Статистика заказов
    orders_today = Order.objects.filter(created__date=today)
    orders_week = Order.objects.filter(created__date__gte=week_ago)
    orders_month = Order.objects.filter(created__date__gte=month_ago)

    # Статистика по статусам
    status_stats = Order.objects.values('status').annotate(
        count=Count('id'),
        total=Sum('items__price')
    )

    # Популярные товары
    popular_products = OrderItem.objects.values(
        'product__name', 'product__article'
    ).annotate(
        total_sold=Sum('quantity'),
        total_revenue=Sum('price')
    ).order_by('-total_sold')[:10]

    # Товары с низким остатком
    low_stock = Product.objects.filter(stock__lt=10, stock__gt=0).order_by('stock')[:10]
    out_of_stock = Product.objects.filter(stock=0)

    context = {
        'orders_today_count': orders_today.count(),
        'orders_today_total': orders_today.aggregate(total=Sum('items__price'))['total'] or 0,
        'orders_week_count': orders_week.count(),
        'orders_week_total': orders_week.aggregate(total=Sum('items__price'))['total'] or 0,
        'orders_month_count': orders_month.count(),
        'orders_month_total': orders_month.aggregate(total=Sum('items__price'))['total'] or 0,
        'status_stats': status_stats,
        'popular_products': popular_products,
        'low_stock': low_stock,
        'out_of_stock_count': out_of_stock.count(),
        'total_products': Product.objects.count(),
        'total_customers': User.objects.filter(groups__name='Customers').count(),
    }

    return render(request, 'management/dashboard.html', context)


@manager_required
def order_list(request):
    """Список всех заказов для менеджера"""
    orders = Order.objects.all().order_by('-created')
    status_choices = Order.STATUS_CHOICES  # Добавляем эту строку
    # Фильтрация
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)

    # Поиск
    search_query = request.GET.get('q', '')
    if search_query:
        orders = orders.filter(
            Q(id__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    context = {
        'orders': orders,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'management/order_list.html', context)


@manager_required
def order_detail(request, order_id):
    """Детальная информация о заказе для менеджера"""
    order = get_object_or_404(Order, id=order_id)

    if request.method == 'POST':
        # Обновление статуса
        new_status = request.POST.get('status')
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            messages.success(request, f'Статус заказа #{order.id} изменен на {order.get_status_display()}')

        # Обновление оплаты
        if 'paid' in request.POST:
            order.paid = True
            messages.success(request, f'Заказ #{order.id} отмечен как оплаченный')
        elif 'unpaid' in request.POST:
            order.paid = False
            messages.success(request, f'Заказ #{order.id} отмечен как неоплаченный')

        order.save()
        return redirect('management:order_detail', order_id=order.id)

    context = {
        'order': order,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'management/order_detail.html', context)


@manager_required
def product_list(request):
    """Список товаров для менеджера"""
    products = Product.objects.all().select_related('category').prefetch_related('compatible_cars')

    # Фильтрация
    category_filter = request.GET.get('category', '')
    if category_filter:
        products = products.filter(category_id=category_filter)

    stock_filter = request.GET.get('stock', '')
    if stock_filter == 'low':
        products = products.filter(stock__lt=10, stock__gt=0)
    elif stock_filter == 'out':
        products = products.filter(stock=0)
    elif stock_filter == 'available':
        products = products.filter(stock__gt=0)

    # Поиск
    search_query = request.GET.get('q', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(article__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    categories = Category.objects.all()

    context = {
        'products': products,
        'categories': categories,
        'category_filter': category_filter,
        'stock_filter': stock_filter,
        'search_query': search_query,
    }
    return render(request, 'management/product_list.html', context)


@manager_required
def product_detail(request, product_id):
    """Детальная информация о товаре для менеджера"""
    product = get_object_or_404(
        Product.objects.select_related('category')
        .prefetch_related('images', 'compatible_cars'),
        id=product_id
    )

    # Статистика продаж этого товара
    order_items = OrderItem.objects.filter(product=product)
    total_sold = order_items.aggregate(total=Sum('quantity'))['total'] or 0
    total_revenue = order_items.aggregate(total=Sum('price'))['total'] or 0

    context = {
        'product': product,
        'total_sold': total_sold,
        'total_revenue': total_revenue,
        'order_items': order_items[:10],  # Последние 10 продаж
    }
    return render(request, 'management/product_detail.html', context)


@manager_required
def sales_statistics(request):
    """Статистика продаж"""

    # Статистика за период
    period = request.GET.get('period', 'month')  # day, week, month, year
    today = timezone.now().date()

    if period == 'day':
        start_date = today
        date_format = '%H:00'
    elif period == 'week':
        start_date = today - timedelta(days=7)
        date_format = '%d.%m'
    elif period == 'year':
        start_date = today - timedelta(days=365)
        date_format = '%m.%Y'
    else:  # month
        start_date = today - timedelta(days=30)
        date_format = '%d.%m'

    # Продажи по датам
    sales_by_date = Order.objects.filter(
        created__date__gte=start_date,
        paid=True
    ).extra(
        select={'date': f"DATE_FORMAT(created, '{date_format}')"}
    ).values('date').annotate(
        total_orders=Count('id'),
        total_revenue=Sum('items__price'),
        total_items=Sum('items__quantity')
    ).order_by('date')

    # Топ категорий
    top_categories = OrderItem.objects.filter(
        order__created__date__gte=start_date,
        order__paid=True
    ).values(
        'product__category__name'
    ).annotate(
        total_revenue=Sum('price'),
        total_sold=Sum('quantity')
    ).order_by('-total_revenue')[:10]

    context = {

        'period': period,
        'sales_by_date': sales_by_date,
        'top_categories': top_categories,
        'start_date': start_date,
        'end_date': today,
    }
    return render(request, 'management/sales_statistics.html', context)
context = {

    }
