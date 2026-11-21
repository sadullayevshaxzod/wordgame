import io
import tempfile
from pathlib import Path
from unittest.mock import patch
from django.test import SimpleTestCase,TestCase,RequestFactory,override_settings
from django.http import JsonResponse,Http404
from django.core.management import call_command
from common.middleware import TrustedProxyMiddleware
from common.media import serve_media
from vocabulary.models import Word

SECRET='gateway-secret-for-tests-only-'+'x'*60
@override_settings(RAILWAY_GATEWAY=True,GATEWAY_SECRET=SECRET)
class GatewayTrust(SimpleTestCase):
    def test_only_authenticated_proxy_can_supply_client_identity(self):
        app=TrustedProxyMiddleware(lambda r:JsonResponse({'ip':r.META['REMOTE_ADDR'],'secure':r.is_secure()}))
        req=RequestFactory().get('/api/vocabulary/words/',HTTP_X_REAL_IP='8.8.8.8',HTTP_X_FORWARDED_PROTO='https')
        self.assertEqual(app(req).status_code,403)
        req.META['HTTP_X_WORDGAME_GATEWAY']='wrong';self.assertEqual(app(req).status_code,403)
        req.META['HTTP_X_WORDGAME_GATEWAY']='\u00ff';self.assertEqual(app(req).status_code,403)
        req.META['HTTP_X_WORDGAME_GATEWAY']=SECRET
        with override_settings(SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https')):
            response=app(req);self.assertEqual(response.status_code,200);self.assertIn(b'8.8.8.8',response.content);self.assertIn(b'true',response.content)
        req.META['HTTP_X_REAL_IP']='1.1.1.1, 8.8.8.8';self.assertEqual(app(req).status_code,400)
    def test_private_healthcheck_works_without_secrets(self):
        app=TrustedProxyMiddleware(lambda r:JsonResponse({'wrong':True}))
        self.assertEqual(app(RequestFactory().get('/api/health/')).status_code,200)
        self.assertEqual(app(RequestFactory().post('/api/health/')).status_code,403)

class MediaSecurity(SimpleTestCase):
    def test_audio_range_head_and_safe_paths(self):
        with tempfile.TemporaryDirectory() as folder,override_settings(MEDIA_ROOT=folder):
            root=Path(folder);(root/'word.mp3').write_bytes(b'ID3abcdefghijk')
            (root/'.private.mp3').write_bytes(b'secret');(root/'bad.html').write_text('<script>bad</script>')
            request=RequestFactory().get('/',HTTP_RANGE='bytes=3-5');r=serve_media(request,'word.mp3')
            self.assertEqual(r.status_code,206);self.assertEqual(b''.join(r.streaming_content),b'abc');r.close()
            r=serve_media(RequestFactory().head('/'),'word.mp3');self.assertEqual(r.status_code,200);self.assertEqual(r['Content-Length'],'14');self.assertEqual(r.content,b'')
            for header in ['bytes=100-200','bytes=0-1,4-5','bytes=-0','bytes='+'1'*5000+'-']:
                self.assertEqual(serve_media(RequestFactory().get('/',HTTP_RANGE=header),'word.mp3').status_code,416)
            for name in ['../private.mp3','.private.mp3','bad.html']:
                with self.assertRaises(Http404):serve_media(RequestFactory().get('/'),name)
            (root/'link.mp3').symlink_to(root/'word.mp3')
            with self.assertRaises(Http404):serve_media(RequestFactory().get('/'),'link.mp3')
            self.assertEqual(serve_media(RequestFactory().post('/'),'word.mp3').status_code,405)

class SeedProtection(TestCase):
    def test_seed_is_idempotent_and_never_replaces_uploads(self):
        Word.objects.create(text='custom')
        with tempfile.TemporaryDirectory() as source,tmp_media() as target:
            root=Path(source);(root/'media').mkdir();(root/'media/a.mp3').write_bytes(b'ID3original');(root/'media/b.mp3').write_bytes(b'ID3missing')
            (target/'a.mp3').write_bytes(b'ID3my-upload')
            with override_settings(BASE_DIR=root,MEDIA_ROOT=target):
                call_command('seed_catalog',stdout=io.StringIO());call_command('seed_catalog',stdout=io.StringIO())
            self.assertEqual(Word.objects.count(),1);self.assertEqual((target/'a.mp3').read_bytes(),b'ID3my-upload');self.assertEqual((target/'b.mp3').read_bytes(),b'ID3missing');self.assertFalse(list(target.glob('.seed-*')))

from contextlib import contextmanager
@contextmanager
def tmp_media():
    with tempfile.TemporaryDirectory() as name:yield Path(name)
