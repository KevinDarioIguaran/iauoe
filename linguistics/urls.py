from django.urls import path
from . import views

app_name = 'linguistics'

urlpatterns = [
    path('', views.index_view, name='index'),
    path('strongs/', views.strongs_entry_list, name='strongs_entry_list'),
    path('strongs/by-number/<str:strong_number>/', views.strongs_entry_by_number, name='strongs_entry_by_number'),
    path('strongs/<int:pk>/', views.strongs_entry_detail, name='strongs_entry_detail'),

    path('source-versions/', views.source_version_list, name='source_version_list'),
    path('source-versions/create/', views.source_version_create, name='source_version_create'),

    path('search-suggestions/', views.search_suggestions, name='search_suggestions'),
]
