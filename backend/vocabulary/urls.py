from django.urls import path
from .views import TopicsView,WordsView,WordDetailView,SetsView,SetWordsView
urlpatterns=[path('topics/',TopicsView.as_view()),path('words/',WordsView.as_view()),path('words/<int:pk>/',WordDetailView.as_view()),path('sets/',SetsView.as_view()),path('sets/<int:pk>/words/',SetWordsView.as_view())]
