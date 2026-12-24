# Tsardoms 1345: Campaign Expansion North

Submod para **Medieval II: Total War (`Tsardoms-3.0`)** en la campaña de 1345 (con `M2EX` y EOP).

Este repositorio utiliza el esquema de **overlay + scripts**: no incluye los ~12,4 GB del mod base, sino únicamente:

- `tools/` — Scripts de construcción, parcheo y sincronización (`sync_overlay.py`).
- `overlay/` — Espejo exacto de los archivos modificados y añadidos respecto a `mods/Tsardoms-3.0/`.
- `docs/` — Documentación y notas de traspaso (`HANDOFF_EXTENSION_NORTE_Y_UNIDADES.md`).
- `CHANGELOG.md` — Historial cronológico de cambios del submod.
- `.agents/skills/` — Skills operativas del repositorio (texturas/modelos de campaña y batalla, etc.).
- `AGENTS.md` — Guía operativa para agentes de IA que trabajen en este proyecto.

## Flujo de trabajo (sincronización con el juego)

Por defecto, `tools/sync_overlay.py` apunta a `D:\Games\Medieval II - Total War\mods\Tsardoms-3.0`. Podés cambiarlo con `--mod-root` o la variable de entorno `TSARDOMS_MOD_ROOT`.

```powershell
# Ver diferencias entre overlay/ y el juego instalado
python tools/sync_overlay.py status

# Exportar los cambios hechos en el juego hacia overlay/
python tools/sync_overlay.py export

# Agregar un archivo nuevo del juego al overlay/ y copiarlo
python tools/sync_overlay.py export --add "data/ruta/al/archivo.txt"

# Desplegar el overlay/ hacia el juego instalado
python tools/sync_overlay.py deploy
```

> Después de desplegar cambios en mapas o textos, recordar borrar `data/world/maps/base/map.rwm` y los `.strings.bin` afectados (o pasar `--clean-cache` en `deploy`).

## Requisitos

- Medieval II: Total War con **M2EX** (`Tsardoms.bat` / `FoC.bat`).
- Mod base `mods/Tsardoms-3.0` y `mods/Fall_of_Constantinople_2.0` (para scripts que importan recursos desde FoC).
- Python 3.x.
