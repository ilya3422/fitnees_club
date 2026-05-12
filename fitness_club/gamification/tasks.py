from celery import shared_task
from django.utils import timezone
from datetime import timedelta


@shared_task
def expire_old_challenges():
    """Завершить челленджи с истекшим сроком."""
    from .models import Challenge
    now = timezone.now()
    expired = Challenge.objects.filter(end_at__lt=now, is_active=True)
    count = expired.count()
    expired.update(is_active=False)
    return f'Expired {count} challenges'


@shared_task
def calculate_period_leaderboard(period='monthly'):
    """Пересчитать таблицу лидеров за период."""
    from django.db.models import Sum
    from .models import XPTransaction, LeaderboardEntry
    from accounts.models import User

    today = timezone.now().date()
    if period in ('weekly', 'week'):
        period = 'week'
        start = today - timedelta(days=today.weekday())
    elif period in ('monthly', 'month'):
        period = 'month'
        start = today.replace(day=1)
    else:
        period = 'all_time'
        start = None

    tx_filter = {}
    if start:
        tx_filter['xp_transactions__created_at__date__gte'] = start
    users = User.objects.filter(**tx_filter).distinct()
    for user in users:
        transactions = user.xp_transactions.all()
        if start:
            transactions = transactions.filter(created_at__date__gte=start)
        total_xp = transactions.aggregate(s=Sum('amount'))['s'] or 0
        LeaderboardEntry.objects.update_or_create(
            user=user, period=period,
            defaults={'score': total_xp, 'updated_at': timezone.now()}
        )
    return f'Calculated {period} leaderboard for {users.count()} users'
