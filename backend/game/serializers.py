from rest_framework import serializers
from common.serializers import StrictSerializer
from .engines import TYPES
class QuestionCountField(serializers.Field):
    def to_internal_value(self,value):
        if value=='all':return value
        if isinstance(value,bool) or not isinstance(value,int) or not 1<=value<=30:raise serializers.ValidationError('1–30 oralig‘idagi son yoki all tanlang.')
        return value
    def to_representation(self,value):return value
class StartInput(StrictSerializer):
    game_type=serializers.ChoiceField(choices=[k for k,l in TYPES]);source=serializers.ChoiceField(choices=['mixed','set'],default='mixed')
    word_set=serializers.IntegerField(min_value=1,required=False);topic=serializers.IntegerField(min_value=1,required=False)
    level=serializers.ChoiceField(choices=['A1','A2','B1'],required=False);language=serializers.ChoiceField(choices=['en','ru'],default='en')
    answer_type=serializers.ChoiceField(choices=['choice','text'],default='choice');count=QuestionCountField(default=10)
    def validate(self,d):
        if d['source']=='set' and 'word_set' not in d:raise serializers.ValidationError({'word_set':'To‘plamni tanlang.'})
        if d['source']!='set' and 'word_set' in d:raise serializers.ValidationError({'word_set':'To‘plam manbasini tanlang.'})
        if d['game_type']=='matching' and d['answer_type']!='choice':raise serializers.ValidationError({'answer_type':'Juftlashda variantli usulni tanlang.'})
        return d
class AnswerInput(StrictSerializer):
    question_id=serializers.UUIDField();answer=serializers.JSONField()
