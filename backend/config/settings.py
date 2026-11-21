from pathlib import Path
import environ
from django.core.exceptions import ImproperlyConfigured
BASE_DIR=Path(__file__).resolve().parent.parent
env=environ.Env(DEBUG=(bool,False));environ.Env.read_env(BASE_DIR/'.env')
DEBUG=env.bool('DEBUG',default=False)
SECRET_KEY=env('SECRET_KEY')
if len(SECRET_KEY)<50:raise ImproperlyConfigured('SECRET_KEY kamida 50 belgidan iborat bo‘lsin.')
ALLOWED_HOSTS=env.list('ALLOWED_HOSTS',default=['127.0.0.1','localhost'] if DEBUG else [])
if not DEBUG and not env.bool('RAILWAY_GATEWAY',default=False) and (not ALLOWED_HOSTS or '*' in ALLOWED_HOSTS):raise ImproperlyConfigured('Production uchun aniq ALLOWED_HOSTS kiriting.')
INSTALLED_APPS=['jazzmin','common.apps.PublicAdminConfig','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','django_otp','django_otp.plugins.otp_totp','rest_framework','users','vocabulary','dialogues','game','ai_examples']
MIDDLEWARE=['common.middleware.TrustedProxyMiddleware','django.middleware.security.SecurityMiddleware','whitenoise.middleware.WhiteNoiseMiddleware','common.middleware.RequestLimitMiddleware','common.middleware.GuestMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django_otp.middleware.OTPMiddleware','django.contrib.messages.middleware.MessageMiddleware','django.middleware.clickjacking.XFrameOptionsMiddleware']
ROOT_URLCONF='config.urls'
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages']}}]
WSGI_APPLICATION='config.wsgi.application';ASGI_APPLICATION='config.asgi.application'
DATABASES={'default':environ.Env.db_url_config(env('DATABASE_URL',default='') or f'sqlite:///{BASE_DIR / "db.sqlite3"}')}
if DATABASES['default']['ENGINE']=='django.db.backends.sqlite3':DATABASES['default']['OPTIONS']={'timeout':20,'transaction_mode':'IMMEDIATE'}
REDIS_URL=env('REDIS_URL',default='')
if not DEBUG and not REDIS_URL:raise ImproperlyConfigured('Production uchun umumiy Redis sozlanishi shart.')
CACHES={'default':{'BACKEND':'django_redis.cache.RedisCache','LOCATION':REDIS_URL,'OPTIONS':{'CLIENT_CLASS':'django_redis.client.DefaultClient','SOCKET_CONNECT_TIMEOUT':2,'SOCKET_TIMEOUT':2}} if REDIS_URL else {'BACKEND':'django.core.cache.backends.locmem.LocMemCache','LOCATION':'wordgame-development'}}
AUTH_USER_MODEL='users.User';AUTHENTICATION_BACKENDS=['users.backends.GuardedModelBackend']
AUTH_PASSWORD_VALIDATORS=[{'NAME':'users.password_validation.UserAttributeSimilarityValidator'},{'NAME':'users.password_validation.MinimumLengthValidator','OPTIONS':{'min_length':12}},{'NAME':'users.password_validation.CommonPasswordValidator'},{'NAME':'users.password_validation.NumericPasswordValidator'}]
LANGUAGE_CODE='uz';TIME_ZONE='Asia/Samarkand';USE_I18N=True;USE_TZ=True;DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
STATIC_URL='/static/';STATIC_ROOT=BASE_DIR/'staticfiles';MEDIA_URL='/media/';MEDIA_ROOT=Path(env('MEDIA_ROOT',default=str(BASE_DIR/'media')))
DATA_UPLOAD_MAX_MEMORY_SIZE=12*1024*1024;FILE_UPLOAD_MAX_MEMORY_SIZE=1024*1024;DATA_UPLOAD_MAX_NUMBER_FIELDS=1000
REST_FRAMEWORK={'DEFAULT_AUTHENTICATION_CLASSES':['common.authentication.PublicCSRF'],'DEFAULT_PERMISSION_CLASSES':['rest_framework.permissions.AllowAny'],'DEFAULT_PARSER_CLASSES':['common.parsers.LimitedJSONParser'],'DEFAULT_RENDERER_CLASSES':['rest_framework.renderers.JSONRenderer'],'DEFAULT_PAGINATION_CLASS':'common.pagination.StandardPagination','PAGE_SIZE':30,'EXCEPTION_HANDLER':'common.exceptions.api_exception_handler','DEFAULT_THROTTLE_CLASSES':[]}
ADMIN_PATH=env('ADMIN_PATH',default='admin/' if DEBUG else '')
if not ADMIN_PATH.endswith('/') or not ADMIN_PATH or not all(c.isalnum() or c in '-_/' for c in ADMIN_PATH) or ADMIN_PATH.startswith('/') or ADMIN_PATH.startswith(('api/','media/','static/')):raise ImproperlyConfigured('ADMIN_PATH xavfsiz nisbiy manzil bo‘lsin va / bilan tugasin.')
ADMIN_REQUIRE_OTP=env.bool('ADMIN_REQUIRE_OTP',default=not DEBUG)
if not DEBUG and not ADMIN_REQUIRE_OTP:raise ImproperlyConfigured('Productionda administrator uchun ikki bosqichli kirish yoqilgan bo‘lsin.')
SESSION_COOKIE_AGE=3600;SESSION_EXPIRE_AT_BROWSER_CLOSE=True;SESSION_COOKIE_SECURE=not DEBUG;SESSION_COOKIE_HTTPONLY=True;SESSION_COOKIE_SAMESITE='Strict'
CSRF_COOKIE_SECURE=not DEBUG;CSRF_COOKIE_SAMESITE='Lax'
CSRF_TRUSTED_ORIGINS=env.list('CSRF_TRUSTED_ORIGINS',default=['http://localhost:5173','http://127.0.0.1:5173'] if DEBUG else [])
CSRF_FAILURE_VIEW='common.exceptions.csrf_failure'
SECURE_SSL_REDIRECT=not DEBUG;SECURE_HSTS_SECONDS=31536000 if not DEBUG else 0;SECURE_HSTS_INCLUDE_SUBDOMAINS=True;SECURE_HSTS_PRELOAD=True;SECURE_CONTENT_TYPE_NOSNIFF=True;X_FRAME_OPTIONS='DENY';SECURE_REFERRER_POLICY='same-origin'
TRUSTED_PROXY_IPS=env.list('TRUSTED_PROXY_IPS',default=[])
if not env.bool('RAILWAY_GATEWAY',default=False) and env.bool('TRUST_PROXY_SSL_HEADER',default=False):
 if not TRUSTED_PROXY_IPS:raise ImproperlyConfigured('HTTPS proxy uchun TRUSTED_PROXY_IPS kiriting.')
 SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')
EMAIL_BACKEND='django.core.mail.backends.dummy.EmailBackend'
GROQ_API_KEY=env('GROQ_API_KEY',default='');GROQ_MODEL=env('GROQ_MODEL',default='openai/gpt-oss-20b')
AI_GLOBAL_DAILY_LIMIT=env.int('AI_GLOBAL_DAILY_LIMIT',default=500)
GAME_TTL_SECONDS=1800
JAZZMIN_SETTINGS={'site_title':'WordGame boshqaruvi','site_header':'WordGame','site_brand':'WordGame','welcome_sign':'Boshqaruv paneliga xush kelibsiz','site_logo':'vocabulary/wordgame.svg','site_icon':'vocabulary/wordgame.svg','custom_css':'vocabulary/admin.css','use_google_fonts_cdn':False,'search_model':['vocabulary.Word'],'order_with_respect_to':['vocabulary.Word','vocabulary.WordSet','dialogues.Dialogue','users.User'],'hide_models':['auth.Group','vocabulary.WordMeaning','vocabulary.Topic','vocabulary.MeaningTranslation','vocabulary.MeaningRelation','otp_totp.TOTPDevice'],'icons':{'vocabulary.Word':'fas fa-book','vocabulary.WordSet':'fas fa-layer-group','dialogues.Dialogue':'fas fa-comments','users.User':'fas fa-user-shield'}}
JAZZMIN_UI_TWEAKS={'theme':'flatly','navbar':'navbar-dark navbar-success','sidebar':'sidebar-dark-success'}
LOGGING={'version':1,'disable_existing_loggers':False,'handlers':{'console':{'class':'logging.StreamHandler'}},'loggers':{'httpx':{'handlers':['console'],'level':'WARNING'},'httpcore':{'handlers':['console'],'level':'WARNING'}}}

FIXTURE_DIRS=[BASE_DIR/'data']
OTP_TOTP_ISSUER='WordGame'
OTP_ADMIN_HIDE_SENSITIVE_DATA=True

# Railway: one public Node gateway, Django is private and authenticates its proxy.
RAILWAY_GATEWAY=env.bool('RAILWAY_GATEWAY',default=False)
GATEWAY_SECRET=env('GATEWAY_SECRET',default='')
if RAILWAY_GATEWAY:
    from urllib.parse import urlsplit
    PUBLIC_ORIGIN=env('PUBLIC_ORIGIN')
    origin=urlsplit(PUBLIC_ORIGIN)
    if origin.scheme!='https' or not origin.hostname or origin.path not in ('','/') or origin.query or origin.fragment or origin.username or origin.password or origin.port not in (None,443):
        raise ImproperlyConfigured('PUBLIC_ORIGIN faqat HTTPS domen bo‘lsin.')
    if len(GATEWAY_SECRET)<50 or GATEWAY_SECRET==SECRET_KEY:
        raise ImproperlyConfigured('GATEWAY_SECRET kamida 50 belgili alohida maxfiy kalit bo‘lsin.')
    ALLOWED_HOSTS=[origin.hostname,'healthcheck.railway.app']
    CSRF_TRUSTED_ORIGINS=[PUBLIC_ORIGIN.rstrip('/')]
    SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')
    USE_X_FORWARDED_HOST=False
# Jazzmin builds some asset URLs from directory prefixes; use compressed storage without a strict manifest.
STORAGES={
    'default':{'BACKEND':'django.core.files.storage.FileSystemStorage'},
    'staticfiles':{'BACKEND':'django.contrib.staticfiles.storage.StaticFilesStorage' if DEBUG else 'whitenoise.storage.CompressedStaticFilesStorage'},
}
# Proxy media paths stay on the browser's public origin; no cross-domain cookies.
