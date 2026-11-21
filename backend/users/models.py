from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class User(AbstractUser):
    email = models.EmailField(unique=True, verbose_name="Email manzili")
    REQUIRED_FIELDS = ["email"]

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
        constraints = [
            models.UniqueConstraint(
                models.functions.Lower("username"), name="username_ci"
            ),
            models.UniqueConstraint(models.functions.Lower("email"), name="email_ci"),
        ]

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        self.username = self.username.strip().lower()
        return super().save(*args, **kwargs)


class LoginGuard(models.Model):
    key = models.CharField(max_length=64, unique=True)
    failures = models.PositiveSmallIntegerField(default=0)
    window_started = models.DateTimeField()
    locked_until = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(
        auto_now=True, db_index=True, verbose_name="Yangilangan vaqt"
    )

    class Meta:
        verbose_name = "Kirish himoyasi"
        verbose_name_plural = "Kirish himoyasi"
