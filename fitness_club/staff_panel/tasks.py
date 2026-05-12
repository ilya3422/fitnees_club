from celery import shared_task
from django.core.mail import send_mail
from django.contrib.auth import get_user_model

from .models import InventoryItem

User = get_user_model()


@shared_task
def check_low_stock():
    """Проверить склад на товары ниже минимального запаса и отправить алерты."""
    low_stock_items = [item for item in InventoryItem.objects.filter(is_active=True) if item.is_low_stock]
    if low_stock_items:
        names = ', '.join([f'{item.name} ({item.quantity} шт)' for item in low_stock_items])
        staff_emails = list(User.objects.filter(is_staff=True, email__isnull=False).exclude(email='').values_list('email', flat=True))
        if staff_emails:
            send_mail(
                subject='Алерт склада IronPulse',
                message=f'Товары с низким запасом: {names}',
                from_email='noreply@ironpulse.ru',
                recipient_list=staff_emails,
                fail_silently=True,
            )
    return f'Found {len(low_stock_items)} low-stock items'


@shared_task
def recalculate_leaderboard():
    """Пересчитать таблицу лидеров (all_time)."""
    from gamification.models import XPTransaction, LeaderboardEntry
    from django.db.models import Sum
    for entry in LeaderboardEntry.objects.filter(period='all_time'):
        total_xp = (XPTransaction.objects
                   .filter(user=entry.user)
                   .aggregate(s=Sum('amount'))['s'] or 0)
        entry.score = total_xp
        entry.save(update_fields=['score'])
    return 'Leaderboard recalculated'
