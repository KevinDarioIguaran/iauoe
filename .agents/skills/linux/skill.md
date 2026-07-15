1. Dependencias de sistema:
   - Cualquier funcionalidad que dependa de un binario del sistema (ej. `pdftoppm` de `poppler-utils`, usado en `library/management/commands/import_codex_pages.py`) debe documentar explícitamente el paquete requerido y el comando de instalación (`apt-get install -y poppler-utils`) en el mismo commit que lo usa, para que el entorno de producción/Docker lo incluya.
   - Antes de invocar un binario externo vía `subprocess`, verifica que exista y maneja el caso de que no esté instalado con un mensaje de error claro (`CommandError`/excepción propia), no un traceback críptico.

2. Procesos en segundo plano:
   - Todo trabajo pesado o de larga duración (conversión de PDFs, envío masivo de correos) va a un worker de Celery (`celery -A iauoe worker`), nunca a un proceso lanzado manualmente sin supervisión (`nohup`, `&` suelto) en producción.
   - Si se necesita un cronjob periódico, usa `CELERY_BEAT_SCHEDULE` (ya configurado en `iauoe/settings.py`, ver `cleanup-pending-users`) en vez de un `cron` del sistema operativo, para mantener la lógica versionada junto al código.

3. Permisos y archivos:
   - Los directorios de `MEDIA_ROOT`/`STATIC_ROOT` deben tener permisos de escritura solo para el usuario/grupo que corre la app (ej. `www-data` o el usuario del contenedor), nunca `777`.
   - Cualquier script que borre archivos (limpieza de storage, ver skill de `django`/señales de borrado) debe verificar que la ruta esté dentro de `MEDIA_ROOT` antes de borrar, para evitar borrar fuera del árbol esperado por un path mal construido.

4. Variables de entorno:
   - Todas las credenciales/config sensibles (`EMAIL_HOST_PASSWORD`, `CELERY_BROKER_URL`, futuras credenciales de Postgres) se leen con `os.getenv(...)` desde un archivo `.env` cargado con `python-dotenv` (ya es el patrón de `iauoe/settings.py`), nunca hardcodeadas ni committeadas.
   - Los defaults en `os.getenv("VAR", default)` deben ser seguros para desarrollo local pero nunca asumidos como válidos para producción (ej. `CELERY_BROKER_URL` con default `redis://localhost:6379/0` está bien en local, pero producción debe sobreescribirlo).

5. Logs:
   - Sigue la configuración de `LOGGING` ya definida en `iauoe/settings.py` (`LOGS_DIR`, formatters `structured`/`verbose`); cualquier logger nuevo (`logging.getLogger(__name__)`) hereda esa configuración, no crees handlers de archivo ad-hoc en un módulo suelto.
   - Rota logs con `logrotate` o el mecanismo del proveedor de hosting, nunca dejes que un archivo de log crezca sin límite en el servidor.

6. Automatización:
   - Los pasos repetibles de operación (backups de BD, limpieza de media huérfana, reprocesar códices fallidos) deben ser `management commands` de Django (`python manage.py <comando>`) documentados, no instrucciones manuales sueltas que solo alguien recuerda de memoria.
