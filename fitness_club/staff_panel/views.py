from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from bookings.models import Attendance, Booking
from club.models import Trainer
from memberships.models import Subscription, Tariff
from notifications.models import Notification
from schedule.models import ClassSession, ClassTemplate

User = get_user_model()


def staff_required(view_func):
    """Декоратор: доступ только для staff (is_staff=True)."""
    from functools import wraps
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, 'Доступ запрещён.')
            return redirect('/')
        return view_func(request, *args, **kwargs)
    return _wrapped


@login_required
@staff_required
def staff_dashboard(request):
    today = date.today()
    week_ago = today - timedelta(days=7)

    # KPI
    new_clients_week = User.objects.filter(date_joined__date__gte=week_ago).count()
    bookings_today = Booking.objects.filter(session__date=today).count()
    attendances_today = Attendance.objects.filter(session__date=today).count()
    revenue_month = Subscription.objects.filter(
        created_at__month=today.month, created_at__year=today.year
    ).aggregate(total=Sum('tariff__yookassa_price'))['total'] or 0

    upcoming_sessions = (ClassSession.objects
        .filter(date__gte=today, status='scheduled')
        .select_related('trainer', 'room')
        .order_by('date', 'start_at')[:10])

    recent_bookings = (Booking.objects
        .select_related('user', 'session')
        .order_by('-booked_at')[:10])

    return render(request, 'staff_panel/dashboard.html', {
        'new_clients_week': new_clients_week,
        'bookings_today': bookings_today,
        'attendances_today': attendances_today,
        'revenue_month': revenue_month,
        'upcoming_sessions': upcoming_sessions,
        'recent_bookings': recent_bookings,
    })


@login_required
@staff_required
def staff_clients(request):
    q = request.GET.get('q', '')
    clients = User.objects.filter(is_staff=False).order_by('-date_joined')
    if q:
        clients = clients.filter(
            Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q)
        )
    return render(request, 'staff_panel/clients.html', {
        'clients': clients[:50],
        'q': q,
    })


@login_required
@staff_required
def staff_client_detail(request, user_id):
    client = get_object_or_404(User, id=user_id, is_staff=False)
    subscriptions = client.subscriptions.select_related('tariff').order_by('-created_at')
    bookings = client.bookings.select_related('session').order_by('-booked_at')[:20]
    attendances = client.attendances.select_related('session').order_by('-checked_in_at')[:20]
    return render(request, 'staff_panel/client_detail.html', {
        'client': client,
        'subscriptions': subscriptions,
        'bookings': bookings,
        'attendances': attendances,
    })


@login_required
@staff_required
def staff_checkin(request):
    today = date.today()
    sessions = (ClassSession.objects
        .filter(date=today, status='scheduled')
        .select_related('trainer', 'room')
        .order_by('start_at'))

    q = request.GET.get('q', '')
    bookings = []
    if q:
        bookings = (Booking.objects
            .filter(
                Q(user__email__icontains=q) | Q(user__first_name__icontains=q) | Q(user__last_name__icontains=q),
                session__date=today,
                status='booked',
            )
            .select_related('user', 'session')
            .order_by('session__start_at')[:20])

    return render(request, 'staff_panel/checkin.html', {
        'sessions': sessions,
        'bookings': bookings,
        'q': q,
    })


@login_required
@staff_required
def staff_checkin_do(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, status='booked')
    session = booking.session

    # Create attendance
    attendance, created = Attendance.objects.get_or_create(
        user=booking.user,
        session=session,
        defaults={
            'booking': booking,
            'checked_in_by': request.user,
            'spent_session': True,
            'xp_earned': 10,
        }
    )
    if created:
        booking.status = 'attended'
        booking.save(update_fields=['status'])

        # Deduct session if applicable
        sub = booking.used_subscription
        if sub and sub.sessions_total > 0 and not attendance.spent_session:
            # Already set spent_session=True in defaults
            pass

        messages.success(request, f'{booking.user.email} отмечен на {session.title}.')
    else:
        messages.info(request, 'Клиент уже отмечен.')

    return redirect('staff_checkin')


@login_required
@staff_required
def staff_schedule(request):
    templates = ClassTemplate.objects.filter(is_active=True).select_related('trainer', 'room')
    today = date.today()
    sessions = (ClassSession.objects
        .filter(date__gte=today)
        .select_related('trainer', 'room', 'template')
        .order_by('date', 'start_at')[:50])
    return render(request, 'staff_panel/schedule.html', {
        'templates': templates,
        'sessions': sessions,
    })


@login_required
@staff_required
def staff_subscriptions(request):
    subs = Subscription.objects.select_related('user', 'tariff').order_by('-created_at')[:50]
    return render(request, 'staff_panel/subscriptions.html', {
        'subscriptions': subs,
    })


@login_required
@staff_required
def staff_payments(request):
    from billing.models import Payment
    payments = Payment.objects.select_related('user', 'subscription').order_by('-created_at')[:50]
    return render(request, 'staff_panel/payments.html', {
        'payments': payments,
    })


@login_required
@staff_required
def staff_freeze_subscription(request, subscription_id):
    from django.db import transaction
    from memberships.models import SubscriptionFreeze
    sub = get_object_or_404(Subscription, id=subscription_id)
    today = date.today()
    try:
        with transaction.atomic():
            freeze = SubscriptionFreeze.objects.create(
                subscription=sub,
                start_date=today,
                end_date=today + timedelta(days=30),
                status='active',
                created_by=request.user,
            )
            sub.end_date = sub.end_date + timedelta(days=30)
            sub.save(update_fields=['end_date'])
            messages.success(request, f'Абонемент заморожен до {freeze.end_date}.')
    except Exception as e:
        messages.error(request, f'Ошибка заморозки: {e}')
    return redirect('staff_subscriptions')

