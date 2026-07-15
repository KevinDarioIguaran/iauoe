from django.urls import path
from . import views

app_name = 'dictionaries'

urlpatterns = [
    path('', views.index_view, name='index'),
    path('strongs/', views.strongs_entry_list, name='strongs_entry_list'),
    path('strongs/create/', views.strongs_entry_create, name='strongs_entry_create'),
    path('strongs/by-number/<str:strong_number>/', views.strongs_entry_by_number, name='strongs_entry_by_number'),
    path('strongs/<int:pk>/', views.strongs_entry_detail, name='strongs_entry_detail'),
    path('strongs/<int:pk>/edit/', views.strongs_entry_update, name='strongs_entry_update'),
    path('strongs/<int:pk>/delete/', views.strongs_entry_delete, name='strongs_entry_delete'),
    
    # Definitions
    path('strongs/<int:entry_pk>/definitions/create/', views.definition_create, name='definition_create'),
    path('definitions/<int:pk>/edit/', views.definition_update, name='definition_update'),
    path('definitions/<int:pk>/delete/', views.definition_delete, name='definition_delete'),
    
    # Derivations
    path('strongs/<int:entry_pk>/derivations/create/', views.derivation_create, name='derivation_create'),
    path('derivations/<int:pk>/edit/', views.derivation_update, name='derivation_update'),
    path('derivations/<int:pk>/delete/', views.derivation_delete, name='derivation_delete'),
    
    # Lexical Relations
    path('strongs/<int:entry_pk>/lexical-relations/create/', views.lexical_relation_create, name='lexical_relation_create'),
    path('lexical-relations/<int:pk>/edit/', views.lexical_relation_update, name='lexical_relation_update'),
    path('lexical-relations/<int:pk>/delete/', views.lexical_relation_delete, name='lexical_relation_delete'),
    
    # Source Versions
    path('source-versions/', views.source_version_list, name='source_version_list'),
    path('source-versions/create/', views.source_version_create, name='source_version_create'),
    
    # API
    path('search-suggestions/', views.search_suggestions, name='search_suggestions'),

    # Códex (public linguistic consultation)
    path('codex/', views.codex_view, name='codex'),
    path('codex/<int:pk>/', views.codex_detail_view, name='codex_detail'),
    path('codex/search/', views.codex_search_view, name='codex_search'),
]