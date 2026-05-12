from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import SocialPost, Comment, Reaction, InterestGroup, Follow, SocialReport


@login_required
def feed(request):
    posts = SocialPost.objects.filter(is_hidden=False).select_related('author').prefetch_related('comments', 'reactions')[:50]
    return render(request, 'social/feed.html', {'posts': posts})


@login_required
def post_create(request):
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if content:
            SocialPost.objects.create(author=request.user, content=content)
        return redirect('feed')
    return redirect('feed')


@login_required
def post_comment(request, pk):
    post = get_object_or_404(SocialPost, pk=pk)
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if text:
            Comment.objects.create(post=post, author=request.user, content=text)
    return redirect('feed')


@login_required
def post_react(request, pk):
    post = get_object_or_404(SocialPost, pk=pk, is_hidden=False)
    rtype = request.POST.get('type', 'like')
    Reaction.objects.get_or_create(post=post, user=request.user, defaults={'type': rtype})
    return redirect('feed')


@login_required
def post_report(request, pk):
    post = get_object_or_404(SocialPost, pk=pk, is_hidden=False)
    if request.method == 'POST':
        reason = request.POST.get('reason', '').strip()
        SocialReport.objects.get_or_create(
            reporter=request.user,
            post=post,
            defaults={'reason': reason}
        )
        messages.success(request, 'Жалоба отправлена на модерацию.')
    return redirect('feed')


@login_required
def groups(request):
    groups_list = InterestGroup.objects.prefetch_related('members')
    return render(request, 'social/groups.html', {'groups': groups_list})


@login_required
def group_detail(request, pk):
    group = get_object_or_404(InterestGroup, pk=pk)
    return render(request, 'social/group_detail.html', {'group': group})


@login_required
def follow_toggle(request, pk):
    user = get_object_or_404('accounts.User', pk=pk)
    follow, created = Follow.objects.get_or_create(follower=request.user, following=user)
    if not created:
        follow.delete()
    return redirect('feed')
