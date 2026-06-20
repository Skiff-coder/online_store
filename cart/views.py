from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from catalog.models import Product
from .models import Cart, CartItem


def get_cart(request):
    """Получить или создать корзину для текущего пользователя/сессии"""
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.save()
            session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key)

    return cart


def cart_detail(request):
    """Страница корзины"""
    cart = get_cart(request)
    context = {
        'cart': cart,
    }
    return render(request, 'cart/cart_detail.html', context)


def cart_add(request, product_slug):
    """Добавить товар в корзину"""
    product = get_object_or_404(Product, slug=product_slug, is_active=True)
    cart = get_cart(request)

    # Проверяем, есть ли уже этот товар в корзине
    cart_item = CartItem.objects.filter(cart=cart, product=product).first()

    if cart_item:
        # Если есть — увеличиваем количество
        cart_item.quantity += 1
        cart_item.save()
        messages.success(request, f'Количество товара "{product.name}" увеличено')
    else:
        # Если нет — создаём новый
        cart_item = CartItem.objects.create(
            cart=cart,
            product=product,
            price=product.price,
            quantity=1
        )
        messages.success(request, f'Товар "{product.name}" добавлен в корзину')

    return redirect('cart:cart_detail')


def cart_remove(request, item_id):
    """Удалить товар из корзины"""
    cart = get_cart(request)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
    product_name = cart_item.product.name
    cart_item.delete()

    messages.success(request, f'Товар "{product_name}" удален из корзины')
    return redirect('cart:cart_detail')


def cart_update(request, item_id):
    """Обновить количество товара в корзине"""
    cart = get_cart(request)
    cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)

    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()

    return redirect('cart:cart_detail')