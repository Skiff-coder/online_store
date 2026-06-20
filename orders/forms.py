from django import forms
from .models import Order


class OrderForm(forms.ModelForm):
    """Форма для оформления заказа (шаг 1 - данные пользователя)"""

    class Meta:
        model = Order
        fields = ['city', 'address', 'comment']
        widgets = {
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите город'}),
            'address': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Введите адрес доставки'}),
            'comment': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Комментарий к заказу (необязательно)'}),
        }
        labels = {
            'city': 'Город',
            'address': 'Адрес доставки',
            'comment': 'Комментарий',
        }


class DeliveryForm(forms.Form):
    """Форма выбора способа доставки (шаг 2)"""
    DELIVERY_CHOICES = (
        ('standard', 'Стандартная доставка'),
        ('express', 'Экспресс-доставка (+500 ₽)'),
    )

    delivery_method = forms.ChoiceField(
        choices=DELIVERY_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='Способ доставки'
    )


class PaymentForm(forms.Form):
    """Форма выбора способа оплаты (шаг 3)"""
    PAYMENT_CHOICES = (
        ('card', 'Онлайн картой'),
        ('account', 'Онлайн со случайного чужого счёта'),
    )

    payment_method = forms.ChoiceField(
        choices=PAYMENT_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='Способ оплаты'
    )