# Fitness Club (Django + Bootstrap)

## Эпики
1. Инициализация проекта и окружения
2. Модели, админка, миграцSии
3. Шаблоны Bootstrap и UI
4. Авторизация и бронирования
5. Тесты, Docker, деплой

## Локальный запуск
```bash
git clone <repo>
cd fitness_club
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py runserver
```

## PostgreSQL для продакшна
- Установите `DATABASE_URL=postgres://user:pass@host:5432/dbname`.
- Выполните `python manage.py migrate`.
- Запустите Gunicorn + Nginx.

## Unit tests
`python manage.py test`

## Расширение
- Stripe: заменить mock во view `stripe_checkout` на реальный Checkout Session.
- Google Calendar sync: Celery beat + Google API.
- PWA: добавить manifest, service worker, offline cache.
- React/Vue вариант: API на DRF + отдельный SPA фронтенд.
