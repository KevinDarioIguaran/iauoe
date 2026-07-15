"""
bible_xml_to_json.py
--------------------
Converts Bible XMLs to nested JSON.

Final output:

{
  "books": [
    {
      "book": 1,
      "title": "Genesis",
      "description": "...",
      "chapters": [
        {
          "chapter": 1,
          "verses": [
            { "verse": 1, "text": "..." }
          ]
        }
      ]
    }
  ],
  "metadata": {
    "language": "Afrikaans",
    "code": "af",
    "rtl": false,
    "country_code": "af",
    "book-details": [ { "id": 1, "title": "...", "description": "..." }, ... ]
  }
}
"""

import os
import json
import time
import argparse
from pathlib import Path
from multiprocessing import Pool, cpu_count
from lxml import etree

# ──────────────────────────────────────────────
DEFAULT_INPUT_DIR        = "/home/k3vin/Documents/iauoe/resources/unfinished-xml bibles"
DEFAULT_OUTPUT_DIR       = "/home/k3vin/Documents/iauoe/resources/bibles"
DEFAULT_TRANSLATIONS_DIR = "/home/k3vin/Documents/iauoe/resources/bible_translations"
DEFAULT_WORKERS          = max(1, cpu_count() - 1)


# ──────────────────────────────────────────────
def load_translation_metadata(xml_path, translations_dir):
    """
    Loads the translation JSON matching the XML filename.
    Returns (full_metadata, book_details_index) where:
    - full_metadata     : the entire JSON (language, code, is_rtl, book-details)
    - book_details_index: dict {id -> {title, description}} for fast lookup
    """
    xml_filename = Path(xml_path).stem
    translation_json_path = os.path.join(translations_dir, f"{xml_filename}.json")

    if not os.path.exists(translation_json_path):
        return None, {}

    try:
        with open(translation_json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Fast index to inject title/description into each book while parsing
        book_details_index = {
            entry["id"]: {
                "title":       entry.get("title", ""),
                "description": entry.get("description", ""),
            }
            for entry in data.get("book-details", [])
        }

        # metadata = full JSON as-is (includes is_rtl)
        return data, book_details_index

    except Exception as e:
        print(f"Warning: could not load metadata for {xml_filename}: {e}")
        return None, {}


# ──────────────────────────────────────────────
def parse_bible(args):
    xml_path, json_path, indent, translations_dir = args
    t0 = time.perf_counter()

    try:
        os.makedirs(os.path.dirname(json_path), exist_ok=True)

        metadata, book_details_index = load_translation_metadata(xml_path, translations_dir)

        books = []
        current_book = None
        current_chap = None
        total_verses = 0

        with open(xml_path, "rb") as f:
            context = etree.iterparse(f, events=("start", "end"), recover=True, huge_tree=True)

            for event, elem in context:
                tag = elem.tag.split("}")[-1].lower()

                # ── BOOK ─────────────────────────────
                if event == "start" and tag == "book":
                    book_id = _safe_int(elem.get("number"))
                    details = book_details_index.get(book_id, {})

                    current_book = {"book": book_id}

                    if details.get("title"):
                        current_book["title"] = details["title"]
                    if details.get("description"):
                        current_book["description"] = details["description"]

                    current_book["chapters"] = []

                elif event == "end" and tag == "book":
                    if current_book:
                        books.append(current_book)
                    current_book = None
                    elem.clear()

                # ── CHAPTER ──────────────────────────
                elif event == "start" and tag == "chapter":
                    current_chap = {
                        "chapter": _safe_int(elem.get("number")),
                        "verses": []
                    }

                elif event == "end" and tag == "chapter":
                    if current_book and current_chap:
                        current_book["chapters"].append(current_chap)
                    current_chap = None

                # ── VERSE ─────────────────────────────
                elif event == "end" and tag == "verse":
                    if current_chap:
                        current_chap["verses"].append({
                            "verse": _safe_int(elem.get("number")),
                            "text":  (elem.text or "").strip()
                        })
                        total_verses += 1
                    elem.clear()

        # ── OUTPUT ────────────────────────────────
        bible_doc = {"books": books}

        if metadata:
            # Rebuild metadata with a guaranteed field order:
            # language → code → rtl → country_code → book-details
            bible_doc["metadata"] = {
                "language":     metadata.get("language", ""),
                "code":         metadata.get("code", ""),
                "rtl":          metadata.get("rtl", False),
                "country_code": metadata.get("country_code", ""),
                "book-details": metadata.get("book-details", []),
            }

        with open(json_path, "w", encoding="utf-8") as out:
            json.dump(bible_doc, out, ensure_ascii=False, indent=indent)

        return {
            "ok":      True,
            "src":     xml_path,
            "dst":     json_path,
            "books":   len(books),
            "verses":  total_verses,
            "elapsed": time.perf_counter() - t0,
        }

    except Exception as e:
        return {
            "ok":      False,
            "src":     xml_path,
            "dst":     json_path,
            "error":   str(e),
            "elapsed": time.perf_counter() - t0,
        }


# ──────────────────────────────────────────────
def _safe_int(v):
    try:
        return int(v)
    except Exception:
        return v


def collect_tasks(input_dir, output_dir, translations_dir, indent):
    tasks = []
    for root, _, files in os.walk(input_dir):
        for f in files:
            if f.endswith(".xml"):
                xml_path  = os.path.join(root, f)
                rel       = os.path.relpath(root, input_dir)
                json_dir  = os.path.join(output_dir, rel)
                json_path = os.path.join(json_dir, Path(f).stem + ".json")
                tasks.append((xml_path, json_path, indent, translations_dir))
    return tasks


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input",        default=DEFAULT_INPUT_DIR)
    parser.add_argument("--output",       default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--translations", default=DEFAULT_TRANSLATIONS_DIR)
    parser.add_argument("--workers",      default=DEFAULT_WORKERS, type=int)
    parser.add_argument("--indent",       default=None, type=int)
    args = parser.parse_args()

    tasks = collect_tasks(args.input, args.output, args.translations, args.indent)

    with Pool(args.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(parse_bible, tasks), 1):
            if r["ok"]:
                print(f"[{i}] OK  {r['books']} books · {r['verses']} verses · {r['elapsed']:.2f}s")
            else:
                print(f"[{i}] ERR {r['src']} → {r['error']}")


if __name__ == "__main__":
    main()