from django.db import models
from django.core.exceptions import ValidationError
from common.models import Timestamped
from common.uploads import validate_audio, validate_image, safe_image
from vocabulary.models import Level, Topic, WordMeaning


class Dialogue(Timestamped):
    title = models.CharField(max_length=150, verbose_name="Nomi")
    slug = models.SlugField(unique=True, verbose_name="Havola nomi (slug)")
    level = models.CharField(max_length=2, choices=Level.choices, default="AB", verbose_name="Daraja")
    language = models.CharField(max_length=5, default="en", verbose_name="Til")
    topics = models.ManyToManyField(Topic, blank=True, verbose_name="Mavzular")
    description = models.TextField(blank=True, verbose_name="Tavsif")
    cover = models.ImageField(
        upload_to="dialogues/images/",
        blank=True,
        validators=[validate_image],
        verbose_name="Muqova rasmi",
    )
    audio = models.FileField(
        upload_to="dialogues/audio/",
        blank=True,
        validators=[validate_audio],
        verbose_name="Audio fayl",
    )
    video_url = models.URLField(blank=True, verbose_name="YouTube video havolasi")
    is_published = models.BooleanField(
        default=False, verbose_name="Saytda ko‘rsatilsin"
    )
    vocabulary = models.ManyToManyField(
        WordMeaning, blank=True, verbose_name="Suhbatdagi so‘zlar"
    )

    def __str__(self):
        return self.title

    def clean(self):
        if self.video_url:
            from urllib.parse import urlparse

            u = urlparse(self.video_url)
            if u.scheme != "https" or u.hostname not in [
                "www.youtube.com",
                "youtube.com",
                "youtu.be",
                "www.youtube-nocookie.com",
            ]:
                raise ValidationError(
                    {"video_url": "YouTube HTTPS havolasini kiriting."}
                )

    def save(self, *args, **kwargs):
        if self.cover and not self.cover._committed:
            self.cover = safe_image(self.cover)
        return super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Suhbat"
        verbose_name_plural = "Suhbatlar"


class DialogueLine(models.Model):
    dialogue = models.ForeignKey(
        Dialogue, on_delete=models.CASCADE, related_name="lines", verbose_name="Suhbat"
    )
    speaker = models.CharField(max_length=60, verbose_name="Suhbatdosh")
    text_en = models.CharField(max_length=1000, verbose_name="Inglizcha matn")
    text_uz = models.CharField(max_length=1200, verbose_name="O‘zbekcha tarjima")
    order = models.PositiveSmallIntegerField(verbose_name="Tartib raqami")
    start_ms = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="Boshlanish vaqti (millisoniya)"
    )
    end_ms = models.PositiveIntegerField(
        null=True, blank=True, verbose_name="Tugash vaqti (millisoniya)"
    )

    class Meta:
        verbose_name = "Suhbat replikasi"
        verbose_name_plural = "Suhbat replikalari"
        ordering = ["order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["dialogue", "order"], name="dialogue_line_order"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(start_ms__isnull=True, end_ms__isnull=True)
                    | models.Q(
                        start_ms__isnull=False,
                        end_ms__isnull=False,
                        end_ms__gt=models.F("start_ms"),
                    )
                ),
                name="valid_line_timing",
            ),
        ]

