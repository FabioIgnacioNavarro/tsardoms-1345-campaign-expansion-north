# AGENTS.md — Tsardoms 1345: Campaign Expansion North

Guía operativa para agentes de IA que modifiquen o depuren este submod.

## 1. Arquitectura y rutas

- **Repositorio (overlay + scripts):** `D:\Games\tsardoms-1345-campaign-expansion-north`
- **Instalación viva del juego:** `D:\Games\Medieval II - Total War`
- **Mod base destino:** `D:\Games\Medieval II - Total War\mods\Tsardoms-3.0`
- **Mod fuente de referencia:** `D:\Games\Medieval II - Total War\mods\Fall_of_Constantinople_2.0`
- **Lanzadores M2EX:** `Tsardoms.bat`, `FoC.bat`, `Teutonic.bat` (en la raíz del juego)
- **Logs de error:** `D:\Games\Medieval II - Total War\system.log.txt`

> Este repositorio **no** contiene los ~12,4 GB de `mods/Tsardoms-3.0/data/`. Solo guarda `tools/`, `docs/` y `overlay/` (espejo de los archivos modificados o nuevos del submod).

## 2. Flujo obligatorio de Git y sincronización

1. **Antes de editar:** revisar `git status` y `python tools/sync_overlay.py status` para confirmar que `overlay/` y el juego están sincronizados.
2. **Al modificar archivos en el juego:**
   - Si el cambio se hace en `mods/Tsardoms-3.0/`, ejecutar `python tools/sync_overlay.py export`.
   - Si se añade un archivo **nuevo** que todavía no existe en `overlay/`, registrarlo explícitamente con `python tools/sync_overlay.py export --add "data/..."`.
3. **Al desplegar cambios desde el repo al juego:** ejecutar `python tools/sync_overlay.py deploy` (usar `--clean-cache` si se tocaron mapas o `data/text/*.txt`).
4. **Nunca commitear:**
   - `*.rwm`, `*.strings.bin`, `*.bak*`, `*.dmp`, `*.lnt`, `__pycache__/`, `saves/`, `logs/`, `reports/`.
   - Archivos de estado en tiempo de ejecución de EOP (`eopScriptsenacted_decisions.lua`, `eopScriptsexpandedDiplomacyList.lua`).
   - Carpetas `_backup_*/` ni archivos base sin modificar de `Tsardoms-3.0`.
5. **Commits pequeños y reversibles:** hacer un commit por cambio funcional probado (mapa, facción, unidades, texturas, UI), evitando acumular nuevas carpetas `_backup_*` en `mods/Tsardoms-3.0/`.

## 3. Reglas técnicas de Medieval II / M2EX / EOP

- **Caché de mapa y textos:** tras editar `data/world/maps/base/map_*.tga` o `descr_regions.txt`, borrar `data/world/maps/base/map.rwm`. Tras editar `data/text/*.txt`, borrar el `.strings.bin` correspondiente.
- **Codificación de archivos:**
  - `data/text/*.txt` de Medieval II suelen requerir UTF-16 LE con BOM o CRLF según el archivo original; **preservar siempre la codificación y los saltos de línea existentes** antes de sobrescribir.
  - Scripts Lua en `eopData/eopScripts/` (como `ancmap2.lua`) van en UTF-8.
- **Respaldo de diagnósticos:** antes de asumir que un crash es por un script nuevo, revisar `D:\Games\Medieval II - Total War\system.log.txt` desde el final buscando `[fatal]` o `[error]`.
- **Archivos sensibles / `battle_models.modeldb`:** validar conteo de cabecera, referencias a skeletons/animaciones en `data/animations/`, y texturas/meshes existentes.
- **Reutilizar scripts idempotentes:** revisar `tools/` antes de crear un script nuevo (`extend_tsardoms_north.py`, `import_foc_units.py`, `wire_foc_recruitment.py`, `add_poland_faction.py`, etc.).

## 4. Documentación de contexto

- Leer `docs/HANDOFF_EXTENSION_NORTE_Y_UNIDADES.md` para conocer el estado histórico de la Fase 1 (extensión del mapa al norte, personajes 1345, títulos, estandartes) y la Fase 2 (importación de unidades FoC 2.0 y facciones con M2EX).
- Para manipular texturas, retratos, banners o modelos de campaña y batalla, leer y seguir siempre la skill `.agents/skills/mtw2-textures-and-models/SKILL.md` (incluye la obligación de mostrar una vista previa `.png` en la respuesta).

## 5. Convenciones de respuesta y validación

- Si se modifica un archivo de datos del juego, verificar sintaxis/referencias y confirmar con el usuario cuando se requiera probar el arranque con `Tsardoms.bat`.
- No modificar archivos fuera de `mods/Tsardoms-3.0/` ni tocar `Fall_of_Constantinople_2.0` (solo lectura).
- No ejecutar `git push` ni crear cambios destructivos (`git reset --hard`, borrar archivos del juego) sin confirmación explícita del usuario.
