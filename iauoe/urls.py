from django.contrib import admin
from django.conf.urls.i18n import i18n_patterns
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', include('blog.urls')),
    path('archeology/', include('archeology.urls')),
    path('calendar/', include('count.urls')),
    path('library/', include('library.urls')),
    path('study/', include('study.urls')),
    path('cuenta/', include('users.urls')),
    path('dictionaries/', include('dictionaries.urls')),
    path('admin/', admin.site.urls),

  #  path('api/', include('library.api.urls')),
    path('i18n/', include('django.conf.urls.i18n')), 
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
