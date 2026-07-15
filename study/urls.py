from django.urls import path
from . import views

app_name = 'study'

urlpatterns = [
    path('', views.index_view, name='index'),
]
