from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Product, Category


def product_list(request):
    """Список товаров с фильтрацией и сортировкой"""
    products = Product.objects.filter(is_active=True, is_deleted=False)

    # Поиск по названию
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(name__icontains=search_query)

    # Фильтр по категории
    category_slug = request.GET.get('category', '')
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug, is_active=True)
        products = products.filter(category=category)

    # Фильтр по цене
    price_min = request.GET.get('price_min', '')
    price_max = request.GET.get('price_max', '')
    if price_min:
        products = products.filter(price__gte=price_min)
    if price_max:
        products = products.filter(price__lte=price_max)

    # Сортировка
    sort = request.GET.get('sort', '-sort_order')
    allowed_sorts = {
        'price': 'price',
        '-price': '-price',
        'purchase_count': '-purchase_count',
        '-purchase_count': '-purchase_count',
        'created_at': '-created_at',
        '-created_at': '-created_at',
        'sort_order': '-sort_order',
    }
    if sort in allowed_sorts:
        products = products.order_by(allowed_sorts[sort])
    else:
        products = products.order_by('-sort_order', '-purchase_count')

    # Пагинация
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    # Категории для фильтра
    categories = Category.objects.filter(is_active=True, is_deleted=False, parent=None)

    context = {
        'products': page_obj,
        'categories': categories,
        'search_query': search_query,
        'category_slug': category_slug,
        'price_min': price_min,
        'price_max': price_max,
        'sort': sort,
    }
    return render(request, 'catalog/product_list.html', context)


def product_detail(request, slug):
    """Детальная страница товара"""
    product = get_object_or_404(
        Product,
        slug=slug,
        is_active=True,
        is_deleted=False
    )
    return render(request, 'catalog/product_detail.html', {'product': product})