import os
import sys

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fitness_club.settings')

import django
django.setup()

exec(open('demo_data.py', encoding='utf-8').read())
