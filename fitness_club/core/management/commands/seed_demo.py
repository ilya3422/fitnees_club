from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from core.models import Trainer, Tariff, ClassSession

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        t,_ = Trainer.objects.get_or_create(name='Анна Петрова', defaults={'photo':'trainers/demo.jpg','specialization':'Crossfit','bio':'Сертифицированный тренер'})
        Tariff.objects.get_or_create(title='Месяц', defaults={'price':2990,'description':'Безлимит'})
        ClassSession.objects.get_or_create(title='HIIT', trainer=t, start_time=timezone.now()+timedelta(days=1), end_time=timezone.now()+timedelta(days=1,hours=1), capacity=12)
        self.stdout.write(self.style.SUCCESS('Demo data seeded'))
