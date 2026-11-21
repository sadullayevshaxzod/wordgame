from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import path,include
from django.views.decorators.csrf import ensure_csrf_cookie
@ensure_csrf_cookie
def csrf(request):return JsonResponse({'ready':True})
def health(request):return JsonResponse({'status':'ok'})
urlpatterns=[path(settings.ADMIN_PATH,admin.site.urls),path('api/csrf/',csrf),path('api/health/',health),path('api/vocabulary/',include('vocabulary.urls')),path('api/dialogues/',include('dialogues.urls')),path('api/game/',include('game.urls')),path('api/ai/',include('ai_examples.urls'))]
if settings.DEBUG:urlpatterns+=static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
elif settings.RAILWAY_GATEWAY:
    from common.media import serve_media
    urlpatterns.append(path('media/<path:name>',serve_media))
handler404='common.exceptions.not_found';handler500='common.exceptions.server_error'
