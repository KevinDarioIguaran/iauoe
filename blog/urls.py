from django.urls import path
from . import views

app_name = 'blog'

urlpatterns = [
    path('', views.index_view, name='index'),
    path('articulos/', views.article_list_view, name='article_list'),
    path('articulo/<slug:slug>/', views.article_detail_view, name='article_detail'),
    path('api/articulo/<int:article_id>/like/', views.like_article_api, name='like_article_api'),
    path('api/articulo/<int:article_id>/dislike/', views.dislike_article_api, name='dislike_article_api'),
    path('api/articulo/<int:article_id>/like-dislike-status/', views.like_dislike_status_api, name='like_dislike_status_api'),
    path('api/articulo/<int:article_id>/comentar/', views.add_comment_api, name='add_comment_api'),
    path('api/articulo/<int:article_id>/comentarios/', views.article_comments_api, name='article_comments_api'),
]