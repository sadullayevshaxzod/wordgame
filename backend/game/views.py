from rest_framework.views import APIView
from rest_framework.response import Response
from common.throttling import enforce_limit,cached_delete
from .engines import TYPES
from .serializers import StartInput,AnswerInput
from . import services
class GameTypes(APIView):
    def get(self,request):return Response([{'key':k,'label':v,'supports_text':k!='matching'} for k,v in TYPES])
class StartView(APIView):
    def post(self,request):
        inp=StartInput(data=request.data);inp.is_valid(raise_exception=True);enforce_limit('game-start',request.META.get('REMOTE_ADDR',''),20,300)
        return Response(services.start(request.guest_key,inp.validated_data),status=201)
class SessionView(APIView):
    def get(self,request,pk):
        state=services.load(request.guest_key,pk);return Response({'session':services.session_data(state),'question':services.question_data(state)})
class AnswerView(APIView):
    def post(self,request,pk):
        inp=AnswerInput(data=request.data);inp.is_valid(raise_exception=True);enforce_limit('game-answer',request.META.get('REMOTE_ADDR',''),180,60)
        return Response(services.answer(request.guest_key,pk,inp.validated_data))
class FinishView(APIView):
    def post(self,request,pk):
        cached_delete(services.key(request.guest_key,pk));return Response({'status':'finished'})
