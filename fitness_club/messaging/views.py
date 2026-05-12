from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.utils import timezone
from .models import Conversation, Message


@login_required
def inbox(request):
    conversations = request.user.conversations.prefetch_related('messages').order_by('-updated_at')
    return render(request, 'messaging/inbox.html', {'conversations': conversations})


@login_required
def conversation_detail(request, pk):
    conversation = get_object_or_404(request.user.conversations, pk=pk)
    messages_qs = conversation.messages.select_related('sender').order_by('created_at')
    messages_qs.filter(is_read=False).exclude(sender=request.user).update(is_read=True, read_at=timezone.now())
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if text:
            Message.objects.create(conversation=conversation, sender=request.user, text=text)
        return redirect('messaging:conversation_detail', pk=pk)
    return render(request, 'messaging/conversation.html', {'conversation': conversation, 'messages_list': messages_qs})


@login_required
def start_conversation(request, user_id):
    from accounts.models import User
    other = get_object_or_404(User, pk=user_id)
    conv = Conversation.objects.filter(participants=request.user).filter(participants=other).first()
    if not conv:
        conv = Conversation.objects.create()
        conv.participants.add(request.user, other)
    return redirect('messaging:conversation_detail', pk=conv.pk)
