from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta, date, time

from club.models import Trainer, Room
from schedule.models import ClassSession, ClassTemplate
from bookings.models import Booking
from memberships.models import Subscription, Tariff


User = get_user_model()


class CoreViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')
        self.trainer = Trainer.objects.create(
            first_name='Иван', last_name='Иванов', slug='ivan-ivanov',
            specialization='Йога', bio='bio'
        )
        self.room = Room.objects.create(name='Зал 1', capacity=20)
        self.template = ClassTemplate.objects.create(
            title='Йога', trainer=self.trainer, room=self.room,
            weekday=0, start_time=time(10, 0), duration_minutes=60, capacity=1
        )
        self.session = ClassSession.objects.create(
            template=self.template, date=date.today() + timedelta(days=1),
            start_at=timezone.now() + timedelta(days=1),
            end_at=timezone.now() + timedelta(days=1, hours=1),
            trainer=self.trainer, room=self.room, capacity=1
        )

    def test_index_page(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)

    def test_trainers_page(self):
        response = self.client.get(reverse('trainers'))
        self.assertEqual(response.status_code, 200)

    def test_trainer_detail_page(self):
        response = self.client.get(reverse('trainer_detail', args=[self.trainer.slug]))
        self.assertEqual(response.status_code, 200)

    def test_schedule_page(self):
        response = self.client.get(reverse('schedule'))
        self.assertEqual(response.status_code, 200)

    def test_faq_page(self):
        response = self.client.get(reverse('faq'))
        self.assertEqual(response.status_code, 200)

    def test_contact_page(self):
        response = self.client.get(reverse('contact'))
        self.assertEqual(response.status_code, 200)

    def test_about_page(self):
        response = self.client.get(reverse('about'))
        self.assertEqual(response.status_code, 200)


class BookingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('demo', email='demo@test.ru', password='pass12345')
        self.trainer = Trainer.objects.create(
            first_name='Иван', last_name='Иванов', slug='ivan-ivanov',
            specialization='Йога', bio='bio'
        )
        self.room = Room.objects.create(name='Зал 1', capacity=20)
        self.session = ClassSession.objects.create(
            date=date.today() + timedelta(days=1),
            start_at=timezone.now() + timedelta(days=1),
            end_at=timezone.now() + timedelta(days=1, hours=1),
            trainer=self.trainer, room=self.room, capacity=1
        )

    def test_booking_creation(self):
        self.client.login(username='demo@test.ru', password='pass12345')
        response = self.client.get(reverse('book_session', args=[self.session.id]))
        self.assertEqual(Booking.objects.count(), 1)

    def test_cancel_booking(self):
        self.client.login(username='demo@test.ru', password='pass12345')
        self.client.get(reverse('book_session', args=[self.session.id]))
        booking = Booking.objects.first()
        response = self.client.get(reverse('cancel_booking', args=[booking.id]))
        self.assertEqual(response.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'cancelled')

    def test_booking_with_full_capacity(self):
        other_user = User.objects.create_user('other', email='other@test.ru', password='pass12345')
        Booking.objects.create(user=other_user, session=self.session, status='booked')
        self.client.login(username='demo@test.ru', password='pass12345')
        response = self.client.get(reverse('book_session', args=[self.session.id]))
        self.assertEqual(Booking.objects.filter(user=self.user).count(), 0)

    def test_booking_requires_login(self):
        response = self.client.get(reverse('book_session', args=[self.session.id]))
        login_url = reverse('login')
        self.assertRedirects(response, f'{login_url}?next=/book/{self.session.id}/')

    def test_booking_with_subscription(self):
        tariff = Tariff.objects.create(
            name='Тест', slug='test', yookassa_price=1000,
            duration_months=1, sessions_per_month=10
        )
        sub = Subscription.objects.create(
            user=self.user, tariff=tariff,
            start_date=date.today(), end_date=date.today() + timedelta(days=30),
            sessions_total=10, sessions_used=0, is_active=True
        )
        self.client.login(username='demo@test.ru', password='pass12345')
        self.client.get(reverse('book_session', args=[self.session.id]))
        booking = Booking.objects.get(user=self.user)
        self.assertEqual(booking.used_subscription, sub)
        sub.refresh_from_db()
        self.assertEqual(sub.sessions_used, 1)
