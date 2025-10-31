from . import views
from django.urls import path


urlpatterns = [
    path('', views.predict_age, name='predict_age'),
]