from django.core.management.base import BaseCommand
from django.db import transaction

import language_tool_python
import re

from library.texts.models import Book, Chapter, Verse


class Command(BaseCommand):
    help = "Normalize uppercase and correct Spanish spelling safely"

    def handle(self, *args, **options):

        self.stdout.write("Starting Spanish LanguageTool...")

        tool = language_tool_python.LanguageTool(
            'es',
            config={
                'cacheSize': 1000,
                'pipelineCaching': True
            }
        )

        self.correct_books(tool)
        self.correct_chapters(tool)
        self.correct_verses(tool)

        self.stdout.write(self.style.SUCCESS("Correction completed."))

    # =========================
    # PIPELINE PRINCIPAL
    # =========================
    def normalize_and_correct(self, tool, text):

        if not text:
            return text

        # 1️⃣ Normalizar mayúsculas primero (limpieza básica)
        text = self.normalize_case(text)

        # 2️⃣ Corrección ortográfica
        text = tool.correct(text)

        # 3️⃣ Ajuste final de MAYÚSCULAS (palabras completas)
        text = self.fix_full_uppercase(text)

        # 4️⃣ Capitalizar inicio de oración
        text = self.capitalize_sentences(text)

        return text

    # =========================
    # 1. NORMALIZAR CASE
    # =========================
    def normalize_case(self, text):

        return text.strip()

    # =========================
    # 2. FIX PALABRAS EN MAYÚSCULA
    # =========================
    def fix_full_uppercase(self, text):

        def fix(match):

            word = match.group(0)

            # evitar referencias tipo 3:16
            if re.match(r'^\d+:\d+$', word):
                return word

            return word.capitalize()

        return re.sub(r'\b[A-ZÁÉÍÓÚÑ]{2,}\b', fix, text)

    # =========================
    # 3. CAPITALIZAR ORACIONES
    # =========================
    def capitalize_sentences(self, text):

        sentences = re.split(r'(?<=[.!?])\s+', text)

        sentences = [
            s[0].upper() + s[1:] if s and s[0].islower() else s
            for s in sentences
        ]

        return " ".join(sentences)

    # =========================
    # BOOKS
    # =========================
    def correct_books(self, tool):

        self.stdout.write("Correcting Book descriptions...")

        batch = []
        batch_size = 100

        for book in Book.objects.iterator(chunk_size=100):

            text = book.description

            corrected = self.normalize_and_correct(tool, text)

            if text and text != corrected:
                book.description = corrected
                batch.append(book)

            if len(batch) >= batch_size:
                self.bulk_update_books(batch)
                batch.clear()

        if batch:
            self.bulk_update_books(batch)

    def bulk_update_books(self, batch):
        with transaction.atomic():
            Book.objects.bulk_update(batch, ["description"])

    # =========================
    # CHAPTERS
    # =========================
    def correct_chapters(self, tool):

        self.stdout.write("Correcting Chapters...")

        batch = []

        for chapter in Chapter.objects.iterator(chunk_size=100):

            text = chapter.content

            corrected = self.normalize_and_correct(tool, text)

            if text and text != corrected:
                chapter.content = corrected
                batch.append(chapter)

            if len(batch) >= 100:
                self.bulk_update_chapters(batch)
                batch.clear()

        if batch:
            self.bulk_update_chapters(batch)

    def bulk_update_chapters(self, batch):
        with transaction.atomic():
            Chapter.objects.bulk_update(batch, ["content"])

    # =========================
    # VERSES
    # =========================
    def correct_verses(self, tool):

        self.stdout.write("Correcting Verses...")

        batch = []
        counter = 0
        total = Verse.objects.count()

        for verse in Verse.objects.iterator(chunk_size=100):

            text = verse.text

            corrected = self.normalize_and_correct(tool, text)

            if text and text != corrected:
                verse.text = corrected
                batch.append(verse)

            counter += 1

            if len(batch) >= 100:
                self.bulk_update_verses(batch)
                batch.clear()

            if counter % 100 == 0:
                self.stdout.write(f"Processed: {counter}/{total}")

        if batch:
            self.bulk_update_verses(batch)

        self.stdout.write("Verses correction finished.")

    def bulk_update_verses(self, batch):
        with transaction.atomic():
            Verse.objects.bulk_update(batch, ["text"])