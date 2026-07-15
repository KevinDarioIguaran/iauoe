1. Contexto del proyecto:
   - `rest_framework` ya está en `INSTALLED_APPS` (`iauoe/settings.py`) pero hoy el proyecto no expone endpoints DRF; toda la interacción "API-like" actual (ej. `dictionaries/views.py` → `search_suggestions`, `codex_search_view`) se hace con vistas de función que devuelven `JsonResponse` a mano, siguiendo el patrón de `.agents/skills/users/skill.md` (JSON + `login_required` + POST).
   - Si el trabajo pedido es pequeño (una vista que responde JSON), sigue el patrón ligero ya existente (`JsonResponse`, `@require_POST`) en vez de introducir DRF solo para eso.
   - Usa DRF (`APIView`/`ViewSet` + `Serializer`) cuando el endpoint necesite: paginación real, versionado, autenticación por token, documentación automática, o sea consumido por un cliente externo/móvil — no para vistas internas simples del propio HTML del sitio.

2. Serializers:
   - Un `Serializer`/`ModelSerializer` por recurso, en `serializers.py` dentro de la app correspondiente (ej. `library/texts/serializers.py` si se expone `Codex`/`CodexPage` como API).
   - Declara explícitamente los campos expuestos (`fields = [...]`), nunca `fields = '__all__'` en un recurso con datos sensibles.
   - Toda validación de negocio (no solo de tipos) va en métodos `validate_<campo>` o `validate()` del serializer, no en la vista.
   - Traduce los mensajes de error de los serializers con `gettext_lazy` igual que en el resto del proyecto.

3. Vistas/ViewSets:
   - Usa `ModelViewSet` solo si el recurso necesita CRUD completo; si es de solo lectura, usa `ReadOnlyModelViewSet` o `generics.ListAPIView`/`RetrieveAPIView` para no exponer más de lo necesario.
   - Define siempre `permission_classes` explícito (nunca dejes el default global sin pensarlo) — ver que el proyecto ya distingue vistas públicas (biblioteca, diccionario) de vistas que requieren sesión (perfil de usuario).
   - Usa `select_related`/`prefetch_related` en el `get_queryset()` igual que ya lo hace `library/views.py` (ej. `Book.objects.select_related('catalog')`), para no introducir N+1 en la API.

4. Autenticación:
   - Si se necesita autenticación por token/JWT para clientes externos, decide explícitamente el esquema (`SessionAuthentication` para el propio frontend, `TokenAuthentication`/JWT solo si hay un consumidor externo real) y documenta la decisión — no actives todos los backends de autenticación "por si acaso".

5. Manejo de errores:
   - Usa las excepciones de DRF (`ValidationError`, `NotFound`, `PermissionDenied`) en vez de retornar `Response({'error': ...}, status=...)` a mano cuando exista la excepción equivalente — mantiene el formato de error consistente.
   - No expongas trazas de error (`str(exc)` completo) al cliente; loguea el detalle con `logger.exception` y responde un mensaje corto y genérico, igual que ya hace `django_dev_toolkit/convert_image.py` (loguea el detalle, lanza `RuntimeError` genérico hacia arriba).

6. Versionado y URLs:
   - Si se expone una API pública nueva, móntala bajo su propio prefijo (`/api/v1/...`) en `iauoe/urls.py`, con su propio `urls.py` por app (mismo patrón de namespacing que ya usan `library`, `blog`, `archeology`).

7. Documentación:
   - Toda vista/serializer de API debe tener un docstring corto que explique el recurso y los parámetros esperados (query params, body), ya que DRF genera la browsable API a partir de esos docstrings.

8. Rendimiento y seguridad:
   - Pagina siempre listados (`PageNumberPagination` o similar) — nunca devuelvas un queryset completo sin límite, especialmente en modelos con volumen alto (ej. `CodexPage`, `VerseWord`).
   - Sube archivos (imágenes, PDFs) a través de los validadores ya existentes en `django_dev_toolkit/validators.py`, nunca aceptes un `FileField` de la API sin pasar por esa validación.
