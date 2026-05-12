from django.db import models


class SocialPost(models.Model):
    author = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='social_posts')
    content = models.TextField()
    image = models.ImageField(upload_to='social/posts/', blank=True)
    is_hidden = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Пост'
        verbose_name_plural = 'Посты'

    def __str__(self):
        return f'Post by {self.author.email}'


class Comment(models.Model):
    post = models.ForeignKey(SocialPost, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='social_comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'


class Reaction(models.Model):
    REACTION_TYPES = [('like', 'Нравится'), ('fire', 'Огонь'), ('strong', 'Сила')]
    post = models.ForeignKey(SocialPost, on_delete=models.CASCADE, related_name='reactions')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='social_reactions')
    type = models.CharField(max_length=10, choices=REACTION_TYPES, default='like')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('post', 'user')
        verbose_name = 'Реакция'
        verbose_name_plural = 'Реакции'


class InterestGroup(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    members = models.ManyToManyField('accounts.User', related_name='interest_groups', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Группа интересов'
        verbose_name_plural = 'Группы интересов'

    def __str__(self):
        return self.name


class GroupPost(models.Model):
    group = models.ForeignKey(InterestGroup, on_delete=models.CASCADE, related_name='posts')
    author = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Пост в группе'
        verbose_name_plural = 'Посты в группах'


class Follow(models.Model):
    follower = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='following')
    following = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='followers')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'following')
        verbose_name = 'Подписка'
        verbose_name_plural = 'Подписки'


class SocialReport(models.Model):
    STATUS_CHOICES = [
        ('open', 'Открыта'),
        ('resolved', 'Решена'),
        ('rejected', 'Отклонена'),
    ]
    reporter = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='social_reports')
    post = models.ForeignKey(SocialPost, on_delete=models.CASCADE, related_name='reports')
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    resolved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_social_reports')
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('reporter', 'post')
        verbose_name = 'Жалоба на пост'
        verbose_name_plural = 'Жалобы на посты'
