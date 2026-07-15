1. Sangría y estilo:
   - SIEMPRE 4 espacios de indentación, sin excepciones (igual que el resto del proyecto).
   - Sigue PEP 8: nombres de variables y funciones en `snake_case`, clases en `PascalCase`, constantes en `MAYUSCULAS`.
   - Nunca uses `import *` (ejemplo existente a evitar: `library/texts/admin.py` usa `from library.texts.models import *`; en código nuevo importa explícitamente cada nombre).

2. Funciones con una sola responsabilidad:
   - Cada función DEBE hacer una sola cosa (mismo principio que `.agents/rules/rules.md` #5).
   - Si una función empieza a tener varias ramas `if/elif` para casos distintos, sepárala en funciones independientes o usa un patrón de despacho (dict de estrategias), no un único método gigante.
   - Ejemplo de referencia ya en el repo: `django_dev_toolkit/convert_image.py` (`convert_image_to_webp`) hace una sola cosa: convertir una imagen ya validada a WebP.

3. Comentarios:
   - No escribas comentarios obvios (regla #1 global).
   - Un docstring SÍ es aceptable y deseable cuando la función no es evidente a simple vista (ver `convert_image_to_webp` o `validate_images` en `django_dev_toolkit/validators.py` como modelo de docstring: explica qué hace, pasos numerados, y qué lanza si falla).
   - Usa docstrings en triple comilla para funciones públicas reutilizables (servicios, utilidades, tasks de Celery); evítalos en funciones triviales de una línea.

4. Manejo de errores:
   - Nunca dejes un `except Exception: pass` silencioso salvo que sea intencional y esté comentado por qué es seguro ignorar el error (ver `users/signals.py`: `delete_profile_image_on_user_delete` captura `OSError` específicamente, no `Exception` genérico).
   - Prefiere capturar excepciones específicas (`OSError`, `ValidationError`, `Codex.DoesNotExist`) en vez de `Exception` a secas, salvo en el borde externo de una task de Celery donde sí se necesita capturar todo para reintentar (ver `users/tasks.py`).
   - Si una función puede fallar de forma esperada (archivo corrupto, red caída, etc.), usa `logger.error(...)` o `logger.exception(...)` antes de relanzar o convertir en `ValidationError`/`RuntimeError`.

5. Validación de entradas:
   - Toda función que reciba un archivo, un formulario o datos externos debe validarlos antes de procesarlos (ver `django_dev_toolkit/validators.py` como el lugar centralizado de validaciones de imágenes — reutilízalo, no dupliques su lógica).
   - No asumas que un campo opcional (`blank=True`, `null=True`) tiene valor: verifica con `if campo:` antes de operar sobre él.

6. Tipado y claridad:
   - Usa type hints en funciones nuevas de utilidades/servicios/tasks cuando el tipo no sea obvio (ej. `def process_codex_pdf(self, codex_id: int, dpi: int = 200, fmt: str = 'png') -> dict:`).
   - Prefiere nombres descriptivos completos (`processed_pages`, no `pp`).

7. Organización:
   - Lógica de negocio reutilizable va en módulos dedicados (`services.py`, `selectors.py`, `tasks.py`, `validators.py`), nunca directamente en `views.py` si ya existe la carpeta/archivo correspondiente en esa app (ver `library/texts/services.py` y `library/texts/selectors.py`, hoy vacíos pero ya reservados para esa separación).
   - Nada de lógica de acceso a base de datos compleja dentro de templates o de `admin.py`; los métodos de admin (`page_count`, etc.) deben ser de una sola línea/consulta simple.

8. Dependencias y entorno:
   - Antes de agregar una librería nueva, revisa si el proyecto ya resuelve ese problema (ej. no agregues otra librería de imágenes: ya están `Pillow` y `pyvips` vía `django_dev_toolkit`).
   - Cualquier dependencia de sistema nueva (como `poppler-utils` para `pdftoppm`) debe documentarse en el mismo commit/PR que la usa.
