
from django.contrib import admin
from django.urls import path,include


from django.views.static import serve
from django.conf import settings

from smart_backend.settings import MEDIA_ROOT

urlpatterns = [
    path('admin/', admin.site.urls),
    path('smart/', include('smart.urls')),
    path('media/<path:path>', serve,{'document_root': settings.MEDIA_ROOT}),
]

