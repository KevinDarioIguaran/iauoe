"""
BIT PACKING SCHEME
------------------
  int64 = book_order(8 bits) << 40 | chapter_num(20 bits) << 20 | verse_num(20 bits)

  Soporta: hasta 255 libros, 1M capitulos, 1M versiculos por capitulo.
  Todas las Biblias conocidas caben holgadamente.

QUERIES TOTALES (40 biblias)
-----------------------------
  Canonical   :   6  (3 SELECT + 3 raw INSERT)
  Por archivo :   5  (lang get_or_create + 3 preload trans + 1 raw INSERT verses)
  Total       :   6 + 40x5 = 206

RAM
----
  GlobalCache : ~8 MB   (sets de int64 + dicts de ints)
  Por archivo : O(chunk) solamente -- nunca > chunk x 200 bytes

FLAGS DISPONIBLES
-----------------
  (ninguno)       Ejecuta solo la carga de JSONs.
  --clear         Elimina todos los datos y termina.
  --reload        Equivale a --clear seguido de carga. Mutuamente exclusivo con --clear.
  --force         Recarga traducciones ya existentes para un idioma dado.
  --json-path P   Carga un unico archivo JSON en la ruta P.
  --json-dir  D   Carga todos los *.json del directorio D (default: resources/bibles).
  --workers   N   Hilos para lectura paralela de archivos (default: 4).
  --chunk     N   Tamano del buffer de VerseTranslation antes de cada flush (default: 5000).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction, connection

from library.texts.models import (
    Book, BookTranslation,
    Chapter, ChapterTranslation,
    Verse, VerseTranslation,
)
from django_dev_toolkit.models import Language


BASE_DIR         = Path(__file__).resolve().parents[3]
DEFAULT_JSON_DIR = BASE_DIR / "resources" / "bibles"
VERSE_CHUNK      = 5_000
DEFAULT_WORKERS  = 4

_CHAP_BITS  = 20
_VERSE_BITS = 20
_CHAP_MASK  = (1 << _CHAP_BITS) - 1
_VERSE_MASK = (1 << _VERSE_BITS) - 1

SPANISH_BOOK_NAMES = {
     1: "Genesis",           2: "Exodo",             3: "Levitico",
     4: "Numeros",           5: "Deuteronomio",       6: "Josue",
     7: "Jueces",            8: "Rut",                9: "1 Samuel",
    10: "2 Samuel",         11: "1 Reyes",            12: "2 Reyes",
    13: "1 Cronicas",       14: "2 Cronicas",         15: "Esdras",
    16: "Nehemias",         17: "Ester",              18: "Job",
    19: "Salmos",           20: "Proverbios",         21: "Eclesiastes",
    22: "Cantares",         23: "Isaias",             24: "Jeremias",
    25: "Lamentaciones",    26: "Ezequiel",           27: "Daniel",
    28: "Oseas",            29: "Joel",               30: "Amos",
    31: "Abdias",           32: "Jonas",              33: "Miqueas",
    34: "Nahum",            35: "Habacuc",            36: "Sofonias",
    37: "Hageo",            38: "Zacarias",           39: "Malaquias",
    40: "Mateo",            41: "Marcos",             42: "Lucas",
    43: "Juan",             44: "Hechos",             45: "Romanos",
    46: "1 Corintios",      47: "2 Corintios",        48: "Galatas",
    49: "Efesios",          50: "Filipenses",         51: "Colosenses",
    52: "1 Tesalonicenses", 53: "2 Tesalonicenses",   54: "1 Timoteo",
    55: "2 Timoteo",        56: "Tito",               57: "Filemon",
    58: "Hebreos",          59: "Santiago",           60: "1 Pedro",
    61: "2 Pedro",          62: "1 Juan",             63: "2 Juan",
    64: "3 Juan",           65: "Judas",              66: "Apocalipsis",
}


def _pack(book_order: int, chap_num: int, verse_num: int) -> int:
    """
    Empaqueta tres coordenadas de localizacion biblica en un unico entero de 64 bits.

    Esquema de bits: book_order(8) | chap_num(20) | verse_num(20)

    Parametros
    ----------
    book_order : Numero de orden del libro (1-255).
    chap_num   : Numero de capitulo dentro del libro (0-1048575).
    verse_num  : Numero de versiculo dentro del capitulo (0-1048575).
                 Pasar 0 cuando se quiere la clave de un capitulo sin versiculo.

    Retorna
    -------
    int  Entero de 64 bits que identifica univocamente la coordenada.
    """
    return (book_order << (_CHAP_BITS + _VERSE_BITS)) | (chap_num << _VERSE_BITS) | verse_num


def _pack_bc(book_pk: int, chap_num: int) -> int:
    """
    Clave compacta para el diccionario GlobalCache.chapters.

    Combina el PK de base de datos del libro con el numero de capitulo en un
    unico entero de 64 bits para que las busquedas en el cache sean O(1) sin
    necesidad de crear tuplas (book_pk, chap_num) en cada iteracion.

    Parametros
    ----------
    book_pk  : PK entero del modelo Book tal como lo asigno la base de datos.
    chap_num : Numero de capitulo dentro de ese libro.

    Retorna
    -------
    int  Clave de 64 bits lista para usar como key de diccionario.
    """
    return (book_pk << _CHAP_BITS) | chap_num


def _pack_cv(chap_pk: int, verse_num: int) -> int:
    """
    Clave compacta para el diccionario GlobalCache.verses.

    Analogo a _pack_bc pero para la relacion capitulo -> versiculo.
    Evita la creacion de tuplas (chap_pk, verse_num) en el loop interno
    de procesamiento de versiculos, que es el mas frecuente de todos.

    Parametros
    ----------
    chap_pk   : PK entero del modelo Chapter.
    verse_num : Numero de versiculo dentro del capitulo.

    Retorna
    -------
    int  Clave de 64 bits lista para usar como key de diccionario.
    """
    return (chap_pk << _VERSE_BITS) | verse_num


@dataclass
class GlobalCache:
    """
    Cache en memoria de la estructura canonica de la Biblia expresada como integers puros.

    Motivacion
    ----------
    Los modelos ORM (Book, Chapter, Verse) existen una sola vez en la base de
    datos, independientemente del idioma. Este cache los almacena como enteros
    para que la fase de traducciones pueda resolver FKs sin hacer SELECT adicionales.

    Estructura interna
    ------------------
    books    : dict[order -> pk]
               Clave   = numero de orden del libro (1-66 para la Biblia protestante).
               Valor   = PK entero asignado por la base de datos.

    chapters : dict[_pack_bc(book_pk, chap_num) -> pk]
               Clave   = entero compacto que une book_pk y numero de capitulo.
               Valor   = PK entero del capitulo.

    verses   : dict[_pack_cv(chap_pk, verse_num) -> pk]
               Clave   = entero compacto que une chap_pk y numero de versiculo.
               Valor   = PK entero del versiculo.

    Por que dicts y no sets
    -----------------------
    Se necesita el PK para construir las claves foraneas de BookTranslation,
    ChapterTranslation y VerseTranslation. El bit-packing es la clave de
    busqueda; el pk entero es el valor que se extrae.

    RAM estimada (Biblia completa, 66 libros / 1189 cap. / 31102 vers.)
    -------------------------------------------------------------------
      books    :    66 x 16 bytes  ~    1 KB
      chapters : 1 189 x 16 bytes  ~   19 KB
      verses   : 31102 x 16 bytes  ~  486 KB   (< 0.5 MB total)

    Politica de actualizacion
    -------------------------
    El cache es append-only durante el canonical pass. Jamas se llama a
    load_from_db() mas de una vez; las actualizaciones incrementales usan
    add_books(), add_chapters_from_db() y add_verses_from_db() para no
    introducir queries SELECT redundantes.
    """

    books:    dict[int, int] = field(default_factory=dict)
    chapters: dict[int, int] = field(default_factory=dict)
    verses:   dict[int, int] = field(default_factory=dict)

    def load_from_db(self) -> None:
        """
        Carga completa inicial desde la base de datos en exactamente 3 queries.

        Ninguna instancia ORM queda en memoria: values_list devuelve tuplas
        de Python que se convierten directamente en entradas del diccionario.
        Despues de este metodo el cache refleja el estado actual de la DB.
        """
        self.books = dict(Book.objects.values_list("order", "pk"))

        self.chapters = {
            _pack_bc(book_pk, number): pk
            for pk, book_pk, number
            in Chapter.objects.values_list("pk", "book_id", "number")
        }

        self.verses = {
            _pack_cv(chapter_pk, number): pk
            for pk, chapter_pk, number
            in Verse.objects.values_list("pk", "chapter_id", "number")
        }

    def add_books(self, created: list[Book]) -> None:
        """
        Incorpora al cache los libros recien insertados sin lanzar SELECT adicionales.

        Se invoca inmediatamente despues de bulk_create para mantener el cache
        sincronizado de forma incremental. Solo actualiza entradas cuyo pk ya
        fue asignado por el motor de base de datos; las entradas con pk=None
        son manejadas por el bloque de fallback del canonical pass.

        Parametros
        ----------
        created : Lista de instancias Book devuelta por bulk_create.
        """
        for b in created:
            if b.pk:
                self.books[b.order] = b.pk

    def add_chapters_from_db(self, book_pks: list[int], known_keys: set[int]) -> None:
        """
        Carga desde la DB solo los capitulos de los libros indicados que aun
        no estan presentes en el cache, filtrando por known_keys para evitar
        sobreescribir entradas ya validas.

        Se llama una unica vez despues del bulk_create de capitulos como
        fallback cuando PostgreSQL con ignore_conflicts no devuelve PKs.

        Parametros
        ----------
        book_pks   : PKs de los libros cuyos capitulos pueden faltar en cache.
        known_keys : Conjunto de claves _pack_bc ya presentes; las nuevas
                     entradas solo se insertan si su clave no esta en este set.
        """
        new_entries = {
            _pack_bc(book_pk, number): pk
            for pk, book_pk, number
            in Chapter.objects
               .filter(book_id__in=book_pks)
               .values_list("pk", "book_id", "number")
            if _pack_bc(book_pk, number) not in self.chapters
        }
        self.chapters.update(new_entries)

    def add_verses_from_db(self, chapter_pks: list[int]) -> None:
        """
        Carga desde la DB solo los versiculos de los capitulos indicados que
        aun no estan presentes en el cache.

        Simetrico a add_chapters_from_db pero para la capa de versiculos.
        Se ejecuta como fallback post-bulk_create cuando el motor no retorna PKs.

        Parametros
        ----------
        chapter_pks : PKs de los capitulos cuyos versiculos pueden faltar en cache.
        """
        new_entries = {
            _pack_cv(chapter_pk, number): pk
            for pk, chapter_pk, number
            in Verse.objects
               .filter(chapter_id__in=chapter_pks)
               .values_list("pk", "chapter_id", "number")
            if _pack_cv(chapter_pk, number) not in self.verses
        }
        self.verses.update(new_entries)


def _apply_db_tuning(vendor: str, cursor) -> dict:
    """
    Aplica configuraciones de sesion al motor de base de datos para maximizar
    el throughput de escritura masiva durante la carga.

    PostgreSQL
    ----------
      synchronous_commit = OFF   Elimina fsync por transaccion: +30-50% velocidad.
      work_mem = 256MB           Permite sorts/joins en memoria sin hits a disco.
      session_replication_role = replica  Desactiva triggers de FK durante la carga,
                                          equivalente a SET CONSTRAINTS DEFERRED pero
                                          mas agresivo y compatible con bulk_create.

    SQLite
    ------
      journal_mode = WAL         Escrituras concurrentes sin bloquear lectores.
      cache_size   = -65536      64 MB de cache de paginas en RAM.
      synchronous  = NORMAL      Reduce fsync manteniendo durabilidad razonable.
      temp_store   = MEMORY      Tablas temporales en RAM.

    Parametros
    ----------
    vendor : Cadena devuelta por connection.vendor ('postgresql', 'sqlite', etc.).
    cursor : Cursor de base de datos activo sobre el que ejecutar los SET.

    Retorna
    -------
    dict  Valores previos necesarios para revertir con _restore_db_tuning.
          En SQLite los PRAGMAs no tienen estado previo recuperable, por lo que
          solo se almacena la clave centinela 'sqlite_tuned': True.
    """
    prev: dict = {}

    if vendor == "postgresql":
        cursor.execute("SHOW synchronous_commit")
        prev["synchronous_commit"] = cursor.fetchone()[0]
        cursor.execute("SET synchronous_commit = OFF")

        cursor.execute("SHOW work_mem")
        prev["work_mem"] = cursor.fetchone()[0]
        cursor.execute("SET work_mem = '256MB'")

        cursor.execute("SET session_replication_role = 'replica'")
        prev["session_replication_role"] = "origin"

    elif vendor == "sqlite":
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA cache_size=-65536")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.execute("PRAGMA temp_store=MEMORY")
        prev["sqlite_tuned"] = True

    return prev


def _restore_db_tuning(vendor: str, cursor, prev: dict) -> None:
    """
    Restaura los parametros de sesion de la base de datos a los valores
    que existian antes de llamar a _apply_db_tuning.

    Solo actua sobre PostgreSQL porque SQLite no expone los valores previos
    de los PRAGMAs de forma fiable. La restauracion garantiza que la sesion
    queda en estado limpio aunque el comando se ejecute dentro de una
    transaccion mas amplia o de un test que reutilice la conexion.

    Parametros
    ----------
    vendor : Cadena devuelta por connection.vendor.
    cursor : Cursor activo sobre la misma conexion donde se aplicaron los SET.
    prev   : Diccionario retornado previamente por _apply_db_tuning.
    """
    if vendor == "postgresql":
        if sc := prev.get("synchronous_commit"):
            cursor.execute(f"SET synchronous_commit = {sc}")
        if wm := prev.get("work_mem"):
            cursor.execute(f"SET work_mem = '{wm}'")
        if srr := prev.get("session_replication_role"):
            cursor.execute(f"SET session_replication_role = '{srr}'")


def _raw_insert_verse_translations(
    cursor,
    vendor: str,
    rows: list[tuple],
    table: str = "library_versetranslation",
) -> int:
    """
    Inserta masivamente filas de VerseTranslation omitiendo el ORM de Django.

    La diferencia de rendimiento frente a bulk_create es significativa porque:
      - No instancia modelos Python.
      - No ejecuta señales pre_save / post_save.
      - PostgreSQL: execute_values agrupa todas las filas en un unico roundtrip
        con un array de parametros, minimizando latencia de red.
      - SQLite: executemany usa una sentencia preparada reutilizada por fila,
        eliminando el overhead de parseo de SQL en cada iteracion.

    Conflictos (ON CONFLICT DO NOTHING / INSERT OR IGNORE) garantizan
    idempotencia si el comando se interrumpe y se relanza.

    Parametros
    ----------
    cursor : Cursor de base de datos activo dentro de una transaccion abierta.
    vendor : 'postgresql' o cualquier otro motor compatible con executemany.
    rows   : Lista de tuplas (verse_id: int, language_id: int, text: str).
             Puede ser una vista parcial de un VerseBuffer (sin copia).
    table  : Nombre de la tabla destino. Sobreescribible en tests.

    Retorna
    -------
    int  Numero de filas del argumento rows (no necesariamente insertadas,
         ya que las existentes son ignoradas silenciosamente).
    """
    if not rows:
        return 0

    if vendor == "postgresql":
        from psycopg2.extras import execute_values
        execute_values(
            cursor,
            f"INSERT INTO {table} (verse_id, language_id, text) "
            f"VALUES %s ON CONFLICT DO NOTHING",
            rows,
            template="(%s, %s, %s)",
            page_size=len(rows),
        )
    else:
        cursor.executemany(
            f"INSERT OR IGNORE INTO {table} (verse_id, language_id, text) VALUES (?,?,?)",
            rows,
        )

    return len(rows)


def _raw_insert_chapter_translations(
    cursor,
    vendor: str,
    rows: list[tuple],
    table: str = "library_chaptertranslation",
) -> None:
    """
    Inserta masivamente filas de ChapterTranslation omitiendo el ORM de Django.

    Equivalente a _raw_insert_verse_translations pero para capitulos.
    Los titulos de capitulo se generan en el loop de streaming con el patron
    '{book_title} {chapter_number}' y se acumulan en una lista plana antes
    de esta llamada, ya que el volumen total (max ~1189 por idioma) no
    justifica el uso de un buffer con flush intermedio.

    Parametros
    ----------
    cursor : Cursor de base de datos activo dentro de una transaccion abierta.
    vendor : 'postgresql' o cualquier otro motor compatible con executemany.
    rows   : Lista de tuplas (chapter_id: int, language_id: int, title: str).
    table  : Nombre de la tabla destino. Sobreescribible en tests.
    """
    if not rows:
        return

    if vendor == "postgresql":
        from psycopg2.extras import execute_values
        execute_values(
            cursor,
            f"INSERT INTO {table} (chapter_id, language_id, title) "
            f"VALUES %s ON CONFLICT DO NOTHING",
            rows,
            page_size=len(rows),
        )
    else:
        cursor.executemany(
            f"INSERT OR IGNORE INTO {table} (chapter_id, language_id, title) VALUES (?,?,?)",
            rows,
        )


class VerseBuffer:
    """
    Buffer de tamano fijo pre-alocado y reutilizable para filas de VerseTranslation.

    Motivacion
    ----------
    En el loop interno de procesamiento de versiculos (el mas frecuente) crear
    y destruir una lista nueva por cada chunk genera presion de GC proporcional
    al numero de chunks procesados. VerseBuffer asigna el array una sola vez y
    lo reutiliza entre flushes mediante reset(), que solo mueve el puntero de
    posicion a cero sin liberar ni reallocar memoria.

    Invariante de tamano
    --------------------
    El buffer nunca contiene mas de `size` elementos. El llamador debe comprobar
    full() despues de cada append y llamar a rows() + reset() cuando sea True.

    Uso tipico
    ----------
        buf = VerseBuffer(size=5_000)

        for verse in source:
            buf.append(verse.pk, lang_pk, verse.text)
            if buf.full():
                flush(buf.rows())
                buf.reset()

        if not buf.empty():
            flush(buf.rows())
            buf.reset()

    Complejidad de memoria
    ----------------------
    O(size) fijo independientemente del numero total de versiculos a procesar.
    Con size=5000 y textos medios de ~60 chars, el buffer ocupa ~300 KB.
    """

    __slots__ = ("_buf", "_size", "_pos")

    def __init__(self, size: int):
        """
        Inicializa el buffer pre-alocando un array de `size` slots.

        Parametros
        ----------
        size : Numero maximo de tuplas (verse_pk, lang_pk, text) que el buffer
               puede contener antes de requerir un flush.
        """
        self._size = size
        self._buf: list[tuple | None] = [None] * size
        self._pos  = 0

    def append(self, verse_pk: int, lang_pk: int, text: str) -> None:
        """
        Escribe una tupla en el slot actual y avanza el puntero.

        No valida si el buffer esta lleno. El llamador debe comprobar full()
        antes de llamar a append para evitar IndexError.

        Parametros
        ----------
        verse_pk : PK entero del modelo Verse.
        lang_pk  : PK entero del modelo Language.
        text     : Texto del versiculo ya normalizado (sin espacios extremos).
        """
        self._buf[self._pos] = (verse_pk, lang_pk, text)
        self._pos += 1

    def full(self) -> bool:
        """
        Retorna True cuando el buffer ha alcanzado su capacidad maxima y debe
        ser descargado antes del proximo append.
        """
        return self._pos >= self._size

    def empty(self) -> bool:
        """
        Retorna True cuando no hay ninguna fila pendiente de flush.
        Util para el flush final fuera del loop principal.
        """
        return self._pos == 0

    def rows(self) -> list[tuple]:
        """
        Retorna una vista (slice) de los elementos validos del buffer sin copiarlos.

        La lista retornada es valida hasta la proxima llamada a reset().
        Pasarla directamente a _raw_insert_verse_translations evita una copia
        extra de hasta 5000 tuplas por chunk.

        Retorna
        -------
        list[tuple]  Sublista de longitud self._pos con las filas pendientes.
        """
        return self._buf[: self._pos]

    def reset(self) -> None:
        """
        Reinicia el puntero de posicion a cero sin liberar el array subyacente.

        Los slots anteriores quedan con sus valores obsoletos pero no son
        accesibles desde rows() hasta que sean sobreescritos por nuevos appends.
        Esta operacion es O(1) y no genera garbage collectable.
        """
        self._pos = 0


class Command(BaseCommand):
    """
    Comando de gestion Django para cargar datos biblicos desde archivos JSON.

    Modos de operacion (flags)
    --------------------------
    (sin flags)    Carga traducciones desde los JSONs sin tocar datos existentes.
    --clear        Elimina todos los registros de todas las tablas y termina.
    --reload       Equivale a --clear seguido de carga completa. Mutuamente
                   exclusivo con --clear.

    Flags de comportamiento
    -----------------------
    --force        Fuerza la recarga de traducciones para idiomas ya presentes.
                   Sin este flag, un idioma existente es omitido con advertencia.

    Flags de origen de datos
    ------------------------
    --json-path P  Carga un unico archivo JSON ubicado en la ruta P.
    --json-dir  D  Carga todos los archivos *.json del directorio D.
                   Valor por defecto: <proyecto>/resources/bibles/
    Ambos son mutuamente exclusivos.

    Flags de rendimiento
    --------------------
    --workers N    Numero de hilos para la lectura paralela de JSON (default: 4).
    --chunk   N    Filas de VerseTranslation que se acumulan en el buffer antes
                   de cada flush raw SQL (default: 5000).

    Pipeline interno
    ----------------
    Fase 1  Lectura paralela de todos los JSON en memoria (ThreadPoolExecutor).
    Fase 2  Canonical pass: construye o completa Book/Chapter/Verse en 1 txn
            global y carga el GlobalCache.
    Fase 3  Translation pass: por cada archivo, inserta traducciones en streaming
            con raw SQL, 1 savepoint por archivo.
    """

    help = "Carga datos de la Biblia desde JSON a la base de datos"
    requires_system_checks = []

    def add_arguments(self, parser):
        """
        Define los argumentos del comando usando flags booleanos y opciones,
        sin subparsers ni subcomandos.

        Flags de modo (mutuamente exclusivos)
        --------------------------------------
        --clear    Eliminar y salir.
        --reload   Eliminar y luego cargar.

        Flags de comportamiento
        -----------------------
        --force    Recargar idiomas ya presentes.

        Opciones de origen (mutuamente exclusivas)
        ------------------------------------------
        --json-path  Ruta a un unico archivo JSON.
        --json-dir   Directorio con multiples archivos JSON.

        Opciones de rendimiento
        -----------------------
        --workers  Hilos paralelos de lectura.
        --chunk    Tamano del buffer de versiculos.
        """
        mode_group = parser.add_mutually_exclusive_group()
        mode_group.add_argument(
            "--clear",
            action="store_true",
            default=False,
            help="Elimina todos los datos de la base de datos y termina.",
        )
        mode_group.add_argument(
            "--reload",
            action="store_true",
            default=False,
            help="Elimina todos los datos y luego ejecuta la carga completa.",
        )

        parser.add_argument(
            "--force",
            action="store_true",
            default=False,
            help="Recarga traducciones de idiomas ya existentes.",
        )

        source_group = parser.add_mutually_exclusive_group()
        source_group.add_argument(
            "--json-path",
            dest="json_path",
            default=None,
            metavar="PATH",
            help="Ruta a un unico archivo JSON.",
        )
        source_group.add_argument(
            "--json-dir",
            dest="json_dir",
            default=str(DEFAULT_JSON_DIR),
            metavar="DIR",
            help=f"Directorio con archivos *.json (default: {DEFAULT_JSON_DIR}).",
        )

        parser.add_argument(
            "--workers",
            type=int,
            default=DEFAULT_WORKERS,
            metavar="N",
            help=f"Hilos para lectura paralela de JSON (default: {DEFAULT_WORKERS}).",
        )
        parser.add_argument(
            "--chunk",
            type=int,
            default=VERSE_CHUNK,
            metavar="N",
            help=f"Filas de VerseTranslation por flush raw SQL (default: {VERSE_CHUNK}).",
        )

    def handle(self, *args, **options):
        """
        Punto de entrada del comando. Despacha al modo correcto segun los flags.

        Orden de evaluacion
        -------------------
        1. --clear   -> _handle_clear() y retorna.
        2. --reload  -> _handle_clear() + continua con carga.
        3. (ninguno) -> directamente a _run_pipeline().
        """
        if options["clear"]:
            self._handle_clear()
            return

        if options["reload"]:
            self._handle_clear()
            self.stdout.write("")

        paths = self._resolve_paths(options)
        self._run_pipeline(
            paths,
            force=options["force"],
            workers=options["workers"],
            chunk=options["chunk"],
        )

    def _run_pipeline(self, paths: list[Path], *, force: bool, workers: int, chunk: int):
        """
        Orquesta las tres fases del pipeline de carga.

        El tuning de base de datos se aplica fuera de cualquier transaccion para
        que los SET de sesion afecten a todas las transacciones posteriores dentro
        de la misma conexion. La restauracion se garantiza mediante finally.

        Fase 1  _read_all_parallel: I/O concurrente, sin DB.
        Fase 2  _ensure_canonical_structure: 1 transaccion global.
        Fase 3  _load_translations x archivo: 1 savepoint por archivo.

        Parametros
        ----------
        paths   : Lista de rutas a archivos JSON a procesar.
        force   : Si True, recarga traducciones existentes.
        workers : Numero de hilos de lectura paralela.
        chunk   : Tamano del buffer de VerseTranslation.
        """
        vendor = connection.vendor
        self.stdout.write(self.style.HTTP_INFO(
            f"engine={vendor}  files={len(paths)}  workers={workers}  chunk={chunk}\n"
        ))

        with connection.cursor() as cur:
            prev = _apply_db_tuning(vendor, cur)

        try:
            raw_data = self._read_all_parallel(paths, workers)
            if not raw_data:
                self.stdout.write(self.style.WARNING("No valid files."))
                return

            cache = GlobalCache()
            self._ensure_canonical_structure(raw_data, cache)

            for path, data in raw_data.items():
                try:
                    self._load_translations(
                        path, data, cache,
                        force=force, chunk=chunk, vendor=vendor,
                    )
                except Exception as exc:
                    self.stdout.write(self.style.ERROR(f"   ERROR  {path.name}: {exc}"))
        finally:
            with connection.cursor() as cur:
                _restore_db_tuning(vendor, cur, prev)

    def _read_all_parallel(self, paths: list[Path], workers: int) -> dict[Path, dict]:
        """
        Lee todos los archivos JSON en paralelo usando un ThreadPoolExecutor.

        El numero de hilos se limita al minimo entre `workers` y el total de
        archivos para no crear hilos ociosos cuando hay pocos archivos.
        Los errores de lectura individuales se registran pero no detienen el
        procesamiento del resto de archivos.

        Parametros
        ----------
        paths   : Lista de rutas a leer.
        workers : Numero maximo de hilos concurrentes.

        Retorna
        -------
        dict[Path, dict]  Mapa de ruta a contenido JSON parseado.
                          Las rutas con error de lectura quedan excluidas.
        """
        results: dict[Path, dict] = {}
        with ThreadPoolExecutor(max_workers=min(workers, len(paths))) as ex:
            futures = {ex.submit(self._read_json, p): p for p in paths}
            for fut in as_completed(futures):
                p = futures[fut]
                try:
                    data = fut.result()
                    if data:
                        results[p] = data
                except Exception as exc:
                    self.stdout.write(self.style.ERROR(f"   ERROR  {p.name}: {exc}"))
        return results

    def _read_json(self, path: Path) -> dict | None:
        """
        Lee y parsea un unico archivo JSON de forma segura.

        Retorna None en caso de cualquier error para que _read_all_parallel
        pueda filtrar el resultado sin propagar la excepcion al pool.

        Parametros
        ----------
        path : Ruta al archivo JSON.

        Retorna
        -------
        dict | None  Contenido parseado o None si la lectura fallo.
        """
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as exc:
            self.stdout.write(self.style.ERROR(f"   ERROR  {path.name}: {exc}"))
            return None

    @transaction.atomic
    def _ensure_canonical_structure(self, raw_data: dict[Path, dict], cache: GlobalCache):
        """
        Fase 2: construye la estructura canonica de Book/Chapter/Verse si no existe.

        Esta fase se ejecuta en una unica transaccion atomica. Si cualquier
        parte falla, ninguna creacion persiste y el estado de la DB queda intacto.

        Algoritmo
        ---------
        1. Preload del cache desde DB (3 queries).
        2. Recorrido de todos los JSONs con bit-packing para acumular los
           conjuntos needed_books, needed_chapters, needed_verses como
           enteros de 64 bits (no tuplas, -70% RAM).
        3. Diferencia con el cache para obtener solo los registros faltantes.
        4. bulk_create con ignore_conflicts para cada nivel.
        5. Actualizacion incremental del cache (append-only, sin SELECT extra).
        6. Fallback SELECT para los PKs que PostgreSQL con ignore_conflicts
           no devuelve (comportamiento de versiones < 4.1 del driver).

        Complejidad de queries
        ----------------------
        3 (preload) + 1-3 (bulk_create, solo si hay datos nuevos) = 3-6 queries
        independientemente del numero de archivos JSON de entrada.

        Parametros
        ----------
        raw_data : Mapa de ruta a contenido JSON parseado (salida de Fase 1).
        cache    : Instancia GlobalCache vacia que sera poblada por este metodo.
        """
        self.stdout.write(self.style.HTTP_INFO("Building canonical structure..."))

        cache.load_from_db()

        needed_books:    set[int] = set()
        needed_chapters: set[int] = set()
        needed_verses:   set[int] = set()

        for data in raw_data.values():
            for book_raw in data.get("books", []):
                bo = book_raw.get("book")
                if bo is None:
                    continue
                needed_books.add(bo)
                for chap_raw in book_raw.get("chapters", []):
                    cn = chap_raw.get("chapter")
                    if cn is None:
                        continue
                    needed_chapters.add(_pack(bo, cn, 0))
                    for v_raw in chap_raw.get("verses", []):
                        vn = v_raw.get("verse")
                        if vn is not None:
                            needed_verses.add(_pack(bo, cn, vn))

        missing_orders = needed_books - set(cache.books.keys())
        if missing_orders:
            new_books = Book.objects.bulk_create(
                [
                    Book(order=o, title_es=SPANISH_BOOK_NAMES.get(o, ""))
                    for o in sorted(missing_orders)
                ],
                ignore_conflicts=True,
            )
            cache.add_books(new_books)

            if any(b.pk is None for b in new_books):
                for order, pk in Book.objects.filter(
                    order__in=missing_orders
                ).values_list("order", "pk"):
                    cache.books[order] = pk

            self.stdout.write(f"   Books created: {len(missing_orders)}")

        missing_chapter_pairs: list[tuple[int, int]] = []
        for packed in needed_chapters:
            bo = packed >> (_CHAP_BITS + _VERSE_BITS)
            cn = (packed >> _VERSE_BITS) & _CHAP_MASK
            book_pk = cache.books.get(bo)
            if book_pk and _pack_bc(book_pk, cn) not in cache.chapters:
                missing_chapter_pairs.append((bo, cn))

        if missing_chapter_pairs:
            new_chapters = Chapter.objects.bulk_create(
                [
                    Chapter(book_id=cache.books[bo], number=cn)
                    for bo, cn in missing_chapter_pairs
                ],
                ignore_conflicts=True,
            )

            for ch in new_chapters:
                if ch.pk:
                    cache.chapters[_pack_bc(ch.book_id, ch.number)] = ch.pk

            missing_book_pks = list({cache.books[bo] for bo, _ in missing_chapter_pairs})
            cache.add_chapters_from_db(missing_book_pks, set(cache.chapters.keys()))

            self.stdout.write(f"   Chapters created: {len(missing_chapter_pairs)}")

        missing_verse_triples: list[tuple[int, int, int]] = []
        for packed in needed_verses:
            bo = packed >> (_CHAP_BITS + _VERSE_BITS)
            cn = (packed >> _VERSE_BITS) & _CHAP_MASK
            vn = packed & _VERSE_MASK
            book_pk = cache.books.get(bo)
            if not book_pk:
                continue
            chap_pk = cache.chapters.get(_pack_bc(book_pk, cn))
            if chap_pk and _pack_cv(chap_pk, vn) not in cache.verses:
                missing_verse_triples.append((bo, cn, vn))

        if missing_verse_triples:
            CHUNK = 10_000
            new_chapter_pks: set[int] = set()

            for i in range(0, len(missing_verse_triples), CHUNK):
                batch = missing_verse_triples[i : i + CHUNK]
                new_verses = Verse.objects.bulk_create(
                    [
                        Verse(
                            chapter_id=cache.chapters[_pack_bc(cache.books[bo], cn)],
                            number=vn,
                        )
                        for bo, cn, vn in batch
                    ],
                    ignore_conflicts=True,
                )

                for v in new_verses:
                    if v.pk:
                        cache.verses[_pack_cv(v.chapter_id, v.number)] = v.pk
                        new_chapter_pks.add(v.chapter_id)

            if new_chapter_pks:
                cache.add_verses_from_db(list(new_chapter_pks))

            self.stdout.write(f"   Verses created: {len(missing_verse_triples)}")

        self.stdout.write(self.style.SUCCESS(
            f"   Cache ready -- "
            f"{len(cache.books)} books / {len(cache.chapters)} chapters / {len(cache.verses)} verses\n"
        ))

    @transaction.atomic
    def _load_translations(
        self,
        path: Path,
        data: dict,
        cache: GlobalCache,
        *,
        force: bool,
        chunk: int,
        vendor: str,
    ):
        """
        Fase 3: carga las traducciones de un unico archivo JSON en streaming.

        Cada llamada se ejecuta en su propio savepoint atomico. Un fallo en un
        archivo no revierte las traducciones ya cargadas de archivos anteriores.

        Estrategia de streaming
        -----------------------
        El loop recorre book -> chapter -> verse acumulando filas de
        VerseTranslation en un VerseBuffer pre-alocado. Cuando el buffer alcanza
        `chunk` entradas se hace flush con raw SQL y se resetea el puntero.
        Esto garantiza que la RAM usada es O(chunk) independientemente del
        tamano total del archivo.

        BookTranslation y ChapterTranslation se manejan aparte porque su
        volumen maximo es pequeño (max 66 y ~1189 por archivo respectivamente)
        y no justifican buffer intermedio.

        Queries ejecutadas por archivo
        ------------------------------
        1. Language.get_or_create             (1 query)
        2. BookTranslation  preload exists    (1 query)
        3. ChapterTranslation preload exists  (1 query)
        4. VerseTranslation  preload exists   (1 query)
        5. raw INSERT verso * N_chunks        (N queries, tipicamente 6-7)
        6. raw INSERT chapter translations    (1 query)
        7. BookTranslation bulk_create/update (1-2 queries)
        Total: ~12-14 queries por archivo.

        Parametros
        ----------
        path   : Ruta del archivo (usada solo para mensajes de log).
        data   : Contenido JSON parseado del archivo.
        cache  : GlobalCache completamente poblado por la Fase 2.
        force  : Si True, omite la comprobacion de idioma ya cargado.
        chunk  : Tamano del VerseBuffer.
        vendor : Motor de base de datos activo.
        """
        self.stdout.write(self.style.HTTP_INFO(f"Loading  {path.name}"))

        books_raw = data.get("books", [])
        if not books_raw:
            self.stdout.write(self.style.WARNING("   WARNING  No books. Skipping."))
            return

        meta         = data.get("metadata", {})
        lang_code    = meta.get("code", "??")
        lang_name    = meta.get("language", "Unknown")
        is_rtl       = bool(meta.get("rtl", False))
        country_code = meta.get("country_code", "")
        book_details: dict[int, dict] = {
            e["id"]: e for e in meta.get("book-details", []) if "id" in e
        }

        lang_obj, created = Language.objects.get_or_create(
            code=lang_code,
            defaults={
                "name": lang_name,
                "is_rtl": is_rtl,
                "country_code": country_code,
            },
        )

        if not created:
            dirty: list[str] = []
            if lang_obj.is_rtl != is_rtl:
                lang_obj.is_rtl = is_rtl
                dirty.append("is_rtl")
            if lang_obj.country_code != country_code:
                lang_obj.country_code = country_code
                dirty.append("country_code")
            if dirty:
                lang_obj.save(update_fields=dirty)

        status = "created" if created else "found"
        rtl_tag = " [RTL]" if is_rtl else ""
        self.stdout.write(f"   Language {status}: {lang_name} ({lang_code}){rtl_tag}")

        lang_pk = lang_obj.pk

        if not force and BookTranslation.objects.filter(language_id=lang_pk).exists():
            self.stdout.write(self.style.WARNING(
                f"   WARNING  '{lang_code}' already loaded. Use --force to reload."
            ))
            return

        existing_bt_pks: set[int] = set(
            BookTranslation.objects
            .filter(language_id=lang_pk)
            .values_list("book_id", flat=True)
        )
        existing_ct_pks: set[int] = set(
            ChapterTranslation.objects
            .filter(language_id=lang_pk)
            .values_list("chapter_id", flat=True)
        )
        existing_vt_pks: set[int] = set(
            VerseTranslation.objects
            .filter(language_id=lang_pk)
            .values_list("verse_id", flat=True)
        )

        bt_create: list[BookTranslation]         = []
        bt_update: list[BookTranslation]         = []
        bt_existing: dict[int, BookTranslation]  = (
            {bt.book_id: bt for bt in BookTranslation.objects.filter(language_id=lang_pk)}
            if existing_bt_pks else {}
        )
        ct_rows: list[tuple] = []

        buf       = VerseBuffer(size=chunk)
        total_vt  = 0

        with connection.cursor() as cur:
            for book_raw in books_raw:
                bo      = book_raw.get("book")
                b_title = book_raw.get("title", "")
                book_pk = cache.books.get(bo)
                if book_pk is None:
                    continue

                chaps_raw = book_raw.get("chapters", [])
                details   = book_details.get(bo, {})
                b_desc    = details.get("description") or book_raw.get("description", "")

                if book_pk in existing_bt_pks:
                    existing = bt_existing.get(book_pk)
                    if existing:
                        changed = False
                        if existing.title != b_title:
                            existing.title = b_title
                            changed = True
                        if existing.description != b_desc:
                            existing.description = b_desc
                            changed = True
                        if existing.chapter_count != len(chaps_raw):
                            existing.chapter_count = len(chaps_raw)
                            changed = True
                        if changed:
                            bt_update.append(existing)
                else:
                    bt_create.append(BookTranslation(
                        book_id=book_pk,
                        language_id=lang_pk,
                        title=b_title,
                        description=b_desc,
                        chapter_count=len(chaps_raw),
                    ))

                for chap_raw in chaps_raw:
                    cn      = chap_raw.get("chapter")
                    chap_pk = cache.chapters.get(_pack_bc(book_pk, cn))
                    if chap_pk is None:
                        continue

                    if chap_pk not in existing_ct_pks:
                        ct_rows.append((chap_pk, lang_pk, f"{b_title} {cn}"))

                    for v_raw in chap_raw.get("verses", []):
                        vn       = v_raw.get("verse")
                        verse_pk = cache.verses.get(_pack_cv(chap_pk, vn))
                        if verse_pk is None or verse_pk in existing_vt_pks:
                            continue

                        buf.append(verse_pk, lang_pk, (v_raw.get("text") or "").strip())

                        if buf.full():
                            total_vt += _raw_insert_verse_translations(
                                cur, vendor, buf.rows()
                            )
                            buf.reset()

            if not buf.empty():
                total_vt += _raw_insert_verse_translations(cur, vendor, buf.rows())
                buf.reset()

            _raw_insert_chapter_translations(cur, vendor, ct_rows)

        if bt_create:
            BookTranslation.objects.bulk_create(bt_create, ignore_conflicts=True)
        if bt_update:
            BookTranslation.objects.bulk_update(
                bt_update, ["title", "description", "chapter_count"]
            )

        self.stdout.write(self.style.SUCCESS(
            f"   OK  {lang_name} ({lang_code}): "
            f"{len(books_raw)} books / {len(ct_rows)} chapter-translations / {total_vt} verse-translations\n"
        ))

    def _resolve_paths(self, options: dict) -> list[Path]:
        """
        Resuelve la lista de archivos JSON a procesar segun los flags de origen.

        Si --json-path fue proporcionado, retorna una lista de un solo elemento
        tras verificar que el archivo existe.

        Si --json-dir fue proporcionado (o se uso el default), busca todos los
        archivos *.json en el directorio, ordenados alfabeticamente, y lanza
        CommandError si el directorio no existe o esta vacio.

        Parametros
        ----------
        options : Diccionario de opciones tal como lo entrega Django al handle().

        Retorna
        -------
        list[Path]  Lista no vacia de rutas a archivos JSON.

        Lanza
        -----
        CommandError  Si la ruta no existe, el directorio no existe o esta vacio.
        """
        if p := options.get("json_path"):
            path = Path(p)
            if not path.exists():
                raise CommandError(f"File not found: {path}")
            return [path]

        d = Path(options.get("json_dir", str(DEFAULT_JSON_DIR)))
        if not d.is_dir():
            raise CommandError(f"Directory not found: {d}")

        paths = sorted(d.glob("*.json"))
        if not paths:
            raise CommandError(f"No JSON files found in: {d}")

        self.stdout.write(self.style.HTTP_INFO(f"Found {len(paths)} files in {d}\n"))
        return paths

    def _handle_clear(self) -> None:
        """
        Elimina todos los registros de todas las tablas en el orden correcto
        para respetar las restricciones de clave foranea.

        El orden de borrado es de la tabla mas dependiente a la mas independiente:
          VerseTranslation -> ChapterTranslation -> BookTranslation ->
          Verse -> Chapter -> Book -> Language

        Se usa DELETE FROM en lugar de TRUNCATE para compatibilidad con SQLite
        y para que el recuento previo sea exacto. Los conteos se obtienen antes
        del borrado para reportarlos al usuario.

        No lanza excepcion en caso de tablas vacias; simplemente reporta 0.
        """
        self.stdout.write(self.style.WARNING("Clearing all data..."))

        counts = {
            "VerseTranslation":   VerseTranslation.objects.count(),
            "ChapterTranslation": ChapterTranslation.objects.count(),
            "BookTranslation":    BookTranslation.objects.count(),
            "Verse":              Verse.objects.count(),
            "Chapter":            Chapter.objects.count(),
            "Book":               Book.objects.count(),
            "Language":           Language.objects.count(),
        }

        tables = [
            "library_versetranslation",
            "library_chaptertranslation",
            "library_booktranslation",
            "library_verse",
            "library_chapter",
            "library_book",
            "utilities_language",
        ]

        with connection.cursor() as cur:
            for t in tables:
                cur.execute(f"DELETE FROM {t}")

        for model, n in counts.items():
            self.stdout.write(f"   {model}: {n} deleted")

        self.stdout.write(self.style.SUCCESS("Clear complete.\n"))