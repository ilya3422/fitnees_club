from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q, Sum
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import User
from bookings.models import Attendance, Booking
from billing.models import Payment
from club.models import Trainer, AdditionalService
from memberships.models import Subscription, Tariff
from schedule.models import ClassSession
from staff_panel.models import ContactRequest, InventoryItem, InventoryTransaction, TrainerSalary


def admin_required(view_func):
    """Decorator: только staff/superuser."""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            return HttpResponseForbidden('Доступ запрещён. Требуется статус персонала.')
        return view_func(request, *args, **kwargs)
    return wrapper


# ─────────────────────────────
# Dashboard
# ─────────────────────────────
@login_required
@admin_required
def dashboard(request):
    today = date.today()
    month_start = today.replace(day=1)

    total_users = User.objects.filter(is_active=True).count()
    total_trainers = Trainer.objects.filter(is_active=True).count()
    active_subs = Subscription.objects.filter(is_active=True).count()
    today_bookings = Booking.objects.filter(session__date=today).count()
    month_revenue = (Payment.objects.filter(created_at__date__gte=month_start, status='succeeded')
                     .aggregate(s=Sum('amount'))['s'] or 0)
    pending_contacts = ContactRequest.objects.filter(is_processed=False).count()

    recent_bookings = (Booking.objects.select_related('user', 'session')
                       .order_by('-booked_at')[:10])
    recent_payments = (Payment.objects.select_related('user')
                       .order_by('-created_at')[:10])

    return render(request, 'custom_admin/dashboard.html', {
        'kpi': {
            'users': total_users,
            'trainers': total_trainers,
            'active_subs': active_subs,
            'today_bookings': today_bookings,
            'month_revenue': month_revenue,
            'pending_contacts': pending_contacts,
        },
        'recent_bookings': recent_bookings,
        'recent_payments': recent_payments,
    })


# ─────────────────────────────
# Users
# ─────────────────────────────
@login_required
@admin_required
def users_list(request):
    q = request.GET.get('q', '')
    users = User.objects.all().order_by('-date_joined')
    if q:
        users = users.filter(Q(email__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q))
    paginator = Paginator(users, 25)
    page = request.GET.get('page')
    return render(request, 'custom_admin/users_list.html', {
        'users': paginator.get_page(page),
        'q': q,
    })


@login_required
@admin_required
def user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.is_active = bool(request.POST.get('is_active'))
        user.is_staff = bool(request.POST.get('is_staff'))
        user.save()
        messages.success(request, 'Пользователь обновлён.')
        return redirect('custom_admin_users')
    return render(request, 'custom_admin/user_form.html', {'obj': user})


@login_required
@admin_required
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.delete()
        messages.success(request, 'Пользователь удалён.')
        return redirect('custom_admin_users')
    return render(request, 'custom_admin/confirm_delete.html', {
        'obj': user, 'name': f'пользователя {user.email}', 'cancel_url': 'custom_admin_users'
    })


# ─────────────────────────────
# Trainers
# ─────────────────────────────
@login_required
@admin_required
def trainers_list(request):
    trainers = Trainer.objects.all().order_by('-created_at')
    return render(request, 'custom_admin/trainers_list.html', {'trainers': trainers})


@login_required
@admin_required
def trainer_add(request):
    if request.method == 'POST':
        Trainer.objects.create(
            first_name=request.POST.get('first_name'),
            last_name=request.POST.get('last_name'),
            slug=request.POST.get('slug'),
            specialization=request.POST.get('specialization', ''),
            bio=request.POST.get('bio', ''),
            experience_years=request.POST.get('experience_years', 0),
            is_active=bool(request.POST.get('is_active')),
        )
        messages.success(request, 'Тренер добавлен.')
        return redirect('custom_admin_trainers')
    return render(request, 'custom_admin/trainer_form.html')


@login_required
@admin_required
def trainer_edit(request, slug):
    trainer = get_object_or_404(Trainer, slug=slug)
    if request.method == 'POST':
        trainer.first_name = request.POST.get('first_name')
        trainer.last_name = request.POST.get('last_name')
        trainer.specialization = request.POST.get('specialization', '')
        trainer.bio = request.POST.get('bio', '')
        trainer.experience_years = request.POST.get('experience_years', 0)
        trainer.is_active = bool(request.POST.get('is_active'))
        trainer.save()
        messages.success(request, 'Тренер обновлён.')
        return redirect('custom_admin_trainers')
    return render(request, 'custom_admin/trainer_form.html', {'obj': trainer})


@login_required
@admin_required
def trainer_delete(request, slug):
    trainer = get_object_or_404(Trainer, slug=slug)
    if request.method == 'POST':
        trainer.delete()
        messages.success(request, 'Тренер удалён.')
        return redirect('custom_admin_trainers')
    return render(request, 'custom_admin/confirm_delete.html', {
        'obj': trainer, 'name': f'тренера {trainer.full_name}', 'cancel_url': 'custom_admin_trainers'
    })


# ─────────────────────────────
# Tariffs
# ─────────────────────────────
@login_required
@admin_required
def tariffs_list(request):
    tariffs = Tariff.objects.all().order_by('yookassa_price')
    return render(request, 'custom_admin/tariffs_list.html', {'tariffs': tariffs})


@login_required
@admin_required
def tariff_add(request):
    if request.method == 'POST':
        Tariff.objects.create(
            name=request.POST.get('name'),
            slug=request.POST.get('slug'),
            description=request.POST.get('description', ''),
            sessions_per_month=request.POST.get('sessions_per_month', 0),
            duration_months=request.POST.get('duration_months', 1),
            yookassa_price=request.POST.get('yookassa_price', 0),
            is_active=bool(request.POST.get('is_active')),
        )
        messages.success(request, 'Тариф добавлен.')
        return redirect('custom_admin_tariffs')
    return render(request, 'custom_admin/tariff_form.html')


@login_required
@admin_required
def tariff_edit(request, pk):
    tariff = get_object_or_404(Tariff, pk=pk)
    if request.method == 'POST':
        tariff.name = request.POST.get('name')
        tariff.description = request.POST.get('description', '')
        tariff.sessions_per_month = request.POST.get('sessions_per_month', 0)
        tariff.duration_months = request.POST.get('duration_months', 1)
        tariff.yookassa_price = request.POST.get('yookassa_price', 0)
        tariff.is_active = bool(request.POST.get('is_active'))
        tariff.save()
        messages.success(request, 'Тариф обновлён.')
        return redirect('custom_admin_tariffs')
    return render(request, 'custom_admin/tariff_form.html', {'obj': tariff})


@login_required
@admin_required
def tariff_delete(request, pk):
    tariff = get_object_or_404(Tariff, pk=pk)
    if request.method == 'POST':
        tariff.delete()
        messages.success(request, 'Тариф удалён.')
        return redirect('custom_admin_tariffs')
    return render(request, 'custom_admin/confirm_delete.html', {
        'obj': tariff, 'name': f'тариф {tariff.name}', 'cancel_url': 'custom_admin_tariffs'
    })


# ─────────────────────────────
# Subscriptions
# ─────────────────────────────
@login_required
@admin_required
def subscriptions_list(request):
    subs = Subscription.objects.select_related('user', 'tariff').order_by('-start_date')
    return render(request, 'custom_admin/subscriptions_list.html', {'subscriptions': subs})


@login_required
@admin_required
def subscription_edit(request, pk):
    sub = get_object_or_404(Subscription, pk=pk)
    if request.method == 'POST':
        sub.start_date = request.POST.get('start_date')
        sub.end_date = request.POST.get('end_date')
        sub.sessions_total = request.POST.get('sessions_total', 0)
        sub.sessions_used = request.POST.get('sessions_used', 0)
        sub.is_active = bool(request.POST.get('is_active'))
        sub.save()
        messages.success(request, 'Абонемент обновлён.')
        return redirect('custom_admin_subscriptions')
    return render(request, 'custom_admin/subscription_form.html', {'obj': sub})


# ─────────────────────────────
# Bookings
# ─────────────────────────────
@login_required
@admin_required
def bookings_list(request):
    bookings = Booking.objects.select_related('user', 'session').order_by('-booked_at')[:100]
    return render(request, 'custom_admin/bookings_list.html', {'bookings': bookings})


# ─────────────────────────────
# Payments
# ─────────────────────────────
@login_required
@admin_required
def payments_list(request):
    payments = Payment.objects.select_related('user').order_by('-created_at')[:100]
    return render(request, 'custom_admin/payments_list.html', {'payments': payments})


# ─────────────────────────────
# Sessions
# ─────────────────────────────
@login_required
@admin_required
def sessions_list(request):
    sessions = ClassSession.objects.select_related('trainer', 'room').order_by('-date', '-start_at')[:100]
    return render(request, 'custom_admin/sessions_list.html', {'sessions': sessions})


@login_required
@admin_required
def session_add(request):
    if request.method == 'POST':
        from schedule.models import ClassTemplate
        template = get_object_or_404(ClassTemplate, pk=request.POST.get('template'))
        ClassSession.objects.create(
            template=template,
            date=request.POST.get('date'),
            start_at=request.POST.get('start_at'),
            end_at=request.POST.get('end_at'),
            trainer_id=request.POST.get('trainer') or None,
            room_id=request.POST.get('room') or None,
            capacity=request.POST.get('capacity', 20),
            status=request.POST.get('status', 'scheduled'),
        )
        messages.success(request, 'Занятие добавлено.')
        return redirect('custom_admin_sessions')
    from club.models import Trainer, Room
    from schedule.models import ClassTemplate
    return render(request, 'custom_admin/session_form.html', {
        'templates': ClassTemplate.objects.filter(is_active=True),
        'trainers': Trainer.objects.filter(is_active=True),
        'rooms': Room.objects.all(),
    })


@login_required
@admin_required
def session_edit(request, pk):
    session = get_object_or_404(ClassSession, pk=pk)
    if request.method == 'POST':
        session.date = request.POST.get('date')
        session.start_at = request.POST.get('start_at')
        session.end_at = request.POST.get('end_at')
        session.capacity = request.POST.get('capacity', 20)
        session.status = request.POST.get('status', 'scheduled')
        session.is_active = bool(request.POST.get('is_active'))
        session.save()
        messages.success(request, 'Занятие обновлено.')
        return redirect('custom_admin_sessions')
    from club.models import Trainer, Room
    return render(request, 'custom_admin/session_form.html', {
        'obj': session,
        'trainers': Trainer.objects.filter(is_active=True),
        'rooms': Room.objects.all(),
    })


# ─────────────────────────────
# Services
# ─────────────────────────────
@login_required
@admin_required
def services_list(request):
    services = AdditionalService.objects.all().order_by('name')
    return render(request, 'custom_admin/services_list.html', {'services': services})


# ─────────────────────────────
# Contacts
# ─────────────────────────────
@login_required
@admin_required
def contacts_list(request):
    contacts = ContactRequest.objects.all().order_by('-created_at')
    return render(request, 'custom_admin/contacts_list.html', {'contacts': contacts})


@login_required
@admin_required
def contact_process(request, pk):
    contact = get_object_or_404(ContactRequest, pk=pk)
    contact.is_processed = True
    contact.processed_by = request.user
    contact.save()
    messages.success(request, 'Заявка обработана.')
    return redirect('custom_admin_contacts')


# ─────────────────────────────
# Reports
# ─────────────────────────────
@login_required
@admin_required
def reports_list(request):
    from staff_panel.models import Report
    reports = Report.objects.select_related('created_by').order_by('-created_at')[:50]
    return render(request, 'custom_admin/reports_list.html', {'reports': reports})


@login_required
@admin_required
def report_generate(request):
    from staff_panel.models import Report
    if request.method == 'POST':
        report = Report.objects.create(
            report_type=request.POST.get('report_type'),
            title=request.POST.get('title'),
            period_start=request.POST.get('period_start'),
            period_end=request.POST.get('period_end'),
            created_by=request.user,
        )
        messages.success(request, 'Отчёт создан.')
        return redirect('custom_admin_reports')
    return render(request, 'custom_admin/report_form.html')


@login_required
@admin_required
def social_moderation(request):
    from social.models import SocialReport
    reports = SocialReport.objects.select_related('reporter', 'post', 'post__author', 'resolved_by').order_by('-created_at')[:100]
    return render(request, 'custom_admin/social_moderation.html', {'reports': reports})


@login_required
@admin_required
def social_moderation_delete_post(request, pk):
    from django.utils import timezone
    from social.models import SocialReport
    report = get_object_or_404(SocialReport, pk=pk)
    if request.method == 'POST':
        report.post.is_hidden = True
        report.post.save(update_fields=['is_hidden'])
        report.status = 'resolved'
        report.resolved_by = request.user
        report.resolved_at = timezone.now()
        report.save(update_fields=['status', 'resolved_by', 'resolved_at'])
        messages.success(request, 'Пост скрыт, жалоба закрыта.')
    return redirect('custom_admin_social_moderation')


@login_required
@admin_required
def social_moderation_resolve(request, pk):
    from django.utils import timezone
    from social.models import SocialReport
    report = get_object_or_404(SocialReport, pk=pk)
    if request.method == 'POST':
        report.status = request.POST.get('status', 'resolved')
        report.resolved_by = request.user
        report.resolved_at = timezone.now()
        report.save(update_fields=['status', 'resolved_by', 'resolved_at'])
        messages.success(request, 'Жалоба обработана.')
    return redirect('custom_admin_social_moderation')


# ─────────────────────────────
# Inventory
# ─────────────────────────────
@login_required
@admin_required
def inventory_list(request):
    items = InventoryItem.objects.prefetch_related('transactions').all()
    low_stock = [i for i in items if i.is_low_stock]
    return render(request, 'custom_admin/inventory_list.html', {'items': items, 'low_stock': low_stock})


# ─────────────────────────────
# Salaries
# ─────────────────────────────
@login_required
@admin_required
def salaries_list(request):
    salaries = TrainerSalary.objects.select_related('trainer').order_by('-created_at')[:50]
    return render(request, 'custom_admin/salaries_list.html', {'salaries': salaries})


@login_required
@admin_required
def staff_list(request):
    staff_users = User.objects.filter(is_staff=True).order_by('last_name', 'first_name')
    return render(request, 'custom_admin/staff_list.html', {'staff_users': staff_users})


# ─────────────────────────────
# Analytics
# ─────────────────────────────
@login_required
@admin_required
def analytics(request):
    today = date.today()
    month_start = today.replace(day=1)

    new_signups = User.objects.filter(date_joined__date__gte=month_start).count()
    active_subs = Subscription.objects.filter(is_active=True).count()
    churn_rate = 0
    total_subs = Subscription.objects.count()
    if total_subs > 0:
        expired = Subscription.objects.filter(is_active=False).count()
        churn_rate = round((expired / total_subs) * 100, 1)

    month_revenue = (Payment.objects.filter(created_at__date__gte=month_start, status='succeeded')
                     .aggregate(s=Sum('amount'))['s'] or 0)
    month_payments_count = Payment.objects.filter(created_at__date__gte=month_start, status='succeeded').count()
    average_check = round(month_revenue / month_payments_count, 2) if month_payments_count else 0
    month_bookings = Booking.objects.filter(booked_at__date__gte=month_start).count()
    month_attendances = Attendance.objects.filter(checked_in_at__date__gte=month_start).count()
    attendance_rate = round((month_attendances / month_bookings) * 100, 1) if month_bookings else 0
    total_contacts = ContactRequest.objects.count()
    processed_contacts = ContactRequest.objects.filter(is_processed=True).count()
    contact_conversion = round((processed_contacts / total_contacts) * 100, 1) if total_contacts else 0

    retention_data = []
    for i in range(6):
        m_start = month_start - timedelta(days=i*30)
        m_end = month_start - timedelta(days=(i-1)*30) if i > 0 else today
        m_revenue = (Payment.objects.filter(created_at__date__gte=m_start, created_at__date__lt=m_end, status='succeeded')
                     .aggregate(s=Sum('amount'))['s'] or 0)
        retention_data.append({'month': m_start.strftime('%b'), 'revenue': m_revenue})

    return render(request, 'custom_admin/analytics.html', {
        'new_signups': new_signups,
        'active_subs': active_subs,
        'churn_rate': churn_rate,
        'month_revenue': month_revenue,
        'average_check': average_check,
        'month_bookings': month_bookings,
        'month_attendances': month_attendances,
        'attendance_rate': attendance_rate,
        'contact_conversion': contact_conversion,
        'retention_data': reversed(retention_data),
    })


@login_required
@admin_required
def leaderboard_recalculate(request):
    if request.method == 'POST':
        from gamification.tasks import calculate_period_leaderboard
        period = request.POST.get('period', 'all_time')
        result = calculate_period_leaderboard(period)
        messages.success(request, result)
    return redirect('custom_admin_analytics')


# ─────────────────────────────
# Mailing / Newsletter
# ─────────────────────────────
@login_required
@admin_required
def mailing(request):
    if request.method == 'POST':
        segment = request.POST.get('segment', 'all')
        subject = request.POST.get('subject', '')
        body = request.POST.get('body', '')
        if segment == 'staff':
            recipients = User.objects.filter(is_staff=True)
        elif segment == 'active_subs':
            recipients = User.objects.filter(subscriptions__is_active=True).distinct()
        else:
            recipients = User.objects.filter(is_active=True)
        messages.success(request, f'Рассылка создана для {recipients.count()} получателей.')
        return redirect('custom_admin_dashboard')
    return render(request, 'custom_admin/mailing.html')
