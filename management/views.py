from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Sum, Q, Avg, Max, Min
from django.utils import timezone
from datetime import timedelta, datetime
from decimal import Decimal
from users.decorators import manager_required
from orders.models import Order, OrderItem
from store.models import Product, Category, CarBrand, CarModel
from django.contrib.auth.models import User
from django.core.paginator import Paginator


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
        'product__id', 'product__name', 'product__article'
    ).annotate(
        total_sold=Sum('quantity'),
        total_revenue=Sum('price')
    ).order_by('-total_sold')[:10]

    # Товары с низким остатком
    low_stock = Product.objects.filter(stock__lt=10, stock__gt=0).order_by('stock')[:10]
    out_of_stock = Product.objects.filter(stock=0)

    # Активные пользователи (сделали заказ за последние 30 дней)
    active_customers = User.objects.filter(
        orders__created__date__gte=month_ago
    ).distinct().count()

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
        'active_customers': active_customers,
    }

    return render(request, 'management/dashboard.html', context)


@manager_required
def order_list(request):
    """Список всех заказов для менеджера"""
    orders = Order.objects.all().order_by('-created')
    status_choices = Order.STATUS_CHOICES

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

    # Пагинация
    paginator = Paginator(orders, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'orders': page_obj,
        'status_choices': status_choices,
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
            Q(description__icontains(search_query))
        )

    # Сортировка
    sort_by = request.GET.get('sort', 'name')
    if sort_by == 'name':
        products = products.order_by('name')
    elif sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    elif sort_by == 'stock_asc':
        products = products.order_by('stock')
    elif sort_by == 'stock_desc':
        products = products.order_by('-stock')
    elif sort_by == 'newest':
        products = products.order_by('-created')

    categories = Category.objects.all()

    # Пагинация
    paginator = Paginator(products, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Статистика товаров
    total_products = Product.objects.count()
    available_products = Product.objects.filter(stock__gt=0).count()
    low_stock_products = Product.objects.filter(stock__lt=10, stock__gt=0).count()
    out_of_stock_products = Product.objects.filter(stock=0).count()

    context = {
        'products': page_obj,
        'categories': categories,
        'category_filter': category_filter,
        'stock_filter': stock_filter,
        'search_query': search_query,
        'sort_by': sort_by,
        'total_products': total_products,
        'available_products': available_products,
        'low_stock_products': low_stock_products,
        'out_of_stock_products': out_of_stock_products,
    }
    return render(request, 'management/product_list.html', context)


@manager_required
def product_detail(request, product_id):
    """Детальная информация о товаре для менеджера"""
    product = get_object_or_404(
        Product.objects.select_related('category')
        .prefetch_related('images', 'compatible_cars', 'compatible_cars__brand'),
        id=product_id
    )

    # Статистика продаж этого товара
    order_items = OrderItem.objects.filter(product=product)
    total_sold = order_items.aggregate(total=Sum('quantity'))['total'] or 0
    total_revenue = order_items.aggregate(total=Sum('price'))['total'] or 0

    # Последние продажи
    recent_sales = order_items.select_related('order').order_by('-order__created')[:10]

    # Продажи по месяцам
    sales_by_month = order_items.extra(
        select={'month': "DATE_FORMAT(order__created, '%%Y-%%m')"}
    ).values('month').annotate(
        quantity_sold=Sum('quantity'),
        revenue=Sum('price')
    ).order_by('-month')[:12]

    context = {
        'product': product,
        'total_sold': total_sold,
        'total_revenue': total_revenue,
        'recent_sales': recent_sales,
        'sales_by_month': sales_by_month,
    }
    return render(request, 'management/product_detail.html', context)


@manager_required
def sales_statistics(request):
    """Статистика продаж"""
    from django.db import connection, models
    from django.db.models import F, Func, Value, CharField
    from django.db.models.functions import ExtractYear, ExtractMonth, ExtractHour

    # Период
    period = request.GET.get('period', 'month')  # day, week, month, year
    today = timezone.now().date()

    if period == 'day':
        start_date = today
        group_by = 'hour'
    elif period == 'week':
        start_date = today - timedelta(days=7)
        group_by = 'day'
    elif period == 'year':
        start_date = today - timedelta(days=365)
        group_by = 'month'
    else:  # month
        start_date = today - timedelta(days=30)
        group_by = 'day'

    # 1. ОБЩАЯ СТАТИСТИКА
    # Получаем оплаченные заказы за период
    paid_orders = Order.objects.filter(
        created__date__gte=start_date,
        paid=True
    )

    # Количество заказов
    total_orders = paid_orders.count()

    # Выручка - суммируем цену всех товаров в заказах
    total_revenue_result = OrderItem.objects.filter(
        order__created__date__gte=start_date,
        order__paid=True
    ).aggregate(total=Sum(F('price') * F('quantity')))

    total_revenue = total_revenue_result['total'] or Decimal('0')

    # Товаров продано
    total_items_result = OrderItem.objects.filter(
        order__created__date__gte=start_date,
        order__paid=True
    ).aggregate(total=Sum('quantity'))

    total_items_sold = total_items_result['total'] or 0

    # 2. ПРОДАЖИ ПО ДАТАМ
    # Получаем оплаченные заказы для группировки
    paid_orders_for_grouping = Order.objects.filter(
        created__date__gte=start_date,
        paid=True
    )

    # Используем Django ORM для форматирования дат без raw SQL
    if group_by == 'hour':
        # Группировка по часам
        orders_by_date = paid_orders_for_grouping.annotate(
            hour=ExtractHour('created')
        ).values('hour').annotate(
            date=models.Value('', output_field=CharField()),  # Заглушка
            total_orders=Count('id')
        )

        # Вручную собираем данные
        sales_by_date_dict = {}
        for item in orders_by_date:
            hour = item['hour']
            date_key = f"{hour:02d}:00"

            # Получаем заказы для этого часа
            hour_orders = paid_orders_for_grouping.filter(
                created__hour=hour
            )

            # Считаем выручку и количество товаров
            hour_revenue = Decimal('0')
            hour_items = 0

            for order in hour_orders:
                order_items = OrderItem.objects.filter(order=order)
                hour_revenue += sum(item.price * item.quantity for item in order_items)
                hour_items += sum(item.quantity for item in order_items)

            sales_by_date_dict[date_key] = {
                'date': date_key,
                'total_orders': item['total_orders'],
                'total_revenue': hour_revenue,
                'total_items': hour_items
            }

        sales_by_date = sorted(sales_by_date_dict.values(), key=lambda x: x['date'])

    elif group_by == 'day':
        # Группировка по дням - используем TruncDate для PostgreSQL
        from django.db.models.functions import TruncDate

        orders_by_date = paid_orders_for_grouping.annotate(
            date_trunc=TruncDate('created')
        ).values('date_trunc').annotate(
            total_orders=Count('id')
        ).order_by('date_trunc')

        # Вручную собираем данные
        sales_by_date_dict = {}
        for item in orders_by_date:
            date_key = item['date_trunc']

            # Получаем заказы для этого дня
            day_orders = paid_orders_for_grouping.filter(
                created__date=date_key
            )

            # Считаем выручку и количество товаров
            day_revenue = Decimal('0')
            day_items = 0

            for order in day_orders:
                order_items = OrderItem.objects.filter(order=order)
                day_revenue += sum(item.price * item.quantity for item in order_items)
                day_items += sum(item.quantity for item in order_items)

            sales_by_date_dict[date_key] = {
                'date': date_key,
                'total_orders': item['total_orders'],
                'total_revenue': day_revenue,
                'total_items': day_items
            }

        sales_by_date = sorted(sales_by_date_dict.values(), key=lambda x: x['date'])

    elif group_by == 'month':
        # Группировка по месяцам
        from django.db.models.functions import TruncMonth

        orders_by_date = paid_orders_for_grouping.annotate(
            month_trunc=TruncMonth('created')
        ).values('month_trunc').annotate(
            total_orders=Count('id')
        ).order_by('month_trunc')

        # Вручную собираем данные
        sales_by_date_dict = {}
        for item in orders_by_date:
            month_key = item['month_trunc']

            # Получаем заказы для этого месяца
            month_orders = paid_orders_for_grouping.filter(
                created__year=month_key.year,
                created__month=month_key.month
            )

            # Считаем выручку и количество товаров
            month_revenue = Decimal('0')
            month_items = 0

            for order in month_orders:
                order_items = OrderItem.objects.filter(order=order)
                month_revenue += sum(item.price * item.quantity for item in order_items)
                month_items += sum(item.quantity for item in order_items)

            # Форматируем месяц для отображения
            month_display = month_key.strftime('%m.%Y')

            sales_by_date_dict[month_display] = {
                'date': month_display,
                'total_orders': item['total_orders'],
                'total_revenue': month_revenue,
                'total_items': month_items
            }

        sales_by_date = sorted(sales_by_date_dict.values(),
                               key=lambda x: datetime.strptime(x['date'], '%m.%Y'))

    else:
        sales_by_date = []

    # 3. ТОП КАТЕГОРИЙ
    top_categories = OrderItem.objects.filter(
        order__created__date__gte=start_date,
        order__paid=True
    ).select_related('product__category').values(
        'product__category__name'
    ).annotate(
        total_revenue=Sum(F('price') * F('quantity')),
        total_sold=Sum('quantity')
    ).order_by('-total_revenue')[:10]

    # 4. ТОП ТОВАРОВ
    top_products = OrderItem.objects.filter(
        order__created__date__gte=start_date,
        order__paid=True
    ).select_related('product').values(
        'product__name', 'product__article'
    ).annotate(
        total_revenue=Sum(F('price') * F('quantity')),
        total_sold=Sum('quantity')
    ).order_by('-total_revenue')[:10]

    # 5. СТАТИСТИКА ПО СТАТУСАМ
    all_orders = Order.objects.filter(created__date__gte=start_date)

    orders_by_status = []
    status_choices = Order.STATUS_CHOICES

    for status_code, status_name in status_choices:
        orders_with_status = all_orders.filter(status=status_code)
        count = orders_with_status.count()

        # Считаем выручку для заказов этого статуса
        status_revenue = Decimal('0')
        for order in orders_with_status:
            order_items = OrderItem.objects.filter(order=order)
            status_revenue += sum(item.price * item.quantity for item in order_items)

        orders_by_status.append({
            'status': status_code,
            'count': count,
            'total_revenue': status_revenue,
            'status_name': status_name
        })

    # 6. РАСЧЕТ СРЕДНЕГО ЧЕКА
    avg_order_value = Decimal('0')
    if total_orders > 0 and total_revenue > 0:
        avg_order_value = total_revenue / Decimal(str(total_orders))

    context = {
        'period': period,
        'start_date': start_date,
        'end_date': today,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'total_items_sold': total_items_sold,
        'sales_by_date': sales_by_date,
        'top_categories': list(top_categories),
        'top_products': list(top_products),
        'orders_by_status': orders_by_status,
        'status_choices': status_choices,
        'avg_order_value': avg_order_value,
        'group_by': group_by,
    }

    return render(request, 'management/sales_statistics.html', context)

@manager_required
def customer_statistics(request):
    """Статистика по покупателям"""

    # Общая статистика по покупателям
    total_customers = User.objects.filter(groups__name='Customers').count()

    # Активные покупатели (с заказами за последние 30 дней)
    active_customers = User.objects.filter(
        orders__created__date__gte=timezone.now().date() - timedelta(days=30)
    ).distinct().count()

    # Покупатели с наибольшим количеством заказов
    top_customers = User.objects.filter(
        orders__isnull=False
    ).annotate(
        order_count=Count('orders'),
        total_spent=Sum('orders__items__price'),
        last_order=Max('orders__created')
    ).order_by('-total_spent')[:10]

    # Распределение по количеству заказов
    customers_by_orders = User.objects.filter(
        orders__isnull=False
    ).values(
        'orders__count'
    ).annotate(
        customer_count=Count('id')
    ).order_by('orders__count')

    context = {
        'total_customers': total_customers,
        'active_customers': active_customers,
        'inactive_customers': total_customers - active_customers,
        'top_customers': top_customers,
        'customers_by_orders': customers_by_orders,
    }
    return render(request, 'management/customer_statistics.html', context)