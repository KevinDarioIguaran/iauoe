

import os

from django.core.management.base import BaseCommand, CommandError

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from library.texts.models import Book


# ── Colores ────────────────────────────────────────────────────────────────────
GOLD      = RGBColor(0xC9, 0xA8, 0x4C)
GOLD_DARK = RGBColor(0x8B, 0x73, 0x40)
BROWN     = RGBColor(0x5C, 0x4A, 0x1E)
GRAY      = RGBColor(0x66, 0x66, 0x66)
BLACK     = RGBColor(0x1A, 0x1A, 0x1A)


# ── Helpers XML ────────────────────────────────────────────────────────────────

def _set_spacing(paragraph, before_pt=0, after_pt=0, line_twips=None):
    pPr = paragraph._p.get_or_add_pPr()
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:before'), str(int(before_pt * 20)))
    spacing.set(qn('w:after'),  str(int(after_pt  * 20)))
    if line_twips:
        spacing.set(qn('w:line'),     str(line_twips))
        spacing.set(qn('w:lineRule'), 'auto')
    pPr.append(spacing)


def _set_border(paragraph, side, color_hex, size, space):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    el = OxmlElement(f'w:{side}')
    el.set(qn('w:val'),   'single')
    el.set(qn('w:sz'),    str(size))
    el.set(qn('w:space'), str(space))
    el.set(qn('w:color'), color_hex)
    pBdr.append(el)
    pPr.append(pBdr)


def _add_page_break(doc):
    p = doc.add_paragraph()
    p._p.clear()
    r = OxmlElement('w:r')
    br = OxmlElement('w:br')
    br.set(qn('w:type'), 'page')
    r.append(br)
    p._p.append(r)


def _fld_run(instr):
    """Devuelve un elemento <w:r> con un campo de Word (PAGE, NUMPAGES, etc.)."""
    r_begin = OxmlElement('w:r')
    fc_begin = OxmlElement('w:fldChar')
    fc_begin.set(qn('w:fldCharType'), 'begin')
    r_begin.append(fc_begin)

    r_instr = OxmlElement('w:r')
    it = OxmlElement('w:instrText')
    it.set(qn('xml:space'), 'preserve')
    it.text = f' {instr} '
    r_instr.append(it)

    r_end = OxmlElement('w:r')
    fc_end = OxmlElement('w:fldChar')
    fc_end.set(qn('w:fldCharType'), 'end')
    r_end.append(fc_end)

    return r_begin, r_instr, r_end


def _styled_run(paragraph, text, size_pt=9, color=GOLD_DARK, bold=False):
    run = paragraph.add_run(text)
    run.font.size      = Pt(size_pt)
    run.font.color.rgb = color
    run.font.name      = 'Georgia'
    run.font.bold      = bold
    return run


# ── Encabezado y pie ───────────────────────────────────────────────────────────

def _build_header_footer(doc):
    section = doc.sections[0]

    # Encabezado
    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _styled_run(hp, '𐤕𐤅𐤓𐤄 𐤉𐤄𐤅𐤄', size_pt=10, color=GOLD_DARK)
    _set_border(hp, 'bottom', 'C9A84C', size=8, space=4)
    _set_spacing(hp, before_pt=0, after_pt=4)

    # Pie de página
    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_border(fp, 'top', 'C9A84C', size=8, space=4)
    _set_spacing(fp, before_pt=4, after_pt=0)

    # Número de página: PAGE / NUMPAGES
    for el in _fld_run('PAGE'):
        _apply_run_style(el, 'C9A84C')
        fp._p.append(el)

    sep = OxmlElement('w:r')
    sep_t = OxmlElement('w:t')
    sep_t.set(qn('xml:space'), 'preserve')
    sep_t.text = ' / '
    _apply_run_style(sep, 'AAAAAA')
    sep.append(sep_t)
    fp._p.append(sep)

    for el in _fld_run('NUMPAGES'):
        _apply_run_style(el, 'C9A84C')
        fp._p.append(el)


def _apply_run_style(r_el, color_hex):
    """Aplica color y fuente a un elemento <w:r> XML."""
    rPr = OxmlElement('w:rPr')
    color = OxmlElement('w:color')
    color.set(qn('w:val'), color_hex)
    sz = OxmlElement('w:sz')
    sz.set(qn('w:val'), '18')   # 9pt
    fonts = OxmlElement('w:rFonts')
    fonts.set(qn('w:ascii'),   'Georgia')
    fonts.set(qn('w:hAnsi'),   'Georgia')
    rPr.append(fonts)
    rPr.append(color)
    rPr.append(sz)
    r_el.insert(0, rPr)


# ── Párrafos con estilo ────────────────────────────────────────────────────────

def _add_book_heading(doc, name):
    p = doc.add_paragraph()
    run = p.add_run(name)
    run.font.name      = 'Georgia'
    run.font.size      = Pt(22)
    run.font.bold      = True
    run.font.color.rgb = GOLD_DARK
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    _set_spacing(p, before_pt=20, after_pt=8)
    _set_border(p, 'bottom', 'C9A84C', size=12, space=4)
    # Outline level 0 para que aparezca en el panel de navegación de Word
    pPr = p._p.get_or_add_pPr()
    outlineLvl = OxmlElement('w:outlineLvl')
    outlineLvl.set(qn('w:val'), '0')
    pPr.append(outlineLvl)
    return p


def _add_chapter_heading(doc, book_name, number):
    p = doc.add_paragraph()
    run = p.add_run(f'{book_name}  {number}')
    run.font.name      = 'Georgia'
    run.font.size      = Pt(13)
    run.font.bold      = True
    run.font.color.rgb = BROWN
    _set_spacing(p, before_pt=12, after_pt=5)
    pPr = p._p.get_or_add_pPr()
    outlineLvl = OxmlElement('w:outlineLvl')
    outlineLvl.set(qn('w:val'), '1')
    pPr.append(outlineLvl)
    return p


def _add_verse(doc, number, text):
    p = doc.add_paragraph()
    _set_spacing(p, before_pt=0, after_pt=2, line_twips=264)

    num_run = p.add_run(f'{number} ')
    num_run.font.bold      = True
    num_run.font.size      = Pt(8)
    num_run.font.color.rgb = GOLD
    num_run.font.name      = 'Georgia'

    text_run = p.add_run(text)
    text_run.font.size      = Pt(11)
    text_run.font.color.rgb = BLACK
    text_run.font.name      = 'Georgia'
    return p


# ── Comando principal ──────────────────────────────────────────────────────────

class Command(BaseCommand):
    help = 'Exporta todos los libros a un documento Word (.docx) — solo python-docx'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output', '-o',
            default='torah_iauoe.docx',
            help='Ruta del .docx a generar (default: torah_iauoe.docx)',
        )
        parser.add_argument(
            '--books', '-b',
            nargs='+',
            metavar='SLUG',
            help='Slugs de libros a exportar (por defecto: todos)',
        )

    def handle(self, *args, **options):
        output_path = os.path.abspath(options['output'])
        book_filter = options.get('books')

        # 1. Obtener libros
        qs = Book.objects.prefetch_related('chapters__verses').order_by('order')
        if book_filter:
            qs = qs.filter(slug__in=book_filter)

        books = list(qs)
        if not books:
            raise CommandError('No se encontraron libros en la base de datos.')

        self.stdout.write(f'Exportando {len(books)} libro(s)…\n')

        # 2. Crear documento
        doc = Document()

        section = doc.sections[0]
        margin = Cm(2)
        section.top_margin    = margin
        section.bottom_margin = margin
        section.left_margin   = margin
        section.right_margin  = margin

        doc.styles['Normal'].font.name = 'Georgia'
        doc.styles['Normal'].font.size = Pt(11)

        _build_header_footer(doc)

        # Eliminar el párrafo vacío inicial si existe
        if doc.paragraphs and doc.paragraphs[0].text == '':
            p = doc.paragraphs[0]
            p._element.getparent().remove(p._element)

        # 3. Contenido
        first_book = True
        for book in books:
            if not first_book:
                _add_page_break(doc)
            first_book = False

            _add_book_heading(doc, book.name)

            if book.description:
                p_desc = doc.add_paragraph(book.description)
                p_desc.runs[0].font.italic     = True
                p_desc.runs[0].font.size       = Pt(10)
                p_desc.runs[0].font.color.rgb  = GRAY
                p_desc.runs[0].font.name       = 'Georgia'
                _set_spacing(p_desc, before_pt=0, after_pt=8)

            chapters = list(book.chapters.all())
            self.stdout.write(f'  ✓ {book.name} ({len(chapters)} capítulos)')

            for chapter in chapters:
                _add_chapter_heading(doc, book.name, chapter.number)
                for verse in chapter.verses.all():
                    _add_verse(doc, verse.number, verse.text)

        # 4. Guardar
        doc.save(output_path)
        self.stdout.write(self.style.SUCCESS(f'\n✅ Documento generado: {output_path}'))