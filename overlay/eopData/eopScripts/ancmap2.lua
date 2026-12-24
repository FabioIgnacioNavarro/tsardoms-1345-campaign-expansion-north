local Draw = require('Draw') --required only for the openAncMap variable :/
local Textures = require('Textures')
local facIcons = {}
local Fonts = require('Fonts')  
local ancMap = {}
    
-- Resolution modifier for different window resolutions, must be multiplied by the pixel coords/sizes of an element
local resMod = {
    x = 1;
    y = 1;
}
    
function ancMap:getResMod()
    local options = M2TWEOP.getOptions2();
    resMod.x = options.campaignResolutionX / 1920;
    resMod.y = options.campaignResolutionY / 1080;
end
    
--center wrapping helper (asked chatgpt for this one, too much work since im lazy)
local function CenteredWrappedText(text)
    local scale = 1.55
    local spacingFactor = 0.6
    local wrapFactor = 0.8
    -- apply scale
    ImGui.SetWindowFontScale(scale)
    local width = ImGui.GetContentRegionAvail()
    local wrapWidth = width * wrapFactor
    -- split into words
    local words = {}
    for word in string.gmatch(text, "%S+") do
        table.insert(words, word)
    end
    -- build wrapped lines
    local lines = {}
    local currentLine = ""
    for _, word in ipairs(words) do
        local testLine = currentLine == "" and word or (currentLine .. " " .. word)
        local lineWidth = ImGui.CalcTextSize(testLine)
        if lineWidth > wrapWidth and currentLine ~= "" then
            table.insert(lines, currentLine)
            currentLine = word
        else
            currentLine = testLine
        end
    end
    if currentLine ~= "" then
        table.insert(lines, currentLine)
    end
    -- use font size for spacing
    local lineHeight = ImGui.GetFontSize()
    -- render centered lines
    for i, line in ipairs(lines) do
        local lineWidth = ImGui.CalcTextSize(line)
        local startX = (width - lineWidth) * 0.5
        ImGui.SetCursorPosX(startX)
        ImGui.Text(line)
        if i < #lines then
            local currentY = ImGui.GetCursorPosY()
            ImGui.SetCursorPosY(currentY - (lineHeight * (1.0 - spacingFactor)))
        end
    end
    -- reset scale (must be explicit)
    ImGui.SetWindowFontScale(1.0)
end
--helpers to check for reqs
    
--Checks if any values in a list coincide with a specified value
local function contains(list, value)
    if not list then return false end
    for _, v in ipairs(list) do
        if v == value then return true end
    end
    return false
end
    
    
    
local function passesRequirements(reqs, context)
    if not reqs then return true end
    
    for key, list in pairs(reqs) do
    
        -- checks for any "exclude" reqs (excludereligion, excludeculture...)
        if key:sub(1, 7) == "exclude" then
            local baseKey = key:sub(8):lower()
    
            if contains(list, context[baseKey]) then    --if any values within the table coincide with any exclude condition, returns false
                return false
            end
    
        -- checks for regular reqs (religion, culture...)
        else
            if not contains(list, context[key]) then    --if no values coincide with the listed conditions, returns false
                return false
            end
        end
    end
    
    
    return true
end
    
--helper to load faction symbol
    
local function loadFacIcon(name)
    local path = M2TWEOP.getModPath() .. "\\data\\ui\\faction_symbols\\" .. name .. ".tga"
    
    local x, y, id = M2TWEOP.loadTexture(path)
    
    facIcons[name] = {
        id = id,
        x  = x,
        y  = y,
        path = path
    }
end
    
    
-- Title class constructor
---@class Title 
---@field anc string    
---@field regions table Region id table 
---@field reqs table    Requirements are string tables (e.g. faction = {"naples","trinacria"})    
---@field reqsdesc string   Text descriptions for requirements.
Title = {}
Title.__index = Title
    
function Title:new(o)
    o = o or {}
    setmetatable(o, self)
    
    -- Required fields
    o.anc       = o.anc or ""
    o.regions   = o.regions or {}
    
    -- Optional UI/info fields
    o.reqs      = o.reqs or {}
    o.reqsdesc  = o.reqsdesc or {}
    
    return o
end
    
--checks availability for faction
function Title:isAvailableFor(fac)
    local context = {
        culture  = M2TWEOP.getCultureName(fac.cultureID),
        religion = M2TWEOP.getReligionName(fac.religion),
        faction  = fac.name
    }
    
    return passesRequirements(self.reqs, context)
end
    
---Titles Table. Holds all title categories and further tables specifying anc internal names, regions and requirements. 
    
local titles = {
    
--========================
-- Catholic Titles
--========================
["Títulos católicos"] = {
    
    Title:new{
        anc = "crown_latin_roman_emperor",
        regions = {182,184,196,188,186,141,169,159,151,136},
        reqs = {excludeculture = {"southern_european","greek","slavic","middle_eastern"}, excludefaction = {"papal_states"}, excludereligion = {"orthodox"}},
        reqsdesc = "Debe ser una facción católica; el líder de facción debe pasar 1 turno en Constantinopla. \nRequiere Príncipe de Acaya, Rey de Tesalónica y Déspota de Epiro."
    },
    
    Title:new{
        anc = "crown_king_of_hungary",
        regions = {31,22,6,26,41,65,46,34,20,7,79,52,47,37,13,57,60,76},
        reqs = {excludeculture = {"greek","slavic","eastern_european","middle_eastern"}},
        reqsdesc = "Requiere Buda (pasar 1 turno). \nLa facción debe controlar los siguientes títulos: Ispán de Pest, Pozsony, Veszprem, Pecs, Ujlak, Ispán de Temes (Temesvar), Varad, Debrecen, Kassa, Nandorfehervar, Zagreb, Voivoda de Transilvania (Gyulafehervar, Fagaras, Kronstadt, Beszterce) y Ban de Eslavonia (Bihac, Pozega, Zagreb)."
    },
    
    Title:new{
        anc = "crown_king_of_bosnia",
        regions = {62,98,74,78,77,87},
        reqs = {excludereligion = {"orthodox","borthodox","islam","heretic"}},
        reqsdesc = "Requiere Bobovac (pasar 1 turno), Doboj, Srebrenik, Jajce, Knez de Knin (Knin), Split."
    },
    
    Title:new{
        anc = "crown_duke_of_milan",
        regions = {45,54,40,69,48,58,56,80,92},
        reqs = {excludereligion = {"orthodox","borthodox","islam","heretic"}},
        reqsdesc = "Requiere Milán (pasar 1 turno). \nLa facción debe controlar Como, Parma, Brescia, Verona, Padua, Bolonia, Pisa y Asti."
    },
    
    Title:new{
        anc = "crown_king_of_trinacria",
        regions = {190,174,183},
        reqs = {religion = {"catholic","hussite"}},
        reqsdesc = "Requiere Palermo (pasar 1 turno). \nLa facción debe controlar Siracusa y Mesina."
    },
    
    Title:new{
        anc = "crown_king_of_naples",
        regions = {130,113,135,125,140,147,162},
        reqs = {religion = {"catholic","hussite"}},
        reqsdesc = "Requiere Nápoles (pasar 1 turno). \nLa facción debe controlar Aquila, Salerno, San Severo, Bari, Potenza, Cosenza."
    },
    
    Title:new{
        anc = "crown_king_of_sicily",
        regions = {190,174,183,130,113,135,125,140,147,162},
        reqs = {religion = {"catholic","hussite"}},
        reqsdesc = "Requiere Rey de Nápoles y Rey de Trinacria. \nPasar 1 turno en Nápoles."
    },
    
    Title:new{
        anc = "crown_king_of_croatia_and_dalmatia",
        regions = {62,98,72,76,60,52,77},
        reqs = {religion = {"catholic","hussite"}},
        reqsdesc = "Requiere Zagreb (pasar 1 turno).\nLa facción debe controlar los siguientes títulos: Ban de Eslavonia (Zagreb, Bihac, Pozega), Ban de Croacia y Dalmacia (Knin, Split, Zadar) y Gran Voivoda de Donji Kraji (Jajce)."
    },
    
    Title:new{
        anc = "crown_king_of_bulgaria",
        regions = {86,118,108},
        reqs = {excludeculture = {"slavic","eastern_european","middle_eastern","greek"}},
        reqsdesc = "Requiere Tarnovo (pasar 1 turno).\nLa facción debe controlar los siguientes títulos: Ban de Vidin y Duque de Filipópolis."
    },
    
    Title:new{
        anc = "crown_voivode_of_transylvania",
        regions = {57,37,13,47},
        reqs = {excludereligion = {"islam","heretic"}},
        reqsdesc = "Requiere Gyulafehervar (pasar 1 turno), Fagaras, Kronstadt, Beszterce."
    },
    
    Title:new{
        anc = "crown_king_of_serbia",
        regions = {105,95,99,90},
        reqs = {excludeculture = {"greek"}, excludereligion = {"islam","heretic"}},
        reqsdesc = "Requiere Ras (pasar 1 turno), Nis, Uzice y Rudnik."
    },
    
    Title:new{
        anc = "crown_tsar_of_serbia",
        regions = {119,139,84,114,120,105,95,90,99,115,109,138,123,141,142,149,124,134},
        reqs = {excludeculture = {"greek"}, excludereligion = {"islam","heretic"}},
        reqsdesc = "Requiere Skopie (el líder de facción debe pasar 1 turno). \nLa facción debe controlar los siguientes títulos: Déspota de Serres (Serres), Déspota de Branicevo (Branicevo), Knez de Kotor (Kotor), Déspota de Zeta (Skadar), Déspota de Rascia (Ras), Kephale de Uzice (Uzice), Kephale de Nis (Nis), Kephale de Rudnik (Rudnik), Sebastocrátor de Kosovo (Prizren), Kephale de Skopie (Skopje), Kephale de Novo Brdo (Novo Brdo), Sebastocrátor de Ohrid (Ohrid), Déspota de Velbazhd (Stip), Déspota de Valona (Valona), Kephale de Berroia (Berroia) y Kephale de Kastoria (Kastoria)."
    },
    
    Title:new{
        anc = "prince_of_achaea",
        regions = {182,184,196,188,186},
        reqs = {religion = {"catholic","hussite"}},
        reqsdesc = "Requiere Andreville (pasar 1 turno). \nLa facción debe controlar los siguientes títulos: Barón de Corinto (Corinto), Barón de Patras (Patras), Barón de Kalamata (Modon), Barón de Geraki (Mystras)."
    },
    
    Title:new{
        anc = "despot_of_epirus",
        regions = {141,169,159},
        reqs = {excludereligion = {"islam","heretic"}},
        reqsdesc = "La facción debe controlar los siguientes 2 títulos: Déspota de Valona (Valona), Déspota de Angelokastron y Lepanto (Lepanto), y luego pasar 1 turno en Ioánina."
    },
    
    Title:new{
        anc = "prince_of_albania",
        regions = {124,134},
        reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"greek"}},
        reqsdesc = "Requiere Durazzo (1 turno) y Señor de Mat (Kruje)."
    },
    
    Title:new{
        anc = "king_of_albania",
        regions = {124,134,141},
        reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"greek"}},
        reqsdesc = "Requiere Príncipe de Albania y Déspota de Valona."
    },

    Title:new{
        anc = "sevastokrator_of_kosovo",
        regions = {109,115,119},
        reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"greek"}},
        reqsdesc = "Requiere Prizren (pasar 1 turno).\nLa facción debe controlar los siguientes títulos: Kephale de Skopje, Kephale de Novo Brdo."
    }
},
    
--========================
-- Orthodox Titles
--========================
["Títulos ortodoxos"] = {
    
    Title:new{
        anc = "crown_tsar_of_bulgaria",
        regions = {86,107,122,118,101,102,91,117,68,108,96},
        reqs = {excludeculture = {"southern_european","northern_european","mediterranean","middle_eastern","greek"}},
        reqsdesc = "Requiere Tarnovgrad (el líder de facción debe pasar 1 turno). \nLa facción debe controlar los títulos: Déspota de Vidin, Sebast de Sredets, Kefaliya de Tsepina, Sebast de Plovdiv, Kefaliya de Lovets, Kefaliya de Nikopol, Sebast de Drastar, Kefaliya de Nesebar y Déspota de Dobruja."
    },
    
    Title:new{
        anc = "crown_roman_emperor",
        regions = {136},
        reqs = {culture = {"greek","eastern_european","slavic"}, excludefaction = {"bosnia"}},
        reqsdesc = "Requiere Konstantinoupolis (el líder de facción debe pasar 1 turno). Los no griegos requieren que las facciones romanas sean destruidas."
    },
    
    Title:new{
        anc = "crown_king_of_serbia",
        regions = {105,95,99,90},
        reqs = {excludeculture = {"greek"}, excludereligion = {"islam","heretic"}},
        reqsdesc = "Requiere Ras (pasar 1 turno), Nis, Uzice y Rudnik."
    },
    
    Title:new{
        anc = "crown_tsar_of_serbia",
        regions = {119,139,84,114,120,105,95,90,99,115,109,138,123,141,142,149,124,134},
        reqs = {excludeculture = {"greek"}, excludereligion = {"islam","heretic"}},
        reqsdesc = "Requiere Skopie (el líder de facción debe pasar 1 turno). \nLa facción debe controlar los siguientes títulos: Déspota de Serres (Serres), Déspota de Branicevo (Branicevo), Knez de Kotor (Kotor), Déspota de Zeta (Skadar), Déspota de Rascia (Ras), Kephale de Uzice (Uzice), Kephale de Nis (Nis), Kephale de Rudnik (Rudnik), Sebastocrátor de Kosovo (Prizren), Kephale de Skopie (Skopje), Kephale de Novo Brdo (Novo Brdo), Sebastocrátor de Ohrid (Ohrid), Déspota de Velbazhd (Stip), Déspota de Valona (Valona), Kephale de Berroia (Berroia) y Kephale de Kastoria (Kastoria)."
    },
    
    Title:new{
        anc = "crown_voivode_of_wallachia",
        regions = {67,61,66,81,63,88},
        reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european","mediterranean"}, excludefaction = {"switzerland", "austria", "croatia"}},
        reqsdesc = "Requiere Arges (pasar 1 turno). \nLa facción debe controlar los títulos: Parcalab de Braila (Braila), Ban de Severin (Severin), Ban de Craiova (Craiova), Parcalab de Dambovita (Targoviste) y Parcalab de Vlasca (Giurgiu)."
    },
    
    Title:new{
        anc = "crown_voivode_of_moldova",
        regions = {23,39,42,16,21,35},
        reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european","mediterranean"}, excludefaction = {"switzerland", "austria", "croatia"}},
        reqsdesc = "Requiere Suceava (pasar 1 turno), Cetatea Alba, Hotin, Targu Neamt, Iasi, Chilia."
    },
    
    Title:new{
        anc = "crown_voivode_of_transylvania",
        regions = {57,37,13,47},
        reqs = {excludereligion = {"islam","heretic"}},
        reqsdesc = "Requiere Gyulafehervar (pasar 1 turno), Fagaras, Kronstadt, Beszterce."
    },
    
    Title:new{
        anc = "crown_prince_of_wal_mld_tsv",
        regions = {67,61,66,81,63,88,23,39,42,16,21,35,57,37,13,47},
        reqs = {faction = {"hungary","bulgaria","wallachia","moldova"}},
        reqsdesc = "Requiere Voivoda de Valaquia, Voivoda de Moldavia y Voivoda de Transilvania."
    },
    
    Title:new{
        anc = "despot_of_morea",
        regions = {182,184,196,188,186},
        reqs = {excludereligion = {"islam","heretic","catholic","hussite"}},
        reqsdesc = "Debe controlar los siguientes títulos: Kephale de Corinto (Corinto), Kephale de Patras (Patras), Kephale de Andravida (Andreville), Kephale de Modon (Modon), y luego pasar 1 turno en Mystras."
    },
    
    Title:new{
        anc = "despot_of_rascia",
        regions = {105,95,99,90},
        reqs = {excludereligion = {"islam","heretic"}},
        reqsdesc = "Requiere Ras (pasar 1 turno), Nis, Uzice y Rudnik."
    },
    
    Title:new{
        anc = "sevastokrator_of_kosovo",
        regions = {124,134,141},
        reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"greek"}},
        reqsdesc = "Requiere Prizren (pasar 1 turno).\nLa facción debe controlar los siguientes títulos: Kephale de Skopje, Kephale de Novo Brdo."
    }
},
    
--========================
-- HRE Titles
--========================
["Títulos del SIR"] = {
    
    Title:new{
        anc = "crown_archduke_of_austria",
        regions = {49,51,14,38,32,33,18,12},
        reqs = {religion = {"catholic", "hussite"}},
        reqsdesc = "El líder de facción debe ser Duque de Austria.\nRequiere Viena (pasar 1 turno), Gorz, Laibach, Cilli, Sankt Veit, Graz, Linz, Innsbruck y Friburgo."
    },
    
    Title:new{
        anc = "duke_of_bavaria",
        regions = {17,2,3},
        reqs = {religion = {"catholic", "hussite"}},
        reqsdesc = "Requiere los siguientes títulos: Duque de Baviera-Múnich, Duque de Baviera-Straubing y Duque de Baviera-Ingolstadt."
    },
    
    Title:new{
        anc = "crown_king_of_bohemia",
        regions = {4,5},
        reqs = {religion = {"catholic","hussite"}},
        reqsdesc = "Requiere los siguientes títulos: Burgrave de Budweis (Ceske Budejovice) y Margrave de Moravia (Brunn). El líder de facción debe pasar 1 turno en Brunn."
    },
    
    Title:new{
        anc = "duke_of_wurttemberg",
        regions = {12,13},
        reqs = {religion = {"catholic", "hussite"}},
        reqsdesc = "Requiere controlar Stuttgart y Urach."
    },

    Title:new{
        anc = "crown_duke_of_swabia",
        regions = {12,13,34,0,29,40,48,28},
        reqs = {religion = {"catholic", "hussite"}},
        reqsdesc = "Requiere ser Duque de Wurtemberg y controlar Augsburgo, Zúrich, Coira y Friburgo."
    },

    Title:new{
        anc = "prince_elector_palatine",
        regions = {0},
        reqs = {religion = {"catholic", "hussite"}},
        reqsdesc = "Requiere ser Conde palatino del Rin y controlar Heidelberg con el líder de facción."
    },

    Title:new{
        anc = "crown_king_of_the_romans",
        regions = {49,51,14,38,32,33,18,12,17,2,3,4,5},
        reqs = {excludeculture = {"eastern_european","greek","slavic","middle_eastern"}, excludefaction = {"papal_states"}},
        reqsdesc = "Requiere al menos uno de los siguientes títulos: Archiduque de Austria, Duque de Baviera o Rey de Bohemia. La autoridad del líder de facción debe ser de al menos 9. No debe existir otro titular para poder adquirirlo."
    },
    
    Title:new{
        anc = "crown_holy_roman_emperor",
        regions = {112},
        reqs = {excludeculture = {"eastern_european","greek","slavic","middle_eastern"}, excludefaction = {"papal_states"}},
        reqsdesc = "Requiere Rey de Romanos. Una vez obtenido este título, debes enviar a tu rey a Roma y pasar el turno en la región para ser coronado Emperador por el Papa. No deben existir otros titulares para poder adquirirlo. NOTA: Solo es necesario pasar el turno dentro de la región del Lacio (Roma). NO es necesario conquistar ni controlar el asentamiento en sí."
    },
},
    
--========================
-- Byzantine Titles
--========================
["Títulos bizantinos"] = {
    
    Title:new{
        anc = "crown_roman_emperor",
        regions = {136},
        reqs = {culture = {"greek","eastern_european","slavic"}, excludefaction = {"bosnia"}},
        reqsdesc = "Requiere Constantinopla (el líder de facción debe pasar 1 turno). \nLa guerra civil romana debe haber terminado."
    },
    
    Title:new{
        anc = "doux_of_aigaiou",
        regions = {156,178,167,152},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Pegai (Pegai), Kephale de Quíos (Chios), Arconte de Lesbos (Mytilene), Kephale de Lemnos (Palaiokastro), pasar 1 turno en Mytilene."
    },
    
    Title:new{
        anc = "doux_of_opsikion",
        regions = {155,157,164,158,161},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Nicea (Iznik), Kephale de Prusa (Bursa), Kephale de Kotyaion (Kutahya), Kephale de Dorileo (Eskisehir), Kephale de Palaeokastron (Balik Hisar); pasar 1 turno en Iznik (Nicea)."
    },
    
    Title:new{
        anc = "doux_of_optimatoi",
        regions = {145,143},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Nicomedia (Iznikmid), Kephale de Skoutarion (Uskudar); pasar 1 turno en Iznikmid (Nicomedia)."
    },
    
    Title:new{
        anc = "doux_of_dalmatia",
        regions = {72,111,98,116,114},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere Doux de Dekatera (Kotor), Doux de Ragousa (Ragusa), Kephale de Ston (Ston), Arconte de Zara (Zadar), Doux de Spalathos (Split); pasar 1 turno en Zadar."
    },
    
    Title:new{
        anc = "doux_of_sikelias",
        regions = {190,174,183,162},
        reqs = {culture = {"greek"}},
        reqsdesc = "Controlar Kephale de Kalavrias (Cosenza), Kephale de Siracusa (Siracusa), Kephale de Mesina (Mesina), Kephale de Palermo (Palermo); pasar 1 turno en Siracusa."
    },
    
    Title:new{
        anc = "doux_of_makedonia_theme",
        regions = {118,132,131,121},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere Kephale de Christoupolis (Christoupolis), Kephale de Didymoteichon (Didymoteichon), Sebastocrátor de Filipópolis (Plovdiv), y luego pasar 1 turno en Adrianópolis."
    },
    
    Title:new{
        anc = "strategos_of_hellas_theme",
        regions = {175,173,160,172},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere que la facción controle los títulos: Sebastokrator de Tesalia (Neopatria), Kephale de la Gran Valaquia (Larissa), Kephale de Eubea (Negroponte), pasar 1 turno en Atenas."
    },
    
    Title:new{
        anc = "doux_of_thrace",
        regions = {117,127,148},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Kallipolis (Gallipoli), Kephale de Messembria (Nesebar), Kephale de Raidestos (Raidestos), pasar 1 turno en Raidestos."
    },
    
    Title:new{
        anc = "doux_of_boulgaria",
        regions = {115,123,119,138,129,122,107,101},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere Kephale de Petrizen (Prizren), Kephale de Estipeon (Stip), Kephale de Prilep (Prilep), Kephale de Achrida (Ohrid), Déspota de Vidin (Vidin), Sebastocrátor de Serdica (Sredets), Kephale de Tzepaina (Tsepina), Kephale de Hisarya (Lovets); pasar 1 turno en Skopie (Skoupoi)."
    },
    
    Title:new{
        anc = "doux_of_dyrrachion",
        regions = {120,134,124},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Lissos (Kruje), Kephale de Scutari (Skadar), pasar 1 turno en Durazzo."
    },
    
    Title:new{
        anc = "doux_of_paristrion",
        regions = {96,108,102,68,91},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Odessos (Varna), Kephale de Tarnovo (Tarnovo), Kephale de Nicopolis (Nikopol), Kephale de Krounoi (Karvuna), pasar 1 turno en Drastar (Silistra)."
    },
    
    Title:new{
        anc = "doux_of_thessalonika",
        regions = {139,142,151},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Berroia (Berroia), Déspota de Serres (Serrai), Déspota de Tesalónica (Salonica); pasar 1 turno en Salonica."
    },
    
    Title:new{
        anc = "doux_of_boukellarion",
        regions = {153,133},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Boli (Bolu), Kephale de Ancyra (Angora), pasar 1 turno en Angora."
    },
    
    Title:new{
        anc = "doux_of_samos",
        regions = {177,189,181,171},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Esmirna (Smyrna), Kephale de Tralles (Guzelhisar), Kephale de Magnesia (Manisa), Doux de Mylasa y Melaundion (Milas); pasar 1 turno en Smyrna."
    },
    
    Title:new{
        anc = "doux_of_thrakesion",
        regions = {179,165,180,170},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Pérgamo (Bergama), Kephale de Filadelfia, Kephale de Laodicea (Ladik), Kephale de Ousakeion (Usak); pasar 1 turno en Filadelfia."
    },
    
    Title:new{
        anc = "doux_of_cibyrrhaeots",
        regions = {197,192,195,194,191},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Rodas (Rhodes), Kephale de Cos (Kos), Kephale de Atalia (Adalia), Kephale de Coracesium (Alaiye), Kephale de Makri (Beskaza); pasar 1 turno en Adalia."
    },
    
    Title:new{
        anc = "strategos_of_mylasa",
        regions = {194,195,189},
        reqs = {culture = {"greek"}},
        reqsdesc = ""
    },
    
    Title:new{
        anc = "doux_of_anatolikon",
        regions = {166,176,185,168},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Iconium (Konya), Kephale de Philomelion (Aksehir), Kephale de Polydorion (Burdur), Kephale de Akroinon (Kara Hissar), pasar 1 turno en Kara Hissar."
    },
    
    Title:new{
        anc = "doux_of_seleucia",
        regions = {193},
        reqs = {culture = {"greek"}},
        reqsdesc = "Pasar 1 turno en Karaman."
    },
    
    Title:new{
        anc = "doux_of_pephlagonia",
        regions = {126,128,146},
        reqs = {culture = {"greek"}},
        reqsdesc = "Requiere los títulos: Kephale de Gangra (Kangri), Kephale de Amastris (Amastri), Kephale de Kastamone (Kastamonu), pasar 1 turno en Kangri."
    },
    
    Title:new{
        anc = "despot_of_morea",
        regions = {182,184,196,188,186},
        reqs = {excludereligion = {"islam","heretic","catholic","hussite"}},
        reqsdesc = "Debe controlar los siguientes títulos: Kephale de Corinto (Corinto), Kephale de Patras (Patras), Kephale de Andravida (Andreville), Kephale de Modon (Modon), y luego pasar 1 turno en Mystras."
    },
    
    Title:new{
        anc = "despot_of_epirus",
        regions = {141,169,159},
        reqs = {excludereligion = {"islam","heretic"}},
        reqsdesc = "Debe controlar los siguientes 2 títulos: Déspota de Valona (Valona), Déspota de Angelokastron y Lepanto (Lepanto), y luego pasar 1 turno en Ioannina."
    },
},
    
--========================
-- Islamic Titles
--========================
["Títulos islámicos"] = {
    
    Title:new{
        anc = "crown_kayser_of_rum",
        regions = {
            171,164,181,189,195,194,168,158,145,133,
            126,146,153,161,156,157,121,148,132,131,
            127,151,175,182,184,188,196,102,86,108,
            101,96,117,68,118,119,122,107,136
        },
        reqs = {religion = {"islam"}},
        reqsdesc = "Debe ser una facción Islámica, el líder de facción debe pasar 1 turno en Constantinopla. \nRequiere Beylerbey de Rumelia, Beylerbey de Anatolia."
    },
    
    Title:new{
        anc = "beylerbey_of_rumelia",
        regions = {121,148,132,131,127,151,175,182,184,188,196,102,86,108,101,96,117,68,118,119,122},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Adrianópolis (1 turno), Sanjakbey de Edirne (Adrianople), Sanjakbey de Gelibolu (Kallipolis), Sanjakbey de Dimetoka (Didymoteichon), Sanjakbey de Vize (Raidestos), Sanjakbey de Kavala (Christoupolis), Sanjakbey de Selanik (Salonica), Sanjakbey de Agriboz (Athens), Sanjakbey de Balibadra (Patras), Sanjakbey de Gastouni (Andreville), Sanjakbey de Moton (Modon), Sanjakbey de Mezistre (Mystras), Sanjakbey de Nigbolu (Nikopol, Tarnovo, Lovets), Sanjakbey de Vidin (Bdin), Sanjakbey de Sofya (Sredets), Alaybey de Tarnovo Kaza (Tarnovgrad), Alaybey de Lovets Kaza (Lovets), Alaybey de Varna (Varna), Alaybey de Nesebar (Nesebar), Alaybey de Karvuna (Karvuna), Sanjakbey de Filibe (Plovdiv, Tsepina) y Sanjakbey de Üsküp (Skopje)."
    },
    
    Title:new{
        anc = "beylerbey_of_silistre",
        regions = {86,91,117,96,68,101,102,108},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Drastar.\nLa facción debe controlar los siguientes títulos: Sanjakbey de Silistre (Drastar, Karvuna, Varna, Nesebar), Sanjakbey de Vidin y Sanjakbey de Nigbolu (Nikopol)."
    },
    
    Title:new{
        anc = "beylerbey_of_budin",
        regions = {86,65,60,41,95,90,84,79,20,26,22},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Buda (pasar 1 turno).\nLa facción debe controlar los siguientes títulos: Sanjakbey de Vidin, Sanjakbey de Sirem (Ujlak), Sanjakbey de Pecuy (Pecs), Sanjakbey de Pojega (Pozega), Sanjakbey de Semendire (Nandorfehervar, Uzice, Branicevo), Sanjakbey de Debrecin, Sanjakbey de Pespirim (Veszprem) y Sanjakbey de Budin (Pest)."
    },
    
    Title:new{
        anc = "beylerbey_of_anatolia",
        regions = {171,164,181,189,195,194,168,158,145,133,126,146,153,161,156,157},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Angora (1 turno), Sanjakbey de Saruhan (Manisa), Sanjakbey de Kütahya (Kutahya), Sanjakbey de Aydin (Guzelhisar), Sanjakbey de Teke (Adalia), Sanjakbey de Kara Hissar (Kara Hissar), Sanjakbey de Sultamonu (Eskisehir), Sanjakbey de Koceali (Iznikmid), Sanjakbey de Bolu (Bolu), Sanjakbey de Kastamonu (Kastamonu), Sanjakbey de Kangri (Kangri), Sanjakbey de Angora (Angora), Sanjakbey de Alaiye (Alaiye), Sanjakbey de Karasi (Balik Hisar), Sanjakbey de Biga (Pegai) y Sanjakbey de Bursa (Bursa)."
    },
    
    Title:new{
        anc = "baylerbey_of_morea",
        regions = {182,184,196,188,186},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere los títulos: Sanjakbey de Balibadra (Patras), Sanjakbey de Gastouni (Andreville), Sanjakbey de Moton (Modon), Sanjakbey de Mezistre (Mystras), pasar 1 turno en Corinto."
    },
    
    Title:new{
        anc = "sanjakbey_of_filibe",
        regions = {118,122},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Filibe (pasar 1 turno). \nLa facción debe controlar el siguiente título: Alaybey de Tsepina Kaza."
    },
    
    Title:new{
        anc = "sanjakbey_of_silistre",
        regions = {91,117,96,68},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Drastar (pasar 1 turno).\nLa facción debe controlar los siguientes títulos: Alaybey de Varna, Alaybey de Nesebar y Alaybey de Karvuna."
    },
    
    Title:new{
        anc = "sanjakbey_of_nigbolu",
        regions = {101,102,108},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Nikopol (pasar 1 turno), Tarnovo y Lovets."
    },
    
    Title:new{
        anc = "sanjakbey_of_eflak",
        regions = {63,88,61,81,66},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Targoviste (pasar 1 turno). \nLa facción debe controlar los siguientes títulos: Alaybey de Yergogu Kaza, Alaybey de Ibrail Kaza, Alaybey de Severin Kaza, Bey de Turnu Nibayet."
    },
    
    Title:new{
        anc = "sanjakbey_of_bogdania",
        regions = {42,39,23,16},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Suceava (pasar 1 turno).\nLa facción debe controlar los siguientes títulos: Alaybey de Hotin, Alaybey de Akkerman Kaza, Alaybey de Kiliya Kaza."
    },
    
    Title:new{
        anc = "sanjakbey_of_ozi",
        regions = {42,25,39},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Ozu-Cale. La facción debe controlar los siguientes títulos: Alaybey de Akkerman Kaza, Alaybey de Kiliya Kaza."
    },
    
    Title:new{
        anc = "sanjakbey_of_semendire",
        regions = {95,90,84,79},
        reqs = {religion = {"islam"}},
        reqsdesc = "Requiere Nandorfehervar (pasar 1 turno). \nLa facción debe controlar los siguientes títulos: Alaybey de Uzice, Alaybey de Branicevo Kaza."
    },
},
    
}
    
local current_category = current_category or 1
local ancImgCache = {}
    
local prevsel;
local prevcat;
    
function mapDraw(regions)             --Function to edit and fill in the mapImage
        if regions then 
            if mapImage then
                if prevsel ~= selected or current_category ~= prevcat then
                    print("REDRAWING MAP")
                    mapImage:clearMapImage()
                    M2TWEOP.unloadTexture(mapid)
                    for i = 1, #regions do
                        mapImage:addRegionColor(regions[i],255,0,0,155)
                    end
                    mapx, mapy, mapid = mapImage:loadMapTexture(M2TWEOP.getModPath() .. "\\eopdata\\resources\\images\\mapregions.dds")
                end
            else
                mapImage = mapImageStruct.makeMapImage()
                for i = 1, #regions do
                    mapImage:addRegionColor(regions[i],255, 0, 0, 155)
                end
                mapx, mapy, mapid = mapImage:loadMapTexture(M2TWEOP.getModPath() .. "\\eopdata\\resources\\images\\mapregions.dds")
            end
        end
end
    
function ancMap:draw() -- to be placed in ImGui Draw function\
    --Setting Font
    ImGui.PushFont(Fonts.smallFont)
    --Local Variables
    ImGui.PushStyleColor(ImGuiCol.Text, 0.0, 0.0, 0.0, 1.0)
    local category_names = {}

    --Stores category names in an array to preserve the order
    for category, _ in pairs(titles) do
        table.insert(category_names, category)
    end
    ImGui.PushStyleVar(ImGuiStyleVar.ScrollbarSize,12)
    ImGui.PushStyleVar(ImGuiStyleVar.ItemSpacing, 0, 4)
    ImGui.PushStyleColor(ImGuiCol.FrameBg,0, 0, 0, 0)       --Set transparent background
    ImGui.PushStyleColor(ImGuiCol.WindowBg,  0, 0, 0, 0)
    ImGui.PushStyleColor(ImGuiCol.ChildBg,   0, 0, 0, 0)
    ImGui.PushStyleVar(ImGuiStyleVar.FrameBorderSize, 0)    --Set transparent window borders
    ImGui.SetNextWindowSize(980, 835)
    --ImGui.PushStyleColor(ImGuiCol.WindowBg, 237/255, 222/255, 190/255, 0.95)      --Sets background colors
    --ImGui.PushStyleColor(ImGuiCol.ChildBg, 237/255, 222/255, 190/255, 0.95)
    local shouldDraw;
    ImGui.SetNextWindowPos(1, -3)
    Draw.openAncMap, shouldDraw = ImGui.Begin("AncMapMain##MAPMAIN", Draw.openAncMap,bit.bor(ImGuiWindowFlags.NoDecoration,ImGuiWindowFlags.NoScrollWithMouse,ImGuiWindowFlags.NoBackground,ImGuiWindowFlags.NoMove))       --AncMap START
        ImGui.Image(Textures.Scroll.img, 950, 835)          --Setting background textures
        ImGui.SetCursorPos(45,270)
        ImGui.Image(Textures.InnerScroll.img,430,550)
        ImGui.SetCursorPos(65,433)
        ImGui.Image(Textures.Separator.img,399,20)
        ImGui.SetCursorPos(470,595)
        ImGui.Image(Textures.Separator.img,410,20)
        ImGui.SetCursorPos(60,46)
        ImGui.Image(Textures.InnerScroll.img,218,32)
    ImGui.SetCursorPos(65,50)
    local shouldDraw = ImGui.BeginChild("AncDescs",399,740,0,bit.bor(ImGuiWindowFlags.NoDecoration,ImGuiWindowFlags.NoBackground,ImGuiWindowFlags.NoScrollbar,ImGuiWindowFlags.NoScrollWithMouse)) --Anc Text Descriptions & Icons        
        ImGui.SetCursorPos(2,2)
        ImGui.PushStyleColor(ImGuiCol.PopupBg,0.92, 0.86, 0.72, 1.0)    --ComboBox formatting 
        ImGui.PushStyleColor(ImGuiCol.Header,1.0, 1.0, 1.0, 0.3)
        ImGui.PushStyleColor(ImGuiCol.HeaderHovered, 1.0, 1.0, 1.0, 0.2)
        ImGui.PushStyleColor(ImGuiCol.HeaderActive,  1.0, 1.0, 1.0, 0.4)
        ImGui.PushStyleVar(ImGuiStyleVar.FramePadding, 8, 3)
        ImGui.SetNextItemWidth(204)
        ImGui.SetWindowFontScale(1.5)
        if ImGui.BeginCombo("##AncCategoryCombo", category_names[current_category]) then --ComboBox for the Major Categories ("Catholic, Orthodox, HRE"...)
            ImGui.SetWindowFontScale(1.5)
            for i, name in ipairs(category_names) do 
                if ImGui.Selectable(name, i == current_category) then
                    current_category = i
                end
            end
            ImGui.SetWindowFontScale(1.0)
            ImGui.EndCombo()
        end
        ImGui.SetWindowFontScale(1.0)
        ImGui.PopStyleVar()
        ImGui.PopStyleColor(4)
        if prevcat ~= current_category then selected = 1 
            for i in ipairs(ancImgCache) do             --Unloads unused images from previous selected category
                local anc = ancImgCache[i]
                M2TWEOP.unloadTexture(anc.id)           --Clears ancImgCache
            end
            ancImgCache = {}
        end
        ImGui.SetCursorPos(0, 34)
        local shouldDraw = ImGui.BeginChild("TitleSelection##MAP",210,192,0,bit.bor(ImGuiWindowFlags.NoTitleBar,ImGuiWindowFlags.NoResize,ImGuiWindowFlags.NoCollapse,ImGuiWindowFlags.NoBackground))        --Title Selection subwindow
                --Sets color for selectables to varying transparencies of white
                ImGui.PushStyleColor(ImGuiCol.Header,1.0,1.0,1.0,0.3);
                ImGui.PushStyleColor(ImGuiCol.HeaderHovered, 1.0,1.0,1.0,0.2);
                ImGui.PushStyleColor(ImGuiCol.HeaderActive,  1.0,1.0,1.0,0.4);
            local currentcat = titles[category_names[current_category]]
            for i = 1, #currentcat do   --Setting the selectables for titles within active category ("Latin Emperor, Despot of Epirus"...)
                local anc = M2TWEOP.getAncillary(currentcat[i].anc)
                --ImGui.TextWrapped(M2TWEOP.getAncillary(currentcat[i].anc).localizedName)
                
                    if ancImgCache[i] and ancImgCache[i].id then
                        local startX = ImGui.GetCursorPosX()        --local variables for image wrapping
                        local startY = ImGui.GetCursorPosY()
                        
                        ImGui.Image(ancImgCache[i].id, ancImgCache[i].x, ancImgCache[i].y)  --Draws anc images
                        ImGui.SetCursorPos(startX, startY )
                        if ImGui.Selectable("##anc"..i, selected == i, 0 ,ancImgCache[i].x,ancImgCache[i].y) then
                            selected = i
                            thisAnc = M2TWEOP.getAncillary(currentcat[selected].anc)
                        end
                        if ImGui.IsItemHovered() then
                            ImGui.BeginTooltip()
                                ImGui.PushStyleColor(ImGuiCol.Text, 1.0, 1.0, 1.0, 1.0)
                                ImGui.SetWindowFontScale(1.6)
                                if anc then ImGui.Text(anc.localizedName) end
                                ImGui.PopStyleColor()
                                ImGui.SetWindowFontScale(1.0)
                            ImGui.EndTooltip()
                        end
                        if ancImgCache[i].x <= ImGui.GetContentRegionMax()-(startX+ancImgCache[i].x) then         --Wrapping for images
                            ImGui.SameLine()
                        end
                    else
                        if anc then
                            local x, y, id = M2TWEOP.loadTexture(largeAncPath(anc.imagePath))
                            ancImgCache[i] = {x = x or 0, y = y or 0, id = id}
                        else
                            ancImgCache[i] = {x = 0, y = 0, id = nil}
                        end
                        --print("LOADED ANC")
                    end
            end
            ImGui.PopStyleColor(3)
        ImGui.EndChild()
                  --ImGui.PushStyleVar(ImGuiStyleVar.FrameBorderSize, 0)    --Set transparent window borders
                ImGui.SetCursorPos(210,0)
                ImGui.BeginChild("AncIMG",189, 220,0,bit.bor(ImGuiWindowFlags.NoDecoration,ImGuiWindowFlags.NoBackground,ImGuiWindowFlags.NoScrollbar,ImGuiWindowFlags.NoScrollWithMouse))
                    local ancImg = ancImgCache[selected]
                    if ancImg and ancImg.id then
                        ImGui.SetCursorPos((ImGui.GetWindowWidth()-ancImg.x)/2-5,(ImGui.GetWindowHeight()-ancImg.y)/2-20)
                        local startpos = ImGui.GetCursorPosX()
                        --Drawing the selected ancillary and its frame
                        ImGui.Image(ancImg.id, ancImg.x*1.2, ancImg.y*1.2)
                        ImGui.SetCursorPos(startpos-12*1.2,ImGui.GetCursorPosY()-(ancImg.y+12)*1.2)
                        ImGui.Image(Textures.portraitFrame.img,87*1.2,82*1.2)
                        --Printing the ancillary's name and centering
                        if thisAnc then
                            CenteredWrappedText(thisAnc.localizedName)
                        end
                    else
                        ImGui.SetWindowFontScale(1.5)
                        ImGui.Text("BUG")
                        ImGui.SetWindowFontScale(1.0)
                    end
                ImGui.EndChild()
                if thisAnc then
                    ImGui.SetCursorPos(5, 236)
                    local shouldDraw = ImGui.BeginChild("ANCEFFECTS##TEXT",380,144,0,bit.bor(ImGuiWindowFlags.NoTitleBar,ImGuiWindowFlags.NoResize,ImGuiWindowFlags.NoCollapse,ImGuiWindowFlags.NoBackground))    --Ancillary effects text subwindow
                        ImGui.SetWindowFontScale(1.6)
                        local effectsDesc =string.gsub(string.gsub(thisAnc.effectsDescription,"%b()",""), "%%", "%%%%") 
                        ImGui.TextWrapped(effectsDesc) --Replaces % symbol for %%, to prevent formatting issues
                        ImGui.SetWindowFontScale(1.0)
                    ImGui.EndChild()
                    ImGui.SetCursorPos(5, 404)
                    local shouldDraw = ImGui.BeginChild("ANCDESC##TEXT",380,332,0,bit.bor(ImGuiWindowFlags.NoTitleBar,ImGuiWindowFlags.NoResize,ImGuiWindowFlags.NoCollapse,ImGuiWindowFlags.NoBackground))           --Ancillary text description subwindow
                        ImGui.SetWindowFontScale(1.6)
                        ImGui.TextWrapped(thisAnc.description)
                        ImGui.SetWindowFontScale(1.0)
                    ImGui.EndChild()
                end
        ImGui.EndChild()
    
    
    
        ImGui.SetCursorPos(980-439-70,50)           --Eyeballed this for now, will be adjusted later if found to be necessary
        local shouldDraw = ImGui.BeginChild("Map##MAIN",434,834,0,bit.bor(ImGuiWindowFlags.NoDecoration,ImGuiWindowFlags.NoScrollWithMouse,ImGuiWindowFlags.NoBackground))    --Central Subwindow for Map and requirement descriptions
            ImGui.BeginChild("MAPIMG##IMG",434,350,0,bit.bor(ImGuiWindowFlags.NoDecoration,ImGuiWindowFlags.NoScrollWithMouse,ImGuiWindowFlags.NoBackground,ImGuiWindowFlags.NoScrollbar))             --MapImage Subwindow
                if selected then mapDraw(currentcat[selected].regions) end               
                if mapImage then 
                    ImGui.SetCursorPos(-3,9) 
                    ImGui.Image(Textures.InnerScroll.img,(Textures.InnerScroll.x)*1.05,Textures.InnerScroll.y*0.92) 
                    ImGui.SetCursorPos((439-mapx)/2-5,18) 
                    ImGui.Image(mapid,mapx,mapy) end   --Draws shaded map highlighting required regions
            ImGui.EndChild()
            local shouldDraw = ImGui.BeginChild("Reqsdesc",415,200,0,bit.bor(ImGuiWindowFlags.NoDecoration,ImGuiWindowFlags.NoBackground))    --Requirement descriptions subwindow
                ImGui.SetWindowFontScale(1.8)
                ImGui.TextWrapped("REQUISITOS")
                ImGui.SetWindowFontScale(1.0)
                ImGui.BeginChild("Reqsdesctext",415,160,0,ImGuiWindowFlags.NoBackground)
                    ImGui.SetWindowFontScale(1.6)
                    if currentcat[selected].reqsdesc then
                        ImGui.TextWrapped(currentcat[selected].reqsdesc)
                    else
                        ImGui.Text("SIN DESCRIPCIÓN")
                    end
                    ImGui.SetWindowFontScale(1.0)
                ImGui.EndChild()
            ImGui.EndChild()
            local shouldDraw = ImGui.BeginChild("Available",410,190,0,bit.bor(ImGuiWindowFlags.NoDecoration,ImGuiWindowFlags.NoBackground))   --Faction availability Subwindow
                ImGui.SetWindowFontScale(1.8)
                ImGui.TextWrapped("DISPONIBILIDAD")
                ImGui.SetWindowFontScale(1.0)
    
                ImGui.BeginChild("AvailableIcons",410,115,0,ImGuiWindowFlags.NoBackground)
                    ImGui.SetWindowFontScale(1.2)
                    for i = 0, 28 do        --iterates thru faction ids for all except timurids, shadow serbia and slave (timurids = 29, slave = 30)
                        local fac = M2TW.campaign:getFactionByID(i)
                        if fac and currentcat[selected]:isAvailableFor(fac) and i ~= 5 then     -- shadow_serbia = 5
                            if facIcons[fac.name] then
                                local startX = ImGui.GetCursorPosX()    --local variables for image wrapping 
                                local startY = ImGui.GetCursorPosY()
                                local x, y , id = facIcons[fac.name].x,facIcons[fac.name].y,facIcons[fac.name].id
                                ImGui.Image(id,x,y)
                                if facIcons[fac.name].x <= ImGui.GetContentRegionMax()-(startX+facIcons[fac.name].x) then         --Wrapping for images
                                    ImGui.SameLine()
                                end
                                if ImGui.IsItemHovered() then       --Tooltips when hovered
                                    ImGui.BeginTooltip()
                                    ImGui.PushStyleColor(ImGuiCol.Text, 1.0, 1.0, 1.0, 1.0) --Set font color to white
                                    ImGui.SetWindowFontScale(1.6)
                                    ImGui.Text(fac.localizedName)
                                    ImGui.SetWindowFontScale(1.0)
                                    ImGui.PopStyleColor()
                                    ImGui.EndTooltip()
                                end
                                --ImGui.SetCursorPos(ImGui.GetCursorPosX()+5,ImGui.GetCursorPosY()+y/4)
                            else
                                loadFacIcon(fac.name)
                            end
                            --if facid then 
                                --ImGui.Image()
                            --end
                            --ImGui.TextWrapped(fac.localizedName)
                        end
                    end
                ImGui.EndChild()
            ImGui.EndChild()
            ImGui.EndChild()
        prevsel = selected
        prevcat = current_category
    
        --exit button texture
        ImGui.SetCursorPos(820*resMod.x, 730 * resMod.y)
        local xPos, yPos = ImGui.GetCursorPos()
        ImGui.Image(Textures.ButtonOkSeal.img, 130 * resMod.x, 110 * resMod.y)
        ImGui.SetCursorPos(xPos, yPos)
        ImGui.PopStyleVar(3)
        --Exit button, without texture in this instance because it needed to be bigger than the button
        Draw:tsCustomButton("##RCMainExitButton", 835*resMod.x, 740*resMod.y, 100*resMod.x, 80*resMod.y,
            function()
                if Draw.grandFiefButton.animPlaying == true then
                    Draw.grandFiefButton:Stop()
                end
                Draw.openAncMap = false
            end,
            "BUTTON_DOWN", {}, "Cerrar este pergamino")
    ImGui.End()
    ImGui.PopStyleColor(4)
    ImGui.SetWindowFontScale(1.0)
    ImGui.PopFont()
end
return ancMap;
