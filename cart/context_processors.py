from .models import Cart


def cart(request):
    """Контекст-процессор для корзины"""
    if request.user.is_authenticated:
        cart_obj, created = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.save()
            session_key = request.session.session_key
        cart_obj, created = Cart.objects.get_or_create(session_key=session_key)

    return {
        'cart': cart_obj,
        'cart_total_items': cart_obj.get_total_items(),
        'cart_total_price': cart_obj.get_total_price(),
    }