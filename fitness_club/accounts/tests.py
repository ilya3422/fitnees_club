from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import UserProfile, Referral


User = get_user_model()


class ReferralTests(TestCase):
    def setUp(self):
        self.referrer = User.objects.create_user('ref', email='ref@test.ru', password='pass12345')
        self.referred = User.objects.create_user('new', email='new@test.ru', password='pass12345')

    def test_referral_creation(self):
        referral = Referral.objects.create(
            referrer=self.referrer, referred=self.referred, bonus_points=100
        )
        self.assertEqual(referral.referrer, self.referrer)
        self.assertEqual(referral.referred, self.referred)
        self.assertEqual(referral.bonus_points, 100)

    def test_referral_related_names(self):
        Referral.objects.create(referrer=self.referrer, referred=self.referred)
        self.assertEqual(self.referrer.referrals_made.count(), 1)
        self.assertIsNotNone(self.referred.referral)

    def test_referral_unique_referred(self):
        Referral.objects.create(referrer=self.referrer, referred=self.referred)
        with self.assertRaises(Exception):
            Referral.objects.create(referrer=self.referrer, referred=self.referred)


class UserProfileTests(TestCase):
    def test_profile_auto_created(self):
        user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')
        self.assertTrue(UserProfile.objects.filter(user=user).exists())

    def test_referral_code_auto_generated(self):
        user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')
        profile = UserProfile.objects.get(user=user)
        self.assertTrue(len(profile.referral_code) > 0)

    def test_referral_code_preserved(self):
        user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')
        profile = UserProfile.objects.get(user=user)
        code = profile.referral_code
        profile.save()
        profile.refresh_from_db()
        self.assertEqual(profile.referral_code, code)
