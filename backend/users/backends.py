from datetime import timedelta
from django.contrib.auth.backends import ModelBackend
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac
from .models import LoginGuard


def guard_key(username):
    return salted_hmac(
        "wordgame.login", str(username).strip().lower(), algorithm="sha256"
    ).hexdigest()


class GuardedModelBackend(ModelBackend):
    """Shared by REST login and Django admin. Persist failed attempts across restarts."""

    @transaction.atomic
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        username = str(username).strip().lower()
        now = timezone.now()
        guard, _ = LoginGuard.objects.get_or_create(
            key=guard_key(username), defaults={"window_started": now}
        )
        guard = LoginGuard.objects.select_for_update().get(pk=guard.pk)
        if guard.locked_until and guard.locked_until > now:
            return None
        if guard.window_started <= now - timedelta(minutes=15):
            guard.failures = 0
            guard.window_started = now
            guard.locked_until = None
        user = super().authenticate(
            request, username=username, password=password, **kwargs
        )
        if user:
            guard.failures = 0
            guard.locked_until = None
            guard.window_started = now
        else:
            guard.failures += 1
            if guard.failures >= 5:
                guard.locked_until = now + timedelta(minutes=15)
        guard.save()
        return user
