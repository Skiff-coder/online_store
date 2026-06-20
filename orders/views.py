from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.db import transaction
from cart.models import Cart, CartItem
from .models import Order, OrderItem
from .forms import OrderForm, DeliveryForm, PaymentForm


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


def calculate_delivery_price(total_price):
    """
    Расчёт стоимости доставки
    - Если сумма заказа < 2000 ₽ - доставка 200 ₽
    - Если сумма заказа >= 2000 ₽ - доставка бесплатная
    - Для экспресс-доставки + 500 ₽
    """
    FREE_DELIVERY_THRESHOLD = 2000
    STANDARD_DELIVERY_PRICE = 200
    EXPRESS_EXTRA_PRICE = 500

    if total_price >= FREE_DELIVERY_THRESHOLD:
        delivery_price = 0
    else:
        delivery_price = STANDARD_DELIVERY_PRICE

    return delivery_price


def checkout_step1(request):
    """Шаг 1 оформления заказа - данные пользователя"""
    cart = get_cart(request)

    if cart.get_total_items() == 0:
        messages.warning(request, 'Корзина пуста!')
        return redirect('cart:cart_detail')

    if request.user.is_authenticated:
        initial_data = {
            'city': getattr(request.user, 'city', ''),
            'address': getattr(request.user, 'address', ''),
        }
    else:
        initial_data = {}

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            request.session['order_data'] = {
                'city': form.cleaned_data['city'],
                'address': form.cleaned_data['address'],
                'comment': form.cleaned_data['comment'],
            }
            return redirect('orders:checkout_step2')
    else:
        form = OrderForm(initial=initial_data)

    return render(request, 'orders/checkout_step1.html', {
        'form': form,
        'cart': cart,
    })


def checkout_step2(request):
    """Шаг 2 - выбор способа доставки"""
    cart = get_cart(request)

    if 'order_data' not in request.session:
        return redirect('orders:checkout_step1')

    if request.method == 'POST':
        form = DeliveryForm(request.POST)
        if form.is_valid():
            request.session['order_data']['delivery_method'] = form.cleaned_data['delivery_method']
            return redirect('orders:checkout_step3')
    else:
        form = DeliveryForm()

    total_price = cart.get_total_price()
    delivery_price = calculate_delivery_price(total_price)

    return render(request, 'orders/checkout_step2.html', {
        'form': form,
        'cart': cart,
        'total_price': total_price,
        'delivery_price': delivery_price,
    })


def checkout_step3(request):
    """Шаг 3 - выбор способа оплаты"""
    cart = get_cart(request)

    if 'order_data' not in request.session:
        return redirect('orders:checkout_step1')

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            request.session['order_data']['payment_method'] = form.cleaned_data['payment_method']
            return redirect('orders:checkout_step4')
    else:
        form = PaymentForm()

    total_price = cart.get_total_price()
    delivery_price = calculate_delivery_price(total_price)

    return render(request, 'orders/checkout_step3.html', {
        'form': form,
        'cart': cart,
        'total_price': total_price,
        'delivery_price': delivery_price,
    })


def checkout_step4(request):
    """Шаг 4 - подтверждение заказа"""
    cart = get_cart(request)

    if 'order_data' not in request.session:
        return redirect('orders:checkout_step1')

    order_data = request.session['order_data']
    total_price = cart.get_total_price()
    delivery_price = calculate_delivery_price(total_price)


    if request.method == 'POST':
        # Проверяем, что корзина не пуста
        if cart.items.count() == 0:
            messages.error(request, 'Корзина пуста!')
            return redirect('cart:cart_detail')

        with transaction.atomic():
            # Создаём заказ
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                total_price=total_price,
                delivery_price=delivery_price,
                delivery_method=order_data.get('delivery_method', 'standard'),
                payment_method=order_data.get('payment_method', 'card'),
                city=order_data.get('city', ''),
                address=order_data.get('address', ''),
                comment=order_data.get('comment', ''),
                status='pending',
            )

            # Переносим товары из корзины в заказ
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    quantity=cart_item.quantity,
                    price=cart_item.price,
                )
                print(f"Перенесён товар: {cart_item.product.name}")

            # Проверяем, что товары добавились в заказ
            print(f"Товаров в заказе: {order.items.count()}")

            # Очищаем корзину ТОЛЬКО ПОСЛЕ переноса товаров
            cart.items.all().delete()

            # Сохраняем ID заказа в сессию
            request.session['order_id'] = order.id

            # ВАЖНО: конвертируем Decimal в float для JSON-сериализации
            request.session['payment_data'] = {
                'order_id': order.id,
                'total_price': float(total_price + delivery_price),
            }

            # Очищаем данные заказа из сессии
            if 'order_data' in request.session:
                del request.session['order_data']

            messages.success(request, 'Заказ создан! Перейдите к оплате.')
            return redirect('orders:payment')

    return render(request, 'orders/checkout_step4.html', {
        'cart': cart,
        'order_data': order_data,
        'total_price': total_price,
        'delivery_price': delivery_price,
    })


def payment(request):
    """Страница оплаты заказа"""
    order_id = request.session.get('order_id')
    if not order_id:
        messages.warning(request, 'Заказ не найден')
        return redirect('cart:cart_detail')

    order = get_object_or_404(Order, id=order_id)
    payment_data = request.session.get('payment_data', {})

    if request.method == 'POST':
        card_number = request.POST.get('card_number', '').strip()

        # Валидация: только цифры, не длиннее 8
        if not card_number.isdigit() or len(card_number) > 8:
            messages.error(request, 'Некорректный номер карты/счёта')
            return render(request, 'orders/payment.html', {
                'order': order,
                'total_price': payment_data.get('total_price', order.total_price),
            })

        # Проверка на чётность
        if int(card_number) % 2 != 0:
            messages.error(request, 'Номер должен быть чётным')
            return render(request, 'orders/payment.html', {
                'order': order,
                'total_price': payment_data.get('total_price', order.total_price),
            })

        # Имитация оплаты
        if card_number.endswith('0'):
            order.status = 'failed'
            order.error_text = 'Ошибка оплаты: номер заканчивается на 0'
            order.save()
            messages.error(request, 'Ошибка оплаты!')
        else:
            order.status = 'paid'
            order.error_text = ''
            order.save()
            messages.success(request, 'Оплата прошла успешно!')

        return redirect('orders:order_detail', order_id=order.id)

    return render(request, 'orders/payment.html', {
        'order': order,
        'total_price': payment_data.get('total_price', order.total_price),
    })


def order_detail(request, order_id):
    """Детальная страница заказа"""
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'orders/order_detail.html', {'order': order})