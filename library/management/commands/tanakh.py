import json
import asyncio
import re
import sys

from django.db import transaction
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django_dev_toolkit.models import Language

from library.texts.models import (
    Catalog, Book, Chapter, Verse,
    OriginalTextVersion, VerseOriginalVersion, VerseOriginalVersionWord,
    VerseTranslation, VerseTranslationWord, WordAlignment,
)
from linguistics.models import Lemma, StrongEntry, PartOfSpeech


DEFAULT_TANAKH_JSON_PATH = settings.BASE_DIR / 'library' / 'texts' / 'resources' / 'tanakh.json'

EXPECTED_FORMAT = """
Expected JSON format:

{
  "metadata": { ... },
  "books": {
    "Gen": {
      "name": "Genesis",
      "abbreviation": "Gen",
      "language": "he",
      "chapters": {
        "1": {
          "1": [
            {
              "ref": "Gen.1.1#01",
              "word_num": 1,
              "hebrew": "...",
              "transliteration": "...",
              "translation": "...",
              "strong": ["H9003"],
              "morphology": ["HR"],
              "lemma": "..."
            }
          ]
        }
      }
    }
  }
}
"""


class Command(BaseCommand):
    help = "Import Bible text data from a JSON file into the database"

    def add_arguments(self, parser):
        parser.add_argument("--file", type=str, help="Path to the JSON file")
        parser.add_argument("--force", action="store_true", help="Clear existing data first")
        parser.add_argument("--check", action="store_true", help="Validate JSON format without importing")
        parser.add_argument("--translate", type=str, metavar="LANG_CODE",
                            help="Translate to specified language code (e.g. 'es', 'en', 'fr')")

    def _validate_json(self, data):
        errors = []
        if not isinstance(data, dict):
            return ["Root must be a JSON object"]
        if "books" not in data:
            return ["Missing 'books' key at root level"]
        books = data["books"]
        if not isinstance(books, dict) or len(books) == 0:
            return ["'books' must be a non-empty object"]
        for abbrev, book in books.items():
            if not isinstance(book, dict):
                errors.append(f"Book '{abbrev}': must be an object")
                continue
            if "name" not in book:
                errors.append(f"Book '{abbrev}': missing 'name'")
            if "language" not in book:
                errors.append(f"Book '{abbrev}': missing 'language'")
            chapters = book.get("chapters")
            if not isinstance(chapters, dict) or len(chapters) == 0:
                errors.append(f"Book '{abbrev}': 'chapters' must be non-empty")
                continue
            for ch_num, chapter in chapters.items():
                if not isinstance(chapter, dict):
                    errors.append(f"Book '{abbrev}' ch.{ch_num}: must be object")
                    continue
                for v_num, words in chapter.items():
                    if not isinstance(words, list) or len(words) == 0:
                        errors.append(f"Book '{abbrev}' {ch_num}:{v_num}: must be non-empty list")
                        continue
                    if len(errors) >= 20:
                        return errors
        return errors

    def _get_or_create_language(self, code, name, is_rtl=False):
        lang, _ = Language.objects.get_or_create(
            code=code, defaults={"name": name, "is_rtl": is_rtl}
        )
        return lang

    def _get_or_create_lemma(self, text, language_code):
        if not text:
            return None
        lemma, _ = Lemma.objects.get_or_create(
            text=text, defaults={"language": language_code}
        )
        return lemma

    def _get_or_create_strong(self, number):
        if not number:
            return None
        lang = 'he' if number.startswith('H') else 'gr'
        entry, _ = StrongEntry.objects.get_or_create(
            number=number, defaults={"language": lang}
        )
        return entry

    def _get_or_create_pos(self, code):
        if not code:
            return None
        pos, _ = PartOfSpeech.objects.get_or_create(code=code)
        return pos

    def _clean_translation_text(self, text):
        """Clean STEPBible markup from translation text before translating."""
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'\[([^\]]+)\]', r'\1', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def _translate_word_glosses(self, word_glosses, lang_code):
        """Translate all word glosses in a single batch call (fast)."""
        from django_dev_toolkit.translate_text import translate_text

        if not word_glosses:
            return []

        batch_size = 100
        results = []
        for i in range(0, len(word_glosses), batch_size):
            batch = word_glosses[i:i + batch_size]
            numbered = [f"{j+1}. {g}" for j, g in enumerate(batch)]
            combined = "\n".join(numbered)
            try:
                translated = asyncio.run(translate_text(combined, lang_code))
                lines = translated.strip().split("\n")
                for j in range(len(batch)):
                    if j < len(lines):
                        cleaned = re.sub(r'^\d+\.\s*', '', lines[j].strip())
                        results.append((batch[j], cleaned))
                    else:
                        results.append((batch[j], batch[j]))
            except Exception:
                for g in batch:
                    results.append((g, g))
        return results

    async def _translate_batch(self, texts, lang_code):
        """Translate a single text."""
        from django_dev_toolkit.translate_text import translate_text
        result = await translate_text(texts, lang_code)
        return result

    def _translate_verses_batch(self, texts, lang_code):
        """Translate verses in numbered batches (one API call per batch)."""
        from django_dev_toolkit.translate_text import translate_text

        if not texts:
            return []

        batch_size = 50
        results = []
        n = len(texts)

        for i in range(0, n, batch_size):
            batch = texts[i:i + batch_size]
            numbered = [f"{j+1}. {t}" for j, t in enumerate(batch)]
            combined = "\n".join(numbered)

            try:
                translated = asyncio.run(translate_text(combined, lang_code))
                lines = translated.strip().split("\n")
                for j in range(len(batch)):
                    if j < len(lines):
                        cleaned = re.sub(r'^\d+\.\s*', '', lines[j].strip())
                        results.append(cleaned)
                    else:
                        results.append(batch[j])
            except Exception:
                results.extend(batch)

            done = min(i + batch_size, n)
            print(f"    translated {done}/{n} verses...", flush=True)

        return results

    def _needleman_wunsch(self, seq_a, seq_b, gap=-1):
        """Global sequence alignment with fuzzy scoring."""
        n, m = len(seq_a), len(seq_b)

        def fuzzy_score(a, b):
            if not a or not b:
                return -2
            if a == b:
                return 3
            if a in b or b in a:
                return 2
            wa, wb = set(a.split()), set(b.split())
            overlap = len(wa & wb)
            if overlap > 0:
                return 1 + overlap
            shorter = min(len(a), len(b))
            longer = max(len(a), len(b))
            if shorter == 0:
                return -1
            common = sum(1 for c in a if c in b)
            ratio = common / longer
            if ratio > 0.5:
                return int(ratio * 2)
            return 0

        dp = [[0] * (m + 1) for _ in range(n + 1)]
        trace = [[0] * (m + 1) for _ in range(n + 1)]

        for i in range(1, n + 1):
            dp[i][0] = dp[i-1][0] + gap
            trace[i][0] = 1
        for j in range(1, m + 1):
            dp[0][j] = dp[0][j-1] + gap
            trace[0][j] = 2

        for i in range(1, n + 1):
            for j in range(1, m + 1):
                s = fuzzy_score(seq_a[i-1], seq_b[j-1])
                diag = dp[i-1][j-1] + s
                up = dp[i-1][j] + gap
                left = dp[i][j-1] + gap
                if diag >= up and diag >= left:
                    dp[i][j] = diag
                    trace[i][j] = 0
                elif up >= left:
                    dp[i][j] = up
                    trace[i][j] = 1
                else:
                    dp[i][j] = left
                    trace[i][j] = 2

        result = []
        i, j = n, m
        while i > 0 or j > 0:
            if i > 0 and j > 0 and trace[i][j] == 0:
                s = fuzzy_score(seq_a[i-1], seq_b[j-1])
                conf = max(0.0, min(1.0, s / 3.0))
                result.append((i-1, j-1, conf))
                i -= 1
                j -= 1
            elif i > 0 and trace[i][j] == 1:
                result.append((i-1, -1, 0.0))
                i -= 1
            else:
                result.append((-1, j-1, 0.0))
                j -= 1

        result.reverse()
        return result

    def _align_words(self, original_words, verse_data_words, translated_tokens, gloss_translations):
        """Align original words to translated tokens using Needleman-Wunsch."""
        n_orig = len(original_words)

        clean = lambda t: t.lower().rstrip('.,;:!?')

        source_tokens = []
        for idx in range(n_orig):
            raw = verse_data_words[idx].get("translation", "") if idx < len(verse_data_words) else ""
            source_tokens.append(clean(self._clean_translation_text(raw.replace("/", " ").strip())))

        target_tokens = [clean(t) for t in translated_tokens]

        source_filtered = [(i, t) for i, t in enumerate(source_tokens) if t]
        if not source_filtered:
            return []

        sf_tokens = [t for _, t in source_filtered]
        sf_indices = [i for i, _ in source_filtered]

        nw_result = self._needleman_wunsch(sf_tokens, target_tokens)

        alignments = []
        for src_aligned, tgt_aligned, confidence in nw_result:
            if src_aligned >= 0 and tgt_aligned >= 0:
                orig_idx = sf_indices[src_aligned]
                ow = original_words[orig_idx]
                alignments.append((ow, tgt_aligned, confidence))

        return alignments

    def _import_text(self, data, options):
        if options["force"]:
            self.stdout.write(self.style.WARNING("Clearing existing data..."))
            VerseTranslationWord.objects.all().delete()
            VerseTranslation.objects.all().delete()
            VerseOriginalVersionWord.objects.all().delete()
            VerseOriginalVersion.objects.all().delete()
            Verse.objects.all().delete()
            Chapter.objects.all().delete()
            Book.objects.all().delete()
            Catalog.objects.all().delete()
            OriginalTextVersion.objects.all().delete()
            self.stdout.write(self.style.WARNING("Done clearing."))

        self.stdout.write(f"Loading {options['file'] or DEFAULT_TANAKH_JSON_PATH}...")

        books_data = data["books"]
        book_order = list(books_data.keys())

        lang_cache = {}
        version_cache = {}

        catalog, _ = Catalog.objects.get_or_create(
            name="Bible",
            defaults={"description": "Imported from STEPBible data"},
        )

        self._get_or_create_language('es', 'Spanish', is_rtl=False)

        total_books = 0
        total_chapters = 0
        total_verses = 0
        total_words = 0
        num_books = len(book_order)

        with transaction.atomic():
            for i, abbrev in enumerate(book_order, start=1):
                book_data = books_data[abbrev]
                book_name = book_data["name"]
                lang_code = book_data["language"]

                if lang_code not in lang_cache:
                    if lang_code == "he":
                        lang_cache[lang_code] = self._get_or_create_language('he', 'Hebrew', is_rtl=True)
                    else:
                        lang_cache[lang_code] = self._get_or_create_language('gr', 'Greek', is_rtl=False)
                language = lang_cache[lang_code]

                if lang_code not in version_cache:
                    version_name = "TAHOT" if lang_code == "he" else "TAGNT"
                    version_cache[lang_code], _ = OriginalTextVersion.objects.get_or_create(
                        name=version_name,
                        defaults={"language": language, "description": f"STEPBible {version_name}"},
                    )
                text_version = version_cache[lang_code]

                book, _ = Book.objects.get_or_create(
                    order=i, defaults={"title": book_name, "catalog": catalog}
                )

                chapters_data = book_data["chapters"]

                chapters_to_create = [
                    Chapter(book=book, number=int(ch_num))
                    for ch_num in chapters_data
                ]
                Chapter.objects.bulk_create(chapters_to_create, ignore_conflicts=True)
                total_chapters += len(chapters_to_create)

                chapters_db = {c.number: c for c in book.chapters.all()}

                verses_to_create = []
                for ch_num, chapter_data in chapters_data.items():
                    ch = chapters_db[int(ch_num)]
                    for v_num in chapter_data:
                        verses_to_create.append(Verse(chapter=ch, number=int(v_num)))
                Verse.objects.bulk_create(verses_to_create, ignore_conflicts=True)

                verses_db = {}
                for v in Verse.objects.filter(chapter__book=book).select_related('chapter'):
                    verses_db[(v.chapter.number, v.number)] = v

                versions_to_create = []
                for ch_num, chapter_data in chapters_data.items():
                    for v_num, words in chapter_data.items():
                        verse = verses_db.get((int(ch_num), int(v_num)))
                        if verse and isinstance(words, list) and len(words) > 0:
                            versions_to_create.append(
                                VerseOriginalVersion(verse=verse, text_version=text_version)
                            )
                VerseOriginalVersion.objects.bulk_create(versions_to_create, ignore_conflicts=True)

                ov_db = {}
                for ov in VerseOriginalVersion.objects.filter(
                    verse__chapter__book=book
                ).select_related('verse'):
                    ov_db[(ov.verse.chapter.number, ov.verse.number)] = ov

                words_batch = []
                book_words = 0

                for ch_num, chapter_data in chapters_data.items():
                    for v_num, words in chapter_data.items():
                        ov = ov_db.get((int(ch_num), int(v_num)))
                        if not ov or not isinstance(words, list):
                            continue

                        for word_pos, word_data in enumerate(words, start=1):
                            hebrew_text = word_data.get("hebrew", "")
                            greek_text = word_data.get("greek", "")
                            text = greek_text or hebrew_text

                            strong_list = word_data.get("strong", [])
                            morph_list = word_data.get("morphology", [])
                            lemma_text = word_data.get("lemma", "")

                            strong_entry = self._get_or_create_strong(
                                strong_list[0] if strong_list else None
                            )
                            lemma = self._get_or_create_lemma(lemma_text, lang_code)
                            pos = self._get_or_create_pos(
                                morph_list[0] if morph_list else None
                            )

                            words_batch.append(VerseOriginalVersionWord(
                                verse_original_version=ov,
                                position=word_pos,
                                text=text,
                                text_normalized=text,
                                transliteration=word_data.get("transliteration", ""),
                                lemma=lemma,
                                strong=strong_entry,
                                part_of_speech=pos,
                                is_rtl=(lang_code == 'he'),
                                is_punctuation=False,
                            ))
                            book_words += 1
                            total_words += 1

                            if len(words_batch) >= 10000:
                                VerseOriginalVersionWord.objects.bulk_create(words_batch)
                                words_batch = []

                if words_batch:
                    VerseOriginalVersionWord.objects.bulk_create(words_batch)

                book_verses = sum(len(ch) for ch in chapters_data.values())
                total_verses += book_verses
                total_books += 1

                self.stdout.write(
                    f"  [{i}/{num_books}] {abbrev:>4} {book_name:<25} "
                    f"{lang_code.upper():>3}  {len(chapters_data):>3}ch  {book_verses:>5}vs  {book_words:>6}w"
                )

        self.stdout.write(self.style.SUCCESS(
            f"\nDone: {total_books} books, {total_chapters} chapters, "
            f"{total_verses} verses, {total_words} words."
        ))

    def _translate_verses(self, data, lang_code):
        from django_dev_toolkit.translate_text import translate_text

        try:
            target_lang = Language.objects.get(code=lang_code)
        except Language.DoesNotExist:
            available = ", ".join(Language.objects.values_list('code', flat=True))
            raise CommandError(
                f"Language '{lang_code}' not found in database. "
                f"Available: {available}"
            )

        print(f"Translating to: {target_lang.name} ({lang_code})", flush=True)

        books_data = data["books"]
        book_order = list(books_data.keys())
        num_books = len(book_order)

        total_translated = 0
        total_skipped = 0
        total_verses = sum(
            len(v)
            for b in books_data.values()
            for v in b.get("chapters", {}).values()
        )

        with transaction.atomic():
            for i, abbrev in enumerate(book_order, start=1):
                book_data = books_data[abbrev]
                book_name = book_data["name"]

                book = Book.objects.filter(title=book_name).first()
                if not book:
                    print(f"  [{i}/{num_books}] {abbrev:>4} {book_name:<25} SKIP (not imported)", flush=True)
                    total_skipped += 1
                    continue

                chapters_data = book_data["chapters"]
                book_translated = 0
                book_skipped = 0

                print(f"  [{i}/{num_books}] {abbrev:>4} {book_name:<25}", flush=True)

                verse_batch = []
                verse_meta = []

                for ch_num, chapter_data in chapters_data.items():
                    chapter = Chapter.objects.filter(book=book, number=int(ch_num)).first()
                    if not chapter:
                        continue

                    for v_num, words in chapter_data.items():
                        verse = Verse.objects.filter(chapter=chapter, number=int(v_num)).first()
                        if not verse:
                            continue

                        existing = VerseTranslation.objects.filter(
                            verse=verse, language=target_lang
                        ).first()
                        if existing:
                            book_skipped += 1
                            total_skipped += 1
                            continue

                        original_text = verse.original_versions.first()
                        if not original_text:
                            continue

                        original_words = original_text.words.order_by('position').all()
                        if not original_words:
                            continue

                        word_translations = []
                        for ow in original_words:
                            raw = words[ow.position - 1].get("translation", "") if ow.position <= len(words) else ""
                            word_translations.append(self._clean_translation_text(raw.replace("/", " ").strip()))

                        english_text = " ".join(wt for wt in word_translations if wt)

                        if not english_text.strip():
                            continue

                        verse_batch.append(english_text)
                        verse_meta.append({
                            'verse': verse,
                            'original_words': list(original_words),
                            'word_translations': word_translations,
                            'words': words,
                            'ch_num': ch_num,
                            'v_num': v_num,
                        })

                if not verse_batch:
                    print(
                        f"  [{i}/{num_books}] {abbrev:>4} {book_name:<25} "
                        f"{book_translated}t {book_skipped}s",
                        flush=True
                    )
                    continue

                print(f"    {len(verse_batch)} verses to translate, batching...", flush=True)

                translated_texts = self._translate_verses_batch(verse_batch, lang_code)

                for idx, translated_text in enumerate(translated_texts):
                    meta = verse_meta[idx]
                    verse = meta['verse']
                    original_words = meta['original_words']
                    word_translations = meta['word_translations']
                    words = meta['words']
                    ch_num = meta['ch_num']
                    v_num = meta['v_num']

                    if not translated_text:
                        translated_text = verse_batch[idx]

                    translated_text = self._clean_translation_text(translated_text)

                    print(f"    {ch_num}:{v_num} {translated_text}", flush=True)

                    vt = VerseTranslation.objects.create(
                        verse=verse,
                        language=target_lang,
                        text=translated_text,
                    )

                    translated_tokens = translated_text.split()
                    for tw_pos, tw_text in enumerate(translated_tokens, start=1):
                        VerseTranslationWord.objects.create(
                            verse_translation=vt,
                            position=tw_pos,
                            text=tw_text,
                            is_punctuation=not tw_text.isalnum(),
                        )

                    gloss_translations = []

                    alignments = self._align_words(original_words, words, translated_tokens, gloss_translations)
                    for ow, tw_pos, confidence in alignments:
                        tw_obj = vt.words.filter(position=tw_pos + 1).first()
                        if tw_obj:
                            WordAlignment.objects.create(
                                original_word=ow,
                                translation_word=tw_obj,
                                confidence=confidence,
                            )

                    book_translated += 1
                    total_translated += 1

                print(
                    f"  [{i}/{num_books}] {abbrev:>4} {book_name:<25} "
                    f"{book_translated}t {book_skipped}s",
                    flush=True
                )

        print(flush=True)
        print(
            f"Done: {total_translated} translated, {total_skipped} skipped, "
            f"{total_verses} total verses.",
            flush=True,
        )

    def handle(self, *args, **options):
        path = options["file"] or DEFAULT_TANAKH_JSON_PATH

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            raise CommandError(f"File not found: {path}")
        except json.JSONDecodeError as e:
            raise CommandError(f"Invalid JSON: {e}")

        errors = self._validate_json(data)
        if errors:
            self.stderr.write(self.style.ERROR("JSON validation failed:"))
            for err in errors:
                self.stderr.write(f"  - {err}")
            self.stderr.write(f"\nExpected format:{EXPECTED_FORMAT}")
            raise CommandError(f"{len(errors)} validation error(s) found")

        if options["check"]:
            books = data["books"]
            total_ch = sum(len(b.get("chapters", {})) for b in books.values())
            total_vs = sum(
                len(v)
                for b in books.values()
                for v in b.get("chapters", {}).values()
            )
            total_w = sum(
                len(word_list)
                for b in books.values()
                for ch in b.get("chapters", {}).values()
                for word_list in ch.values()
            )
            self.stdout.write(self.style.SUCCESS(
                f"JSON is valid: {len(books)} books, {total_ch} chapters, "
                f"{total_vs} verses, {total_w} words."
            ))
            return

        if options["translate"]:
            self._translate_verses(data, options["translate"])
            return

        self._import_text(data, options)
