import unicodedata
from django.db.models import Q,Prefetch
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from .models import Word,WordMeaning,WordSet,Topic
from .serializers import WordSerializer,SetSerializer,TopicSerializer
def filtered_meanings(params):
    if 'part_of_speech' in params:raise ValidationError({'part_of_speech':'So‘z turkumi bo‘yicha filtrlash qo‘llanmaydi.'})
    qs=WordMeaning.objects.filter(is_published=True,translations__language='uz',translations__is_accepted=True).distinct()
    level=params.get('level');language=params.get('language','en');topic=params.get('topic');ws=params.get('set')
    if language not in ['en','ru']:raise ValidationError({'language':'Til noto‘g‘ri tanlangan.'})
    qs=qs.filter(word__language=language)
    if level:
        if level not in ['A1','A2','B1']:raise ValidationError({'level':'A1, A2 yoki B1 darajasini tanlang.'})
        qs=qs.filter(level=level)
    if topic:
        if not topic.isascii() or not topic.isdigit() or len(topic)>10:raise ValidationError({'topic':'Mavzuni ro‘yxatdan tanlang.'})
        qs=qs.filter(topics__id__in=get_object_or_404(Topic,pk=int(topic)).descendant_ids())
    if ws:
        if not ws.isascii() or not ws.isdigit() or len(ws)>10:raise ValidationError({'set':'To‘plamni ro‘yxatdan tanlang.'})
        qs=qs.filter(sets__id__in=get_object_or_404(WordSet,pk=int(ws),is_published=True).descendant_ids())
    search=params.get('search','').strip()
    if len(search)>100 or any(c in search for c in '<>') or any(unicodedata.category(c).startswith('C') for c in search):raise ValidationError({'search':'Qidiruvga 100 belgigacha oddiy matn kiriting.'})
    if search:qs=qs.filter(Q(word__text__icontains=search)|Q(translations__text__icontains=search))
    return qs.distinct()
class TopicsView(generics.ListAPIView):
    serializer_class=TopicSerializer
    def get_queryset(self):
        ids=set()
        for t in Topic.objects.filter(Q(meanings__is_published=True)|Q(word_sets__is_published=True)).distinct():
            while t and t.pk not in ids:ids.add(t.pk);t=t.parent
        return Topic.objects.filter(pk__in=ids).order_by('order','title')
class WordsView(generics.ListAPIView):
    serializer_class=WordSerializer
    def get_queryset(self):
        ms=filtered_meanings(self.request.query_params)
        return Word.objects.filter(meanings__in=ms).distinct().prefetch_related(Prefetch('meanings',queryset=ms.prefetch_related('translations','topics'))).order_by('text','id')
class WordDetailView(generics.RetrieveAPIView):
    serializer_class=WordSerializer
    queryset=Word.objects.filter(meanings__is_published=True).distinct().prefetch_related(Prefetch('meanings',queryset=WordMeaning.objects.filter(is_published=True).prefetch_related('translations','topics')))
class SetsView(generics.ListAPIView):
    serializer_class=SetSerializer
    def get_queryset(self):
        qs=WordSet.objects.filter(is_published=True).select_related('topic')
        level=self.request.query_params.get('level');parent=self.request.query_params.get('parent')
        if level:
            if level not in ['A1','A2','B1']:raise ValidationError({'level':'A1, A2 yoki B1 tanlang.'})
            ids=[s.pk for s in qs if WordMeaning.objects.filter(sets__id__in=s.descendant_ids(),level=level,is_published=True).exists()];qs=qs.filter(pk__in=ids)
        if parent is not None:
            if parent in ('','root'):qs=qs.filter(parent__isnull=True)
            elif parent.isascii() and parent.isdigit() and len(parent)<=10:qs=qs.filter(parent_id=int(parent))
            else:raise ValidationError({'parent':'Ota to‘plam noto‘g‘ri tanlangan.'})
        return qs.order_by('order','id')
class SetWordsView(WordsView):
    def get_queryset(self):
        params=self.request.query_params.copy();params['set']=str(self.kwargs['pk']);ms=filtered_meanings(params)
        return Word.objects.filter(meanings__in=ms).distinct().prefetch_related(Prefetch('meanings',queryset=ms.prefetch_related('translations','topics'))).order_by('text','id')
