import uuid

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt

from memberships.models import Subscription, Tariff
from .models import Payment, PromoCode, PromoCodeUsage


def _get_yookassa_client():
    try:
        from yookassa import Configuration, Payment as YooPayment
        Configuration.configure(
            settings.YOOKASSA_SHOP_ID,
            settings.YOOKASSA_SECRET_KEY,
        )
        return YooPayment
    except Exception:
        return None


@login_required
def init_payment(request, tariff_id):
    tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
    idempotence_key = str(uuid.uuid4())
    promo = None
    discount = 0
    amount = tariff.yookassa_price
    promo_code = request.POST.get('promo_code', '').strip() if request.method == 'POST' else request.GET.get('promo_code', '').strip()
    if promo_code:
        promo = PromoCode.objects.filter(code__iexact=promo_code).first()
        if promo and promo.is_valid() and not PromoCodeUsage.objects.filter(promo_code=promo, user=request.user).exists():
            if promo.discount_percent:
                discount = tariff.yookassa_price * promo.discount_percent / 100
            elif promo.discount_amount:
                discount = promo.discount_amount
            amount = max(tariff.yookassa_price - discount, 0)
        else:
            messages.error(request, 'Промокод недействителен, уже использован или истёк.')
            return redirect('buy_tariff', tariff_id=tariff.id)

    payment = Payment.objects.create(
        user=request.user,
        amount=amount,
        status='pending',
        idempotence_key=idempotence_key,
    )
    if promo and discount:
        PromoCodeUsage.objects.create(
            promo_code=promo,
            user=request.user,
            payment=payment,
            discount_applied=discount,
        )
        promo.used_count += 1
        promo.save(update_fields=['used_count'])

    yoo_payment_cls = _get_yookassa_client()
    if yoo_payment_cls is None:
        messages.error(request, 'Платёжная система временно недоступна.')
        return redirect('tariffs')

    try:
        yoo_payment = yoo_payment_cls.create({
            'amount': {'value': str(amount), 'currency': 'RUB'},
            'confirmation': {
                'type': 'redirect',
                'return_url': request.build_absolute_uri(reverse('payment_success')),
            },
            'capture': True,
            'description': f'Оплата тарифа {tariff.name}',
            'metadata': {
                'payment_id': str(payment.id),
                'user_id': str(request.user.id),
                'tariff_id': str(tariff.id),
            },
        }, idempotence_key)

        payment.yookassa_payment_id = yoo_payment.id
        payment.yookassa_confirmation_url = yookassa_confirmation_url = yoo_payment.confirmation.confirmation_url
        payment.save(update_fields=['yookassa_payment_id', 'yookassa_confirmation_url'])

        return redirect(yookassa_confirmation_url)
    except Exception as e:
        messages.error(request, f'Ошибка при создании платежа: {e}')
        return redirect('tariffs')


@login_required
def payment_success(request):
    messages.success(request, 'Платёж обрабатывается. Статус обновится в ближайшее время.')
    return redirect('profile')


@csrf_exempt
def yookassa_webhook(request):
    if request.method != 'POST':
        return HttpResponse(status=405)

    try:
        import json
        data = json.loads(request.body)
        payment_obj = data.get('object', {})
        metadata = payment_obj.get('metadata', {})
        payment_id = metadata.get('payment_id')
        status = payment_obj.get('status')

        if payment_id:
            payment = Payment.objects.get(id=payment_id)
            if status == 'succeeded':
                payment.status = 'succeeded'
                payment.payment_method = payment_obj.get('payment_method', {}).get('type', '')
                payment.save(update_fields=['status', 'payment_method'])

                # Create subscription
                tariff_id = metadata.get('tariff_id')
                if tariff_id:
                    from datetime import date, timedelta
                    tariff = Tariff.objects.get(id=tariff_id)
                    end = date.today() + timedelta(days=30 * tariff.duration_months)
                    Subscription.objects.create(
                        user=payment.user,
                        tariff=tariff,
                        start_date=date.today(),
                        end_date=end,
                        sessions_total=tariff.sessions_per_month * tariff.duration_months,
                        sessions_used=0,
                        is_active=True,
                    )
            elif status == 'canceled':
                payment.status = 'cancelled'
                payment.save(update_fields=['status'])

        return HttpResponse(status=200)
    except Exception:
        return HttpResponse(status=200)
