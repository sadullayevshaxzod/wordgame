from django.urls import path
from .views import GenerateView

urlpatterns = [path("meanings/<int:pk>/examples/", GenerateView.as_view())]
