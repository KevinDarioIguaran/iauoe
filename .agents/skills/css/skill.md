1. Tailwind CSS únicamente:
   - PROHIBIDO usar CSS puro/hojas de estilo propias salvo que se solicite explícitamente (regla #5 de `.agents/skills/frontend_ui/skill.md`). Usa siempre clases utilitarias de Tailwind.
   - Excepción aceptada ya presente en el repo: archivos vendorizados de terceros que el proyecto no controla (ej. `django_dev_toolkit/static/django_dev_toolkit/css/django_dev_toolkit/messages.css`, `library/pipelines/**/*.css` de los pipelines externos de datos) — esos no se tocan con Tailwind, son recursos externos congelados.

2. Paleta de colores del proyecto (biblioteca / temática "pergamino"):
   - Fondo principal claro: `#F5F1E8` (navbar, paneles).
   - Acento principal (marca): `#C65D3B`, hover `#B54D2B`.
   - Bordes suaves: `#E8E0D0`, `#D4C5B0`.
   - Texto secundario/muted: `#8B7355`, `#5C4A2A`.
   - Texto oscuro principal: `#2C3E50`, `#3D3530`.
   - Visor oscuro (códex): fondo `#1a1a1a`, paneles `#2a2a2a`, bordes `#444`/`#555`, texto `#ccc`/`#999`, página tipo papel `#f5f0e6`.
   - No introduzcas colores nuevos sin necesidad; reutiliza esta paleta para mantener coherencia visual entre módulos (biblioteca, diccionario, códex).

3. Botones (copia exacta de `.agents/skills/frontend_ui/skill.md`, sección 6, no la reinventes):
   - Acción principal: `flex flex-row justify-center items-center px-5 py-2 bg-[#C65D3B] text-white rounded-lg hover:bg-[#B54D2B] transition-colors text-sm font-medium gap-2`
   - Destructiva: `flex flex-row justify-center items-center px-5 py-2 border border-red-400 text-red-700 rounded-lg hover:bg-red-50 transition-colors text-sm font-medium gap-2`
   - Secundaria: `flex flex-row justify-center items-center px-5 py-2 border border-gray-300 text-gray-800 rounded-lg hover:bg-gray-100 transition-colors text-sm font-medium gap-2`
   - Ancho completo: agrega `w-full`.
   - Siempre con ícono de Font Awesome; si no existe el ícono exacto, usa uno genérico (`fa-solid fa-circle`) antes que dejar el botón sin ícono.

4. Inputs (igual, copia de `.agents/skills/frontend_ui/skill.md`, sección 7):
   - `px-4 py-3 border-2 border-[#E8E0D0] focus:border-[#C65D3B] focus:outline-none rounded-lg text-sm text-[#2C3E50] placeholder-[#8B7355] transition-colors`
   - Textareas agregan `resize-none` y `rows="4"` como base.
   - Ancho completo: `w-full`.

5. Contenedores:
   - Contenedor padre de una tarjeta/componente: `bg-white rounded-xl p-5` como base obligatoria (sección 5 de `frontend_ui`), ajustando `border`/`shadow` según el contexto visual (ver `templates/library/search.html`: `bg-white border border-[#E8E0D0] rounded-xl p-5 hover:border-[#C65D3B]/100 hover:shadow-sm transition-all`).

6. Responsive:
   - Mobile-first: clases base sin prefijo para mobile, `sm:`/`md:`/`lg:` para escalar hacia arriba (ver `_library_navbar.html`: `flex flex-col sm:flex-row`, y `templates/partials/library/_book_list.html`: `grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6`).
   - No fijes anchos en píxeles para layouts de contenido; usa `max-w-*` + `mx-auto` (patrón ya usado: `max-w-7xl mx-auto`, `max-w-4xl mx-auto`).

7. Transiciones y estados:
   - Toda interacción visual (hover, focus, toggle) debe llevar `transition-colors` o `transition-all` con una duración implícita de Tailwind (no definas duraciones custom salvo necesidad puntual, ver `duration-500`/`duration-300` ya usados en `codex_viewer.html` para las páginas).
   - Estados activos/inactivos de tabs o botones toggle se manejan intercambiando clases completas vía JS (ver `filterCatalog()` en `_library_navbar.html`), no con clases condicionales complejas en el template.

8. Iconografía:
   - Font Awesome (`fa-solid fa-*`) es el set de íconos estándar del proyecto; no mezcles con otra librería de íconos salvo un requerimiento explícito.
