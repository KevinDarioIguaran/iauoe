"""
Load interlinear data (word-by-word Strong's numbers) from JSON files.

Usage:
    python manage.py load_interlinear --json-dir resources/interlinear
    python manage.py load_interlinear --json-file resources/interlinear/Genesis.json
"""

import json
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from library.texts.models import Book, Chapter, Verse, VerseWord


BOOK_NAME_MAP = {
    'Genesis': 'Genesis', 'Exodus': 'Exodo', 'Leviticus': 'Levitico',
    'Numbers': 'Numeros', 'Deuteronomy': 'Deuteronomio',
    'Joshua': 'Josue', 'Judges': 'Jueces', 'Ruth': 'Rut',
    '1Samuel': '1 Samuel', '2Samuel': '2 Samuel',
    '1Kings': '1 Reyes', '2Kings': '2 Reyes',
    '1Chronicles': '1 Cronicas', '2Chronicles': '2 Cronicas',
    'Ezra': 'Esdras', 'Nehemiah': 'Nehemias', 'Esther': 'Ester',
    'Job': 'Job', 'Psalms': 'Salmos', 'Proverbs': 'Proverbios',
    'Ecclesiastes': 'Eclesiastes', 'Song_of_solomon': 'Cantares',
    'Isaiah': 'Isaias', 'Jeremiah': 'Jeremias', 'Lamentations': 'Lamentaciones',
    'Ezekiel': 'Ezequiel', 'Daniel': 'Daniel',
    'Hosea': 'Oseas', 'Joel': 'Joel', 'Amos': 'Amos',
    'Obadiah': 'Abdias', 'Jonah': 'Jonas', 'Micah': 'Miqueas',
    'Nahum': 'Nahum', 'Habakkuk': 'Habacuc', 'Zephaniah': 'Sofonias',
    'Haggai': 'Hageo', 'Zechariah': 'Zacarias', 'Malachi': 'Malaquias',
    'Matthew': 'Mateo', 'Mark': 'Marcos', 'Luke': 'Lucas', 'John': 'Juan',
    'Acts': 'Hechos', 'Romans': 'Romanos',
    '1Corinthians': '1 Corintios', '2Corinthians': '2 Corintios',
    'Galatians': 'Galatas', 'Ephesians': 'Efesios',
    'Philippians': 'Filipenses', 'Colossians': 'Colosenses',
    '1Thessalonians': '1 Tesalonicenses', '2Thessalonians': '2 Tesalonicenses',
    '1Timothy': '1 Timoteo', '2Timothy': '2 Timoteo',
    'Titus': 'Tito', 'Philemon': 'Filemon', 'Hebrews': 'Hebreos',
    'James': 'Santiago', '1Peter': '1 Pedro', '2Peter': '2 Pedro',
    '1John': '1 Juan', '2John': '2 Juan', '3John': '3 Juan',
    'Jude': 'Judas', 'Revelation': 'Apocalipsis',
}


class Command(BaseCommand):
    help = 'Carga datos interlineales (Strong\'s por palabra) desde JSON'

    def add_arguments(self, parser):
        parser.add_argument('--json-dir', type=str, help='Directorio con JSONs interlineales')
        parser.add_argument('--json-file', type=str, help='Archivo JSON individual')

    def handle(self, *args, **options):
        json_dir = options.get('json_dir')
        json_file = options.get('json_file')

        if not json_dir and not json_file:
            raise CommandError('Especifica --json-dir o --json-file')

        if json_file:
            self._load_file(Path(json_file))
        else:
            dir_path = Path(json_dir)
            if not dir_path.exists():
                raise CommandError(f'Directorio no existe: {json_dir}')
            files = sorted(dir_path.glob('*.json'))
            self.stdout.write(f'Encontrados {len(files)} archivos')
            for f in files:
                self._load_file(f)

    def _load_file(self, path: Path):
        book_name = path.stem
        es_title = BOOK_NAME_MAP.get(book_name)
        if not es_title:
            self.stderr.write(f'Libro desconocido: {book_name}, saltando')
            return

        try:
            book = Book.objects.get(title_es=es_title)
        except Book.DoesNotExist:
            self.stderr.write(f'Libro no encontrado en DB: {es_title}')
            return

        with open(path, 'r', encoding='utf-8') as f:
            verses_data = json.load(f)

        self.stdout.write(f'  {book_name} ({es_title}): {len(verses_data)} versos')

        bulk_words = []
        created = 0

        for vdata in verses_data:
            verse_id = vdata.get('id', '')
            if len(verse_id) < 6:
                continue

            ch_num = int(verse_id[2:5])
            v_num = int(verse_id[5:8])

            try:
                chapter = Chapter.objects.get(book=book, number=ch_num)
                verse = Verse.objects.get(chapter=chapter, number=v_num)
            except (Chapter.DoesNotExist, Verse.DoesNotExist):
                continue

            for word in vdata.get('verse', []):
                strongs = word.get('number', '')
                if not strongs:
                    continue
                strongs = strongs.upper().replace('H', 'H').replace('G', 'G')
                bulk_words.append(VerseWord(
                    verse=verse,
                    position=word.get('i', 0),
                    original=word.get('word', ''),
                    strongs_number=strongs,
                    translation=word.get('text', ''),
                ))
                created += 1

            if len(bulk_words) >= 5000:
                VerseWord.objects.bulk_create(bulk_words, ignore_conflicts=True)
                bulk_words = []

        if bulk_words:
            VerseWord.objects.bulk_create(bulk_words, ignore_conflicts=True)

        self.stdout.write(f'    -> {created} palabras cargadas')
