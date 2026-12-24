# Handoff: Tsardoms 1345: Campaign Expansion North

**Última actualización:** 2026-12-24  
**Repositorio (overlay + scripts):** `D:\Games\tsardoms-1345-campaign-expansion-north`  
**GitHub (público):** https://github.com/FabioIgnacioNavarro/tsardoms-1345-campaign-expansion-north  
**Instalación del juego:** `D:\Games\Medieval II - Total War`  
**Mod base destino:** `mods/Tsardoms-3.0`  
**Lanzadores M2EX:** `Tsardoms.bat`, `FoC.bat`, `Teutonic.bat`

> Para el historial detallado de cambios por fecha y script, consultar [CHANGELOG.md](../CHANGELOG.md).

---

## 1. Objetivo del proyecto
Adaptar `mods/Tsardoms-3.0` (campaña de 1345) incorporando las regiones norteñas y orografía de `Fall_of_Constantinople_2.0` (FoC 2.0), regiones personalizadas (Palatinado y Frankfurt), personajes históricos de 1345, títulos EOP, biografías, retratos, estandartes, el roster de unidades y reclutamiento de FoC 2.0, y nuevas facciones aprovechando `M2EX` (>31 facciones).

---

## 2. Estado actual de las fases

| Fase | Estado | Resumen |
|---|---|---|
| **Fase 1** — Mapa norte, historia, títulos y arte | **Completada** | 13 regiones nuevas, Dniéper navegable, personajes 1345, retratos `69×96`, títulos EOP y estandartes (`tools/extend_tsardoms_north.py`). |
| **Fase 2A** — Unidades FoC 2.0 y reclutamiento | **Completada** | 38 unidades importadas (`tools/import_foc_units.py`), reglas de reclutamiento, `GOTHIC_ARMOR` y mercenarios (`tools/wire_foc_recruitment.py`). |
| **Landmarks y Borgoña** | **Completada** | Praga, Cracovia, Kiev, Cilli y evento `MARY_OF_BURGUNDY_RISING` (`tools/apply_landmarks_and_burgundy.py`). |
| **Fase 2B** — Facción #32: Polonia (`poland`) | **Completada (en pulido)** | Facción jugable #32 funcionando sobre `M2EX`, política de asentamientos, 4 edificios de Cracovia, unidades, `crown_king_of_poland`, logo limpio en 7 culturas, banner `symbols4.tga`, DDS `A8R8G8B8` y texturas 1345 (`pol_general_*_ts.tga`). |
| **Control de versiones y documentación** | **Completada** | Repo overlay + `tools/sync_overlay.py` + `AGENTS.md` + `CHANGELOG.md` + skill `.agents/skills/mtw2-textures-and-models/SKILL.md`. |

---

## 3. Flujo de trabajo para continuar
1. Antes de editar archivos en `mods/Tsardoms-3.0/`:
   ```powershell
   cd D:\Games\tsardoms-1345-campaign-expansion-north
   python tools/sync_overlay.py status
   ```
2. Tras editar o crear archivos en el juego:
   ```powershell
   python tools/sync_overlay.py export
   # Si hay archivos nuevos no registrados en overlay/:
   python tools/sync_overlay.py export --add "data/ruta/al/archivo"
   ```
3. Para desplegar en otra instalación limpia de `Tsardoms-3.0`:
   ```powershell
   python tools/sync_overlay.py deploy --clean-cache
   ```
4. **Texturas y modelos:** seguir siempre `.agents/skills/mtw2-textures-and-models/SKILL.md` (entregar siempre vista previa `.png` en el output).
5. **Diagnóstico:** si `Tsardoms.bat` falla, leer el final de `D:\Games\Medieval II - Total War\system.log.txt` buscando `[fatal]` o `[error]`.

---

## 4. Pendientes conocidos / Próximos pasos sugeridos
- Revisar y revertir visibilidad jugable temporal de `slave` en `descr_sm_factions.txt` cuando finalicen las pruebas.
- Continuar verificación en campaña/batalla de las texturas y modelos recientes de Polonia (especialmente `pol_northern_flag.texture` y `pol_northern_officer.texture`).
- Evaluar limpieza de las carpetas `_backup_*` históricas dentro de `mods/Tsardoms-3.0/` ahora que el estado actual está respaldado en GitHub.
- Actualizar `CHANGELOG.md` en cada nuevo commit funcional relevante.
