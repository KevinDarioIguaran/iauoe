1. Contratos claros y consistentes:
   - Toda respuesta JSON del proyecto sigue una forma predecible. El patrón ya usado (`dictionaries/views.py` → `search_suggestions`, `codex_search_view`) responde `{"suggestions": [...]}`; mantén esa consistencia de "clave contenedora + lista/objeto" para endpoints nuevos del mismo dominio, en vez de inventar una forma distinta por vista.
   - Para endpoints de mutación (crear/editar/borrar), responde siempre con un status HTTP correcto (`200`/`201`/`204`/`400`/`403`/`404`) y un cuerpo mínimo (`{"success": true}` o `{"error": "..."}`), nunca un `200` con un mensaje de error escondido dentro.

2. Métodos HTTP con intención:
   - `GET` solo para lectura, nunca para mutar datos (evita endpoints tipo `GET /borrar-codex/<id>/`).
   - Mutaciones (crear, editar, borrar) van por `POST`/`PUT`/`PATCH`/`DELETE` según corresponda, protegidas con `@require_POST`/`@require_http_methods` o el equivalente de DRF.
   - Sigue el patrón ya fijado en `.agents/skills/users/skill.md`: toda vista de mutación de datos del propio usuario es `POST` + `login_required` + JSON.

3. Autenticación y autorización:
   - Todo endpoint que exponga o modifique datos de un usuario requiere `login_required` (vistas de función) o `permission_classes` explícito (DRF).
   - Los endpoints puramente de lectura pública (biblioteca, diccionario) no requieren autenticación, pero sí deben limitar el volumen de datos devuelto (paginación, `[:10]`/`[:20]` como ya hace `dictionaries/views.py`).

4. Validación de entrada:
   - Valida siempre `request.GET`/`request.POST`/el body JSON antes de usarlos (longitud mínima de query, tipos esperados) — ver `search_suggestions`: `if len(query) < 2: return JsonResponse({'suggestions': []})` como patrón de guard clause simple.
   - Nunca confíes en un `id`/parámetro numérico sin castear y validar (`get_object_or_404` para vistas de función, `serializers` para DRF).

5. Manejo de errores:
   - Errores esperables (no encontrado, dato inválido) devuelven un status apropiado con un mensaje claro; errores inesperados se loguean con `logger.exception` y devuelven un mensaje genérico al cliente, nunca la traza completa.
   - No captures excepciones amplias solo para devolver `pass`/una lista vacía sin registrar nada (evita silenciar errores reales, como ya se ve en un `except (Language.DoesNotExist, Exception): pass` demasiado amplio en `dictionaries/views.py`: sé lo más específico posible en excepciones nuevas).

6. Versionado y compatibilidad:
   - Si un endpoint ya es consumido por JS en producción, cualquier cambio de forma de la respuesta es un cambio incompatible: versiona el endpoint (`/api/v2/...`) o agrega el campo nuevo sin quitar el viejo, en vez de romper el contrato existente.

7. Rendimiento:
   - Limita siempre el tamaño de las respuestas de listados (`[:15]`, paginación real) — nunca devuelvas una tabla completa sin límite a través de un endpoint JSON.
   - Usa `select_related`/`prefetch_related`/`only()` en las consultas que alimentan la respuesta, igual que en las vistas HTML del proyecto.

8. Documentación mínima:
   - Cada vista que actúa como endpoint debe tener un docstring o comentario breve indicando método esperado, parámetros y forma de la respuesta, para que otro desarrollador no tenga que leer el JS consumidor para entender el contrato.
