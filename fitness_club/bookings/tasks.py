from celery import shared_task
from django.utils import timezone
from datetime import timedelta, date

from notifications.tasks import send_session_reminder, create_inapp_notification


@shared_task
def generate_sessions_from_templates():
    """Генерация ClassSession из ClassTemplate на ближайшие 30 дней."""
    from schedule.models import ClassTemplate, ClassSession
    today = date.today()
    for day_offset in range(30):
        target_date = today + timedelta(days=day_offset)
        for template in ClassTemplate.objects.filter(is_active=True, weekday=target_date.weekday()):
            from datetime import datetime
            start_dt = datetime.combine(target_date, template.start_time)
            end_dt = start_dt + timedelta(minutes=template.duration_minutes)
            ClassSession.objects.get_or_create(
                template=template, date=target_date,
                defaults={
                    'start_at': start_dt,
                    'end_at': end_dt,
                    'trainer': template.trainer,
                    'room': template.room,
                    'capacity': template.capacity,
                }
            )


@shared_task
def notify_upcoming_sessions():
    """Отправить напоминания за 24ч до занятия."""
    from bookings.models import Booking
    from schedule.models import ClassSession
    tomorrow = timezone.now().date() + timedelta(days=1)
    bookings = Booking.objects.filter(
        session__date=tomorrow,
        status='booked',
        notified_24h=False,
    ).select_related('user', 'session')
    for b in bookings:
        send_session_reminder.delay(b.user_id, b.session_id)
        create_inapp_notification.delay(
            b.user_id,
            'Напоминание о занятии',
            f'Завтра в {b.session.start_at.strftime("%H:%M")} — {b.session.title or "Занятие"}',
            'reminder'
        )
        b.notified_24h = True
        b.save(update_fields=['notified_24h'])
