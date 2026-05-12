from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
import json
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db import models, transaction
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone

from club.models import AdditionalService, FAQItem, Trainer
from memberships.models import Tariff
from schedule.models import ClassSession
from .forms import ContactForm, RegisterForm
from .models import PushSubscription
from bookings.models import Booking
from gamification.models import ChallengeParticipant, LeaderboardEntry
from notifications.models import NotificationPreference
from social.models import Follow, InterestGroup, SocialPost


User = get_user_model()


def index(request):
    sessions = (ClassSession.objects
        .filter(date__gte=timezone.now().date(), status='scheduled', is_active=True)
        .select_related('trainer', 'room')
        .order_by('date', 'start_at')[:6])
    featured_trainers = Trainer.objects.filter(is_featured=True, is_active=True)[:4]
    return render(request, 'core/index.html', {
        'sessions': sessions,
        'featured_trainers': featured_trainers,
    })


def trainers(request):
    trainer_list = Trainer.objects.filter(is_active=True).order_by('-is_featured', 'last_name')
    return render(request, 'core/trainers.html', {'trainers': trainer_list})


def trainer_detail(request, slug):
    trainer = get_object_or_404(Trainer, slug=slug, is_active=True)
    reviews = trainer.reviews.filter(is_approved=True).select_related('user').order_by('-created_at')[:10]
    return render(request, 'core/trainer_detail.html', {
        'trainer': trainer,
        'reviews': reviews,
    })


def schedule(request):
    sessions = (ClassSession.objects
        .filter(date__gte=timezone.now().date(), status='scheduled', is_active=True)
        .select_related('trainer', 'room')
        .order_by('date', 'start_at'))
    return render(request, 'core/schedule.html', {'sessions': sessions})


def tariffs(request):
    tariff_list = Tariff.objects.filter(is_active=True).order_by('yookassa_price')
    return render(request, 'core/tariffs.html', {'tariffs': tariff_list})


def faq(request):
    faqs = FAQItem.objects.all().order_by('order', 'id')
    return render(request, 'core/faq.html', {'faqs': faqs})


def about(request):
    return render(request, 'core/about.html')


def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        messages.success(request, 'Регистрация завершена. Теперь войдите в аккаунт.')
        return redirect('login')
    return render(request, 'registration/register.html', {'form': form})


@login_required
def profile(request):
    user = request.user
    active_subscription = user.subscriptions.filter(is_active=True).first()
    upcoming_bookings = (user.bookings
        .filter(status='booked', session__date__gte=timezone.now().date())
        .select_related('session', 'session__trainer')
        .order_by('session__date', 'session__start_at')[:10])
    past_bookings = (user.bookings
        .filter(session__date__lt=timezone.now().date())
        .select_related('session', 'session__trainer')
        .order_by('-session__date')[:10])
    notifications = user.notifications.filter(is_read=False).order_by('-created_at')[:5]
    pt_bookings = user.pt_bookings.select_related('trainer').order_by('-date')[:10]
    service_bookings = user.service_bookings.select_related('service').order_by('-date')[:10]
    achievements = user.achievements.select_related('achievement').order_by('-earned_at')[:10]
    gift_certificates = user.purchased_certificates.filter(status='active').order_by('-created_at')[:10]
    loyalty_points = user.loyalty_points.aggregate(total=models.Sum('points'))['total'] or 0
    challenge_participations = ChallengeParticipant.objects.filter(user=user).select_related('challenge')[:5]
    leaderboard_entry = LeaderboardEntry.objects.filter(user=user, period='all_time').first()
    social_posts_count = SocialPost.objects.filter(author=user).count()
    following_count = Follow.objects.filter(follower=user).count()
    groups_count = InterestGroup.objects.filter(members=user).count()
    notification_preference, created = NotificationPreference.objects.get_or_create(user=user)
    return render(request, 'core/profile.html', {
        'active_subscription': active_subscription,
        'upcoming_bookings': upcoming_bookings,
        'past_bookings': past_bookings,
        'notifications': notifications,
        'pt_bookings': pt_bookings,
        'service_bookings': service_bookings,
        'achievements': achievements,
        'gift_certificates': gift_certificates,
        'loyalty_points': loyalty_points,
        'challenge_participations': challenge_participations,
        'leaderboard_entry': leaderboard_entry,
        'social_posts_count': social_posts_count,
        'following_count': following_count,
        'groups_count': groups_count,
        'notification_preference': notification_preference,
    })


@login_required
def book_session(request, session_id):
    session = get_object_or_404(ClassSession, id=session_id, status='scheduled', is_active=True)
    if session.available_spots <= 0:
        messages.error(request, 'Свободных мест нет.')
        return redirect('schedule')
    user = request.user
    active_sub = user.subscriptions.filter(is_active=True).first()
    if active_sub and active_sub.sessions_used >= active_sub.sessions_total and active_sub.sessions_total > 0:
        messages.error(request, 'В абонементе не осталось занятий.')
        return redirect('schedule')
    with transaction.atomic():
        booking, created = Booking.objects.get_or_create(
            user=user, session=session,
            defaults={'status': 'booked', 'source': 'web', 'used_subscription': active_sub}
        )
    if created:
        if active_sub and active_sub.sessions_total > 0:
            active_sub.sessions_used += 1
            active_sub.save(update_fields=['sessions_used'])
        messages.success(request, f'Вы записаны на {session.start_at.strftime("%d.%m %H:%M")}')
        send_mail(
            'Подтверждение записи',
            f'Вы записаны на занятие {session.start_at}',
            settings.DEFAULT_FROM_EMAIL or 'noreply@ironpulse.ru',
            [user.email], fail_silently=True
        )
    else:
        messages.info(request, 'Вы уже записаны на это занятие.')
    return redirect('profile')


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user, status='booked')
    with transaction.atomic():
        booking.status = 'cancelled'
        booking.cancelled_at = timezone.now()
        booking.save(update_fields=['status', 'cancelled_at'])
        sub = booking.used_subscription
        if sub and sub.sessions_total > 0:
            sub.sessions_used = max(0, sub.sessions_used - 1)
            sub.save(update_fields=['sessions_used'])
    messages.success(request, 'Запись отменена.')
    return redirect('profile')


def contact(request):
    form = ContactForm(request.POST or None)
    if form.is_valid():
        # TODO: save to ContactRequest model (Phase 5 / staff_panel)
        messages.success(request, 'Сообщение отправлено. Мы свяжемся с вами в ближайшее время.')
        return redirect('contact')
    return render(request, 'core/contact.html', {'form': form})


def buy_tariff(request, tariff_id):
    tariff = get_object_or_404(Tariff, id=tariff_id, is_active=True)
    promo = None
    discount = 0
    final_price = tariff.yookassa_price
    if request.method == 'POST':
        from billing.models import PromoCode
        code = request.POST.get('promo_code', '').strip().upper()
        if code:
            promo = PromoCode.objects.filter(code__iexact=code).first()
            if promo and promo.is_valid():
                if promo.discount_percent:
                    discount = tariff.yookassa_price * promo.discount_percent / 100
                elif promo.discount_amount:
                    discount = promo.discount_amount
                final_price = max(tariff.yookassa_price - discount, 0)
                messages.success(request, f'Промокод {promo.code} применён.')
            else:
                messages.error(request, 'Промокод недействителен или истёк.')
                promo = None
    return render(request, 'core/buy_tariff.html', {
        'tariff': tariff,
        'promo': promo,
        'discount': discount,
        'final_price': final_price,
    })


def services(request):
    from club.models import AdditionalService
    services_list = AdditionalService.objects.filter(is_active=True)
    return render(request, 'core/services.html', {'services': services_list})


def referral(request):
    from accounts.models import Referral
    if request.user.is_authenticated:
        referral_obj = Referral.objects.filter(referred=request.user).first()
        referrals_made = request.user.referrals_made.all()
    else:
        referral_obj = None
        referrals_made = []
    return render(request, 'core/referral.html', {
        'referral_obj': referral_obj,
        'referrals_made': referrals_made,
    })


def pt_booking(request, slug):
    from club.models import Trainer, PersonalTrainingBooking
    trainer = get_object_or_404(Trainer, slug=slug, is_active=True)
    if request.method == 'POST':
        date = request.POST.get('date')
        start_time = request.POST.get('start_time')
        notes = request.POST.get('notes', '')
        if date and start_time:
            PersonalTrainingBooking.objects.create(
                user=request.user,
                trainer=trainer,
                date=date,
                start_time=start_time,
                notes=notes,
                status='pending',
            )
            messages.success(request, 'Заявка на ПТ отправлена. Менеджер свяжется с вами.')
            return redirect('trainer_detail', slug=slug)
    return render(request, 'core/pt_booking.html', {'trainer': trainer})


@login_required
def save_push_subscription(request):
    if request.method == 'POST' and request.headers.get('content-type') == 'application/json':
        data = json.loads(request.body)
        PushSubscription.objects.update_or_create(
            user=request.user,
            endpoint=data.get('endpoint'),
            defaults={
                'p256dh': data.get('keys', {}).get('p256dh', ''),
                'auth': data.get('keys', {}).get('auth', ''),
                'is_active': True,
            }
        )
        return JsonResponse({'status': 'ok'})
    return JsonResponse({'status': 'error'}, status=400)


@login_required
def notification_settings(request):
    preference, created = NotificationPreference.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        preference.email_enabled = bool(request.POST.get('email_enabled'))
        preference.push_enabled = bool(request.POST.get('push_enabled'))
        preference.booking_reminders = bool(request.POST.get('booking_reminders'))
        preference.subscription_expiring = bool(request.POST.get('subscription_expiring'))
        preference.marketing = bool(request.POST.get('marketing'))
        preference.messages = bool(request.POST.get('messages'))
        preference.save()
        messages.success(request, 'Настройки уведомлений сохранены.')
        return redirect('profile')
    return render(request, 'core/notification_settings.html', {'preference': preference})
