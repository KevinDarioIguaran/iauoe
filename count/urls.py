from django.urls import path
from . import views

app_name = 'count'

urlpatterns = [
    path('', views.index_view, name='index'),
    path('print/', views.calendar_print_view, name='calendar_print'),
    path('print/<int:year_number>/', views.calendar_print_view, name='calendar_print_year'),

    path('<int:year_number>/', views.index_view, name='year_detail'),
    path('<int:year_number>/<int:month_number>/', views.month_detail_view, name='month_detail'),
    path('<int:year_number>/<int:month_number>/<int:day_number>/', views.day_detail_view, name='day_detail'),
    path('event/<int:pk>/', views.event_detail_view, name='event_detail'),
    
    path('vs-gregorian/<int:year_number>/', views.vs_gregorian_view, name='vs_gregorian'),
]