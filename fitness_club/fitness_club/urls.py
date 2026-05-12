from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),
    path('billing/', include('billing.urls')),
    path('fitness/', include('fitness.urls')),
    path('staff/', include('staff_panel.urls')),
    path('admin-panel/', include('custom_admin.urls')),
    path('social/', include('social.urls')),
    path('messages/', include('messaging.urls')),
    path('challenges/', include('gamification.urls')),
    path('api/', include('api.urls')),
    path('', include('content.urls')),
    path('', include('core.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
