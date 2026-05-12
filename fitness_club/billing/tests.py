import json
from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch, MagicMock

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from memberships.models import Tariff, Subscription
from .models import Payment, PromoCode, PromoCodeUsage, Refund, GiftCertificate, LoyaltyPoint


User = get_user_model()


class PromoCodeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')

    def test_promocode_valid(self):
        promo = PromoCode.objects.create(
            code='TEST10', discount_percent=10, max_uses=5
        )
        self.assertTrue(promo.is_valid())

    def test_promocode_expired(self):
        promo = PromoCode.objects.create(
            code='OLD', discount_percent=10,
            valid_until=timezone.now() - timedelta(days=1)
        )
        self.assertFalse(promo.is_valid())

    def test_promocode_max_uses(self):
        promo = PromoCode.objects.create(code='LIMIT1', discount_percent=10, max_uses=1, used_count=1)
        self.assertFalse(promo.is_valid())

    def test_promocode_inactive(self):
        promo = PromoCode.objects.create(code='OFF', discount_percent=10, is_active=False)
        self.assertFalse(promo.is_valid())

    def test_promocode_discount_amount(self):
        promo = PromoCode.objects.create(code='AMOUNT', discount_amount=Decimal('100.00'))
        self.assertTrue(promo.is_valid())

    def test_promocode_usage_unique(self):
        promo = PromoCode.objects.create(code='ONCE', discount_percent=10)
        payment = Payment.objects.create(user=self.user, amount=Decimal('1000.00'), status='pending')
        PromoCodeUsage.objects.create(promo_code=promo, user=self.user, payment=payment, discount_applied=100)
        with self.assertRaises(Exception):
            PromoCodeUsage.objects.create(promo_code=promo, user=self.user, payment=payment, discount_applied=100)


class RefundTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')
        self.payment = Payment.objects.create(user=self.user, amount=Decimal('1000.00'), status='succeeded')

    def test_refund_creation(self):
        refund = Refund.objects.create(
            payment=self.payment, user=self.user, amount=Decimal('500.00'),
            reason='Клиент передумал'
        )
        self.assertEqual(refund.status, 'requested')
        self.assertEqual(refund.amount, Decimal('500.00'))

    def test_refund_full(self):
        refund = Refund.objects.create(
            payment=self.payment, user=self.user, amount=Decimal('1000.00')
        )
        self.assertEqual(self.payment.refunds.count(), 1)

    def test_refund_status_choices(self):
        refund = Refund.objects.create(payment=self.payment, user=self.user, amount=Decimal('100.00'))
        refund.status = 'approved'
        refund.save()
        self.assertEqual(refund.status, 'approved')


class PaymentTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')

    def test_payment_creation(self):
        payment = Payment.objects.create(user=self.user, amount=Decimal('1500.00'))
        self.assertEqual(payment.status, 'pending')

    def test_payment_statuses(self):
        payment = Payment.objects.create(user=self.user, amount=Decimal('100.00'))
        for status in ['succeeded', 'cancelled', 'refunded']:
            payment.status = status
            payment.save()
            payment.refresh_from_db()
            self.assertEqual(payment.status, status)


class YookassaMockTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')
        self.tariff = Tariff.objects.create(
            name='Тест', slug='test', yookassa_price=Decimal('1000.00'),
            duration_months=1, sessions_per_month=10
        )

    @patch('billing.views._get_yookassa_client')
    def test_init_payment_success(self, mock_get_client):
        mock_yoo = MagicMock()
        mock_yoo.create.return_value = MagicMock(
            id='test-payment-id',
            confirmation=MagicMock(confirmation_url='https://yookassa.ru/test')
        )
        mock_get_client.return_value = mock_yoo

        self.client.login(username='demo@test.ru', password='pass12345')
        response = self.client.post(reverse('init_payment', args=[self.tariff.id]))
        self.assertEqual(Payment.objects.count(), 1)
        payment = Payment.objects.first()
        self.assertEqual(payment.status, 'pending')
        self.assertEqual(payment.yookassa_payment_id, 'test-payment-id')
        self.assertRedirects(response, 'https://yookassa.ru/test', fetch_redirect_response=False)

    @patch('billing.views._get_yookassa_client')
    def test_init_payment_with_promocode(self, mock_get_client):
        promo = PromoCode.objects.create(code='SAVE50', discount_percent=50)
        mock_yoo = MagicMock()
        mock_yoo.create.return_value = MagicMock(
            id='test-payment-id',
            confirmation=MagicMock(confirmation_url='https://yookassa.ru/test')
        )
        mock_get_client.return_value = mock_yoo

        self.client.login(username='demo@test.ru', password='pass12345')
        response = self.client.post(
            reverse('init_payment', args=[self.tariff.id]),
            {'promo_code': 'SAVE50'}
        )
        payment = Payment.objects.first()
        self.assertEqual(payment.amount, Decimal('500.00'))
        self.assertEqual(PromoCodeUsage.objects.count(), 1)
        promo.refresh_from_db()
        self.assertEqual(promo.used_count, 1)

    def test_init_payment_no_yookassa(self):
        with patch('billing.views._get_yookassa_client', return_value=None):
            self.client.login(username='demo@test.ru', password='pass12345')
            response = self.client.post(reverse('init_payment', args=[self.tariff.id]))
            self.assertRedirects(response, reverse('tariffs'))

    def test_yookassa_webhook_succeeded(self):
        payment = Payment.objects.create(user=self.user, amount=Decimal('1000.00'), status='pending')
        payload = {
            'object': {
                'status': 'succeeded',
                'metadata': {
                    'payment_id': str(payment.id),
                    'tariff_id': str(self.tariff.id),
                },
                'payment_method': {'type': 'bank_card'}
            }
        }
        response = self.client.post(
            reverse('yookassa_webhook'),
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        payment.refresh_from_db()
        self.assertEqual(payment.status, 'succeeded')
        self.assertTrue(Subscription.objects.filter(user=self.user, tariff=self.tariff).exists())

    def test_yookassa_webhook_cancelled(self):
        payment = Payment.objects.create(user=self.user, amount=Decimal('1000.00'), status='pending')
        payload = {
            'object': {
                'status': 'canceled',
                'metadata': {'payment_id': str(payment.id)}
            }
        }
        response = self.client.post(
            reverse('yookassa_webhook'),
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        payment.refresh_from_db()
        self.assertEqual(payment.status, 'cancelled')

    def test_payment_success_view(self):
        self.client.login(username='demo@test.ru', password='pass12345')
        response = self.client.get(reverse('payment_success'))
        self.assertRedirects(response, reverse('profile'))


class GiftCertificateTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')

    def test_certificate_creation(self):
        cert = GiftCertificate.objects.create(
            code='GIFT123', amount=Decimal('5000.00'),
            purchaser=self.user, valid_until=timezone.now() + timedelta(days=365)
        )
        self.assertEqual(cert.status, 'active')


class LoyaltyPointTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')

    def test_points_creation(self):
        point = LoyaltyPoint.objects.create(user=self.user, points=100, reason='purchase')
        self.assertEqual(point.points, 100)
