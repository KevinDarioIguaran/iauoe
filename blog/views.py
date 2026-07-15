import json

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST, require_GET
from django.db.models import Count, Q, F
from django.core.paginator import Paginator
from .models import *

MAX_DEPTH = 5


def index_view(request):
    hero_article = Article.objects.filter(
        status='published'
    ).select_related('author', 'author__user', 'category').prefetch_related('tags').first()

    article_cards = Article.objects.filter(
        status='published'
    ).exclude(
        id=hero_article.id if hero_article else None
    ).select_related('author', 'author__user', 'category').prefetch_related('tags')[:6]

    news_list = Article.objects.filter(
        status='published'
    ).exclude(
        id=hero_article.id if hero_article else None
    ).select_related('author', 'category').order_by('-published_at')[:5]

    context = {
        'hero_article': hero_article,
        'article_cards': article_cards,
        'news_list': news_list,
    }

    return render(request, 'blog/index.html', context)


def article_list_view(request):
    category_slug = request.GET.get('category', '')
    tag_slug      = request.GET.get('tag', '')
    search_query  = request.GET.get('q', '')

    articles = Article.objects.filter(
        status='published'
    ).select_related('author', 'author__user', 'category').prefetch_related('tags')

    if category_slug:
        articles = articles.filter(category__slug=category_slug)
    if tag_slug:
        articles = articles.filter(tags__slug=tag_slug)
    if search_query:
        articles = articles.filter(
            Q(title__icontains=search_query) |
            Q(summary__icontains=search_query) |
            Q(content__icontains=search_query)
        )

    paginator   = Paginator(articles, 9)
    page_number = request.GET.get('page', 1)
    page_obj    = paginator.get_page(page_number)

    categories = ArticleCategories.objects.annotate(
        article_count=Count('article', filter=Q(article__status='published'))
    ).filter(article_count__gt=0)

    popular_tags = ArticleTags.objects.annotate(
        article_count=Count('article', filter=Q(article__status='published'))
    ).filter(article_count__gt=0).order_by('-article_count')[:15]

    context = {
        'articles':          page_obj,
        'categories':        categories,
        'popular_tags':      popular_tags,
        'selected_category': category_slug,
        'selected_tag':      tag_slug,
        'search_query':      search_query,
        'total_results':     paginator.count,
    }

    return render(request, 'blog/article_list.html', context)


def article_detail_view(request, slug):
    article = get_object_or_404(
        Article.objects.select_related(
            'author', 'author__user', 'category'
        ).prefetch_related('tags', 'comments', 'comments__user', 'likes', 'dislikes'),
        slug=slug,
        status='published'
    )

    Article.objects.filter(id=article.id).update(views=F('views') + 1)
    article.refresh_from_db(fields=['views'])

    related_articles = Article.objects.filter(
        category=article.category,
        status='published'
    ).exclude(id=article.id).select_related('author', 'author__user', 'category')[:3]

    is_liked    = False
    is_disliked = False
    if request.user.is_authenticated:
        is_liked    = article.likes.filter(user=request.user).exists()
        is_disliked = article.dislikes.filter(user=request.user).exists()

    has_comments = article.comments.filter(is_active=True, parent=None).exists()

    context = {
        'article':          article,
        'related_articles': related_articles,
        'is_liked':         is_liked,
        'is_disliked':      is_disliked,
        'has_comments':     has_comments,
        'likes_count':      article.likes.count(),
        'dislikes_count':   article.dislikes.count(),
    }

    return render(request, 'blog/article_detail.html', context)


@require_POST
@login_required
def like_article_api(request, article_id):
    article = get_object_or_404(Article, id=article_id, status='published')
    ArticleDislike.objects.filter(article=article, user=request.user).delete()

    like, created = ArticleLike.objects.get_or_create(article=article, user=request.user)

    if not created:
        like.delete()

    return JsonResponse({
        'success':        True,
    })


@require_POST
@login_required
def dislike_article_api(request, article_id):
    article = get_object_or_404(Article, id=article_id, status='published')
    ArticleLike.objects.filter(article=article, user=request.user).delete()

    dislike, created = ArticleDislike.objects.get_or_create(article=article, user=request.user)
    if not created:
        dislike.delete()

    return JsonResponse({
        'success':  True,
    })


@require_GET
@login_required
def like_dislike_status_api(request, article_id):
    article = get_object_or_404(Article, id=article_id, status='published')

    likes = article.likes.count()
    dislikes = article.dislikes.count()

    return JsonResponse({
        'likes':    likes,
        'dislikes': dislikes,
    })



def _get_depth(comment):
    """Sube por la cadena de padres para calcular la profundidad real del comentario."""
    depth = 0
    current = comment
    while current.parent_id is not None:
        depth += 1
        current = current.parent
        if depth >= MAX_DEPTH:
            break
    return depth


def _serialize_comment(comment, depth=0):
    """
    Serializa un comentario recursivamente incluyendo su profundidad real.
    Se detiene en MAX_DEPTH para evitar recursión infinita.
    """
    data = {
        'id':         comment.id,
        'user':       comment.user.get_full_name() or comment.user.email,
        'content':    comment.content,
        'created_at': comment.created_at.strftime('%d %b %Y, %H:%M'),
        'depth':      depth,
        'replies':    [],
    }

    if depth < MAX_DEPTH:
        for reply in comment.replies.filter(is_active=True).order_by('created_at'):
            data['replies'].append(_serialize_comment(reply, depth + 1))

    return data


@require_POST
@login_required
def add_comment_api(request, article_id):
    try:
        body = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Datos inválidos.'}, status=400)

    content   = body.get('content', '').strip()
    parent_id = body.get('parent_id')

    if not content:
        return JsonResponse({'success': False, 'error': 'El comentario no puede estar vacío.'}, status=400)
    if len(content) > 2000:
        return JsonResponse({'success': False, 'error': 'El comentario es demasiado largo.'}, status=400)

    article = get_object_or_404(Article, id=article_id, status='published')

    parent      = None
    reply_depth = 0
    if parent_id:
        parent      = get_object_or_404(ArticleComment, id=parent_id, article=article, is_active=True)
        reply_depth = _get_depth(parent) + 1
        if reply_depth > MAX_DEPTH:
            return JsonResponse(
                {'success': False, 'error': 'Profundidad máxima de respuestas alcanzada.'},
                status=400
            )

    comment = ArticleComment.objects.create(
        article=article,
        user=request.user,
        content=content,
        parent=parent,
    )

    return JsonResponse({
        'success':   True,
        'is_reply':  parent is not None,
        'parent_id': parent_id,
        'comment': {
            'id':         comment.id,
            'user':       comment.user.get_full_name() or comment.user.email,
            'content':    comment.content,
            'created_at': comment.created_at.strftime('%d %b %Y, %H:%M'),
            'depth':      reply_depth,
            'replies':    [],
        }
    }, status=201)


@require_GET
def article_comments_api(request, article_id):
    page_number = request.GET.get('page', 1)

    comments_qs = ArticleComment.objects.filter(
        article_id=article_id,
        is_active=True,
        parent=None,
    ).select_related('user').prefetch_related(
        'replies__user',
        'replies__replies__user',
        'replies__replies__replies__user',
        'replies__replies__replies__replies__user',
        'replies__replies__replies__replies__replies__user',
    )

    paginator = Paginator(comments_qs, 10)
    page      = paginator.get_page(page_number)

    return JsonResponse({
        'comments':    [_serialize_comment(c, depth=0) for c in page.object_list],
        'has_next':    page.has_next(),
        'next_page':   page.next_page_number() if page.has_next() else None,
        'total_count': paginator.count,
    })