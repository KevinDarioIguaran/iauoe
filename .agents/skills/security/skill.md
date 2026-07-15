1. Validación de archivos subidos (ya hay un estándar en el proyecto, reutilízalo siempre):
   - Toda imagen subida por un usuario pasa por `django_dev_toolkit/validators.py` (`validate_images`): valida extensión, tamaño, que el archivo no esté corrupto, que el formato real coincida con la extensión (previene archivos disfrazados), y dimensiones máximas. No aceptes un `ImageField`/`FileField` de imagen sin este validador.
   - Toda imagen se re-procesa con `django_dev_toolkit/convert_image.py` (`convert_image_to_webp`) antes de guardarse definitivamente: esto elimina metadata EXIF y cualquier payload oculto, y normaliza el formato final — regla #4 de `.agents/rules/rules.md` ("siempre convierte las imágenes... a webp con calidad de 80").
   - `SVG` está explícitamente prohibido como extensión de imagen de usuario (`django_dev_toolkit/validators.py` lanza `ValueError` si se intenta habilitar) por riesgo de XSS embebido en el propio SVG — no lo reactives sin una razón de peso y sanitización adicional.
   - Para archivos no-imagen (PDFs de códices), valida al menos: extensión esperada, tamaño máximo, y que el contenido real sea un PDF válido (no solo confiar en la extensión) antes de encolar el procesamiento.

2. Inyección y datos hacia el frontend:
   - Nunca serialices estructuras Python hacia JS con `str()`/`repr()` de una tupla/lista (patrón riesgoso ya presente en `library/views.py codex_viewer`: `pages_json = str(pages)`); usa siempre `json.dumps(...)` + `mark_safe`, o mejor, el tag `{{ valor|json_script:"id" }}` de Django, que además escapa correctamente para HTML.
   - Todo dato mostrado en un template que provenga de un usuario (búsquedas, títulos) se escapa automáticamente por el motor de templates de Django — no marques nada como `|safe` a menos que estés 100% seguro de que no contiene HTML/JS controlado por el usuario.

3. CSRF y autenticación:
   - Toda vista de mutación de datos (`POST`) debe estar protegida por el middleware CSRF de Django (ya activo en `MIDDLEWARE`); cualquier `fetch` desde JS debe enviar el token CSRF, nunca deshabilitar la protección con `csrf_exempt` salvo un caso de integración externa justificado y documentado.
   - Vistas que exponen o modifican datos del propio usuario requieren `login_required` (patrón ya fijado en `.agents/skills/users/skill.md`), y deben verificar que el objeto pertenece al usuario autenticado antes de operar sobre él (evita IDOR: que un usuario borre/edite datos de otro solo cambiando un `id` en la URL).

4. Manejo de errores sin fuga de información:
   - No devuelvas trazas de excepción completas (`str(exc)` crudo) en respuestas al cliente; loguea el detalle completo con `logger.exception`/`logger.error` (patrón ya usado en `convert_image_to_webp`, `import_codex_pages.py`) y responde un mensaje genérico y corto.
   - `DEBUG = False` en producción siempre (verificar que no dependa de un default inseguro en `settings.py`).

5. Archivos y storage:
   - Al borrar registros con archivos asociados (`FileField`/`ImageField`), borra también el archivo físico vía señales `post_delete` (ver skill de `django`) — dejar archivos huérfanos no solo desperdicia espacio, también puede filtrar contenido que debería considerarse eliminado.
   - Nunca construyas una ruta de archivo a partir de un `page_number`/`id`/nombre provisto por el usuario sin sanitizar; usa siempre los mecanismos de `upload_to` de Django (que ya generan nombres seguros) en vez de concatenar strings manualmente hacia el filesystem.

6. Configuración sensible:
   - Todas las credenciales (`EMAIL_HOST_PASSWORD`, tokens, futuras claves de Postgres/Redis) viven solo en variables de entorno, nunca en el código ni en el repo (`.env` no versionado, `.env.example` sí).
   - Revisa `ALLOWED_HOSTS`/`CSRF_TRUSTED_ORIGINS` antes de cada despliegue: no dejes entradas de túneles temporales de desarrollo (ej. `trycloudflare.com`) en la configuración de producción real.

7. Dependencias:
   - Mantén las dependencias de Python fijadas a versiones concretas y actualízalas deliberadamente revisando el changelog de seguridad, en especial librerías que procesan archivos no confiables (`Pillow`, `pyvips`, procesamiento de PDF).

8. Principio de mínimo privilegio:
   - Las tasks de Celery y comandos de management que operan sobre archivos deben correr con el usuario de sistema menos privilegiado posible, y solo deben tener acceso de escritura al árbol de `MEDIA_ROOT`, no al resto del sistema de archivos.
