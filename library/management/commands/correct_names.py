"""
Comando de Django: correct_names
==============================
Gestiona la corrección de nombres en versos y descripciones usando un motor C++ optimizado.
Los nombres se consultan directamente desde la base de datos (modelo Character y CharacterTranslation),
filtrados por idioma. El formato de reemplazo es:

    hebreo(transliteracion)[nombre pagano]

Si la transliteración está vacía o es "-", se omite el paréntesis:

    hebreo[nombre pagano]

Ejemplos de uso:
    python manage.py correct_names
    python manage.py correct_names --language es
    python manage.py correct_names --recompile

Ubica este archivo en:
    library/management/commands/correct_names.py
"""

import os
import subprocess
import sys
import tempfile
import threading

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from library.texts.models import Book, Character, CharacterTranslation, Verse
from django_dev_toolkit.models import Language

BASE_DIR   = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TOOLS_DIR  = os.path.join(BASE_DIR, "tools")
ENGINE_SRC = os.path.join(TOOLS_DIR, "correct_names_engine.cpp")
ENGINE_BIN = os.path.join(TOOLS_DIR, "correct_names_engine")

PIPE_CHUNK = 5000

TYPE_VERSE = "V"
TYPE_DESC  = "D"

SAFE_NL = "__NL__" 



def _needs_recompile():
    if not os.path.exists(ENGINE_BIN):
        return True
    return os.path.getmtime(ENGINE_SRC) > os.path.getmtime(ENGINE_BIN)


def _compile_engine(stdout_writer):
    cmd = ["g++", "-O2", "-std=c++17", "-o", ENGINE_BIN, ENGINE_SRC]
    stdout_writer(f"Compilando motor C++…\n  {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise CommandError(f"\n❌ Compilación fallida:\n{result.stderr}")
    stdout_writer("✔ Motor compilado correctamente.")



def _export_names_to_tsv(language_code: str, stdout_writer) -> str:
    """
    Consulta la DB y escribe un archivo TSV temporal con el formato:
        pagano\thebreo\transliteracion

    Devuelve la ruta al archivo temporal.
    Lanza CommandError si no existe el idioma o no hay nombres.
    """
    try:
        lang = Language.objects.get(code__iexact=language_code)
    except Language.DoesNotExist:
        raise CommandError(
            f"No se encontró el idioma '{language_code}' en la base de datos.\n"
            f"Idiomas disponibles: {', '.join(Language.objects.values_list('code', flat=True))}"
        )

    # Get CharacterTranslations for this language
    char_translations = CharacterTranslation.objects.filter(language=lang).select_related("character")
    count = char_translations.count()

    if count == 0:
        raise CommandError(f"No hay nombres registrados para el idioma '{language_code}'.")

    stdout_writer(f"Exportando {count} nombres del idioma '{lang.name}' ({lang.code}) a TSV…")

    # Archivo temporal: se borra automáticamente al cerrarlo (delete=False para pasarlo al proceso)
    tmp = tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".tsv",
        prefix="correct_names_",
        delete=False,
        encoding="utf-8",
    )

    written = 0
    for ct in char_translations.iterator(chunk_size=500):
        pagano = ct.name.strip()
        hebrew = (ct.character.hebrew or "").strip()
        # Character model doesn't have transliteration field, use empty string
        transliteration = ""

        # Saltar entradas incompletas
        if not pagano or not hebrew:
            continue

        # Escapar tabuladores por si acaso
        pagano = pagano.replace("\t", " ")
        hebrew = hebrew.replace("\t", " ")
        transliteration = transliteration.replace("\t", " ")

        tmp.write(f"{pagano}\t{hebrew}\t{transliteration}\n")
        written += 1

    tmp.flush()
    tmp.close()

    stdout_writer(f"✔ {written} nombres exportados → {tmp.name}")
    return tmp.name


# ──────────────────────────────────────────────
# Comando principal
# ──────────────────────────────────────────────

class Command(BaseCommand):
    help = "Reemplaza nombres en versos y descripciones usando el motor C++. Los nombres se leen desde la DB."

    def add_arguments(self, parser):
        parser.add_argument(
            "--language",
            default="es",
            help="Código de idioma a usar (debe coincidir con Language.code). Por defecto: 'es'.",
        )
        parser.add_argument(
            "--recompile",
            action="store_true",
            help="Fuerza recompilación del motor C++ aunque el binario ya exista.",
        )

    def handle(self, *args, **options):
        language = options["language"]

        # 1. Compilar si hace falta
        if options["recompile"] or _needs_recompile():
            _compile_engine(self.stdout.write)

        # 2. Exportar nombres desde la DB a un TSV temporal
        tsv_path = _export_names_to_tsv(language, self.stdout.write)

        try:
            self._run(tsv_path)
        finally:
            # Limpiar el archivo temporal siempre
            if os.path.exists(tsv_path):
                os.remove(tsv_path)

    def _run(self, tsv_path: str):
        # 3. Lanzar el motor C++
        proc = subprocess.Popen(
            [ENGINE_BIN, tsv_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )

        def _relay_stderr():
            for raw in proc.stderr:
                self.stdout.write(f"[C++] {raw.rstrip()}")

        threading.Thread(target=_relay_stderr, daemon=True).start()

        total_verses = Verse.objects.count()
        total_books  = Book.objects.exclude(description="").count()
        self.stdout.write(f"Versos: {total_verses} | Descripciones: {total_books}")

        # ── ENVÍO ──────────────────────────────
        def _send():
            try:
                # Versos
                for i, verse in enumerate(
                    Verse.objects.only("id", "text").iterator(chunk_size=500)
                ):
                    proc.stdin.write(f"{TYPE_VERSE}:{verse.id}\t{verse.text}\n")
                    if i % 1000 == 0:
                        proc.stdin.flush()

                # Descripciones (saltos de línea escapados)
                for i, book in enumerate(
                    Book.objects.exclude(description="")
                    .only("id", "description")
                    .iterator(chunk_size=100)
                ):
                    safe = book.description.replace("\n", SAFE_NL)
                    proc.stdin.write(f"{TYPE_DESC}:{book.id}\t{safe}\n")
                    if i % 50 == 0:
                        proc.stdin.flush()

                proc.stdin.write("\n")
                proc.stdin.flush()
                proc.stdin.close()

            except BrokenPipeError:
                pass

        threading.Thread(target=_send, daemon=True).start()

        # ── RECEPCIÓN Y ACUMULACIÓN ─────────────
        pending_verses: dict[int, str] = {}
        pending_books:  dict[int, str] = {}
        updated_verses = 0
        updated_books  = 0

        def _flush_verses():
            nonlocal updated_verses
            if not pending_verses:
                return
            objs = []
            for v in Verse.objects.filter(pk__in=pending_verses.keys()).only("id", "text"):
                v.text = pending_verses[v.pk]
                objs.append(v)
            with transaction.atomic():
                Verse.objects.bulk_update(objs, ["text"])
            updated_verses += len(objs)
            pending_verses.clear()

        def _flush_books():
            nonlocal updated_books
            if not pending_books:
                return
            objs = []
            for b in Book.objects.filter(pk__in=pending_books.keys()).only("id", "description"):
                b.description = pending_books[b.pk]
                objs.append(b)
            with transaction.atomic():
                Book.objects.bulk_update(objs, ["description"])
            updated_books += len(objs)
            pending_books.clear()

        for raw in proc.stdout:
            line = raw.rstrip("\n")
            if "\t" not in line:
                continue

            key, new_text = line.split("\t", 1)
            tipo, item_id = key.split(":")
            item_id = int(item_id)

            if tipo == TYPE_VERSE:
                pending_verses[item_id] = new_text
                if len(pending_verses) >= PIPE_CHUNK:
                    _flush_verses()

            elif tipo == TYPE_DESC:
                restored = new_text.replace(SAFE_NL, "\n")
                pending_books[item_id] = restored
                if len(pending_books) >= 50:
                    _flush_books()

        _flush_verses()
        _flush_books()
        proc.wait()

        self.stdout.write(
            self.style.SUCCESS(
                f"✔ OK\nVersos actualizados:      {updated_verses}\n"
                f"Descripciones actualizadas: {updated_books}"
            )
        )