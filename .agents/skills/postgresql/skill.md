1. Estado actual del proyecto:
   - Hoy `iauoe/settings.py` usa SQLite (`django.db.backends.sqlite3`) para desarrollo. Cualquier cambio de esquema debe seguir siendo compatible con una futura migración a PostgreSQL (motor recomendado para producción dado el volumen de datos bíblicos/lexicográficos): evita features específicas de SQLite (ej. tipos dinámicos) y usa siempre los tipos de campo de Django, que son portables entre motores.
   - Si el trabajo pedido incluye configurar Postgres, usa variables de entorno (mismo patrón que el resto de `settings.py`: `os.getenv(...)`) para host, puerto, usuario, contraseña y nombre de base — nunca credenciales hardcodeadas.

2. Índices:
   - Sigue el patrón ya usado en `library/texts/models.py`: `db_index=True` en columnas de búsqueda/filtrado frecuente (`title_es`, `strongs_number`), e índices compuestos vía `Meta.indexes` para combinaciones de filtro habituales (`models.Index(fields=['verse', 'position'])`, `models.Index(fields=['language', 'name'])`).
   - Antes de agregar un índice nuevo, verifica que realmente exista una consulta que lo aproveche (evita indexar "por si acaso"; cada índice tiene costo de escritura).

3. Integridad referencial:
   - Usa `on_delete` explícito y con intención en cada `ForeignKey` (`CASCADE` cuando el hijo no tiene sentido sin el padre — ej. `CodexPage.codex`; `SET_NULL` cuando el hijo puede sobrevivir sin el padre — ej. `Book.catalog`). No dejes el default de Django sin pensarlo.
   - Usa `unique_together` (o `UniqueConstraint` en Django moderno) para reglas de unicidad compuestas, tal como ya hace `CodexPage.Meta.unique_together = ('codex', 'page_number')`.

4. Consultas eficientes (N+1):
   - Usa `select_related` para relaciones `ForeignKey`/`OneToOne` y `prefetch_related` para relaciones inversas/`ManyToMany`, siguiendo el patrón ya consistente en `library/views.py` (`Book.objects.select_related('catalog')`, `StrongsEntry.objects.select_related(...).prefetch_related(...)`).
   - Usa `.only(...)`/`.values_list(...)` cuando solo necesites un subconjunto de columnas de una tabla grande (ver `library/views.py`: `Book.objects.filter(...).only('id', 'title_es', 'catalog_id', 'order')`).
   - Para escrituras masivas, usa `bulk_create(..., ignore_conflicts=True)` en lotes (ya es el patrón de `import_codex_pages.py`), nunca un `.save()` en bucle para cientos/miles de filas.

5. Transacciones:
   - Envuelve en `transaction.atomic()` cualquier operación que modifique varias tablas relacionadas y deba ser todo-o-nada (ej. reemplazar el PDF de un `Codex`: borrar páginas viejas + resetear contadores + encolar la task debe ser atómico salvo la propia tarea de Celery, que corre fuera de la transacción).

6. Migraciones:
   - Nunca edites a mano una migración ya aplicada en producción; genera una nueva migración para corregir algo.
   - Para cambios de tipo de columna con datos existentes, escribe una migración de datos (`RunPython`) explícita en vez de confiar en la conversión automática de Django/Postgres.

7. Seguridad:
   - Nunca construyas SQL crudo por concatenación de strings; usa el ORM o, si es estrictamente necesario un `raw()`/`extra()`, usa siempre parámetros (`%s`) nunca f-strings/format dentro del SQL.
   - Las credenciales de conexión a Postgres en producción van solo por variables de entorno/`django-environ`, nunca commiteadas al repo (mismo criterio que ya se aplica a `EMAIL_HOST_PASSWORD` en `settings.py`).
