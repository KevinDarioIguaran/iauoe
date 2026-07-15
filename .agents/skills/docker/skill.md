1. Estado actual:
   - El repositorio no incluye hoy un `Dockerfile`/`docker-compose.yml` en la raíz del proyecto Django (sí existe uno aislado en `library/pipelines/morphhb/Dockerfile`, para el pipeline de datos morfológicos del hebreo — ese es un contenedor independiente de utilidades de importación de datos, no de la app web). Si se pide dockerizar la app principal, créalo desde cero siguiendo estas reglas, sin asumir configuración previa.

2. Imagen de la app Django:
   - Usa multi-stage build: una etapa `builder` que instale dependencias de compilación (si `pyvips`/`Pillow` las requieren) y una etapa final `slim` que copie solo lo necesario, para mantener la imagen final ligera.
   - Instala explícitamente las dependencias de sistema que el código requiere en runtime:
     - `poppler-utils` (para `pdftoppm`, usado por la conversión de códices).
     - Librerías de `pyvips`/`libvips` (usadas por `django_dev_toolkit/convert_image.py`).
   - No corras la app como `root` dentro del contenedor; crea un usuario de aplicación dedicado.

3. Worker de Celery:
   - Define un servicio separado en `docker-compose.yml` para el worker (`celery -A iauoe worker -l info`) y, si aplica, otro para `celery beat` (dado que `CELERY_BEAT_SCHEDULE` ya está configurado en `iauoe/settings.py`).
   - El worker debe compartir la misma imagen/base que la app web (mismas dependencias de sistema: `poppler-utils`, etc.), para que las tasks (ej. `process_codex_pdf`) puedan ejecutar los mismos binarios.
   - Monta el mismo volumen de `MEDIA_ROOT` en la app y en el worker, para que las imágenes generadas por la task sean visibles para ambos.

4. Servicios de infraestructura:
   - Redis como servicio propio (`redis:alpine` o similar) para `CELERY_BROKER_URL`/`CELERY_RESULT_BACKEND`.
   - Si se migra a PostgreSQL (ver skill de `postgresql`), agrega el servicio `postgres` con un volumen nombrado persistente, nunca datos de BD dentro de la imagen.

5. Variables de entorno y secretos:
   - Usa un archivo `.env` (no versionado, con `.env.example` sí versionado como plantilla) referenciado por `env_file` en `docker-compose.yml`, reflejando exactamente las variables que `iauoe/settings.py` ya lee vía `os.getenv`.
   - Nunca incluyas secretos (`EMAIL_HOST_PASSWORD`, credenciales de BD) directamente en el `Dockerfile` ni en capas de la imagen.

6. Archivos estáticos y media:
   - En producción, `collectstatic` debe correr como parte del build o de un paso de despliegue explícito, sirviendo `STATIC_ROOT` con un servidor dedicado (Nginx/whitenoise), no con el `runserver` de Django.
   - `MEDIA_ROOT` debe vivir en un volumen persistente fuera del ciclo de vida del contenedor (los PDFs y páginas de códex no deben perderse al recrear el contenedor).

7. Buenas prácticas generales:
   - `.dockerignore` debe excluir `venv/`, `__pycache__/`, `.git/`, `media/` de desarrollo, `db.sqlite3` y logs (mismo criterio que ya usa el `.gitignore` del proyecto para `celerybeat-schedule*`).
   - Cada imagen debe ser reproducible: fija versiones exactas en `requirements.txt` (`==`), no rangos abiertos, para evitar builds distintos en el tiempo.
   - Expón healthchecks simples (`HEALTHCHECK` en el Dockerfile o `healthcheck` en compose) para la app web y para el worker, verificando que Celery pueda conectar al broker.
