import uuid
from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils.html import format_html
from .models import Word,WordMeaning,MeaningTranslation,WordSet,WordSetItem,Topic,MeaningRelation
class MeaningForm(forms.ModelForm):
    uzbek=forms.CharField(label='O‘zbekcha tarjima',max_length=150)
    word_sets=forms.ModelMultipleChoiceField(label='To‘plamlar',queryset=WordSet.objects.filter(is_published=True),required=True)
    class Meta:
        model=WordMeaning
        fields=['uzbek','part_of_speech','level','definition_en','image','audio','phonetic','word_sets','is_published']
        help_texts={'part_of_speech':'Ma’lumot uchun; qidiruv va o‘yinda filtrlash uchun ishlatilmaydi.','is_published':'O‘chirilsa, keyingi tozalashda bu ma’no olib tashlanadi.'}
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        if self.instance.pk:
            t=self.instance.translations.filter(language='uz',is_primary=True,is_accepted=True).first();self.initial['uzbek']=t.text if t else '';self.initial['word_sets']=self.instance.sets.all()
        else:self.initial['is_published']=True;self.instance.sense_key=uuid.uuid4().hex
    def clean_uzbek(self):
        from common.utils import plain_text
        try:return plain_text(self.cleaned_data['uzbek'],150)
        except Exception as exc:raise forms.ValidationError('Tarjimaga 150 belgigacha oddiy matn kiriting.') from None
class MeaningInline(admin.StackedInline):
    model=WordMeaning;form=MeaningForm;extra=0;min_num=1
    fields=['uzbek','part_of_speech','level','definition_en','word_sets','image','audio','phonetic','is_published']
    verbose_name='Ma’no va tarjima';verbose_name_plural='Tarjima, rasm va talaffuz'
@admin.register(Word)
class WordAdmin(admin.ModelAdmin):
    fields=['text','language'];inlines=[MeaningInline];save_on_top=True
    list_display=['text','translation','levels','collections','thumbnail','audio_player']
    search_fields=['text','meanings__translations__text'];list_filter=['meanings__level','meanings__sets']
    def get_queryset(self,request):return super().get_queryset(request).prefetch_related('meanings__translations','meanings__sets')
    @admin.display(description='Tarjimalar')
    def translation(self,obj):return ', '.join(dict.fromkeys(t.text for m in obj.meanings.all() for t in m.translations.all() if t.is_accepted and t.language=='uz'))
    @admin.display(description='Darajalar')
    def levels(self,obj):return ', '.join(dict.fromkeys(m.level for m in obj.meanings.all()))
    @admin.display(description='To‘plamlar')
    def collections(self,obj):return ', '.join(dict.fromkeys(s.title for m in obj.meanings.all() for s in m.sets.all()))
    @admin.display(description='Rasm')
    def thumbnail(self,obj):
        m=next((m for m in obj.meanings.all() if m.image),None)
        return format_html('<img src="{}" width="64" height="48" alt="">',m.image.url) if m else 'Rasm yo‘q'
    @admin.display(description='Audio')
    def audio_player(self,obj):
        m=next((m for m in obj.meanings.all() if m.audio),None)
        return format_html('<audio controls preload="none" src="{}"></audio>',m.audio.url) if m else 'Audio yo‘q'
    @transaction.atomic
    def save_formset(self,request,form,formset,change):
        objects=formset.save(commit=False)
        for obj in formset.deleted_objects:obj.delete()
        for obj in objects:
            obj.save();f=next(f for f in formset.forms if f.instance is obj);d=f.cleaned_data
            current=obj.translations.filter(language='uz',is_primary=True).first()
            target=obj.translations.filter(language='uz',text=d['uzbek']).first()
            obj.translations.filter(language='uz').update(is_primary=False)
            if target is None and current is not None:
                current.text=d['uzbek'];current.is_primary=True;current.is_accepted=True;current.save()
            else:
                MeaningTranslation.objects.update_or_create(meaning=obj,language='uz',text=d['uzbek'],defaults={'is_primary':True,'is_accepted':True})
            obj.sets.set(d['word_sets']);obj.topics.set(Topic.objects.filter(word_sets__in=d['word_sets']).distinct())
        formset.save_m2m()
@admin.register(WordMeaning)
class MeaningAdmin(admin.ModelAdmin):
    def has_add_permission(self,request):return False
    search_fields=['word__text','translations__text'];list_display=['word','level'];fields=['word','part_of_speech','level','definition_en','image','audio','phonetic','is_published']
    def get_model_perms(self,request):return {}
class SetItemInline(admin.TabularInline):
    model=WordSetItem;extra=0;autocomplete_fields=['meaning']
@admin.register(WordSet)
class SetAdmin(admin.ModelAdmin):
    list_display=['title','parent','order','is_published'];fields=['title','slug','parent','topic','cover','order','description','is_published'];search_fields=['title'];list_filter=['parent','is_published'];prepopulated_fields={'slug':('title',)};inlines=[SetItemInline]
@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    search_fields=['title']
    def get_model_perms(self,request):return {}
@admin.register(MeaningRelation)
class RelationAdmin(admin.ModelAdmin):
    fields=['source','target','kind'];autocomplete_fields=['source','target'];list_display=['source','kind','target']
    def get_model_perms(self,request):return {}
