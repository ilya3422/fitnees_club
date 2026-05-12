from django.urls import path
from . import views

app_name = 'social'

urlpatterns = [
    path('', views.feed, name='feed'),
    path('post/create/', views.post_create, name='post_create'),
    path('post/<int:pk>/comment/', views.post_comment, name='post_comment'),
    path('post/<int:pk>/react/', views.post_react, name='post_react'),
    path('post/<int:pk>/report/', views.post_report, name='post_report'),
    path('groups/', views.groups, name='groups'),
    path('groups/<int:pk>/', views.group_detail, name='group_detail'),
    path('follow/<int:pk>/', views.follow_toggle, name='follow_toggle'),
]
