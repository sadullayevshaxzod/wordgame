from django.urls import path
from .views import GameTypes,StartView,SessionView,AnswerView,FinishView
urlpatterns=[path('types/',GameTypes.as_view()),path('sessions/',StartView.as_view()),path('sessions/<uuid:pk>/',SessionView.as_view()),path('sessions/<uuid:pk>/answer/',AnswerView.as_view()),path('sessions/<uuid:pk>/finish/',FinishView.as_view())]
