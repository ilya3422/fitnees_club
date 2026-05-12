from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta

from .models import Notification


@shared_task
def send_session_reminder(user_id, session_id):
    """Отправить email-напоминание о предстоящем занятии."""
    from accounts.models import User
    from schedule.models import ClassSession
    try:
        user = User.objects.get(id=user_id)
        session = ClassSession.objects.select_related('trainer').get(id=session_id)
        if user.email:
            send_mail(
                subject=f'Напоминание: {session.title or "Занятие"}',
                message=f'Здравствуйте! Напоминаем, что завтра в {session.start_at.strftime("%H:%M")} у вас занятие.',
                from_email='noreply@ironpulse.ru',
                recipient_list=[user.email],
                fail_silently=True,
            )
    except Exception:
        pass


@shared_task
def create_inapp_notification(user_id, title, message, notification_type='info'):
    Notification.objects.create(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type,
    )


@shared_task
def send_daily_digest():
    """Ежедневная сводка для менеджеров."""
    from bookings.models import Booking
    from memberships.models import Subscription
    today = timezone.now().date()
    bookings_count = Booking.objects.filter(session__date=today).count()
    active_subs = Subscription.objects.filter(is_active=True).count()
    print(f'Daily digest: {bookings_count} bookings today, {active_subs} active subscriptions.')
