from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),
    path('tutors/', include('tutors.urls')),
    path('admins/', include('admins.urls')),
    path('accounts/', include('allauth.urls')),
    path("chat/", include("chat.urls")),

]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)