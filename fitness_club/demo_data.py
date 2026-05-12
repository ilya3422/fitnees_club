from django.utils import timezone
from datetime import date, time, datetime, timedelta
from accounts.models import User
from club.models import Room, FAQItem, Trainer
from schedule.models import ClassTemplate, ClassSession
from memberships.models import Tariff

# Create rooms
room1, _ = Room.objects.get_or_create(name='Зал А', defaults={'capacity': 20, 'color': '#6366f1'})
room2, _ = Room.objects.get_or_create(name='Зал Б', defaults={'capacity': 15, 'color': '#22c55e'})

# Create trainers
for i, data in enumerate([
    ('Алексей', 'Петров', 'aleksey-petrov', 'Силовые тренировки', 8),
    ('Мария', 'Иванова', 'mariya-ivanova', 'Йога и пилатес', 6),
    ('Дмитрий', 'Сидоров', 'dmitriy-sidorov', 'Кроссфит', 5),
    ('Анна', 'Смирнова', 'anna-smirnova', 'Стретчинг', 4),
    ('Игорь', 'Кузнецов', 'igor-kuznetsov', 'Бокс', 10),
    ('Елена', 'Васильева', 'elena-vasilieva', 'Кардио', 3),
], 1):
    Trainer.objects.get_or_create(slug=data[2], defaults={
        'first_name': data[0], 'last_name': data[1], 'specialization': data[3],
        'experience_years': data[4], 'is_active': True,
        'is_featured': i <= 4,
    })

# Create tariffs
Tariff.objects.get_or_create(slug='start', defaults={
    'name': 'Старт', 'description': '8 занятий в месяц', 'duration_months': 1,
    'sessions_per_month': 8, 'yookassa_price': 2900, 'freeze_days_allowed': 7,
})
Tariff.objects.get_or_create(slug='base', defaults={
    'name': 'Базовый', 'description': 'Безлимит на 3 месяца', 'duration_months': 3,
    'sessions_per_month': 0, 'yookassa_price': 7900, 'is_popular': True,
    'freeze_days_allowed': 14,
})
Tariff.objects.get_or_create(slug='pro', defaults={
    'name': 'Про', 'description': 'Безлимит на 12 месяцев', 'duration_months': 12,
    'sessions_per_month': 0, 'yookassa_price': 24900, 'freeze_days_allowed': 30,
})

# Create FAQ
faqs = [
    ('Как записаться на занятие?', 'Авторизуйтесь и выберите занятие в расписании.'),
    ('Можно ли заморозить абонемент?', 'Да, в зависимости от тарифа от 7 до 30 дней.'),
    ('Есть ли пробное занятие?', 'Да, первое занятие бесплатно для новых клиентов.'),
    ('Какие часы работы?', 'Ежедневно с 7:00 до 23:00.'),
    ('Есть ли парковка?', 'Да, бесплатная парковка для клиентов.'),
]
for q, a in faqs:
    FAQItem.objects.get_or_create(question=q, defaults={'answer': a})

# Create class templates
trainers = list(Trainer.objects.filter(is_active=True))
rooms = list(Room.objects.all())
templates = [
    ('Йога утром', 0, time(7, 0), 60, 'Начальный', 15),
    ('Кроссфит', 1, time(19, 0), 60, 'Средний', 20),
    ('Пилатес', 2, time(18, 0), 55, 'Начальный', 12),
    ('Бокс', 3, time(20, 0), 75, 'Средний', 10),
    ('Стретчинг', 4, time(12, 0), 45, 'Начальный', 20),
    ('Кардио', 5, time(10, 0), 50, 'Средний', 25),
]
for i, (title, wd, st, dur, diff, cap) in enumerate(templates):
    ClassTemplate.objects.get_or_create(
        title=title, weekday=wd, start_time=st,
        defaults={
            'trainer': trainers[i % len(trainers)],
            'room': rooms[i % len(rooms)],
            'duration_minutes': dur,
            'difficulty': diff,
            'capacity': cap,
        }
    )

# Generate sessions for next 14 days
for template in ClassTemplate.objects.filter(is_active=True):
    for day_offset in range(14):
        target_date = date.today() + timedelta(days=day_offset)
        if target_date.weekday() == template.weekday:
            start_dt = datetime.combine(target_date, template.start_time)
            end_dt = start_dt + timedelta(minutes=template.duration_minutes)
            ClassSession.objects.get_or_create(
                template=template, date=target_date,
                defaults={
                    'start_at': start_dt,
                    'end_at': end_dt,
                    'trainer': template.trainer,
                    'room': template.room,
                    'capacity': template.capacity,
                }
            )

print('Demo data created successfully')
