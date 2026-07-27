from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Prefetch

from library.texts.models import Book, Chapter, Verse, Catalog, BookTranslation, ChapterTranslation, VerseTranslation, VerseOriginalVersion, VerseOriginalVersionWord, VerseTranslationWord, WordAlignment
from library.utilities_app.views import get_user_language, highlight_text, parse_reference, normalize, get_catalogs_with_books


def index_view(request):
    language = get_user_language()
    catalogs, book_ids = get_catalogs_with_books(language)
    return render(request, 'library/index.html', {'catalogs': catalogs, 'language': language})


def book_detail(request, order):
    language = get_user_language()
    catalogs, _ = get_catalogs_with_books(language)
    book = get_object_or_404(Book.objects.select_related('catalog'), order=order)
    book_translation = get_object_or_404(BookTranslation, book=book, language=language)

    prev_book = Book.objects.filter(order=book.order - 1).only('order', 'title').first()
    next_book = Book.objects.filter(order=book.order + 1).only('order', 'title').first()

    prev_trans = BookTranslation.objects.filter(book=prev_book, language=language).only('title').first() if prev_book else None
    next_trans = BookTranslation.objects.filter(book=next_book, language=language).only('title').first() if next_book else None

    return render(request, 'library/book_detail.html', {
        'book': book,
        'book_translation': book_translation,
        'chapters': book.chapters.only('number'),
        'prev_book': prev_book,
        'next_book': next_book,
        'prev_trans': prev_trans,
        'next_trans': next_trans,
        'catalogs': catalogs,
    })


def chapter_detail(request, order, chapter_number):
    language = get_user_language()
    catalogs, _ = get_catalogs_with_books(language)
    book = get_object_or_404(Book.objects.select_related('catalog'), order=order)
    book_translation = get_object_or_404(BookTranslation, book=book, language=language)
    chapter = get_object_or_404(Chapter, book=book, number=chapter_number)
    chapter_translation = get_object_or_404(ChapterTranslation, chapter=chapter, language=language)

    verse_translations = VerseTranslation.objects.filter(
        verse__chapter=chapter,
        language=language
    ).select_related('verse').only('verse__number', 'text').order_by('verse__number')

    verse_ids = [vt.verse_id for vt in verse_translations]

    # Obtener solo la PRIMERA versión original disponible por verso
    # (evita mostrar múltiples idiomas originales)
    vov_by_verse = {}
    for vov in VerseOriginalVersion.objects.filter(
        verse_id__in=verse_ids,
    ).select_related('text_version').only('verse_id', 'id', 'text_version__id').order_by('verse_id', 'id'):
        if vov.verse_id not in vov_by_verse:
            vov_by_verse[vov.verse_id] = vov

    # Obtener palabras originales solo de la versión seleccionada
    vov_ids = [vov.id for vov in vov_by_verse.values()]
    original_words = VerseOriginalVersionWord.objects.filter(
        verse_original_version_id__in=vov_ids,
    ).select_related(
        'verse_original_version',
        'strong',
        'part_of_speech',
    ).only(
        'text', 'transliteration', 'is_rtl',
        'verse_original_version_id',
        'strong__number',
        'part_of_speech__code',
    ).order_by('id')

    words_by_verse = {}
    for vw in original_words:
        words_by_verse.setdefault(vw.verse_original_version_id, []).append(vw)

    for vt in verse_translations:
        vov = vov_by_verse.get(vt.verse_id)
        vt.original_words = words_by_verse.get(vov.id, []) if vov else []
        vt.original_text = ' '.join(w.text for w in vt.original_words) if vt.original_words else ''

        trans_words = list(VerseTranslationWord.objects.filter(
            verse_translation=vt
        ).order_by('position'))
        vt.trans_words = trans_words

        orig_by_id = {ow.id: ow for ow in vt.original_words}
        tw_by_id = {tw.id: tw for tw in trans_words}
        for tw in trans_words:
            tw.strong_number = ''
        for align in WordAlignment.objects.filter(
            original_word_id__in=list(orig_by_id.keys()),
            translation_word_id__in=list(tw_by_id.keys()),
        ).select_related('original_word__strong'):
            tw = tw_by_id.get(align.translation_word_id)
            ow = orig_by_id.get(align.original_word_id)
            if tw and ow and ow.strong:
                if not tw.strong_number:
                    tw.strong_number = ow.strong.number
                elif ow.strong.number not in tw.strong_number:
                    tw.strong_number = tw.strong_number + ',' + ow.strong.number
                if not getattr(tw, 'orig_word_id', None):
                    tw.orig_word_id = ow.id

    prev_chapter = Chapter.objects.filter(book=book, number=chapter_number - 1).first()
    next_chapter = Chapter.objects.filter(book=book, number=chapter_number + 1).first()

    return render(request, 'library/chapter_detail.html', {
        'book': book,
        'book_translation': book_translation,
        'chapter': chapter,
        'chapter_translation': chapter_translation,
        'verses': verse_translations,
        'prev_chapter': prev_chapter,
        'next_chapter': next_chapter,
        'catalogs': catalogs,
        'language_code': language.code,
    })


def search_view(request):
    language = get_user_language()
    query = request.GET.get('q', '').strip()
    catalog_id = request.GET.get('catalog', '').strip()

    catalogs, book_ids_with_translation = get_catalogs_with_books(language)
    active_catalog = None
    results = []

    book_qs = Book.objects.filter(
        id__in=book_ids_with_translation
    ).only(
        'id', 'title', 'catalog_id', 'order'
    ).select_related('catalog').order_by('order')

    if catalog_id:
        book_qs = book_qs.filter(catalog_id=catalog_id)
        active_catalog = catalogs.filter(id=catalog_id).first()

    if query:
        book_list = list(book_qs)
        book_translations = {
            bt.book_id: bt
            for bt in BookTranslation.objects.filter(
                book_id__in=[b.id for b in book_list],
                language=language
            ).only('book_id', 'title')
        }

        book_ref, chapter_ref, verse_start, verse_end = parse_reference(
            query, book_list, book_translations
        )

        if book_ref and chapter_ref is None and verse_start is None:
            return redirect('library:book_detail', order=book_ref.order)

        qs = VerseTranslation.objects.filter(language=language).select_related(
            'verse__chapter__book'
        )

        if catalog_id:
            qs = qs.filter(verse__chapter__book__catalog_id=catalog_id)

        highlight_words = []

        if book_ref:
            qs = qs.filter(verse__chapter__book=book_ref)

            if chapter_ref:
                qs = qs.filter(verse__chapter__number=chapter_ref)

                if verse_start and verse_end:
                    qs = qs.filter(verse__number__gte=verse_start, verse__number__lte=verse_end)
                elif verse_start:
                    qs = qs.filter(verse__number=verse_start)

            book_trans_ref = book_translations.get(book_ref.id)
            highlight_words = [book_trans_ref.title if book_trans_ref else book_ref.title]

        else:
            if len(query) < 3:
                qs = qs.none()
            else:
                norm_q = normalize(query)

                book_ids = [
                    b.id for b in book_list
                    if norm_q == normalize(book_translations.get(b.id).title if book_translations.get(b.id) else b.title)
                ]

                qs = qs.filter(verse__chapter__book_id__in=book_ids) if book_ids else qs.none()

                highlight_words = [query]

        results = list(qs)
        book_ids = set(v.verse.chapter.book_id for v in results)
        book_translations = {
            (bt.book_id, bt.language.code): bt.title
            for bt in BookTranslation.objects.filter(
                book_id__in=book_ids,
                language__code__in=set(v.language.code for v in results)
            ).only('book_id', 'language__code', 'title')
        }

        for v in results:
            v.highlighted_text = highlight_text(v.text, highlight_words)
            v.book_order = v.verse.chapter.book.order
            v.book_name = book_translations.get((v.verse.chapter.book_id, v.language.code), v.verse.chapter.book.title)
            v.chapter_number = v.verse.chapter.number
            v.verse_number = v.verse.number

    return render(request, 'library/search.html', {
        'query': query,
        'results': results,
        'catalogs': catalogs,
        'active_catalog': active_catalog,
        'active_catalog_id': catalog_id,
    })
