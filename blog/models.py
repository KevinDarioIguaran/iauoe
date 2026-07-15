from django.db import models
from django.db.models import F
from django.utils.text import slugify
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.urls import reverse
from django.conf import settings
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class ArticleCategories(models.Model):
    name = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ArticleTags(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)

    class Meta:
        verbose_name = "Tag"
        verbose_name_plural = "Tags"
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ArticleOwner(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)

    def __str__(self):
        return str(self.user)


class Article(models.Model):
    STATUS_CHOICES = (
        ('draft', _('Borrador')),
        ('published', _('Publicado')),
    )

    title = models.CharField(
        max_length=250,
        verbose_name=_('Titulo'),
        help_text=_('Ingrese el titulo del articulo')
    )   
    slug = models.SlugField(
        unique=True,
        blank=True,
        verbose_name=_('Slug'),
        help_text=_('Ingrese el slug del articulo (se generará automáticamente si se deja en blanco(si no sabe como generar el slug, deje este campo en blanco))')
    )
    summary = models.TextField(
        max_length=500,
        verbose_name=_('Resumen'),
        help_text=_('Ingrese el resumen del articulo')
    )
    content = models.TextField(
        verbose_name=_('Contenido'),
        help_text=_('Ingrese el contenido del articulo')
    )
    category = models.ForeignKey(
        ArticleCategories,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name=_('Categoría'),
        help_text=_('Seleccione la categoría del articulo')
    )
    tags = models.ManyToManyField(
        ArticleTags,
        blank=True,
        verbose_name=_('Etiquetas'),
        help_text=_('Seleccione las etiquetas del articulo')
    )
    author = models.ForeignKey(
        ArticleOwner,
        on_delete=models.CASCADE,
        verbose_name=_('Autor'),
        help_text=_('Seleccione el autor del articulo')
    )
    featured_image = models.ImageField(
        upload_to='articles/featured/',
        verbose_name=_('Imagen destacada'),
        help_text=_('Seleccione la imagen destacada del articulo')
    )
    image_two = models.ImageField(
        upload_to='articles/extra/', blank=True, null=True,
        verbose_name=_('Imagen 2'),
        help_text=_('Seleccione la imagen 2 del articulo')
    )
    image_three = models.ImageField(
        upload_to='articles/extra/', blank=True, null=True,
        verbose_name=_('Imagen 3'),
        help_text=_('Seleccione la imagen 3 del articulo')
    )
    pdf_file = models.FileField(
        upload_to='articles/pdfs/', blank=True, null=True,
        verbose_name=_('Archivo PDF'),
        help_text=_('Seleccione el archivo PDF del articulo')
    )
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name=_('Estado'),
        help_text=_('Seleccione el estado del articulo(Borrador o Publicado)')

    )
    views = models.PositiveIntegerField(
        default=0,
        verbose_name=_('Visualizaciones'),
        help_text=_('Número de veces que se ha visto el articulo')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Creado el'),
        help_text=_('Fecha y hora de creación del articulo')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Actualizado el'),
        help_text=_('Fecha y hora de la última actualización del articulo')
    )
    published_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_('Publicado el'),
        help_text=_('Fecha y hora de publicación del articulo')
    )

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if self.status == 'published' and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('blog:article_detail', kwargs={'slug': self.slug})

    def __str__(self):
        return self.title


class ArticleComment(models.Model):
    article = models.ForeignKey(
        Article,
        on_delete=models.CASCADE,
        verbose_name=_('Artículo'),
        help_text=_('Seleccione el artículo al que pertenece el comentario'),
        related_name='comments'
        
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name=_('Usuario'),
        help_text=_('Seleccione el usuario que realiza el comentario')
    )

    parent = models.ForeignKey(                 
        'self',
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name='replies',
        verbose_name=_('Comentario padre'),
        help_text=_('Seleccione el comentario al que responde (dejar en blanco si no es una respuesta)')
    )

    content = models.TextField(
        verbose_name=_('Contenido del comentario'),
        help_text=_('Ingrese el contenido del comentario')
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Creado el'),
        help_text=_('Fecha y hora de creación del comentario')
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name=_('Activo'),
        help_text=_('Indica si el comentario está activo')
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Comment by {self.user.get_full_name() or self.user.email}'

class ArticleLike(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('article', 'user')

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.email} likes {self.article.title}'


class ArticleDislike(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='dislikes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('article', 'user')

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.email} dislikes {self.article.title}'