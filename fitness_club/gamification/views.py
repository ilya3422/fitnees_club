from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Challenge, ChallengeParticipant, LeaderboardEntry, UserLevel, UserAchievement, Competition, CompetitionResult


@login_required
def challenges(request):
    now = timezone.now()
    active = Challenge.objects.filter(is_active=True, start_at__lte=now, end_at__gte=now)
    my = ChallengeParticipant.objects.filter(user=request.user).select_related('challenge')
    return render(request, 'gamification/challenges.html', {'active_challenges': active, 'my_participations': my})


@login_required
def challenge_join(request, pk):
    challenge = get_object_or_404(Challenge, pk=pk, is_active=True)
    ChallengeParticipant.objects.get_or_create(user=request.user, challenge=challenge)
    return redirect('gamification:challenges')


@login_required
def leaderboard(request):
    entries = LeaderboardEntry.objects.filter(period='all_time').select_related('user').order_by('-score')[:50]
    return render(request, 'gamification/leaderboard.html', {'entries': entries})


@login_required
def my_achievements(request):
    achievements = UserAchievement.objects.filter(user=request.user).select_related('achievement')
    level = getattr(request.user, 'level', None)
    return render(request, 'gamification/my_achievements.html', {'achievements': achievements, 'level': level})


@login_required
def competitions(request):
    now = timezone.now()
    active = Competition.objects.filter(is_active=True, start_at__lte=now, end_at__gte=now)
    return render(request, 'gamification/competitions.html', {'competitions': active})


@login_required
def competition_detail(request, pk):
    competition = get_object_or_404(Competition, pk=pk, is_active=True)
    results = CompetitionResult.objects.filter(competition=competition).select_related('user').order_by('rank')[:50]
    return render(request, 'gamification/competition_detail.html', {'competition': competition, 'results': results})
