from django.urls import path, include
from . import views

app_name = 'library'

urlpatterns = [
    path('', views.index_view, name='index'),
    path('buscar/', views.search_view, name='search'),

    path('libro/<int:order>/', views.book_detail, name='book_detail'),
    path('libro/<int:order>/<int:chapter_number>/', views.chapter_detail, name='chapter_detail'),
]