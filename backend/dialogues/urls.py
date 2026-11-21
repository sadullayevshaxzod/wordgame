from django.urls import path
from .views import DialogueList, DialogueDetail

urlpatterns = [
    path("", DialogueList.as_view()),
    path("<int:pk>/", DialogueDetail.as_view()),
]
