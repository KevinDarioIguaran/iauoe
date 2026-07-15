1. Estructura por app (sigue el patrón ya usado en `library/texts/`, `users/`):
   - `models.py` — solo definición de modelos y sus `Meta`, sin lógica de negocio pesada.
   - `admin.py` — solo configuración del admin (`list_display`, `inlines`, `search_fields`).
   - `services.py` — lógica de negocio (crear, actualizar, orquestar) que no pertenece a una vista ni a un modelo.
   - `selectors.py` — consultas de lectura complejas reutilizables (evita repetir `select_related`/`prefetch_related` en cada vista).
   - `tasks.py` — tareas de Celery (ver skill de Testing/patrones ya usados en `users/tasks.py`).
   - `signals.py` — señales `pre_save`/`post_save`/`post_delete`, conectadas en `apps.py` → `ready()`, NUNCA importadas/conectadas directamente en `models.py`.

2. Modelos:
   - Todo campo visible para el usuario final DEBE tener `verbose_name` con `gettext_lazy` (`_()`), igual que en `library/texts/models.py` y `django_dev_toolkit/models.py`. No dejes modelos nuevos sin traducir.
   - Usa `help_text` en campos de formularios/admin cuando el propósito no sea obvio (ver `blog/models.py`: cada campo del `Article` tiene `help_text` en español).
   - Define siempre `Meta.verbose_name`, `verbose_name_plural` y `ordering` explícitos.
   - Para borrado en cascada de archivos (imágenes, PDFs), usa señales `post_delete` que borren el archivo físico del storage — Django NO lo hace automáticamente (ver ejemplo ya existente: `users/signals.py` → `delete_profile_image_on_user_delete`). Aplica el mismo patrón a cualquier modelo nuevo con `FileField`/`ImageField`.
   - Para reemplazo de un archivo (`FileField` que cambia en un `update`), usa `pre_save` comparando el valor anterior en BD antes de sobrescribir, y borra el archivo viejo tras guardar el nuevo.

3. Vistas:
   - Una vista = una responsabilidad (regla ya fijada en `.agents/skills/users/skill.md`: "que cada vista haga una sola cosa"). No mezcles, por ejemplo, actualizar perfil y cambiar contraseña en la misma vista.
   - Vistas que solo cambian datos del usuario autenticado (perfil, preferencias, borrado de cuenta) deben:
     - Requerir `login_required`.
     - Ser `POST`.
     - Recibir y responder JSON, no HTML (salvo la vista de perfil, que sí puede ser HTML — excepción explícita ya documentada en `.agents/skills/users/skill.md`).
   - Para contenido de solo lectura orientado a HTML (libros, capítulos, buscador, códices), sigue el patrón ya usado en `library/views.py`: función simple, obtiene datos vía `selectors`/queryset directo, arma el contexto, renderiza un template.
   - Usa siempre `get_object_or_404` en vez de `try/except DoesNotExist` manual cuando el resultado deba ser un 404 real.

4. Formularios:
   - Para modificar cualquier modelo, usa `django.forms.ModelForm` con su propio `save()` explícito, llamado solo si el formulario es válido (regla #7 y #8 de `.agents/rules/rules.md`).
   - Las plantillas de formularios van en `templates/partials/<app_name>/`, nombradas `_nombre_componente.html` (regla #4 de `.agents/skills/frontend_ui/skill.md`).
   - Usa los validadores de Django ya existentes antes de escribir uno nuevo (ej. validación de email, `django_dev_toolkit/validators.py` para imágenes) — regla #9 de `.agents/rules/rules.md`.

5. Rutas y URLs:
   - Usa siempre rutas relativas de Django (`{% url %}`, `reverse()`), nunca URLs hardcodeadas, excepto en JS que no pasa por el motor de templates de Django (regla #6 de `.agents/rules/rules.md`).
   - Cada app define su propio `app_name` en `urls.py` (ya es el patrón: `app_name = 'library'`, `app_name = 'archeology'`, etc.). No olvides este namespace al crear una app nueva.

6. Señales y tasks:
   - Antes de crear una signal nueva, revisa `django_dev_toolkit/signals.py` como referencia de estilo: `pre_save` guarda el estado anterior en `instance._original_state`, `post_save`/`post_delete` hacen el efecto secundario con try/except + logging, nunca dejan que un fallo de la signal rompa el guardado principal.
   - Cualquier proceso potencialmente lento (conversión de imágenes/PDFs, envío de correo) va a una task de Celery, nunca de forma síncrona dentro de la vista o el `save()` del modelo (ver `users/tasks.py send_activation_email` como referencia).

7. Admin:
   - No uses `TabularInline`/`StackedInline` para relaciones con cientos de registros (ej. páginas de un códex); en su lugar registra el modelo hijo aparte con su propio `ModelAdmin`, `list_filter` por el padre, y un link desde el padre ("Ver páginas (N)").
   - Todo método calculado del admin (`page_count`, badges de estado) debe tener `short_description`/`@admin.display(description=...)` en español.

8. Internacionalización:
   - Todo texto visible al usuario (labels, mensajes, títulos de botones) usa `{% trans %}`/`{% blocktrans %}` en templates y `gettext_lazy as _` en Python — es el estándar en absolutamente todo el proyecto (`blog`, `library`, `count`, `dictionaries`, etc.). No introduzcas strings sin traducir.

9. Migraciones:
   - Una migración por cambio lógico coherente (no mezcles cambios de varios modelos no relacionados en una sola migración salvo que Django los agrupe automáticamente).
   - Nombra los campos nuevos con el mismo estilo de alineación en columnas que ya usa el proyecto cuando el archivo lo amerite (ver alineación de `=` en `library/texts/models.py`, clase `Book`).
