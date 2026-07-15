from django.contrib import admin
from .models import (
    ArticleCategories,
    ArticleComment,
    ArticleTags,
    ArticleOwner,
    Article,
    ArticleLike,
    ArticleDislike,
)


@admin.register(ArticleCategories)
class ArticleCategoriesAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ArticleTags)
class ArticleTagsAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(ArticleOwner)
class ArticleOwnerAdmin(admin.ModelAdmin):
    list_display = ('user',)
    search_fields = ('user__username',)


class ArticleLikeInline(admin.TabularInline):
    model = ArticleLike
    extra = 0


class ArticleDislikeInline(admin.TabularInline):
    model = ArticleDislike
    extra = 0


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'author',
        'category',
        'status',
        'views',
        'created_at',
        'published_at',
    )
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('title', 'summary', 'content')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('tags',)
    readonly_fields = ('views', 'created_at', 'updated_at', 'published_at')
    inlines = [ArticleLikeInline, ArticleDislikeInline]
    date_hierarchy = 'created_at'


@admin.register(ArticleLike)
class ArticleLikeAdmin(admin.ModelAdmin):
    list_display = ('article', 'user')
    search_fields = ('article__title', 'user__username')


@admin.register(ArticleDislike)
class ArticleDislikeAdmin(admin.ModelAdmin):
    list_display = ('article', 'user')
    search_fields = ('article__title', 'user__username')

@admin.register(ArticleComment)
class ArticleCommentAdmin(admin.ModelAdmin):
    list_display = ('article', 'user', 'content', 'created_at')
    search_fields = ('article__title', 'user__username', 'content')
    readonly_fields = ('created_at',)