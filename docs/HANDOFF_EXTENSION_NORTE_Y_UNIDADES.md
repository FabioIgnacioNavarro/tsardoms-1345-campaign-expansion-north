# Handoff: Extensión Norte de Tsardoms-3.0 (1345) + Importación de Unidades FoC 2.0

**Fecha:** 2026-12-21  
**Workspace:** `d:\Games\Medieval II - Total War`  
**Lanzadores M2EX en raíz:** `Tsardoms.bat`, `FoC.bat`, `Teutonic.bat`

---

## 1. Objetivo del proyecto
Adaptar `mods/Tsardoms-3.0` (campaña de 1345) para incorporar las regiones y la orografía norteña de `mods/Fall_of_Constantinople_2.0` (FoC 2.0), más regiones personalizadas (Palatinado y Frankfurt), personajes históricos de 1345, títulos EOP, biografías, retratos, escudos/banners, adaptación del roster de unidades desde FoC 2.0 y, posteriormente, una nueva facción de prueba aprovechando `M2EX`.

---

## 2. Fase 1 — Extensión del mapa, historia, títulos y arte (COMPLETADA Y PROBADA)
Todo el trabajo de la Fase 1 es idempotente y está automatizado en:
- **Script principal:** `tools/extend_tsardoms_north.py`
- **Respaldo previo a Fase 1:** `mods/Tsardoms-3.0/_backup_pre_north_extension/`

### Qué incluye `tools/extend_tsardoms_north.py`:
1. **Mapa y orografía (`data/world/maps/base/`):**
   - Extensión de 21 filas en `map_regions.tga` (`396x330`) y 42 filas en mapas de alta resolución (`793x661`), copiando el corredor del Dniéper navegable de FoC 2.0 (puertos de Kiev y Cherkasy) y `Oleski`.
   - 13 regiones nuevas: `Prague` y `Opava` asignadas a `bohemia` (Praga como capital), más 11 rebeldes (`Nurnberg`, `Krakow`, `Pilzno`→Sandomierz, `Lwow`, `Krzemieniec`→Volinia, `Kyiv`, `Urach`, `Cherkasy`, `Cremnicia`, `Heidelberg` como castillo en `(19, 311)` y `Frankfurt` como ciudad en `(27, 322)`).
   - Limpieza de bosques/colinas/montañas bajas en `map_ground_types.tga` alrededor de `Frankfurt (27, 322)` (radio 3) y `Wurzburg (39, 323)` (radio 2).
   - Borrado automático de `map.rwm` y archivos `.strings.bin` modificados al ejecutarse.
2. **Personajes, biografías, retratos y modelos (`descr_strat.txt`, `export_vnvs.txt`, `descr_character.txt`, `descr_model_strat.txt`):**
   - Personajes históricos de 1345: `Jan_Jindrich` en Praga, `Petr z_Rozmberka` en Opava, `Zdenek_1` en Brunn, `Johann_II von_Hohenzollern` en Núremberg, `Albrecht von_Hohenzollern` en Ansbach, `Friedrich_IX von_Hohenzollern` en Hohenzollern (`22, 288`), `Spycimir Leliwita` en Cracovia (`Bohemian Bodyguard`), `Fyodor Gediminovich` en Kiev (`Boieri Bodyguards`), `Rudolf_II Wittelsbach` en Heidelberg, `Ruprecht_I Wittelsbach` en Worms (`19, 317`), `Rudolf von_Praunheim` en Frankfurt.
   - Biografías sin título/salto inicial en `export_vnvs.txt` y rasgos `Biography_*` en `export_descr_character_traits.txt`.
   - Retratos `69x96` sobre fondo marrón oscuro en `data/ui/custom_portraits/Johann_II_Hohenzollern/` y `Rudolf_II_Wittelsbach/`.
   - Modelo de campaña estilo 1345 para Hohenzollern (`wur_general_3_noble_5_Hohenzolern`, basado en `hun_general_2_general.cas` + `wur_general_3_noble_5_Hohenzolern_ts.tga`, `Effect Level 6` en `House_Wurttemberg_5_von_Hohenzollern_t`), asignado en el hueco 6 de `bavaria`, `austria`, `switzerland`, `croatia`, `milan`, `venice`, `genoa` y `florence` en `descr_character.txt` (sin sobrescribir `bohemia`=`jan_zizka` ni `hungary`=`Hunyadi`).
3. **Fuertes, brujas y guarniciones:**
   - Fuertes alemanes/húngaros/polacos de FoC + `Worms (19, 317)` + `Frankenstein (26, 315)` + `Schaffhausen` deduplicado a `(19, 278)`.
   - Brujas de renombrado en `campaign_script.txt` (incluyendo `Harburg` movida a `(53, 296) -> (52, 296)` para evitar el río).
   - Guarniciones de 2–5 unidades en 14 fuertes rebeldes vacíos alemanes, húngaros y polacos, y `Austrian Bodyguard` / `Bohemian Bodyguard` / `Boieri Bodyguards` / `Kul Horse Archers Bodyguards` para generales rebeldes.
   - `Nurnberg`: torre bajada de `cannon_towers` a `ballista_towers`.
   - `Konstanz`, `Chur` y `Trient`: títulos asignados a `Ulrich von_Konstanz`, `Ulrich von_Lenzburg` y `Nikolaus von_Brunn`.
4. **Títulos, EOP, UI y textos:**
   - Títulos de FoC con descripciones completas en español desde `Fall_of_Constantinople_2.0_ESPAOL_addon_more_upkeep_in_forts`, más `count_palatine_of_rhine`, `prince_elector_palatine` y `reichsschultheiss_of_frankfurt` con iconos en pergamino (`41x41`, `50x50`, `64x64`).
   - Diccionario `ancmap2.lua` (UTF-8) y `titlesList.lua`.
   - Estandartes rebeldes en `data/banners/symbols27.tga` (Palatinado, Frankfurt, Burgraviato de Núremberg, Condado de Zollern) y `Banners.lua`.
   - Universidades construibles `charles_university` y `jagiellonian_university` (excluidas del inicio de 1345).
   - Corrección de líneas partidas y traducciones al español en `data/text/export_units.txt` y `data/text/historic_events.txt` (respaldos `.bak_pre_orphanfix`).
   - Reducción de alcance de `Burg Crossbowmen` (`160 -> 120` en `export_descr_unit.txt`) y copia de tarjetas `unit_info`/`units` faltantes para `slave`.
   - `slave` habilitada temporalmente como facción jugable en `descr_sm_factions.txt` para pruebas.

---

## 3. Fase 2A — Importación de unidades desde FoC 2.0 (BLOQUEADO AL ARRANCAR)
Se creó un segundo script independiente para importar unidades de FoC 2.0:
- **Script:** `tools/import_foc_units.py`
- **Respaldo previo a Fase 2A:** `mods/Tsardoms-3.0/_backup_pre_unit_import/` (contiene los originales limpios de Fase 1 de `export_descr_unit.txt`, `descr_mount.txt`, `descr_projectile.txt`, `unit_models/battle_models.modeldb` y `text/export_units.txt`).

### Estado actual al momento de parar
El juego **no arranca** con `Tsardoms.bat`. En `system.log.txt` (21/12/2026 17:39:29) aparece:
```
17:39:29.509 [core.assert] [fatal] ERROR: src\game\display\game_gfx.cpp(961)
17:39:29.621 [script.err] [error] Script Error in data/export_descr_unit.txt(20843)
17:39:29.621 [core.assert] [fatal] ERROR: src\game\unit_db.cpp(387)
17:39:29.621 [core.assert] [error] DATA: src\game\data\DataErrors.cpp(53)
export_descr_unit.txt: 1 problem(s) - 1 fatal, 0 error, 0 warning
17:39:29.621 [data.invalid] [error] DATABASE_TABLE error found : error reading record from file data/export_descr_unit.txt.
```

### Diagnóstico observado hasta ahora
- La línea `20843` de `export_descr_unit.txt` corresponde a `type Rus Long Spearmen` (en la ejecución actual con 18 unidades polacas/lituanas/rutenas importadas, `551` unidades en total).
- Antes, con 38 unidades (`571` total) falló en `Welsche Garde` (`21857`), con 33 (`566`) en `Szekely Lancers` (`21825`) y con 32 (`565`) en `Saxon Gunners` (`21789`).
- **Patrón clave:** en todos los intentos tras editar `battle_models.modeldb`, **siempre aparece primero `src\game\display\game_gfx.cpp(961)`** antes de que `unit_db.cpp(387)` falle en `export_descr_unit.txt`.
- Se verificó que `rus_long_spearmen`, `rus_long_spearmen_ug1`, `rus_banner` y `rus_flag` están en `battle_models.modeldb`, que sus `.mesh`, `.texture` y `.spr` existen en `data/`, y que `spear_bonus_6`, `long_pike` y `start_phalanxing` existen en el `export_descr_unit.txt` original de Tsardoms.
- Sin embargo, `battle_models.modeldb` original (`_backup_pre_unit_import/data/unit_models/battle_models.modeldb`) tenía `942` en la cabecera pero `943` coincidencias con el regex de nivel superior, y al añadir bloques desde `Fall_of_Constantinople_2.0/data/unit_models/battle_models.modeldb` se dispara `game_gfx.cpp(961)`.

### Cómo debe retomar el siguiente agente
1. **Confirmar línea base:** restaurar temporalmente los 5 archivos de `mods/Tsardoms-3.0/_backup_pre_unit_import/data/` sobre `mods/Tsardoms-3.0/data/` y verificar que el juego vuelve a arrancar limpio (sin `game_gfx.cpp(961)`).
2. **Aislar `battle_models.modeldb` vs `export_descr_unit.txt`:**
   - Probar añadiendo **1 sola unidad** de FoC que ya use un modelo existente en Tsardoms (sin tocar `battle_models.modeldb`) para confirmar si `export_descr_unit.txt` acepta unidades nuevas sin límite en `533`.
   - Revisar la estructura exacta del encabezado y pie de `battle_models.modeldb` (por qué `bk_bm` tenía `942` en cabecera vs `943` bloques, si `5 blank ...` cuenta o no en el índice, o si algún bloque añadido de FoC referencia un esqueleto/animación que no existe en `Tsardoms-3.0/data/animations/`).
3. **Una vez arranque con las unidades importadas:**
   - Vincular las nuevas unidades en `export_descr_buildings.txt` (manteniendo condiciones de época/eventos de FoC como `HANDGUN 1` para las de pólvora).

---

## 4. Fase 2B — Pendiente
- Crear una **nueva facción de prueba** para verificar si esta compilación de `M2EX` tolera más de 31 facciones en `descr_sm_factions.txt` (actualmente `Tsardoms-3.0` tiene 31 exactas).
- Cuando terminen las pruebas, recordar revertir la visibilidad jugable de `slave` en `descr_sm_factions.txt` si ya no se necesita.
