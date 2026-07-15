1. Contexto del proyecto:
   - El frontend actual de este repo es Django + JavaScript vainilla servido por templates (no hay build step de TypeScript configurado hoy). Antes de introducir TypeScript en una parte del proyecto, confirma que vale la pena el costo de un paso de compilación/bundling nuevo para ese contexto puntual (ej. un widget aislado, un componente embebido complejo), en vez de imponerlo a todo el sitio.
   - Si se introduce TypeScript para una pieza concreta (ej. un componente de visor interactivo más avanzado), debe compilar a un `.js` plano que se sirva como estático igual que el resto (`static/js/...`), sin romper el patrón de un archivo JS = un dominio.

2. Tipado estricto:
   - Activa `strict: true` en el `tsconfig.json` de cualquier proyecto/paquete TypeScript nuevo. No uses `any` salvo en los límites con librerías sin tipos, y en ese caso encapsula el `any` en una función tipada que exponga un tipo seguro hacia el resto del código.
   - Define interfaces/types explícitos para cualquier payload JSON que venga del backend Django (ej. la respuesta de `codex_search_view`, o el `pages_json` del visor de códex), reflejando exactamente los campos que la vista Django realmente serializa.

3. Responsabilidad única (mismo principio que JavaScript):
   - Cada función/método hace una sola cosa. Prefiere funciones puras y pequeñas por sobre clases con muchos métodos no relacionados.
   - Nada de funciones anónimas sueltas en el código de negocio; usa funciones nombradas o arrow functions asignadas a una constante con nombre descriptivo (`const nextPage = (): void => {...}`).

4. Interoperabilidad con Django:
   - Todo dato que Django inyecta en el HTML (vía `{{ variable|safe }}` o `json_script`) debe parsearse con `JSON.parse` sobre un `<script type="application/json">` (usa el tag `json_script` de Django en vez de interpolar directamente en JS), nunca confiando en `str()` de Python como en el ejemplo antiguo de `pages_json` de `codex_viewer.html` (que debe migrarse a `json.dumps` real, ver skill de `django`/`security`).

5. Organización:
   - Un módulo TypeScript por dominio, igual que la regla de "un archivo JS = un dominio"; evita un único archivo monolítico de tipos globales para todo el sitio.
   - Exporta tipos/interfaces compartidos desde un archivo `types.ts` dedicado por feature, no los redefinas en cada archivo que los consume.

6. Build y despliegue:
   - Si agregas un paso de build (esbuild/tsc/vite), documenta el comando exacto en el README del proyecto y asegúrate de que el resultado final (`.js` compilado) quede en la misma carpeta `static/` que ya sirve `STATICFILES_DIRS` (`iauoe/settings.py`), para no romper `collectstatic`.

7. Errores y validación:
   - Modela los estados de error explícitamente en los tipos (ej. `type CodexStatus = 'pending' | 'processing' | 'done' | 'error'`, reflejando los `choices` reales del modelo `Codex` en Django) en vez de usar `string` genérico, para que el compilador detecte estados no manejados.
