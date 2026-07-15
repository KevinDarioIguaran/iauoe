from django.utils.translation import get_language
from library.texts.models import Book, Chapter, Verse, Catalog, BookTranslation, ChapterTranslation, VerseTranslation
from django.http import Http404
from django.db.models import Prefetch
from django_dev_toolkit.models import Language
import re
import unicodedata


def normalize(text):
    return ''.join(
        c for c in unicodedata.normalize('NFKD', text)
        if not unicodedata.combining(c)
    ).lower().strip()


def get_user_language():
    lang_code = get_language()
    try:
        return Language.objects.get(code=lang_code)
    except Language.DoesNotExist:
        raise Http404


def highlight_text(text, words):
    for word in words:
        text = re.compile(re.escape(word), re.IGNORECASE).sub(
            lambda m: f'<mark>{m.group(0)}</mark>', text
        )
    return text


def parse_reference(query, book_qs, book_translations=None):
    query = query.strip()

    if len(query) < 2:
        return None, None, None, None

    query = query.replace('.', ':')
    query = re.sub(r'\s+', ' ', query)

    m = re.match(
        r'^(.+?)\s*(\d+)?(?::(\d+)(?:-(\d+))?)?$',
        query
    )

    if not m:
        return None, None, None, None

    raw_book = normalize(m.group(1))
    chapter_num = int(m.group(2)) if m.group(2) else None
    verse_start = int(m.group(3)) if m.group(3) else None
    verse_end = int(m.group(4)) if m.group(4) else None

    book = None
    best_score = 0

    for b in book_qs:
        book_title = book_translations.get(b.id).title if book_translations and book_translations.get(b.id) else b.title_es
        norm_name = normalize(book_title)

        if raw_book == norm_name:
            book = b
            break

        if raw_book in norm_name or norm_name in raw_book:
            score = min(len(raw_book), len(norm_name))
            if score > best_score:
                best_score = score
                book = b

    return book, chapter_num, verse_start, verse_end

def get_catalogs_with_books(language):
    book_ids = BookTranslation.objects.filter(language=language).values_list('book_id', flat=True)
    return Catalog.objects.filter(
        books__id__in=book_ids
    ).prefetch_related(
        Prefetch(
            'books',
            queryset=Book.objects.filter(id__in=book_ids).order_by('order').prefetch_related(
                Prefetch(
                    'translations',
                    queryset=BookTranslation.objects.filter(language=language),
                    to_attr='user_translation'
                )
            ),
            to_attr='translated_books'
        )
    ).distinct(), book_ids

