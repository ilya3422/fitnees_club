from datetime import timedelta, date

from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Tariff, Subscription, SubscriptionFreeze


User = get_user_model()


class SubscriptionFreezeTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')
        self.tariff = Tariff.objects.create(
            name='Тест', slug='test', yookassa_price=1000,
            duration_months=1, sessions_per_month=10, freeze_days_allowed=14
        )
        self.subscription = Subscription.objects.create(
            user=self.user, tariff=self.tariff,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=30),
            sessions_total=10, sessions_used=0, is_active=True
        )

    def test_freeze_creation(self):
        freeze = SubscriptionFreeze.objects.create(
            subscription=self.subscription,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=7),
            status='active'
        )
        self.assertEqual(freeze.status, 'active')
        self.assertEqual(self.subscription.freezes.count(), 1)

    def test_freeze_status_choices(self):
        freeze = SubscriptionFreeze.objects.create(
            subscription=self.subscription,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=7)
        )
        for status in ['completed', 'cancelled']:
            freeze.status = status
            freeze.save()
            freeze.refresh_from_db()
            self.assertEqual(freeze.status, status)

    def test_freeze_multiple(self):
        SubscriptionFreeze.objects.create(
            subscription=self.subscription,
            start_date=date.today(),
            end_date=date.today() + timedelta(days=7)
        )
        SubscriptionFreeze.objects.create(
            subscription=self.subscription,
            start_date=date.today() + timedelta(days=10),
            end_date=date.today() + timedelta(days=14)
        )
        self.assertEqual(self.subscription.freezes.count(), 2)
