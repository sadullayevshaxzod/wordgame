from rest_framework import serializers
from .models import Topic,Word,WordMeaning,MeaningTranslation,WordSet
class TopicSerializer(serializers.ModelSerializer):
    class Meta:model=Topic;fields=['id','title','slug','parent','order']
class TranslationSerializer(serializers.ModelSerializer):
    class Meta:model=MeaningTranslation;fields=['language','text','is_primary','is_accepted']
class MeaningSerializer(serializers.ModelSerializer):
    word_id=serializers.IntegerField(read_only=True)
    text=serializers.CharField(source='word.text',read_only=True)
    language=serializers.CharField(source='word.language',read_only=True)
    translations=serializers.SerializerMethodField()
    topics=TopicSerializer(many=True,read_only=True)
    def get_translations(self,obj):return TranslationSerializer([t for t in obj.translations.all() if t.is_accepted],many=True).data
    class Meta:model=WordMeaning;fields=['id','word_id','text','language','part_of_speech','level','definition_en','image','audio','phonetic','translations','topics']
class WordSerializer(serializers.ModelSerializer):
    meanings=serializers.SerializerMethodField()
    parts_of_speech=serializers.SerializerMethodField()
    def get_meanings(self,obj):return MeaningSerializer([m for m in obj.meanings.all() if m.is_published],many=True,context=self.context).data
    def get_parts_of_speech(self,obj):return list(dict.fromkeys(m.part_of_speech for m in obj.meanings.all() if m.is_published))
    class Meta:model=Word;fields=['id','language','text','parts_of_speech','meanings']
class SetSerializer(serializers.ModelSerializer):
    ready_count=serializers.SerializerMethodField()
    def get_ready_count(self,obj):
        qs=WordMeaning.objects.filter(sets__id__in=obj.descendant_ids(),is_published=True)
        request=self.context.get('request')
        if request and request.query_params.get('level'):qs=qs.filter(level=request.query_params['level'])
        return qs.values('word_id').distinct().count()
    class Meta:model=WordSet;fields=['id','title','slug','topic','level','description','cover','parent','order','ready_count']
