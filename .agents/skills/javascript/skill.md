1. Principio de responsabilidad única (obligatorio, ya normado en `.agents/skills/frontend_ui/skill.md`):
   - Cada función DEBE hacer una sola cosa: enviar un formulario, abrir un modal, cerrar un modal, actualizar UI, calcular zoom, etc. Nunca un handler genérico con múltiples `if/else`/`switch` para casos distintos.
   - Ejemplo correcto ya en el repo: `templates/library/codex_viewer.html` separa `nextPage`, `prevPage`, `goToPage`, `onSliderChange`, `zoomIn`, `zoomOut`, `zoomReset` en funciones independientes en vez de un único `handleControl(action)`.

2. Nada de funciones anónimas (regla #12 de `.agents/rules/rules.md`):
   - Prohibido `onclick="() => {...}"` o `addEventListener('click', () => {...})` con lógica embebida.
   - Declara siempre funciones nombradas (`function nextPage() {...}` o `window.nextPage = function nextPage() {...}`) y referencia el nombre desde el HTML/listener.
   - Los listeners de eventos (`keydown`, `touchstart`) sí pueden usar `function(e) {...}` con nombre implícito de variable/callback si siguen el patrón ya usado en `codex_viewer.html`, pero cuando la lógica crece, extráela a una función nombrada aparte.

3. Reutilización antes que duplicación:
   - Antes de escribir una utilidad nueva, revisa si ya existe en la carpeta `base`/`static/js/` común del proyecto (regla #10 de `.agents/rules/rules.md`).
   - Está PROHIBIDO modificar las funciones JS que estén en la carpeta base (regla #11) — si necesitas una variante, crea una función nueva con otro nombre, no toques el archivo compartido.
   - El modal dinámico existente NUNCA se modifica (`openModal`/`closeModal` no se tocan); si necesitas otro comportamiento, crea un modal nuevo siguiendo responsabilidad única, no le agregues lógica condicional al dinámico.

4. Un archivo JS = un dominio:
   - Cada archivo `.js` se enfoca en un solo dominio/feature (ej. `static/js/dictionaries/codex.js` para el buscador de Strong's, un futuro `static/js/library/codex_viewer.js` para el visor de códex) — no mezcles lógica de dominios distintos en el mismo archivo.

5. Depuración:
   - No dejes `console.log`/`console.error`/`console.warn` en el código final salvo que se pida explícitamente (regla #3 de `frontend_ui`, y regla equivalente en `.agents/skills/users/skill.md`).
   - Los errores que sí deban registrarse en desarrollo van detrás de un flag o se eliminan antes de entregar.

6. Comunicación con el backend:
   - Las vistas de mutación de datos (crear/editar/borrar) devuelven JSON; consúmelas con `fetch` + `async/await`, verificando siempre `response.ok` antes de asumir éxito.
   - Envía el `X-CSRFToken` en cada `fetch` que mute datos (lee la cookie `csrftoken`, patrón estándar de Django), nunca omitas el CSRF pensando que "es solo JS".
   - Los mensajes de error/éxito de esas respuestas se muestran con los partials ya existentes en `templates/partials/messages/` (regla #12 de `frontend_ui`), no con `alert()` nativo del navegador.

7. Manipulación del DOM:
   - No construyas HTML complejo con concatenación de strings dentro de JS; si necesitas insertar un fragmento repetible (ej. `_codex_suggestion_item.html`), pide ese fragmento ya renderizado al backend o usa un `<template>` HTML como base y clónalo, en vez de `innerHTML` con markup embebido en el `.js`.
   - Cachea referencias a elementos del DOM que se usan repetidamente dentro de una misma función en vez de volver a llamar `document.getElementById` en cada línea (ver `updateView()` en `codex_viewer.html` como ejemplo ya correcto: obtiene todas las referencias al inicio de la función).

8. Compatibilidad y APIs del navegador:
   - Para APIs con soporte desigual entre navegadores (Fullscreen API, por ejemplo), escribe un pequeño helper que intente los métodos con prefijo (`webkitRequestFullscreen`, etc.) en vez de asumir soporte universal del método estándar.
   - Maneja siempre el caso de error de una promesa del navegador (`.catch(err => ...)`), nunca la dejes sin manejar.

9. Rendimiento:
   - Precarga recursos pesados (imágenes de la siguiente página) de forma anticipada pero sin bloquear la interacción, tal como ya hace `preloadImage()` en `codex_viewer.html`.
   - Evita recalcular/releer el DOM dentro de bucles; usa variables locales para tamaños/posiciones que no cambian durante la iteración.
