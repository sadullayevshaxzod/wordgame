import secrets
from ipaddress import ip_address
from django.conf import settings
from django.http import JsonResponse
from django.core.signing import BadSignature
class TrustedProxyMiddleware:
    def __init__(self,get_response):self.get_response=get_response
    def __call__(self,request):
        if getattr(settings,'RAILWAY_GATEWAY',False):
            if request.path=='/api/health/' and request.method in ('GET','HEAD'):
                return JsonResponse({'status':'ok'})
            from secrets import compare_digest
            supplied=request.META.get('HTTP_X_WORDGAME_GATEWAY','')
            if not isinstance(supplied,str) or not compare_digest(supplied.encode(),settings.GATEWAY_SECRET.encode()):
                return JsonResponse({'success':False,'message':'Bu ulanishga ruxsat yo‘q.'},status=403)
            try:request.META['REMOTE_ADDR']=str(ip_address(request.META.get('HTTP_X_REAL_IP','')))
            except ValueError:return JsonResponse({'success':False,'message':'So‘rov manzili noto‘g‘ri.'},status=400)
            request.META['HTTP_X_FORWARDED_PROTO']='https'
            request.META.pop('HTTP_X_FORWARDED_HOST',None)
            request.META.pop('HTTP_X_FORWARDED_FOR',None)
            return self.get_response(request)
        if request.META.get('REMOTE_ADDR') in settings.TRUSTED_PROXY_IPS:
            real=request.META.get('HTTP_X_REAL_IP')
            if real:
                try:request.META['REMOTE_ADDR']=str(ip_address(real))
                except ValueError:return JsonResponse({'success':False,'message':'So‘rov manzili noto‘g‘ri.'},status=400)
        else:
            request.META.pop('HTTP_X_FORWARDED_PROTO',None)
        request.META.pop('HTTP_X_FORWARDED_FOR',None)
        return self.get_response(request)
class GuestMiddleware:
    def __init__(self,get_response):self.get_response=get_response
    def __call__(self,request):
        fresh=False
        try:key=request.get_signed_cookie('wg_guest',salt='public-browser',max_age=7200)
        except (KeyError,BadSignature):key=secrets.token_urlsafe(32);fresh=True
        request.guest_key=key
        response=self.get_response(request)
        if fresh and request.path.startswith('/api/'):
            response.set_signed_cookie('wg_guest',key,salt='public-browser',max_age=7200,httponly=True,secure=not settings.DEBUG,samesite='Lax')
        if request.path.startswith('/api/'):
            response['Cache-Control']='no-store'
            if response.status_code>=400 and 'json' not in response.get('Content-Type',''):
                response=JsonResponse({'success':False,'message':'So‘rov bajarilmadi. Ma’lumotlarni tekshiring.'},status=response.status_code)
        return response
class RequestLimitMiddleware:
    def __init__(self,get_response):self.get_response=get_response
    def __call__(self,request):
        from common.throttling import enforce_limit
        from rest_framework.exceptions import APIException
        try:
            if request.path.startswith('/api/'):
                try:size=int(request.META.get('CONTENT_LENGTH') or 0)
                except ValueError:return JsonResponse({'success':False,'message':'So‘rov hajmi noto‘g‘ri.'},status=400)
                if size>65536:return JsonResponse({'success':False,'message':'So‘rov hajmi 64 KB dan oshmasin.'},status=413)
                enforce_limit('api',request.META.get('REMOTE_ADDR','unknown'),240,60)
            if request.path=='/'+settings.ADMIN_PATH+'login/' and request.method=='POST':enforce_limit('admin-login',request.META.get('REMOTE_ADDR','unknown'),10,900)
        except APIException as exc:
            wait=getattr(exc,'wait',None);data={'success':False,'message':'So‘rovlar soni cheklangan. Keyinroq urinib ko‘ring.' if exc.status_code==429 else 'Xizmat vaqtincha mavjud emas. Keyinroq urinib ko‘ring.'}
            if wait:data['retry_after']=int(wait)
            response=JsonResponse(data,status=exc.status_code)
            if wait:response['Retry-After']=str(int(wait))
            return response
        return self.get_response(request)
