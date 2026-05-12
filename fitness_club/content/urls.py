from django.urls import path
from . import views

app_name = 'content'

urlpatterns = [
    path('news/', views.news_list, name='news_list'),
    path('news/<slug>/', views.news_detail, name='news_detail'),
    path('gallery/', views.gallery, name='gallery'),
    path('videos/', views.videos, name='videos'),
]
