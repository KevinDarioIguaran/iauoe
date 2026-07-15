1. Ubicación y estructura:
   - Cada app tiene su `tests.py` (patrón ya presente aunque vacío en `archeology/tests.py`, `blog/tests.py`, `count/tests.py`, etc.) o un paquete `tests/` si crece demasiado para un solo archivo. Escribe los tests en la app cuyo comportamiento cubren, no en un módulo central genérico.
   - Usa `django.test.TestCase` para tests que tocan la base de datos (usa transacciones que se revierten automáticamente entre tests).

2. Qué cubrir siempre:
   - Reglas de negocio en `services.py`/`selectors.py`: casos normales, casos límite (querysets vacíos, valores `None`/`blank`) y casos de error esperado.
   - Señales con efectos secundarios (borrado de archivos, disparo de tasks): verifica que el efecto ocurra exactamente una vez y no se duplique ni se omita.
   - Vistas JSON: status code correcto, forma exacta del payload de respuesta, y que requieran autenticación/método HTTP cuando corresponda (`login_required`, `@require_POST`).
   - Validadores (`django_dev_toolkit/validators.py`): casos de archivo inválido, extensión no permitida, tamaño excedido, extensión que no coincide con el formato real — cada `ValidationError` posible debe tener su propio test.

3. Tasks de Celery:
   - En tests, ejecuta las tasks de forma síncrona con `CELERY_TASK_ALWAYS_EAGER=True` (vía `@override_settings`) o llamando directamente a la función subyacente, nunca dependas de un broker/worker real corriendo durante la suite de tests.
   - Verifica tanto el camino feliz (task completa, actualiza `status=done`, crea los registros esperados) como el camino de fallo (task captura la excepción, marca `status=error`, no dependas de reintentos reales en el test — mockea `self.retry` si hace falta).

4. Mocking y aislamiento:
   - Mockea llamadas a sistemas externos (descarga de un PDF por URL, ejecución de `pdftoppm`/`subprocess`, envío real de correo) — los tests no deben depender de red ni de binarios del sistema para pasar de forma determinística en CI.
   - Usa `unittest.mock.patch` apuntando exactamente al símbolo importado en el módulo bajo test (no al módulo original), para evitar mocks que no se apliquen.

5. Datos de prueba:
   - Usa fixtures mínimas construidas en el propio test (`Model.objects.create(...)`) en vez de fixtures JSON gigantes difíciles de mantener, salvo para datos de referencia realmente estáticos (ej. catálogo de libros bíblicos).
   - Genera archivos de prueba (imágenes, PDFs) con `django.core.files.uploadedfile.SimpleUploadedFile`, usando bytes mínimos válidos (ej. un PNG de 1x1 real) en vez de bytes arbitrarios que no representen un archivo válido.

6. Assertions claras:
   - Un `assert`/`self.assertX` por comportamiento verificado, con mensajes descriptivos cuando el fallo no sea autoexplicativo.
   - Prefiere `self.assertEqual(expected, actual)` en ese orden consistente, y `self.assertRaises(ValidationError)` como context manager en vez de try/except manual dentro del test.

7. Cobertura de regresión:
   - Todo bug corregido (ej. archivos huérfanos al borrar un `Codex`) debe llevar un test que reproduzca el bug original y falle sin el fix, para evitar que reaparezca en el futuro.

8. Rendimiento de la suite:
   - Evita tests que dependan de `time.sleep` para esperar un efecto asíncrono; usa `CELERY_TASK_ALWAYS_EAGER` o llama la función directamente para que el test sea determinístico e instantáneo.
