---
name: mtw2-textures-and-models
description: Cómo inspeccionar, editar, crear y validar texturas y modelos de unidades y personajes de campaña y batalla en Medieval II: Total War / Tsardoms 1345: Campaign Expansion North (.tga, .dds, .texture, .mesh, .cas, .spr, battle_models.modeldb, descr_model_strat.txt, descr_character.txt, retratos y banners). Obliga a generar y mostrar siempre una vista previa en PNG en el output.
---

# Texturas y Modelos — Campaña y Batalla (Tsardoms 1345)

Usar esta skill siempre que la tarea involucre crear, editar, recolorear, importar o depurar texturas, retratos, estandartes, iconos de UI o modelos 3D de **personajes de campaña** o **unidades de batalla** en `mods/Tsardoms-3.0/`.

## Regla obligatoria de salida visual (PNG)

**Siempre** que manipules, crees, recolorees, repares o inspecciones una textura, banner, retrato, atlas de UI o textura de unidad/personaje:

1. **Generá un archivo `.png` de vista previa** del resultado final (y, si corresponde, un comparativo *antes vs después* o zoom de la zona modificada) en el directorio de scratch/artefactos del agente o en `previews/` (ignorado por Git).
2. **Mostrá ese `.png` en tu output** (embebido en la respuesta/artefacto o con su ruta absoluta enlazada si el entorno no renderiza inline) para que el usuario pueda analizarlo visualmente antes de dar por terminado el cambio.
3. No consideres finalizada ninguna tarea visual sin haber entregado el `.png` correspondiente.

---

## 1. Personajes y modelos de campaña (strat map)

### Archivos clave
- `data/descr_character.txt` — Asigna los modelos de campaña a cada facción (por nivel/hueco, p. ej. `Effect Level 6` para casas nobles como `House_Wurttemberg_5_von_Hohenzollern_t`; no sobrescribir huecos ocupados por personajes históricos clave como `jan_zizka` o `Hunyadi`).
- `data/descr_model_strat.txt` — Declara el modelo `.cas` y la textura `.tga` por facción (`texture <faccion>, models_strat/agents/.../*.tga`).
- `data/models_strat/agents/<faccion>/textures/*.tga` — Texturas de líderes, herederos y nobles.
- `data/models_strat/symbols/*.cas` y `data/models_strat/symbols/textures/#banner_symbol_<faccion>.dds` — Símbolos 3D sobre el mapa.
- `data/banners/symbols*.tga` y `eopData/eopScripts/Rebel_Factions/Banners.lua` — Estandartes en campaña (atlas `128×128` dividido en 4 cuadrantes de `64×64`; modificar solo el cuadrante asignado al `standard_index` para no pisar otras facciones).
- `data/ui/custom_portraits/<Nombre>/` — Retratos personalizados (`portrait_young.tga`, `portrait_old.tga`, `portrait_dead.tga`) en **`69×96`**.
- `data/ui/<cultura>/interface/stratpage_02.tga` — Atlas de UI de campaña (si se actualiza un escudo de facción, replicarlo en las 7 culturas: `eastern_european`, `greek`, `mediterranean`, `middle_eastern`, `northern_european`, `slavic`, `southern_european`).

### Convenciones de formato
- **Texturas de agentes (`models_strat/agents/...`):** **`512×512` RGBA TGA sin comprimir** (formato nativo de `Tsardoms-3.0`, ej. `wur_general_3_noble_5_Hohenzolern_ts.tga`).
- **Atlas de banners y UI (`symbols*.tga`, `stratpage_02.tga`):** RGBA TGA con compresión `tga_rle`, preservando el canal alfa exacto y anti-aliasing en bordes circulares.
- **Símbolos `.dds` (`#banner_symbol_*.dds`):**
  - Validar siempre la cabecera mágica `b'DDS '` (un archivo corrupto causa siluetas negras en campaña).
  - Usar potencia de dos (p. ej. `128×128`), formato limpio **`A8R8G8B8` (BGRA8888) con cadena completa de mipmaps** (8 niveles para `128×128`).
  - Usar **minúsculas** en `.cas` tanto en disco como en `descr_sm_factions.txt` (en Windows renombrar vía archivo temporal si solo cambia mayúscula/minúscula).
- **Residencia/edificios de campaña (`models_strat/residences/.../*.tga.dds`):** comprobar que la cabecera empiece por `b'DDS '`; si un `.tga.dds` tiene cabecera inválida, convertir/reemplazar por un DDS válido (p. ej. DXT5).

### Buenas prácticas de recoloreado/edición de tela
- Reutilizar bases UV nativas de `Tsardoms-3.0` (p. ej. Bohemia) para que el mapeo UV encaje al 100% con el `.cas`.
- **Proteger siempre:** piel, armadura metálica/cota de malla (baja saturación), cuero, cinturones, hebillas y adornos dorados.
- Para paneles de sobreveste, usar **flood-fill desde los bordes** para separar fondo exterior negro/transparente de líneas oscuras internas de emblemas viejos, y proteger el cuello de malla y rodilleras/codilleras metálicas.
- Al estampar emblemas/águilas sobre tela, atenuar el blanco puro (~`0.84` de brillo) y opcionalmente modular ligeramente con la luminancia de la tela base para conservar pliegues y textura tejida.

---

## 2. Unidades y modelos de batalla

### Archivos clave
- `data/export_descr_unit.txt` — Define `type`, `soldier`, `armour_ug_models`, `officer`, `ownership`, `era`, `card_pic_dir`, `info_pic_dir` y `dictionary`.
- `data/unit_models/battle_models.modeldb` — Registro binario/textual de modelos, mallas, esqueletos, texturas, normal maps, sprites y facciones.
- `data/unit_models/_units/<faccion>/` — Archivos `.mesh`, `.texture` (y `.texture.dds` si acompaña) y normal maps (`*_normal.texture`).
- `data/unit_sprites/*.spr` — Sprites de distancia (con sus compañeros `.tga`, `.tga.dds` o `.dds`).
- `data/ui/unit_info/<faccion>/<dict>_info.tga` y `data/ui/units/<faccion>/#<dict>.tga` — Tarjetas de UI de batalla.
- `data/text/export_units.txt` — Nombres y descripciones (borrar `export_units.txt.strings.bin` tras editar).

### Reglas críticas de `battle_models.modeldb`
1. **Prefijo de longitud exacto:** cada nombre de modelo, facción o ruta lleva delante su longitud en caracteres (ej. `18 polish_knights_ug1`, `6 poland`). **Recalcular siempre el número si cambia el string.**
2. **Conteo de cabecera:** la cabecera `serialization::archive ... <N> ...` debe coincidir exactamente con el total de bloques del archivo (incluyendo el bloque `blank` inicial que Tsardoms-3.0 tiene al principio).
3. **Dos secciones por facción:** al agregar una facción nueva a un modelo existente (p. ej. `6 poland`), **incrementar el contador y añadir la entrada en AMBAS secciones**:
   - Sección de **texturas** (diffuse + normal + `.spr`).
   - Sección de **attachments** (diffuse + normal + flag final `0`).
4. **Activos completos:** al importar desde `Fall_of_Constantinople_2.0`, copiar **todos** los `.mesh`, `.texture`, `.texture.dds` (si existe), `.spr` y sus `.tga`/`.dds` asociados.
5. **Esqueletos/animaciones:** verificar que el esqueleto referenciado exista en `data/descr_skeleton.txt` y `data/animations/skeletons.idx`.
6. **Diagnóstico de errores:** si el juego no arranca, revisar el final de `D:\Games\Medieval II - Total War\system.log.txt`. Un error `game_gfx.cpp(961)` antes de `unit_db.cpp(387)` suele indicar problema en `battle_models.modeldb`, cabecera o activos gráficos faltantes/corruptos.

---

## 3. Flujo de trabajo y validación antes de cerrar

1. Respaldar o verificar estado con `git status` y `python tools/sync_overlay.py status`.
2. Aplicar los cambios preferentemente con scripts idempotentes en `tools/` (ver `apply_poland_dxt5_and_textures.py`, `craft_polish_textures_from_foc.py`, `polish_banner_and_textures.py`, `import_foc_units.py`, `fix_poland_round4.py`).
3. Verificar programáticamente:
   - Dimensiones exactas (`512×512`, `128×128`, `69×96`, etc.) y modo `RGBA`.
   - Cabecera `b'DDS '` válida en todo `.dds` / `.tga.dds` tocado.
   - Coincidencia de nombres/mayúsculas entre rutas en texto y archivos en disco.
4. **Exportar y mostrar el `.png` de vista previa** en el output para inspección del usuario.
5. Sincronizar al repositorio con `python tools/sync_overlay.py export` (o `--add "data/..."` si es un archivo nuevo).
