import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fitness_club.settings')
app = Celery('fitness_club')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
