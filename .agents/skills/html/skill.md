1. Templates de Django, no HTML plano:
   - Todo HTML de este proyecto vive dentro del sistema de templates de Django (`{% extends %}`, `{% block %}`, `{% include %}`), nunca archivos `.html` sueltos servidos como estáticos para contenido dinámico.
   - Toda página completa extiende `base/base.html` y define `{% block title %}` y `{% block content %}` (ver `templates/library/codex_viewer.html`, `templates/library/index.html`, `templates/library/search.html` como referencia consistente).
   - Scripts específicos de una página van en `{% block extra_scripts %}` (ver `codex_viewer.html`), no sueltos fuera de bloques.

2. Componentes parciales:
   - Cualquier fragmento reutilizable (tarjeta, navbar, lista, item de sugerencia) va en `templates/partials/<app_name>/`, con el nombre `_nombre_componente.html` (regla #4 de `.agents/skills/frontend_ui/skill.md`). Ejemplos ya existentes: `templates/partials/library/_library_navbar.html`, `templates/partials/library/_book_list.html`, `templates/partials/dictionaries/_codex_suggestion_item.html`.
   - No incrustes HTML dentro de JavaScript (`innerHTML` con strings largos de markup); si necesitas HTML dinámico, tráelo desde un partial vía `{% include %}` o pídelo al backend ya renderizado.

3. Semántica y accesibilidad:
   - Usa etiquetas semánticas: `<header>`, `<footer>`, `<nav>`, `<main>`, `<article>`, `<section>` en vez de `<div>` genérico cuando el rol lo amerite (ver `codex_viewer.html`: `<header>`/`<footer>` correctos para el visor).
   - Todo botón de solo ícono debe llevar `title` descriptivo (ver los botones de zoom/navegación del visor de códex: `title="{% trans 'Acercar' %}"`).
   - Toda imagen de contenido debe llevar `alt` (usa `alt=""` explícito solo si es puramente decorativa).
   - Usa `<button type="button">` para acciones que no envían un formulario (ver `_library_navbar.html`: `id="books-toggle"` es `type="button"` porque está dentro de un `<form>` de búsqueda pero no debe enviarlo).

4. Internacionalización en templates:
   - Todo texto visible usa `{% trans %}` o `{% blocktrans %}` con `{% load i18n %}` al inicio del archivo — sin excepción, es 100% consistente en todo el repo.

5. Formularios:
   - Los formularios de modificación de datos usan los `ModelForm` de Django, renderizados en un partial dedicado dentro de `templates/partials/<app>/`, nunca un formulario HTML crudo construido a mano campo por campo si Django puede generarlo.
   - Todo formulario que muta datos debe incluir `{% csrf_token %}`.

6. Consistencia de markup con Tailwind:
   - No mezcles CSS inline (`style="..."`) salvo casos puntuales de valores calculados dinámicamente (ver `codex_viewer.html`: `style="max-height: calc(100vh - 80px);"` es aceptable porque es un valor de layout específico, no un reemplazo de clases utilitarias).
   - Sigue las clases de botones/inputs ya estandarizadas en `.agents/skills/frontend_ui/skill.md` (sección 6 y 7) en vez de inventar variantes nuevas.

7. IDs y hooks para JS:
   - Usa `id` únicos y descriptivos para elementos que el JS necesita manipular (`#viewer-container`, `#page-slider`, `#loading-overlay`, patrón ya usado en `codex_viewer.html`), y `data-*` attributes para pasar datos del backend al frontend, no atributos ad-hoc sin prefijo.
