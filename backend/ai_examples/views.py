from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.views import APIView
from rest_framework.response import Response
from common.serializers import StrictSerializer
from common.throttling import enforce_limit
from vocabulary.models import WordMeaning
from .services import generate
class Input(StrictSerializer):
    level=serializers.ChoiceField(choices=['A1','A2','B1']);count=serializers.ChoiceField(choices=[5,10])
class GenerateView(APIView):
    def post(self,request,pk):
        inp=Input(data=request.data);inp.is_valid(raise_exception=True)
        meaning=get_object_or_404(WordMeaning.objects.select_related('word').prefetch_related('translations'),pk=pk,is_published=True,word__language='en')
        enforce_limit('examples-ip',request.META.get('REMOTE_ADDR',''),2,300)
        enforce_limit('examples-total','global',settings.AI_GLOBAL_DAILY_LIMIT,86400)
        return Response(generate(meaning,**inp.validated_data))
