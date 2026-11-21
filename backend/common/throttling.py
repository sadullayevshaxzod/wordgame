import math,secrets,time,threading
from contextlib import contextmanager
from django.conf import settings
from django.core.cache import cache
from django.utils.crypto import salted_hmac
from rest_framework.exceptions import APIException,Throttled
class TemporaryUnavailable(APIException):
    status_code=503;default_detail='Xizmat vaqtincha mavjud emas. Keyinroq urinib ko‘ring.'
_mutex=threading.RLock()
def identity(value):return salted_hmac('public-limit',str(value),algorithm='sha256').hexdigest()
LUA="""
local t=redis.call('TIME');local now=t[1]*1000+math.floor(t[2]/1000)
local window=tonumber(ARGV[1]);local limit=tonumber(ARGV[2])
redis.call('ZREMRANGEBYSCORE',KEYS[1],'-inf',now-window)
if redis.call('ZCARD',KEYS[1])>=limit then
 local first=redis.call('ZRANGE',KEYS[1],0,0,'WITHSCORES')
 return math.max(1,math.ceil((tonumber(first[2])+window-now)/1000))
end
redis.call('ZADD',KEYS[1],now,ARGV[3]);redis.call('PEXPIRE',KEYS[1],window);return 0
"""
def enforce_limit(scope,key,limit,seconds):
    key='limit:'+scope+':'+identity(key)
    try:
        if settings.REDIS_URL:
            from django_redis import get_redis_connection
            wait=int(get_redis_connection('default').eval(LUA,1,key,seconds*1000,limit,secrets.token_hex(12)))
        else:
            with _mutex:
                now=time.time();history=[t for t in cache.get(key,[]) if t>now-seconds]
                wait=max(1,math.ceil(history[0]+seconds-now)) if len(history)>=limit else 0
                if not wait:history.append(now);cache.set(key,history,seconds)
    except Exception:raise TemporaryUnavailable() from None
    if wait:raise Throttled(wait=wait)
def cached_get(key):
    try:return cache.get(key)
    except Exception:raise TemporaryUnavailable() from None
def cached_set(key,value,timeout):
    try:cache.set(key,value,timeout)
    except Exception:raise TemporaryUnavailable() from None
def cached_delete(key):
    try:cache.delete(key)
    except Exception:raise TemporaryUnavailable() from None
@contextmanager
def game_lock(key):
    if not settings.REDIS_URL:
        with _mutex:yield
        return
    try:
        lock=cache.lock('game-lock:'+key,timeout=15,blocking_timeout=0)
        acquired=lock.acquire(blocking=False)
    except Exception:raise TemporaryUnavailable() from None
    if not acquired:
        from common.exceptions import Conflict
        raise Conflict('Javobingiz tekshirilmoqda. Birozdan keyin urinib ko‘ring.')
    try:yield
    finally:
        try:lock.release()
        except Exception:pass
