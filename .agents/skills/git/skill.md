1. Commits atómicos:
   - Un commit = un cambio lógico coherente (ej. "agregar señales de borrado de archivos de Codex" separado de "agregar columna de códices en la UI"), nunca mezclar features de módulos no relacionados (`library` + `blog` en el mismo commit sin razón).
   - El mensaje de commit describe el "qué" y el "por qué", no una lista de archivos tocados (eso ya lo muestra el diff).

2. Migraciones y commits:
   - Las migraciones de Django (`*/migrations/000X_*.py`) se commitean SIEMPRE junto con el cambio de modelo que las genera, en el mismo commit — nunca por separado ni "para después".
   - No edites a mano una migración ya commiteada y potencialmente aplicada; si algo estuvo mal, agrega una migración correctiva nueva.

3. Ramas:
   - Una rama por feature/fix, nombrada de forma descriptiva (`feature/codex-celery-progress`, `fix/codex-file-cleanup`), no ramas genéricas tipo `fix` o `cambios`.
   - Mantén las ramas de vida corta; si una rama vive semanas sin mergear, hay que sincronizarla seguido contra la rama principal para evitar conflictos grandes.

4. Archivos que nunca se commitean:
   - Sigue el `.gitignore` ya existente: `venv/`, `.git/`, `node_modules/`, `bibles/`, `*.xml` de datos, `*.sqlite3`, `media/`, `staticfiles/`, `celerybeat-schedule*`, `celerybeat.pid`.
   - Nunca commitees un `.env` con secretos reales; solo `.env.example` con claves sin valores sensibles.
   - No commitees archivos generados (imágenes de páginas de códex, PDFs subidos por usuarios) — esos son datos de `media/`, no código fuente.

5. Revisión de código:
   - Antes de abrir un PR, verifica que no queden `console.log`, comentarios de depuración, ni código comentado sin usar (regla #9 de `frontend_ui`, regla #3 de `users`).
   - Verifica que las nuevas cadenas de texto visible tengan su marcado de traducción (`_()`/`{% trans %}`) antes de pedir revisión — evita una segunda ronda solo por i18n faltante.
   - El PR debe indicar explícitamente: migraciones nuevas, variables de entorno nuevas, dependencias de sistema nuevas (ej. `poppler-utils`), y comandos a correr en despliegue (`migrate`, reiniciar worker de Celery) — mismo criterio ya usado en el prompt de la feature de Códex.

6. Resolución de conflictos:
   - Ante un conflicto en `migrations/`, nunca elijas "aceptar los dos" sin revisar manualmente: puede duplicar operaciones o dejar el grafo de dependencias de migraciones roto. Regenera con `makemigrations --merge` si es necesario y verifica el resultado antes de commitear.

7. Etiquetas y versiones:
   - Si el proyecto empieza a usar tags de versión, sigue SemVer (`vMAYOR.MENOR.PARCHE`) y documenta los cambios relevantes de cada tag en un `CHANGELOG.md` breve, no en la descripción del commit únicamente.
