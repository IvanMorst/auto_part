from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from django.core.paginator import Paginator
from django.db.models import Count
from .models import Product, Category, CarBrand, CarModel
from .filters import ProductFilter
from django.contrib.auth import logout
from django.shortcuts import redirect

def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True).select_related('category').prefetch_related('compatible_cars')
    car_brands = CarBrand.objects.all()

    # Поиск по запросу
    search_query = request.GET.get('q', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(article__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    # Фильтрация по категории
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    # Применение фильтров
    product_filter = ProductFilter(request.GET, queryset=products)
    products = product_filter.qs

    # Сортировка
    sort = request.GET.get('sort', 'name')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'name':
        products = products.order_by('name')
    elif sort == 'newest':
        products = products.order_by('-created')
    else:
        products = products.order_by('name')

    # Пагинация
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'category': category,
        'categories': categories,
        'car_brands': car_brands,
        'page_obj': page_obj,
        'filter': product_filter,
        'search_query': search_query,
        'current_sort': sort,
    }
    return render(request, 'store/product/list.html', context)


def product_detail(request, id, slug):
    product = get_object_or_404(
        Product.objects.select_related('category')
        .prefetch_related('images', 'compatible_cars'),
        id=id, slug=slug, available=True
    )

    # Похожие товары
    similar_products = Product.objects.filter(
        category=product.category,
        available=True
    ).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'similar_products': similar_products,
    }
    return render(request, 'store/product/detail.html', context)
def custom_logout(request):
    logout(request)
    return redirect('store:product_list')

def search_products(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(available=True)

    def custom_logout(request):
        logout(request)
        return redirect('store:product_list')
    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(article__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query) |
            Q(compatible_cars__name__icontains=query) |
            Q(compatible_cars__brand__name__icontains=query)
        ).distinct()

    # Сортировка для поиска
    sort = request.GET.get('sort', 'name')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'name':
        products = products.order_by('name')
    elif sort == 'newest':
        products = products.order_by('-created')

    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'products': page_obj,
        'query': query,
        'current_sort': sort,
        'results_count': products.count(),
    }
    return render(request, 'store/product/search.html', context)