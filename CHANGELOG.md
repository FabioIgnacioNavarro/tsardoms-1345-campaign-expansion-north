# Changelog — Tsardoms 1345: Campaign Expansion North

Registro cronológico de cambios del submod para **Medieval II: Total War (`Tsardoms-3.0` / `M2EX`)**.

## [2026-12-25] — Pulido completo de infantería/proyectiles polacos, progresión visual de 3 estadios y roster de batallas personalizadas
- **Alabarderos burg (`Burg Halberdiers`, 3 estadios diferenciados):**
  - Creada `poland/textures/burg_halberdiers_ug0.texture` (BGRA8 + mipmaps) retirando las zonas de cota de malla por gambesón acolchado con cordones y mangas de tela, conservando los tabardos con Águila Piast y Cruz Jagellónica (enlazada a `6 poland` en `16 burg_halberdiers`).
  - Nivel 1 (`20 burg_halberdiers_ug1`): cota de malla + sobrevestes Piast/Jagellón (`poland/textures/burg_halberdiers_ug1.texture`).
  - Nivel 2 (`20 burg_halberdiers_ug2`): actualizado al alabardero tardío con celadas y placas de FoC 2.0 (`burg_halberdiers_ug2_foc_lod0.mesh` + texturas `burg_halberdiers_ug2.texture` + `dienstleute_infantry_ug2_foc_att.texture` para las 32 facciones).
- **Lanceros burg (`Burg Spearmen`, 3 estadios diferenciados):**
  - Nivel 0 (`13 burg_spearmen`): `6 poland` actualizado a túnicas oscuras (`bohemia/textures/burg_militia_ug0.texture`) + escudos redondos.
  - Nivel 1 (`17 burg_spearmen_ug1`): actualizada la malla a `burg_spearmen_ug1_foc_lod0.mesh` (gambesones acolchados + paveses rectangulares) con la tabla completa de 32 facciones de paveses (los 4 paveses decorados de Cracovia en `poland/attachments/burg_militia_ug1_att.texture` para Polonia).
  - Nivel 2 (`17 burg_spearmen_ug2`): enlazado `6 poland` a `poland/textures/burg_halberdiers_ug1.texture` + `burg_halberdiers_ug1_normal.texture` (cota de malla + sobrevestes Piast/Jagellón + paveses de Cracovia).
- **Ballesteros burg (`Burg Crossbowmen`):**
  - `16 burg_crossbowmen` (nivel 0): `6 poland` actualizado a `bohemia/textures/burg_militia_ug0.texture` (túnicas oscuras idénticas a FoC 2.0), manteniendo gambesones acolchados en `ug1`.
- **Arbalesteros pesados (`Austrian Heavy Crossbowmen`, 3 estadios diferenciados):**
  - Nivel 0 (`polish_heavy_crossbowmen_ts.texture`): corregidas las mangas *mi-parti* heredadas de Bohemia a carmesí simétrico con vivo marfil y casco pintado en hierro/blanco.
  - Nivel 1 (`30 austrian_heavy_crossbowmen_ug1`): corregido bug de UV de caras metálicas en `6 poland` usando `austria/textures/dienstleute_infantry_ug1.texture` (brigandina roja + gambesón blanco + peto de acero).
  - Nivel 2 (nuevo bloque `30 austrian_heavy_crossbowmen_ug2`, `989/989` modelos): portado el modelo exacto de FoC 2.0 (`austrian_heavy_crossbowmen_ug2_foc_lod0.mesh`, `dienstleute_infantry_ug2_foc_normal/att` y `heavy_crossbowmen_ug1.texture` para Polonia, Austria, Baviera, Bohemia y Slave), conectado en `export_descr_unit.txt`.
- **Alabarderos acorazados (`Austrian Armoured Halberdiers`), Ballesteros montados y Abanderado polaco:**
  - `20 armoured_halberdiers`: `6 poland` usa `polish_armoured_halberdiers.texture` de FoC 2.0 tanto en cuerpo como en `att` (1 estadio `39`).
  - `23 mounted_crossbowmen_ug1`: corregido bug de UV en `6 poland` (body y att actualizados a `hungarian_mounted_crossbowmen_ug1` + `_ug1_att`).
  - `poland/attachments/polish_flag_att.texture`: reparada la franja superior UV (`y=0..256`) trasplantando hoja de espada de acero, guarda, vaina y 6 cabezas alineadas al UV de Tsardoms-3.0 manteniendo intactas las 4 banderas polacas.
- **Roster de batallas personalizadas y eras de Polonia (`export_descr_unit.txt`, `export_descr_buildings.txt`):**
  - Quitadas de `era` para Polonia: `Cillian Knights` (también sin entrada `6 poland` en `modeldb`), `Royal Hussars`, `German Polearm Militia` (*Soldener*) y `German Spearmen`.
  - Pasadas a tardías (`era 2` solamente): `Lesser Knights` (también con `and event_counter GOTHIC_ARMOR 1` en las 12 líneas de Polonia en `export_descr_buildings.txt`), `Krakow Banner` y `Polish Horse Archers` (*Obrona Potoczysta*).
  - Añadidas a las `era` de Polonia: `Pavise Spearmen` (`0, 1, 2`), `Austrian Heavy Crossbowmen` (`0, 1, 2`), `Mounted Crossbowmen` (`0, 1, 2`), `Austrian Armoured Halberdiers` (`1, 2`), `Hungarian Hussars` (`2`) y `Ruthenian Peasants` (`ownership` + `0, 1, 2`).

## [2026-12-25] — Escolta real tardía compartida (Polonia/Bohemia), texturas UG0/UG1/General polacos, Gryfit y auditoría global de `general_unit`
- **Escolta real polaca UG0 y UG1 (`tools/craft_poland_bodyguard_ug0.py`, `tools/craft_poland_bodyguard_ug1.py`):**
  - `polish_bodyguard_ug0.texture` (`2048×1024`, conectada a `6 poland` en `austrian_bodyguard_ug0`): tabardos carmesí (Águila Piast) y azul (Vytis dorado), 5 escudos heráldicos (Piast, Gryf, Jastrzębiec, Łodzia y Vytis), banderines de lanza Piast y Vytis y bandera bicolor marfil/carmesí.
  - `polish_bodyguard_ug1.texture` y `polish_bodyguard_ug1_att.texture` (`1024×1024`, conectadas a `6 poland` en `austrian_bodyguard_ug1` y `hun_captain`): 3 tabardos (Piast, Vytis dorado y Gryf envejecido), 9 escudos (Piast ×2, Gryf, Vytis, Łodzia, Poraj, Jastrzębiec, Topór y Sol de Podolia), gallardetes Piast/bicolor y reparación de la zona UV de casco+penacho en `ug1_att` desde base húngara.
- **Intercambio General ↔ Capitán polaco (`tools/craft_pol_general_and_captain_swap.py`):**
  - Nuevo `pol_general` sobre `hungarian_captain_lod0.mesh` con texturas doradas de comandante `pol_general_body.texture` y `pol_general_att.texture` (bacinete abierto con borde dorado y penacho rojiblanco, 3 tabardos Piast carmesí con galón dorado brocado y cinturón dorado, escudos exclusivos Piast/Vytis con reborde dorado y maza de guerra).
  - El modelo previo (`pol_general_lod0.mesh` + `pol_general_knight.texture`) pasó a `11 pol_captain` y quedó asignado al capitán polaco en `descr_character.txt`.
- **Actualización de caparazón real polaco (`tools/craft_poland_royal_barded_horse.py`):**
  - Reemplazada la variante 4 de `poland_royal_barded_horse.texture` (Zadora) por **Casa Gryfit** (grifo rojo pintado a mano sobre paño trasero blanco y paño delantero carmesí).
- **Escolta real tardía compartida (`Bohemian Late Bodyguard` / `Bohemian_Late_Bodyguard`, `tools/add_poland_late_bodyguard.py`):**
  - Creada la unidad tardía `Bohemian Late Bodyguard` (`era 1` y `era 2`) compartida entre `poland` y `bohemia` (`Bohemian Bodyguard` queda en `era 0` para ambas), usando `austrian_bodyguard_ug2` → `french_knights_ug2` (añadida `6 poland` a `18 french_knights_ug2`), montura dedicada `poland gothic armoured horse` (`descr_mount.txt`, `25 mount_poland_gothic_horse` en `battle_models.modeldb` con `988` modelos, `gothic_armoured_horse_lod0.mesh`, `poland_armoured_horse.texture` para `6 poland` y `bohemia_armoured_horse.texture` para `7 bohemia`), textos `Escolta real` en `export_units.txt` y tarjetas propias de FoC 2.0 (`#Bohemian_Late_Bodyguard.tga` y `Bohemian_Late_Bodyguard_info.tga`) para Polonia y Bohemia.
  - Quitada `poland` de `era 0/1/2` de `Balestreri Estensi` en `export_descr_unit.txt`.
- **Auditoría global de generales y sistema de 2 niveles (`export_descr_unit.txt`, `descr_strat.txt`, `campaign_script.txt`):**
  - Creadas 3 escoltas nobles/especiales con `free_upkeep_unit, no_custom, general_unit, command`: `Polish Feudal Knights Bodyguards` (asignada a `Msciwuj Tarnowski` y `Stanislaw Sandomierski`), `Tatar Heavy Horse Archers Bodyguards` (asignada a los 4 nobles tártaros en `descr_strat.txt`) y `Hussite Halberdiers Bodyguards` (asignada a los 6 spawns de `Jan Zizka` y `Prokop` en `campaign_script.txt`, dejando `Ritters Bodyguards` como primera `general_unit` para nobles bohemios comunes).
  - Adaptada Bosnia al sistema de 2 niveles (`Vuk Kosaca`, `Vukac Hrvatinic` y `Sanko Sankovic` → `Bosnian Vlastella Bodyguards`, manteniendo a `Stepan II` y `Vladislav Kotromanic` en `Bosnian Bodyguard`).
  - Corregido `Fussstreithammer Infantry Bodyguards` en `export_descr_unit.txt` (añadidos `free_upkeep_unit, no_custom, general_unit` y retiradas líneas `era 0/1/2`).
  - Corregidos spawns en `campaign_script.txt`: reaparición bohemia en Brünn (`Austrian Bodyguard` → `Bohemian Bodyguard` ×2), incursiones IA de Rodas (`Hospitaller Sergeants` → `Hospitaller Knights Bodyguards` ×4) y Otomanos (`Sipahi Lancers` → `Sipahi Lancers Bodyguards` ×12), y 29 spawns de condottieri italianos (`Condottieri Heavy Cavalry` → `Condottieri Heavy Cavalry Bodyguards`).

## [2026-12-25] — Caparazón real de caballos polacos + biblioteca heráldica RGBA (21 símbolos)
- **Caparazón real polaco (`poland_royal_barded_horse.texture`, `tools/craft_poland_royal_barded_horse.py`):**
  - Creada textura propia `1024×1024` (DDS BGRA8 + mipmaps) en `data/unit_models/Mounts/Barded_Horse/textures/poland_royal_barded_horse.texture` y conectada a `6 poland` en `mount_royal_barded_horse` (`battle_models.modeldb`, `986/986` modelos válidos).
  - 4 variantes heráldicas alineadas 1:1 con el UV de `bohemia_royal_barded_horse.texture`: (1) Casa Piast carmesí plisado con 4 Águilas Piast, (2) Casa Poraj carmesí/negro con rosa blanca de 5 pétalos transparente respetando correas y testeras, (3) Casa Niesobia rojo/oro acolchado, y (4) Casa Zadora azul con león escupiendo fuego.
- **Biblioteca heráldica polaco-lituana (`assets/heraldry/poland/`, `tools/extract_poland_heraldry_library.py`):**
  - Extraídos 21 componentes heráldicos independientes con fondo transparente (`RGBA`) en el repositorio (sin alterar los archivos del juego), incluyendo Águilas Piast, Cruz Jagellónica, Vytis, Topór, Lis, Sol de Podolia, Odrowąż, Niesobia, Zadora limpio, Columnas de Gediminas, Jastrzębiec, Łodzia, Wieniawa, Rawicz, Wąż, Ślepowron, Rosa Poraj y Grifo Gryf, junto a `_OVERVIEW_ALL_SYMBOLS.png`.

## [2026-12-24] — Rey, Heredero y General polacos en batalla + mejoras FoC 2.0
- **Rey (`hun_king`) y Heredero (`eur_heir`) polacos (`tools/craft_poland_royal_battle_textures.py`):**
  - Añadidas entradas `6 poland` en `battle_models.modeldb` y monitores `ROYAL BATTLE MODELS` en `campaign_script.txt` (`change_battle_model poland leader hun_king` / `heir eur_heir`).
  - Creadas texturas propias `pol_king.texture`, `pol_king_att.texture`, `pol_heir.texture` y `pol_heir_att.texture` (capas y tabardos carmesí con Águila Piast, 5 escudos y 4 paños polacos/lituanos sin flecha de Lis).
- **General polaco 1345 (`pol_general`, `tools/craft_pol_general_knight.py`, `tools/upgrade_pol_general_commander.py`):**
  - Creado bloque propio `11 pol_general` (`985 → 986`) con malla exclusiva `pol_general_lod0.mesh` fijada a **bacinete abierto (`Helmet_10`)**, armadura de placas pesada (`Body_04`) y **espada sin lanza** (`Sword_02` + `MTW2_HR_Sword`).
  - Creada `pol_general_knight.texture` con los 3 tabardos en carmesí + Águila Piast + galón dorado brocado horizontal, y escudos exclusivos Piast/Vytis.
  - Asignado `battle_model pol_general` a `faction poland` en `descr_character.txt` (y `hun_captain` con base bohemia).
- **Mejoras de armadura de FoC 2.0 conectadas:**
  - Enlazadas las texturas/attachments polacos existentes en `battle_models.modeldb` para `burg_spearmen_ug1/ug2`, `burg_halberdiers_ug1`, `pavise_spearmen_ug1`, `austrian_heavy_crossbowmen_ug1`, `pavise_crossbowmen_ug1`, `mounted_sergeants_ug1` y `austrian_bodyguard_ug2`.

## [2026-12-24] — Banderín a cuadrículas, oficial lituano restaurado y cobertura `6 poland` completa
- **Caballeros feudales polacos (`polish_feudal_knights_ug1.texture`):**
  - Reemplazado el banderín rojo de la flecha de Lis por el banderín rojiblanco a cuadrículas (cabeza de toro coronada) de los caballeros polacos mercenarios para mayor variedad heráldica.
  - Verificado que `polish_knights_ug2` ya tiene entrada `6 poland` en `battle_models.modeldb` (`985/985` modelos válidos).
- **Oficial lituano (`lithuanian_officer`):**
  - Corregido el conflicto de UV (la malla `lithuanian_officer_lod0.mesh` coincidía con FoC 2.0, pero `Tsardoms-3.0` tenía una textura `lithuanian_heavy_spearmen.texture` con otro UV y caras superpuestas sobre cascos/escudos).
  - Añadidas texturas limpias de FoC 2.0 en `data/unit_models/_units/poland/` (`lithuanian_officer_body.texture`, `_normal.texture`, `lithuanian_officer_att.texture`) sin pisar `mercs/`, y reasignado `18 lithuanian_officer` en `battle_models.modeldb`.
- **Cobertura `6 poland` en `battle_models.modeldb`:**
  - Añadida la entrada `6 poland` (texturas y attachments) a los 23 modelos de mejora de armadura faltantes del roster polaco (usando bases verificadas de Bohemia/Austria/Hungary/Merc como placeholders seguros hasta crear las texturas propias de Polonia).
- **Scripts de pulido heráldico:** añadidos los scripts en `tools/` (`apply_foc_poland_heraldry.py`, `fix_poland_models_and_textures.py`, `refine_poland_textures_v2.py`, `rebuild_poland_heraldry_v3.py`–`v5.py`, `final_poland_polish_v6.py`, `fix_pavise_spearmen_and_heavy_xbow.py`).

## [2026-12-24] — Repositorio, Skill de texturas y documentación
- Inicializado repositorio independiente en modo **overlay + scripts** en `D:\Games\tsardoms-1345-campaign-expansion-north` y publicado en GitHub (`main`).
- Añadido `tools/sync_overlay.py` (`status`, `export`, `export --add`, `deploy --clean-cache`) con 141 archivos en `overlay/` (`58,94 MB`).
- Añadido `AGENTS.md` con rutas, flujo de Git/sincronización y reglas técnicas de Medieval II / M2EX / EOP.
- Añadida skill `.agents/skills/mtw2-textures-and-models/SKILL.md` documentando manipulación de texturas/modelos de campaña y batalla con salida obligatoria en `.png`.
- Creado `CHANGELOG.md` y actualizado `docs/HANDOFF_EXTENSION_NORTE_Y_UNIDADES.md` al estado real del proyecto.

## [2026-12-22] — Facción #32: Reino de Polonia (`poland`) + arte 1345 + landmarks
- **Prueba `M2EX` >31 facciones (`tools/add_poland_faction.py`):**
  - Añadida la facción jugable `poland` (Reino de Polonia) como facción **#32**, confirmando soporte para más de 31 facciones en `M2EX`.
- **Logotipos, sprites UI y edificios de Cracovia (`tools/finish_poland_assets.py`):**
  - Registrados sprites de logo de Polonia en `data/ui/shared.sd` y `data/ui/strategy.sd`.
  - Portados 4 edificios históricos de 1345 para Cracovia desde FoC 2.0: `vawel_castle`, `florians_gate`, `saint_marys_basilica`, `sukiennice`.
- **Política de asentamientos polaca (`tools/port_poland_policy.py`):**
  - Portada `poland_settlement_policy` desde FoC 2.0 con sus 17 iconos `#northern_european_poland_*.tga`, textos en español (fallback inglés) y `core_poland` en `Krakow_Region` y `Pilzno_Region`.
  - Registrada tabla de catálogo en `eopData/eopScripts/FactionCatalogueTables.lua` y ajustes en `data/descr_ex.txt`.
- **Rondas de corrección y pulido de Polonia (`fix_poland_issues.py`, `fix_poland_round2.py`–`round6.py`):**
  - **Ronda 2:** nombre de región `Pequeña Polonia`, agentes polacos con nombres/rasgos/coordenadas propias, reclutamiento de Polonia en `export_descr_buildings.txt` y `export_descr_unit.txt`.
  - **Ronda 3:** texturas de Cracovia (`krakow.tga/.dds`, `mariacka.tga/.dds`), iconos de edificios en `eastern_european`, color de facción carmesí/blanco (`190,25,30` / `240,240,240`), limpieza de artefactos en `FACTION_LOGO_POLAND`, unidad `Polish Feudal Knights` (`Caballeros polacos`).
  - **Ronda 4:** reemplazado `mariacka.tga.dds` corrupto por DDS DXT5 válido; añadido `6 poland` a `polish_knights_ug1` en `battle_models.modeldb` (texturas + attachments); tarjetas UI de `Polish_Knights` y `Polish_Feudal_Knights`; diferenciación entre `Caballeros polacos` y `Caballeros polacos mercenarios`; nombres limpios en `data/text/names.txt`.
  - **Ronda 5:** corregidos saltos de línea literales `\n` en `export_units.txt` y portados modelos de Polonia desde FoC (`pol_captain.tga`).
  - **Ronda 6:** eliminado general rebelde duplicado `Zdenek_13` en Sandomierz, corregido título duplicado `Rey Rey Spycimir` (`%S` en `expanded.txt`), renombrado `Stanislaw Sandomierski` y portado auxiliar `crown_king_of_poland`.
- **Banners, DDS y texturas de campaña estilo 1345 (`polish_banner_and_textures.py`, `apply_poland_dxt5_and_textures.py`, `craft_polish_textures_from_foc.py`):**
  - `#banner_symbol_poland.dds` y `_rebels.dds` generados en `128×128 A8R8G8B8` con 8 mipmaps y `.cas` en minúsculas en `descr_sm_factions.txt`.
  - Cuadrante inferior derecho de `data/banners/symbols4.tga` (`standard_index 15`) actualizado con escudo circular carmesí y águila Piast.
  - Limpiado borde cuadrado de `FACTION_LOGO_POLAND` en `stratpage_02.tga` en las 7 culturas.
  - Texturas `512×512` RGBA TGA sin comprimir de líder, heredero y noble (`pol_general_5_leader_ts.tga`, `pol_general_4_heir_ts.tga`, `pol_general_3_noble_ts.tga`) creadas sobre bases nativas de `Tsardoms-3.0` (Bohemia) para UV exacto.
  - Texturas de batalla `pol_northern_flag.texture` y `pol_northern_officer.texture` añadidas en `data/unit_models/_units/poland/textures/`.
- **Landmarks y evento de Borgoña (`tools/apply_landmarks_and_burgundy.py`):**
  - Añadidos landmarks históricos (Praga, Cracovia, Kiev, Cilli) y evento `MARY_OF_BURGUNDY_RISING` / `BURGUNDIAN_UNITS 1` desde FoC 2.0.

## [2026-12-21 / 2026-12-22] — Fase 2A: Importación de unidades FoC 2.0 y reclutamiento
- **Importación de unidades (`tools/import_foc_units.py`):**
  - Importadas 38 unidades de combate desde `Fall_of_Constantinople_2.0` (monturas, proyectiles, bloques de `battle_models.modeldb` con conteo exacto de cabecera, `.mesh`/`.texture`/`.spr`, textos en `export_units.txt` y tarjetas UI).
- **Reclutamiento y mercenarios (`tools/wire_foc_recruitment.py`):**
  - Añadidos `hidden_resources` (`buda`, `cilli`, `ferrara`, `core_kiev`) en `descr_regions.txt`.
  - Vinculadas reglas `recruit_pool` y condición `GOTHIC_ARMOR` en `export_descr_buildings.txt`.
  - Añadidas regiones norteñas y pools mercenarios husitas y de la estepa en `descr_mercenaries.txt`.

## [2026-12-19 / 2026-12-21] — Fase 1: Extensión Norte del mapa, historia, títulos y arte
- Todo automatizado de forma idempotente en `tools/extend_tsardoms_north.py`:
  - **Mapa y orografía:** extensión de 21 filas en `map_regions.tga` (`396×330`) y 42 filas en mapas HD (`793×661`), corredor del Dniéper navegable y 13 regiones nuevas (`Prague`, `Opava`, `Nurnberg`, `Krakow`, `Pilzno`/Sandomierz, `Lwow`, `Krzemieniec`/Volinia, `Kyiv`, `Urach`, `Cherkasy`, `Cremnicia`, `Heidelberg`, `Frankfurt`).
  - **Personajes 1345, biografías y retratos:** 11 personajes históricos, biografías en `export_vnvs.txt` y `export_descr_character_traits.txt`, retratos `69×96` de `Johann_II_Hohenzollern` y `Rudolf_II_Wittelsbach`, y modelo Hohenzollern (`wur_general_3_noble_5_Hohenzolern_ts.tga`).
  - **Fuertes, guarniciones y renombrados:** fuertes alemanes/húngaros/polacos, `Worms`, `Frankenstein`, `Schaffhausen` deduplicado, brujas en `campaign_script.txt` y guarniciones rebeldes.
  - **Títulos, EOP y estandartes:** títulos de FoC en español + `count_palatine_of_rhine`, `prince_elector_palatine`, `reichsschultheiss_of_frankfurt` (`41×41`, `50×50`, `64×64`), `ancmap2.lua`, `titlesList.lua`, `symbols27.tga` y `Banners.lua`.
  - **Universidades y textos:** `charles_university`, `jagiellonian_university`, limpieza de líneas partidas en `export_units.txt` y `historic_events.txt`, alcance de `Burg Crossbowmen` (`160 → 120`).
