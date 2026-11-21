import unicodedata
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from common.models import Timestamped
from common.uploads import validate_image, validate_audio, safe_image


class Level(models.TextChoices):
    GENERAL = "AB", "A1–A2 umumiy"
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"
    C2 = "C2"


class PartOfSpeech(models.TextChoices):
    NOUN = "noun", "Ot"
    VERB = "verb", "Fe’l"
    ADJECTIVE = "adjective", "Sifat"
    ADVERB = "adverb", "Ravish"
    PRONOUN = "pronoun", "Olmosh"
    PREPOSITION = "preposition", "Predlog"
    CONJUNCTION = "conjunction", "Bog‘lovchi"
    DETERMINER = "determiner", "Aniqlovchi"
    ARTICLE = "article", "Artikl"
    NUMBER = "number", "Son"
    MODAL = "modal", "Modal fe’l"
    AUXILIARY = "auxiliary", "Yordamchi fe’l"
    INTERJECTION = "interjection", "Undov"
    PHRASE = "phrase", "Ibora"
    OTHER = "other", "Boshqa"


def normalize_word(text):
    return " ".join(unicodedata.normalize("NFKC", text).strip().casefold().split())


class Topic(Timestamped):
    def descendant_ids(self):
        seen={self.pk};todo=[self.pk]
        while todo:
            ids=set(type(self).objects.filter(parent_id__in=todo).values_list('pk',flat=True))-seen
            seen.update(ids);todo=list(ids)
        return seen

    title = models.CharField(max_length=100, verbose_name="Nomi")
    slug = models.SlugField(unique=True, verbose_name="Havola nomi (slug)")
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        verbose_name="Yuqori mavzu",
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib raqami")

    class Meta:
        verbose_name = "Mavzu"
        verbose_name_plural = "Mavzular"
        ordering = ["order", "title"]

    def clean(self):
        p = self.parent
        seen = {self.pk} if self.pk else set()
        while p:
            if p.pk in seen:
                raise ValidationError("Mavzu o‘ziga yoki o‘z avlodiga bog‘lanmasin.")
            seen.add(p.pk)
            p = p.parent

    def __str__(self):
        return self.title


class Word(Timestamped):
    def clean(self):
        from .quality import clean_lexeme
        self.text=clean_lexeme(self.text)

    language = models.CharField(
        max_length=5,
        default="en",
        choices=[("en", "Inglizcha"), ("ru", "Ruscha")],
        verbose_name="Til",
    )
    text = models.CharField(
        max_length=120, db_index=True, verbose_name="So‘z yoki tarjima"
    )
    normalized_text = models.CharField(
        max_length=120, editable=False, verbose_name="Qidiruv uchun so‘z"
    )

    class Meta:
        verbose_name = "So‘z"
        verbose_name_plural = "So‘zlar"
        ordering = ["text", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["language", "normalized_text"], name="unique_language_word"
            )
        ]

    def save(self, *args, **kwargs):
        self.text = " ".join(self.text.strip().split())
        self.normalized_text = normalize_word(self.text)
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.text} ({self.language})"


class WordMeaning(Timestamped):
    audio = models.FileField("Shu ma’noga tegishli American audio", upload_to="meanings/audio/", blank=True, validators=[validate_audio])
    phonetic = models.CharField("en-US transkripsiya", max_length=150, blank=True)

    word = models.ForeignKey(
        Word, on_delete=models.CASCADE, related_name="meanings", verbose_name="So‘z"
    )
    sense_key = models.CharField(
        max_length=80, default="primary", verbose_name="Ma’no belgisi"
    )
    part_of_speech = models.CharField(
        max_length=20, choices=PartOfSpeech.choices, verbose_name="So‘z turkumi"
    )
    level = models.CharField(
        max_length=2, choices=Level.choices, db_index=True, verbose_name="Daraja"
    )
    definition_en = models.CharField(
        max_length=600, blank=True, verbose_name="Inglizcha izoh"
    )
    image = models.ImageField(
        upload_to="words/images/",
        blank=True,
        validators=[validate_image],
        verbose_name="Rasm",
    )
    topics = models.ManyToManyField(
        Topic, blank=True, related_name="meanings", verbose_name="Mavzular"
    )
    is_published = models.BooleanField(
        default=False, db_index=True, verbose_name="Saytda ko‘rsatilsin"
    )

    class Meta:
        verbose_name = "So‘z ma’nosi"
        verbose_name_plural = "So‘zlar"
        ordering = ["word__text", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["word", "part_of_speech", "sense_key"], name="unique_word_sense"
            )
        ]
        indexes = [models.Index(fields=["is_published", "level"])]

    def clean(self):
        if self.is_published and (not self.image or not self.audio):
            raise ValidationError('Faol ma’noga rasm va audio biriktiring.')

    def save(self, *args, **kwargs):
        if self.image and not self.image._committed:
            self.image = safe_image(self.image)
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.word.text} / {self.part_of_speech} / {self.level}"


class MeaningTranslation(models.Model):
    meaning = models.ForeignKey(
        WordMeaning,
        on_delete=models.CASCADE,
        related_name="translations",
        verbose_name="So‘z ma’nosi",
    )
    language = models.CharField(max_length=5, default="uz", verbose_name="Til")
    text = models.CharField(max_length=150, verbose_name="So‘z yoki tarjima")
    is_primary = models.BooleanField(default=False, verbose_name="Asosiy tarjima")
    is_accepted = models.BooleanField(
        default=True, verbose_name="Javob sifatida qabul qilinsin"
    )

    class Meta:
        verbose_name = "Tarjima"
        verbose_name_plural = "Tarjimalar"
        constraints = [
            models.UniqueConstraint(
                fields=["meaning", "language", "text"],
                name="unique_meaning_translation",
            ),
            models.UniqueConstraint(
                fields=["meaning", "language"],
                condition=models.Q(is_primary=True),
                name="one_primary_translation",
            ),
        ]

    def __str__(self):
        return self.text


class WordSet(Timestamped):
    parent = models.ForeignKey("self", verbose_name="Ota to‘plam", null=True, blank=True, on_delete=models.PROTECT, related_name="children")
    order = models.PositiveIntegerField("Tartib", default=0)

    def clean(self):
        seen={self.pk} if self.pk else set()
        p=self.parent
        while p:
            if p.pk in seen:
                raise ValidationError({"parent":"To‘plam o‘ziga yoki avlodiga bog‘lanmasin."})
            seen.add(p.pk);p=p.parent

    def descendant_ids(self):
        seen={self.pk}; todo=[self.pk]
        while todo:
            ids=set(type(self).objects.filter(parent_id__in=todo,is_published=True).values_list('pk',flat=True))-seen
            seen.update(ids);todo=list(ids)
        return seen

    def save(self, *args, **kwargs):
        if self.cover and not self.cover._committed:
            self.cover = safe_image(self.cover)
        return super().save(*args, **kwargs)

    cover = models.ImageField("To‘plam rasmi", upload_to="sets/", blank=True, validators=[validate_image])
    title = models.CharField(max_length=150, verbose_name="Nomi")
    slug = models.SlugField(unique=True, verbose_name="Havola nomi (slug)")
    topic = models.ForeignKey(
        Topic,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="word_sets",
        verbose_name="Mavzu",
    )
    level = models.CharField(
        max_length=2, choices=Level.choices, blank=True, verbose_name="Daraja"
    )
    description = models.TextField(blank=True, verbose_name="Tavsif")
    is_published = models.BooleanField(
        default=False, verbose_name="Saytda ko‘rsatilsin"
    )
    meanings = models.ManyToManyField(
        WordMeaning,
        through="WordSetItem",
        related_name="sets",
        verbose_name="So‘z ma’nolari",
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "So‘zlar to‘plami"
        verbose_name_plural = "So‘zlar to‘plamlari"


class WordSetItem(models.Model):
    word_set = models.ForeignKey(
        WordSet, on_delete=models.CASCADE, related_name="items", verbose_name="To‘plam"
    )
    meaning = models.ForeignKey(
        WordMeaning, on_delete=models.CASCADE, verbose_name="So‘z ma’nosi"
    )
    order = models.PositiveIntegerField(default=0, verbose_name="Tartib raqami")

    class Meta:
        verbose_name = "To‘plamdagi so‘z"
        verbose_name_plural = "To‘plamdagi so‘zlar"
        ordering = ["order", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["word_set", "meaning"], name="unique_set_meaning"
            )
        ]


class MeaningRelation(models.Model):
    source = models.ForeignKey(WordMeaning,on_delete=models.CASCADE,related_name='outgoing_relations',verbose_name='Birinchi ma’no')
    target = models.ForeignKey(
        WordMeaning,
        on_delete=models.CASCADE,
        related_name="incoming_relations",
        verbose_name="Bog‘langan ma’no",
    )
    kind = models.CharField(
        max_length=10,
        choices=[("antonym", "Antonim"), ("synonym", "Sinonim")],
        verbose_name="Bog‘lanish turi",
    )

    class Meta:
        verbose_name = "Sinonim yoki antonim"
        verbose_name_plural = "Sinonim va antonimlar"
        constraints = [
            models.UniqueConstraint(
                fields=["source", "target", "kind"], name="unique_meaning_relation"
            ),
            models.CheckConstraint(
                condition=models.Q(source__lt=models.F("target")),
                name="canonical_meaning_relation",
            ),
        ]

    def clean(self):
        if self.source_id == self.target_id:
            raise ValidationError("Ma’noni o‘zi bilan bog‘lamang.")
        if self.source_id and self.target_id and self.source_id > self.target_id:
            self.source_id, self.target_id = self.target_id, self.source_id
        if (
            self.source_id
            and self.target_id
            and self.source.word.language != self.target.word.language
        ):
            raise ValidationError("Bir xil tildagi ma’nolarni bog‘lang.")

    def save(self, *args, **kwargs):
        self.clean()
        return super().save(*args, **kwargs)

