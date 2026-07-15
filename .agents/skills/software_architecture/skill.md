1. Separación por app de dominio:
   - El proyecto ya está organizado por apps de Django con responsabilidad clara: `library` (biblioteca de textos/libros/versos/códices), `dictionaries` (léxico Strong's), `blog`, `count` (calendario), `archeology`, `study`, `users`, `django_dev_toolkit` (utilidades transversales). Toda funcionalidad nueva debe ubicarse en la app cuyo dominio corresponde, no en `django_dev_toolkit` "porque es genérico" salvo que sea verdaderamente transversal a todas las apps.
   - Dentro de `library`, ya existe una sub-organización por subdominio (`library/texts`, `library/characters`, `library/lexicon`, `library/morphology`, `library/utilities_app`) — sigue ese mismo patrón de subcarpetas con `models.py`/`admin.py`/`services.py` propios en vez de acumular todo en el `library` raíz.

2. Capas dentro de una app:
   - `models.py`: solo estructura de datos y reglas de integridad (constraints, `Meta`).
   - `selectors.py`: lectura (queries complejas reutilizables).
   - `services.py`: escritura/orquestación (lo que antes iría "a mano" en una vista).
   - `views.py`: coordina HTTP ↔ servicios/selectores; no contiene lógica de negocio pesada ni queries complejas inline.
   - `tasks.py`: trabajo asíncrono (Celery).
   - `signals.py`: efectos secundarios reactivos a cambios de modelo (limpieza de archivos, invalidación de caché, disparo de tasks).
   - Esta separación ya está reservada como estructura de carpetas en `library/texts/` (con `selectors.py`/`services.py` vacíos, listos para usarse) — respétala en vez de volver a poner esa lógica en `views.py`.

3. Acoplamiento y utilidades transversales:
   - `django_dev_toolkit` es el lugar correcto para lo verdaderamente compartido entre apps: validación de imágenes, conversión a WebP, mensajes de UI, gestión de idiomas. Cualquier utilidad nueva realmente transversal (no específica de un dominio) va ahí, no duplicada en cada app.
   - Evita que una app de dominio (`library`) importe directamente modelos internos de otra (`dictionaries`) salvo que sea estrictamente necesario (ya ocurre puntualmente, ej. `library/views.py` usa `dictionaries` para Strong's vía `VerseWord`) — cuando ocurra, hazlo explícito y documentado, no accidental.

4. Procesos largos fuera del ciclo request/response:
   - Cualquier operación que pueda tardar más de lo razonable para una respuesta HTTP (conversión de PDF a imágenes, envío de correo, generación de reportes) se modela como una task de Celery disparada desde una signal o servicio, nunca ejecutada síncronamente en la vista.
   - El estado de progreso de un proceso largo se persiste en el propio modelo (campos `status`/`processed_pages`/`total_pages`, como se definió para `Codex`), no solo en el resultado efímero de la task — así el admin/usuario puede consultarlo en cualquier momento, incluso tras un reinicio del worker.

5. Extensibilidad e internacionalización como requisito de diseño:
   - El modelo de datos de `library.texts` ya está diseñado para multi-idioma desde el inicio (`BookTranslation`, `ChapterTranslation`, `VerseTranslation`, todas con `unique_together = (entidad, language)`). Cualquier entidad de contenido nueva que pueda necesitar traducción debe seguir el mismo patrón de tabla `Entidad` + `EntidadTranslation`, no un campo `title_es`/`title_en` hardcodeado por idioma.

6. Simplicidad sobre abstracción prematura:
   - No introduzcas un patrón de diseño complejo (factory, strategy, repository genérico) si una función simple o un `QuerySet` directo resuelve el problema con la misma claridad — el resto del proyecto favorece funciones simples y explícitas sobre abstracciones tempranas.
   - Solo abstrae cuando haya una duplicación real de 2+ lugares con la misma lógica, no de forma especulativa ("por si se necesita después").

7. Consistencia de estado (progreso, estados finitos):
   - Modela estados con `choices` explícitos (`pending`/`processing`/`done`/`error`) en vez de flags booleanos sueltos (`is_ready`, `has_error`) que puedan combinarse en estados inválidos simultáneamente.
