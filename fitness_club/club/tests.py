from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import AdditionalService, ServiceBooking, Trainer, PersonalTrainingBooking


User = get_user_model()


class ServiceBookingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')
        self.service = AdditionalService.objects.create(
            name='Массаж', slug='massage', price=2500, duration_minutes=60
        )

    def test_service_booking_creation(self):
        booking = ServiceBooking.objects.create(
            user=self.user, service=self.service,
            date=date.today(), start_time=time(14, 0)
        )
        self.assertEqual(booking.status, 'pending')
        self.assertEqual(str(booking), f'{self.user.email} — Массаж {date.today()}')

    def test_service_booking_statuses(self):
        booking = ServiceBooking.objects.create(
            user=self.user, service=self.service,
            date=date.today(), start_time=time(14, 0)
        )
        for status in ['confirmed', 'cancelled', 'completed']:
            booking.status = status
            booking.save()
            booking.refresh_from_db()
            self.assertEqual(booking.status, status)


class PersonalTrainingBookingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')
        self.trainer = Trainer.objects.create(
            first_name='Иван', last_name='Иванов', slug='ivan-ivanov',
            specialization='Силовые'
        )

    def test_pt_booking_creation(self):
        booking = PersonalTrainingBooking.objects.create(
            user=self.user, trainer=self.trainer,
            date=date.today(), start_time=time(10, 0)
        )
        self.assertEqual(booking.status, 'pending')
        self.assertEqual(booking.duration_minutes, 60)

    def test_pt_booking_status_choices(self):
        booking = PersonalTrainingBooking.objects.create(
            user=self.user, trainer=self.trainer,
            date=date.today(), start_time=time(10, 0)
        )
        for status in ['confirmed', 'cancelled', 'completed']:
            booking.status = status
            booking.save()
            booking.refresh_from_db()
            self.assertEqual(booking.status, status)
