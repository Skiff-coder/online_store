from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/step1/', views.checkout_step1, name='checkout_step1'),
    path('checkout/step2/', views.checkout_step2, name='checkout_step2'),
    path('checkout/step3/', views.checkout_step3, name='checkout_step3'),
    path('checkout/step4/', views.checkout_step4, name='checkout_step4'),
    path('payment/', views.payment, name='payment'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
]