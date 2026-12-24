--FactionalTitles.lua
        
local Context = require('GameContext')
        
local factional_Titles = {
    kantakouzenos = {
		count = "Kephalikevon",
		countHeir = "Topoteretes",
		county = "Politeia",          
		duke = "Arconte",
		dukeHeir = "Synarchontas",
		duchy = "Arcontado",          
        king = "Déspota",
		kingHeir = "Kaesaras",
        kingdom = "Despotado",
		emperor = "Basileus",
		emperorHeir = "Symbasileus",
        Empire = "Imperio",
	},
byzantium = {
		count = "Kephalikevon",
		countHeir = "Topoteretes",
		county = "Politeia",          
		duke = "Arconte",
		dukeHeir = "Synarchontas",
		duchy = "Arcontado",          
        king = "Déspota",
		kingHeir = "Kaesaras",
        kingdom = "Despotado",
		emperor = "Basileus",
		emperorHeir = "Symbasileus",
		empire = "Imperio",
	},
    aydin = {
        count = "Aga",
        countHeir = "Aga Oglu",
        county = "Agalik",
        duke = "Bey",
        dukeHeir = "Beyzade",
        duchy = "Beylik",
        king = "Sultán",
        kingHeir = "Sehzade",
        kingdom = "Sultanato",
        emperor = "Sultán de Sultanes",
        emperorHeir = "Sehzade",
        empire = "Gran Sultanato",
	},
    ottoman = {
        count = "Aga",
        countHeir = "Aga Oglu",
        county = "Agalik",
        duke = "Bey",
        dukeHeir = "Beyzade",
        duchy = "Beylik",
        king = "Sultán",
        kingHeir = "Sehzade",
        kingdom = "Sultanato",
        emperor = "Sultán de Sultanes",
        emperorHeir = "Sehzade",
		empire = "Imperio",
	},
    karaman = {
        count = "Aga",
        countHeir = "Aga Oglu",
        county = "Agalik",
        duke = "Bey",
        dukeHeir = "Beyzade",
        duchy = "Beylik",
        king = "Sultán",
        kingHeir = "Sehzade",
        kingdom = "Sultanato",
        emperor = "Sultán de Sultanes",
        emperorHeir = "Sehzade",
        empire = "Gran Sultanato",
	},
    tatars = {
        count = "Noyan",
        countHeir = "Tarkhan",
        county = "Ulus",
        duke = "Beg",
        dukeHeir = "Tarkhan",
        duchy = "Beglik",
        king = "Khan",
        kingHeir = "Khanzada",
        kingdom = "Kanato",
        emperor = "Khagan",
        emperorHeir = "Khanzada",
        empire = "Kaganato",
	},
	serbia = {
		count = "Zupan",
		countHeir = "Vlastelin",
		county = "Zupanato",
		duke = "Déspota",
		dukeHeir = "Zupán",
		duchy = "Despotado",
		king = "Kralj",
		kingHeir = "Knez",
		kingdom = "Reino",
		emperor = "Zar",
		emperorHeir = "Knez",
		empire = "Zarato",
	},
    bulgaria = {
		count = "Boyardo",
		countHeir = "Zupán",
		county = "Boyardato",
		duke = "Déspota",
        dukeHeir = "Knyaz",
		duchy = "Despotado",
        king = "Kral",
        kingHeir = "Knyaz",
		kingdom = "Reino",
		emperor = "Zar",
        emperorHeir = "Knyaz",
		empire = "Zarato",
	},
	wallachia = {
		count = "Boyardo",
		countHeir = "Zupán",
		county = "Boyardato",
		duke = "Voivoda",
		dukeHeir = "Cneaz",
		duchy = "Voivodato",
		king = "Príncipe",
		kingHeir = "Voivoda",
		kingdom = "Principado",
		emperor = "Zar",
		emperorHeir = "Crai",
		empire = "Zarato",
	},
	moldova = {
		count = "Boyardo",
		countHeir = "Zupán",
		county = "Boyardato",
		duke = "Voivoda",
		dukeHeir = "Cneaz",
		duchy = "Voivodato",
		king = "Príncipe",
		kingHeir = "Voivoda",
		kingdom = "Principado",
		emperor = "Zar",
		emperorHeir = "Crai",
		empire = "Zarato",
	},
	bosnia = {
		count = "Zupan",
		countHeir = "Vlastelin",
		county = "Zupanato",
		duke = "Veliki Zupán",         -- mantener, es el título histórico
		dukeHeir = "Zupán",
		duchy = "Gran Zupanato",
		king = "Ban",
		kingHeir = "Knez",
		kingdom = "Banato",            -- "Banate" → banato, forma española consolidada
		emperor = "Kralj",
		emperorHeir = "Knez",
		empire = "Reino",              -- "Kingdom" → reino, mismo criterio que serbia
	},
	ragusa = {
		count = "Consejero",
		countHeir = "Patricio Mayor",
		county = "Ciudad-estado",
		duke = "Rector",               -- mantener, es el título histórico de Ragusa
		dukeHeir = "Consejero",
		duchy = "República",
		king = "Rector",
		kingHeir = "Consejero",
		kingdom = "Ducado",
		emperor = "Rector y Káiser",
		emperorHeir = "Cónsul",
		empire = "Imperio",
	},
	venice = {
		count = "Dogo",
		countHeir = "Patricio Mayor",
		county = "Ciudad-estado",
		duke = "Dogo",
		dukeHeir = "Consejero",
		duchy = "República",
		king = "Dogo",
		kingHeir = "Gran Consejero",
		kingdom = "Ducado",
		emperor = "Gran Dogo",
		emperorHeir = "Gran Consejero",
		empire = "Talasocracia",
	},
	genoa = {
		count = "Dogo",
		countHeir = "Patricio Mayor",
		county = "Ciudad-estado",
		duke = "Dogo",
		dukeHeir = "Consejero",
		duchy = "República",
		king = "Dogo",
		kingHeir = "Consejero",
		kingdom = "Ducado",
		emperor = "Gran Dogo",
		emperorHeir = "Consejero Mayor",
		empire = "Talasocracia",
	},
	florence = {
		count = "Podestà",             -- mantener con tilde italiana
		countHeir = "Gonfaloniére",    -- mantener con tilde
		county = "Ciudad-estado",
		duke = "Podestà",
		dukeHeir = "Gonfaloniére",
		duchy = "República",
		king = "Duque",
		kingHeir = "Signore",
		kingdom = "Ducado",
		emperor = "Gran Duque",
		emperorHeir = "Conde",
		empire = "Imperio",
	},
	milan = {
        count = "Conte",
		countHeir = "Cavaliere",        -- mantener, es término italiano consolidado
		county = "Condado",
		duke = "Signore",
		dukeHeir = "Podestà",
		duchy = "Ducado",
		king = "Gran Signore",
		kingHeir = "Signore",
        kingdom = "Archiducado",
		emperor = "Gran Duque",
		emperorHeir = "Conde",
		empire = "Imperio",
	},
    naples = {
		count = "Zot",
		countHeir = "Zot i Ri",
		county = "Condado",
        duke = "Duque",
		dukeHeir = "Zot",
		duchy = "Ducado",
		king = "Kral",
		kingHeir = "Príncipe",
		kingdom = "Reino",
		emperor = "Gran Déspota",
		emperorHeir = "Príncipe",
		empire = "Imperio",
	},
	trinacria = {
		count = "Zot",
		countHeir = "Zot i Ri",
		county = "Condado",
        duke = "Duque",
		dukeHeir = "Zot",
		duchy = "Ducado",
		king = "Kral",
		kingHeir = "Príncipe",
		kingdom = "Reino",
		emperor = "Gran Déspota",
		emperorHeir = "Príncipe",
		empire = "Imperio",
	},
    achaia = {
        count = "Graf",
        countHeir = "Señor",
        county = "Condado",
		duke = "Príncipe",
        dukeHeir = "Conde",
		duchy = "Principado",
		king = "Kral",
		kingHeir = "Príncipe",
		kingdom = "Reino",
		emperor = "Gran Déspota",
		emperorHeir = "Príncipe",
		empire = "Imperio",
	},
    croatia = {
		count = "Zot",
		countHeir = "Zot i Ri",
		county = "Condado",
        duke = "Duque",
		dukeHeir = "Zot",
		duchy = "Ducado",
		king = "Kral",
		kingHeir = "Príncipe",
		kingdom = "Reino",
		emperor = "Gran Déspota",
		emperorHeir = "Príncipe",
		empire = "Imperio",
	},
    hungary = {
		count = "Zot",
		countHeir = "Zot i Ri",
		county = "Condado",
        duke = "Duque",
		dukeHeir = "Zot",
		duchy = "Ducado",
		king = "Kral",
		kingHeir = "Príncipe",
		kingdom = "Reino",
		emperor = "Gran Déspota",
		emperorHeir = "Príncipe",
		empire = "Imperio",
	},
    bohemia = {
        count = "Graf",
        countHeir = "Burggraf",
        county = "Condado",
        duke = "Duque",
		dukeHeir = "Zot",
		duchy = "Ducado",
		king = "Kral",
		kingHeir = "Príncipe",
		kingdom = "Reino",
		emperor = "Gran Déspota",
		emperorHeir = "Príncipe",
		empire = "Imperio",
	},
    austria = {
		count = "Zot",
		countHeir = "Zot i Ri",
		county = "Condado",
        duke = "Duque",
		dukeHeir = "Zot",
		duchy = "Ducado",
        king = "Archiduque",
        kingHeir = "Conde",
        kingdom = "Archiducado",
		emperor = "Kaiser",                
		emperorHeir = "Príncipe",
		empire = "Imperio",
	},
    bavaria = {
		count = "Zot",
		countHeir = "Zot i Ri",
		county = "Condado",
        duke = "Duque",
		dukeHeir = "Zot",
		duchy = "Ducado",
		king = "Kral",
		kingHeir = "Príncipe",
		kingdom = "Reino",
		emperor = "Kaiser",                
		emperorHeir = "Príncipe",
		empire = "Imperio",
	},
	switzerland = {
		count = "Landammann",
		countHeir = "Ammann",  
		county = "Cantón",                
		duke = "Schultheiss",
		dukeHeir = "Landammann",
		duchy = "Confederación",     
		king = "Schultheiss",
		kingHeir = "Landammann",
		kingdom = "Gran Confederación",
		emperor = "Kaiser",                
		emperorHeir = "Príncipe",
		empire = "Imperio",
	},
	albania = {
		count = "Zot",
		countHeir = "Zot i Ri",
		county = "Condado",
		duke = "Príncipe",
		dukeHeir = "Zot",
		duchy = "Principado",
		king = "Kral",
		kingHeir = "Príncipe",
		kingdom = "Reino",
		emperor = "Gran Déspota",
		emperorHeir = "Príncipe",
		empire = "Imperio",
	},
    rhodes = {    --doesn't change
        count = "unused",
        countHeir = "unused",
        county = "unused",
        duke = "unused",
        dukeHeir = "unused",
        duchy = "unused",
        king = "unused",
        kingHeir = "unused",
        kingdom = "unused",
        emperor = "unused",
        emperorHeir = "unused",
        empire = "unused",
	},
    papal_states = {    --doesn't change
        count = "unused",
        countHeir = "unused",
        county = "unused",
        duke = "unused",
        dukeHeir = "unused",
        duchy = "unused",
        king = "unused",
        kingHeir = "unused",
        kingdom = "unused",
        emperor = "unused",
        emperorHeir = "unused",
        empire = "unused",
	},
     timurids = {    --doesn't change
        count = "Aga",
        countHeir = "Aga oglu",
        county = "Agalik",
        duke = "Bey",
        dukeHeir = "Beyzade",
        duchy = "Beylik",
        king = "Sultán",
        kingHeir = "Sehzade",
        kingdom = "Sultanato",
        emperor = "Sultán de Sultanes",
        emperorHeir = "Sehzade",
        empire = "Gran Sultanato",
	},
    shadow_serbia = {
		count = "Zupan",
        countHeir = "Mladi Zupan",
		county = "Zupanato",
		duke = "Déspota",
		dukeHeir = "Zupán",
		duchy = "Despotado",
        king = "Déspota",
		kingHeir = "Knez",
        kingdom = "Despotado",
		emperor = "Zar",
        emperorHeir = "Kralj",
		empire = "Zarato",
	},
        
        
}
        
        
function factional_Titles.kantakouzenos:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("kantakouzenos");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta griega", "Líder rebelde", "Comandante"
    end
        
    M2TWEOP.logGame("Checking if civil war is over");
    if(M2TWEOP.getScriptCounter("CIVIL_WAR_KANTAKOUZENOS3") == 0 and M2TWEOP.getScriptCounter("CIVIL_WAR_BYZANTIUM3") == 0) then
        --print(" Roman Civil war not over")
        return "Imperio Romano - Cantacuceno", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
    M2TWEOP.logGame("Checking if civil war not over done");
    --- UNIQUE TITLES --
    if(M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name
    or factionStruct.leader.fullName == "Ioannes Kantakouzenos") then
        return "Imperio Romano", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(M2TW.campaign:getSettlementByName("Ioannina").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Ioannina").isCapital) then
        return "Despotado de Epiro", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Mystras").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Mystras").isCapital) then
        return "Despotado de Morea", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Salonica").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Salonica").isCapital) then
        return "Despotado de Tesalónica", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    ----------
        
    if(factionStruct.settlementsNum > 4) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
    M2TWEOP.logGame("Exiting factionalTitles");
end
        
        
function factional_Titles.byzantium:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("byzantium");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta griega", "Líder rebelde", "Comandante"
    end
        
    M2TWEOP.logGame("Checking if civil war is over");
    if(M2TWEOP.getScriptCounter("CIVIL_WAR_KANTAKOUZENOS3") == 0 and M2TWEOP.getScriptCounter("CIVIL_WAR_BYZANTIUM3") == 0) then
        M2TWEOP.logGame("Roman Civil war not over. Defaulting to starting names");
        return "Imperio Romano - Regencia", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
    --M2TWEOP.logGame("Checking if civil war not over done");
    --- UNIQUE TITLES --
    if(M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Imperio Romano", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if((M2TW.campaign:getSettlementByName("Ioannina").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Ioannina").isCapital)
    or (M2TW.campaign:getSettlementByName("Lepanto").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Lepanto").isCapital)) then
        return "Despotado de Epiro", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Mystras").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Mystras").isCapital) then
        return "Despotado de Morea", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Salonica").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Salonica").isCapital) then
        return "Despotado de Tesalónica", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    ----------
        
    if(factionStruct.settlementsNum > 4) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
    M2TWEOP.logGame("Exiting factionalTitles");
end
        
        
function factional_Titles.aydin:determineTitle()
    M2TWEOP.logGame("ENTERED factional_Titles.aydin:determineTitle");
        
    local factionStruct = M2TW.campaign:getFaction("aydin");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta tribal túrquica", "Aga", "Gazi"
    end
        
        
    --- UNIQUE TITLES --
    if(M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Konya").ownerFaction.name == factionStruct.name) then
        return "Sultanato Aydínida de Rum", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    ----------
        
    if(factionStruct.settlementsNum > 10
    and M2TW.campaign:getSettlementByName("Guzelhisar").isCapital) then
        return tostring(factional_Titles[factionStruct.name].kingdom) .. " de " .. "Aydin", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 10) then
        return tostring(factional_Titles[factionStruct.name].kingdom) .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and M2TW.campaign:getSettlementByName("Guzelhisar").isCapital) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Aydin"), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
        if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
        
    M2TWEOP.logGame("RETURNED NOTHING FROM factional_Titles.aydin:determineTitle");
end
        
        
function factional_Titles.ottoman:determineTitle()
    M2TWEOP.logGame("ENTERED factional_Titles.ottoman:determineTitle");
        
    local factionStruct = M2TW.campaign:getFaction("ottoman");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta tribal túrquica", "Aga", "Gazi"
    end
        
    --- UNIQUE TITLES --
    if(factionStruct.settlementsNum > 20
    and (M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
        or M2TW.campaign:getSettlementByName("Adrianople").ownerFaction.name == factionStruct.name)) then
        return "Sultanato Otomano", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(M2TW.campaign:getSettlementByName("Konya").ownerFaction.name == factionStruct.name
    and factionStruct.settlementsNum > 10) then
        return "Sultanato Otomano de Rum", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    ----------
        
    if(factionStruct.settlementsNum > 16
    and string.find(factionStruct.leader.fullName, "Osmanoglu")) then
        return "Sultanato Otomano", factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 16) then
        return tostring(factional_Titles[factionStruct.name].kingdom) .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and string.find(factionStruct.leader.fullName, "Osmanoglu")
    or M2TW.campaign:getSettlementByName("Bursa").ownerFaction.name == factionStruct.name) then
        return "Beylik Otomano", factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
        if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
        
    M2TWEOP.logGame("RETURNED NOTHING FROM factional_Titles.ottoman:determineTitle");
end
        
        
function factional_Titles.karaman:determineTitle()
    M2TWEOP.logGame("ENTERED factional_Titles.karaman:determineTitle");
        
    local factionStruct = M2TW.campaign:getFaction("karaman");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta tribal túrquica", "Aga", "Gazi"
    end
        
        
    --- UNIQUE TITLES --
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Konya").ownerFaction.name == factionStruct.name)
    and factionStruct.settlementsNum > 10) then
        return "Sultanato Karamánida de Rum", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    ----------
        
    if(factionStruct.settlementsNum > 12
    and M2TW.campaign:getSettlementByName("Konya").isCapital) then
        return tostring(factional_Titles[factionStruct.name].kingdom) .. " de " .. "Rum", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 12) then
        return tostring(factional_Titles[factionStruct.name].kingdom) .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and M2TW.campaign:getSettlementByName("Konya").isCapital) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Karaman"), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
        if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
        
    M2TWEOP.logGame("RETURNED NOTHING FROM factional_Titles.aydin:determineTitle");
end
        
        
function factional_Titles.tatars:determineTitle()
    M2TWEOP.logGame("ENTERED factional_Titles.tatars:determineTitle");
        
    local factionStruct = M2TW.campaign:getFaction("tatars");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta tribal tártara", "Tarkhan", "Bagatur"
    end
        
        
    --- UNIQUE ------
        
    if(Context.currentYear < 1420 and factionStruct.settlementsNum > 2) then
        return "La Horda de Oro", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(Context.currentYear > 1419 and factionStruct.settlementsNum < 4) then
        return "Kanato de Crimea", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    ----------------
        
    if(factionStruct.settlementsNum > 25) then
        return tostring(factional_Titles[factionStruct.name].kingdom) .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 12) then
        return tostring(factional_Titles[factionStruct.name].kingdom) .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and (M2TW.campaign:getSettlementByName("Qirim").ownerFaction.name == factionStruct.name
    or   M2TW.campaign:getSettlementByName("Caffa").ownerFaction.name == factionStruct.name
    or   M2TW.campaign:getSettlementByName("Theodoro").ownerFaction.name == factionStruct.name)) then
        return "Kanato de Crimea", factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
        
    M2TWEOP.logGame("RETURNED NOTHING FROM factional_Titles.tatars:determineTitle");
end
        
        
function factional_Titles.serbia:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("serbia");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta serbia", "Líder rebelde", "Comandante"
    end
        
        
    --- UNIQUE TITLES --
    if(M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name) then
        return "Zarato de los Serbios y Romanos", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 15
    or (factionStruct.settlementsNum > 9
        and M2TW.campaign:getSettlementByName("Skopje").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Serrai").ownerFaction.name == factionStruct.name)
        ) then
        return "Zarato de Serbia", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 9) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Serbia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end    
        
    if((M2TW.campaign:getSettlementByName("Ioannina").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Ioannina").isCapital)
    or (M2TW.campaign:getSettlementByName("Lepanto").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Lepanto").isCapital)) then
        return "Despotado de Epiro", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Salonica").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Salonica").isCapital) then
        return tostring("Despotado" .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Larissa").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Larissa").isCapital) then
        return tostring("Despotado" .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Kastoria").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Kastoria").isCapital) then
        return tostring("Despotado" .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
    ----------
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.bulgaria:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("bulgaria");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta búlgara", "Líder rebelde", "Comandante general"
    end
        
        
    --- UNIQUE TITLES ---
    if(M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name) then
        return "Zarato de los Búlgaros y los Romanos", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 6
    and (M2TW.campaign:getSettlementByName("Tarnovo").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Ohrid").ownerFaction.name == factionStruct.name)) then
        return "Zarato de Bulgaria", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
   if(M2TW.campaign:getSettlementByName("Bdin").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Bdin").isCapital) then
        return tostring("Zarato" .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Salonica").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Salonica").isCapital) then
        return tostring("Zarato" .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 9) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Bulgaria"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if((M2TW.campaign:getSettlementByName("Ioannina").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Ioannina").isCapital)
    or (M2TW.campaign:getSettlementByName("Lepanto").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Lepanto").isCapital)) then
        return "Despotado de Epiro", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    -----------------------
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.wallachia:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("wallachia");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta valaca", "Líder rebelde", "Comandante"
    end
        
        
    --- UNIQUE TITLES ---
    if(M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name) then
        return "Zarato de Rumania", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 19
    and M2TW.campaign:getSettlementByName("Theodoro").ownerFaction.name == factionStruct.name
    and (M2TW.campaign:getSettlementByName("Arges").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Targoviste").ownerFaction.name == factionStruct.name)
    and (M2TW.campaign:getSettlementByName("Tarnovo").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Ohrid").ownerFaction.name == factionStruct.name)) then
        return "Zarato de los Valacos, Búlgaros y Rusos", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 12
    and (M2TW.campaign:getSettlementByName("Tarnovo").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Ohrid").ownerFaction.name == factionStruct.name)) then
        return "Zarato de los Valacos y Búlgaros", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 12
    and (M2TW.campaign:getSettlementByName("Theodoro").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Targoviste").ownerFaction.name == factionStruct.name)) then
        return "Zarato de los Valacos y Rusos", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 9
    and (M2TW.campaign:getSettlementByName("Fagaras").ownerFaction.name == factionStruct.name
         and(M2TW.campaign:getSettlementByName("Kronstadt").ownerFaction.name == factionStruct.name
             or M2TW.campaign:getSettlementByName("Gyulafehervar").ownerFaction.name == factionStruct.name
             or M2TW.campaign:getSettlementByName("Beszterce").ownerFaction.name == factionStruct.name))
    and (M2TW.campaign:getSettlementByName("Arges").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Targoviste").ownerFaction.name == factionStruct.name)
    and (M2TW.campaign:getSettlementByName("Targu_Neamt").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Suceava").ownerFaction.name == factionStruct.name)) then
        return tostring("Gran " .. factional_Titles[factionStruct.name].kingdom .. " de " .. "Valaquia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 9
    and (M2TW.campaign:getSettlementByName("Fagaras").ownerFaction.name == factionStruct.name
         and(M2TW.campaign:getSettlementByName("Kronstadt").ownerFaction.name == factionStruct.name
             or M2TW.campaign:getSettlementByName("Gyulafehervar").ownerFaction.name == factionStruct.name
             or M2TW.campaign:getSettlementByName("Beszterce").ownerFaction.name == factionStruct.name))
    and (M2TW.campaign:getSettlementByName("Arges").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Targoviste").ownerFaction.name == factionStruct.name)) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Valaquia y Transilvania"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 9
    and (M2TW.campaign:getSettlementByName("Arges").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Targoviste").ownerFaction.name == factionStruct.name)
    and (M2TW.campaign:getSettlementByName("Targu_Neamt").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Suceava").ownerFaction.name == factionStruct.name)) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Valaquia y Moldavia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 3
    and (M2TW.campaign:getSettlementByName("Arges").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Targoviste").ownerFaction.name == factionStruct.name)) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Valaquia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Fagaras").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Kronstadt").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Gyulafehervar").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Beszterce").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Transilvania"), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if((M2TW.campaign:getSettlementByName("Karvuna").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Karvuna").isCapital)) then
        return "Despotado de Dobruja", "Déspota", "Boyardo";
    end
        
    if((M2TW.campaign:getSettlementByName("Halicz").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Halicz").isCapital)) then
        return "Principado de Galicia-Volinia", "Príncipe", "Comes";
    end
        
    -----------------------
        
    if(factionStruct.settlementsNum > 2) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.moldova:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("moldova");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta moldava", "Líder rebelde", "Comandante"
    end
        
        
    --- UNIQUE TITLES ---
    if(M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name) then
        return "Zarato de Rumania", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 19
    and M2TW.campaign:getSettlementByName("Theodoro").ownerFaction.name == factionStruct.name
    and (M2TW.campaign:getSettlementByName("Arges").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Suceava").ownerFaction.name == factionStruct.name)
    and (M2TW.campaign:getSettlementByName("Tarnovo").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Targoviste").ownerFaction.name == factionStruct.name)) then
        return "Zarato de la Gran Moldavia", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 14
    and (M2TW.campaign:getSettlementByName("Theodoro").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Suceava").ownerFaction.name == factionStruct.name)) then
        return "Zarato de los Moldavos y Rusos", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 10
    and (M2TW.campaign:getSettlementByName("Arges").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Targoviste").ownerFaction.name == factionStruct.name)
    and (M2TW.campaign:getSettlementByName("Targu_Neamt").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Suceava").ownerFaction.name == factionStruct.name)
    and (M2TW.campaign:getSettlementByName("Fagaras").ownerFaction.name == factionStruct.name
         and(M2TW.campaign:getSettlementByName("Kronstadt").ownerFaction.name == factionStruct.name
             or M2TW.campaign:getSettlementByName("Gyulafehervar").ownerFaction.name == factionStruct.name
             or M2TW.campaign:getSettlementByName("Beszterce").ownerFaction.name == factionStruct.name))) then
        return tostring("Gran " .. factional_Titles[factionStruct.name].kingdom .. " de " .. "Moldavia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 9
    and (M2TW.campaign:getSettlementByName("Arges").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Targoviste").ownerFaction.name == factionStruct.name)
    and (M2TW.campaign:getSettlementByName("Targu_Neamt").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Suceava").ownerFaction.name == factionStruct.name)) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Moldavia y Valaquia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 9
    and (M2TW.campaign:getSettlementByName("Fagaras").ownerFaction.name == factionStruct.name
         and(M2TW.campaign:getSettlementByName("Kronstadt").ownerFaction.name == factionStruct.name
             or M2TW.campaign:getSettlementByName("Gyulafehervar").ownerFaction.name == factionStruct.name
             or M2TW.campaign:getSettlementByName("Beszterce").ownerFaction.name == factionStruct.name))
    and (M2TW.campaign:getSettlementByName("Targu_Neamt").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Suceava").ownerFaction.name == factionStruct.name)) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Moldavia y Transilvania"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 3
    and (M2TW.campaign:getSettlementByName("Targu_Neamt").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Suceava").ownerFaction.name == factionStruct.name)) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Moldavia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Fagaras").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Kronstadt").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Gyulafehervar").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Beszterce").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Transilvania"), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 2) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if((factionStruct.settlementsNum >= 1
        and M2TW.campaign:getSettlementByName("Karvuna").ownerFaction.name == factionStruct.name)) then
        return "Despotado de Dobruja", "Déspota", "Boyardo";
    end
        
    if((factionStruct.settlementsNum >= 1
        and M2TW.campaign:getSettlementByName("Halicz").ownerFaction.name == factionStruct.name)) then
        return "Principado de Galicia-Volinia", "Príncipe", "Comes";
    end
        
    -----------------------
        
    if(factionStruct.settlementsNum >= 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.bosnia:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("bosnia");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta bosnia", "Líder rebelde", "Comandante"
    end
        
        
    --- UNIQUE TITLES --
    if(M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name) then
        return "Zarato de los Eslavos y Romanos", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 19) then
        return "Zarato de Bosnia", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and M2TW.campaign:getSettlementByName("Bobovac").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Bosnia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
    ----------
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.ragusa:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("ragusa");
        
    --print("name: " .. factionStruct.name .. " settlementsNum: " .. factionStruct.settlementsNum);
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta ragusana", "Líder electo", "Capitán"
    end
        
        
    --- UNIQUE TITLES --
    if(M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Consejo Imperial de los Romanos", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 29) then
        return factional_Titles[factionStruct.name].empire .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
    ----------
        
    if(factionStruct.settlementsNum > 14) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.venice:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("venice");
        
    if factionStruct.settlementsNum < 1 then
        return "Alzamiento de condotieros", "Condottiero", "Teniente"
    end
        
        
    --- UNIQUE TITLES --
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Constantinople").isCapital)
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "República de los Romanos", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 29) then
        return factional_Titles[factionStruct.name].empire .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
    ----------
        
    if(factionStruct.settlementsNum > 14
    and factionStruct.capital.name == "Venezia") then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Venecia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 14) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and factionStruct.capital.name == "Venezia") then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Venecia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum >= 1
    and M2TW.campaign:getSettlementByName("Candia").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Candia").isCapital) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de Creta"), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1
    and factionStruct.capital.name == "Venezia") then
        return tostring(factional_Titles[factionStruct.name].country .. " de " .. "Venecia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.genoa:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("genoa");
        
    if factionStruct.settlementsNum < 1 then
        return "Alzamiento de condotieros", "Condottiero", "Teniente"
    end
        
        
    --- UNIQUE TITLES --
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Constantinople").isCapital)
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "República de los Romanos", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 29) then
        return factional_Titles[factionStruct.name].empire .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
    ----------
        
    if(factionStruct.settlementsNum > 14
    and M2TW.campaign:getSettlementByName("Genova").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Génova"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 14) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and M2TW.campaign:getSettlementByName("Genova").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Génova"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1
    and M2TW.campaign:getSettlementByName("Genova").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. "Génova"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.florence:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("florence");
        
    if factionStruct.settlementsNum < 1 then
        return "Alzamiento de condotieros", "Condottiero", "Teniente"
    end
        
        
    --- UNIQUE TITLES --
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Constantinople").isCapital)
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Imperium Romaniae", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 29) then
        return factional_Titles[factionStruct.name].empire .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
    ----------
        
    if(factionStruct.settlementsNum > 14
    and factionStruct.capital.name == "Firenze") then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Florencia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 14) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and factionStruct.capital.name == "Firenze") then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Florencia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1
    and factionStruct.capital.name == "Firenze") then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. "Florencia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.milan:determineTitle()
    local factionStruct = M2TW.campaign:getFaction("milan");
        
    if factionStruct.settlementsNum < 1 then
        return "Alzamiento de condotieros", "Condottiero", "Teniente"
    end
        
        
    --- UNIQUE TITLES --
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and factionStruct.capital.name == "Constantinople")
    or factionStruct.capital.name == "Rome") then
        return "Imperium Romaniae", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 29) then
        return factional_Titles[factionStruct.name].empire .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 19
    and((M2TW.campaign:getSettlementByName("Napoli").ownerFaction.name == factionStruct.name)
        and(M2TW.campaign:getSettlementByName("Milan").ownerFaction.name == factionStruct.name)
        and(M2TW.campaign:getSettlementByName("Ravenna").ownerFaction.name == factionStruct.name)
        and(M2TW.campaign:getSettlementByName("Firenze").ownerFaction.name == factionStruct.name))) then
        return "Reino de Italia", "Rey", "Príncipe";
    end
        
    if(factionStruct.settlementsNum > 19 
        and M2TW.campaign:getSettlementByName("Milan").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Brescia").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Parma").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Asti").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Verona").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Padova").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Como").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Pisa").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Bologna").ownerFaction.name == factionStruct.name 
        or factionStruct:ancillaryExists("crown_duke_of_milan") ) then
        return "Archiducado de Milán", "Archiduque", "Príncipe";
    end
        
    if( M2TW.campaign:getSettlementByName("Milan").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Brescia").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Parma").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Asti").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Verona").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Padova").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Como").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Pisa").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Bologna").ownerFaction.name == factionStruct.name ) then
        return "Ducado de Milán", "Duque", "Príncipe";
    end
        
    if(factionStruct.settlementsNum > 1 and M2TW.campaign:getSettlementByName("Milan").ownerFaction.name == factionStruct.name) then
        return "Señorío de Milán", factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
    ----------
        
    if(factionStruct.settlementsNum > 14) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
function factional_Titles.naples:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("naples");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta napolitana", "Líder rebelde", "Comandante general"
    end
        
        
    if(factionStruct.capital.name == "Constantinople"
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Imperium Romaniae", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 39
    and(M2TW.campaign:getSettlementByName("Napoli").ownerFaction.name == factionStruct.name)
    or(M2TW.campaign:getSettlementByName("Siracusa").ownerFaction.name == factionStruct.name)
    or(M2TW.campaign:getSettlementByName("Ravenna").ownerFaction.name == factionStruct.name)
    or(M2TW.campaign:getSettlementByName("Firenze").ownerFaction.name == factionStruct.name)) then
        return factional_Titles[factionStruct.name].empire .. " de Italia", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 39) then
        return factional_Titles[factionStruct.name].empire .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 19
    and(M2TW.campaign:getSettlementByName("Napoli").ownerFaction.name == factionStruct.name)
    or(M2TW.campaign:getSettlementByName("Siracusa").ownerFaction.name == factionStruct.name)
    or(M2TW.campaign:getSettlementByName("Ravenna").ownerFaction.name == factionStruct.name)
    or(M2TW.campaign:getSettlementByName("Firenze").ownerFaction.name == factionStruct.name)) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de Italia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 7
    and M2TW.campaign:getSettlementByName("Napoli").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Palermo").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Sicilia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
        
    if(factionStruct.settlementsNum > 5
    and M2TW.campaign:getSettlementByName("Napoli").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Nápoles"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 9) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 3
    and M2TW.campaign:getSettlementByName("Napoli").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Nápoles"), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Patras").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Patras").isCapital)
    or(M2TW.campaign:getSettlementByName("Corinth").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Corinth").isCapital)
    or(M2TW.campaign:getSettlementByName("Andreville").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Andreville").isCapital)
    or(M2TW.campaign:getSettlementByName("Mystras").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Mystras").isCapital) then

        return "Principado de Acaya", "Príncipe", "Señor";
    end
        
    if(M2TW.campaign:getSettlementByName("Lepanto").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Lepanto").isCapital
    or(M2TW.campaign:getSettlementByName("Ioannina").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Ioannina").isCapital)) then
        return tostring("Despotado de Epiro"), "Déspota", "Señor";
    end
        
    if(M2TW.campaign:getSettlementByName("Atenas").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Atenas").isCapital) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Atenas"), factional_Titles[factionStruct.name].duke, "Señor";
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.trinacria:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("trinacria");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta siciliana", "Líder rebelde", "Comandante"
    end
        
        
    --- UNIQUE TITLES --
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Constantinople").isCapital)
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Imperium Romaniae", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 29) then
        return factional_Titles[factionStruct.name].empire, factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
    ----------
        
    if(factionStruct.settlementsNum > 1
    and (factionStruct.capital.name == "Palermo"
         or factionStruct.capital.name == "Messina"
         or factionStruct.capital.name == "Siracusa")) then
        --print("DEBUG: Trinacria capital is in Sicily");
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Trinacria"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 7
    and M2TW.campaign:getSettlementByName("Napoli").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Palermo").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Sicilia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 5
    and M2TW.campaign:getSettlementByName("Napoli").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. "Nápoles"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 14) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Patras").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Patras").isCapital)
    or(M2TW.campaign:getSettlementByName("Corinth").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Corinth").isCapital)
    or(M2TW.campaign:getSettlementByName("Andreville").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Andreville").isCapital)
    or(M2TW.campaign:getSettlementByName("Mystras").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Mystras").isCapital) then

        return "Principado" .. " de " .. "Acaya", "Príncipe", "Señor";
    end
        
    if(M2TW.campaign:getSettlementByName("Atenas").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Atenas").isCapital) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Atenas"), factional_Titles[factionStruct.name].duke, "Vicario General";
    end
        
    if(M2TW.campaign:getSettlementByName("Neopatria").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Neopatria").isCapital) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. "Neopatras"), factional_Titles[factionStruct.name].duke, "Vicario General";
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.achaia:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("achaia");
    local naplesStruct = M2TW.campaign:getFaction("naples");
    local campaignStruct = M2TW.campaign;
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta franca", "Líder rebelde", "Comandante"
    end
        
        
    --- UNIQUE TITLES --

    if((campaignStruct:checkDipStance(dipRelType.suzerain, factionStruct , naplesStruct) == true)
    or (naplesStruct.settlementsNum < 1 or naplesStruct.numOfCharacters < 1)
    or (factionStruct.leader:hasAncillary("bailif_achaea") == true
        and naplesStruct.settlementsNum > 0
        and naplesStruct.numOfCharacters > 0) ) then
        return "Principado de Acaya", "Bailío", "Mariscal";
    end
        
    if((factionStruct.capital.localizedName == "Constantinople")
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Imperium Romaniae", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 29) then
        return tostring(factional_Titles[factionStruct.name].empire .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if factionStruct.capital.name == "Salonica" then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de Tesalónica"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if factionStruct.capital.name == "Nicosie" then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de Chipre"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    ----------
        
    if(factionStruct.settlementsNum > 12) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.capital.localizedName == "Patras")
    or(factionStruct.capital.localizedName == "Corinth")
    or(factionStruct.capital.localizedName == "Andreville")
    or(factionStruct.capital.localizedName == "Mystras") then
        return "Principado" .. " de " .. "Acaya", "Príncipe", "Señor";
    end
        
    if(factionStruct.capital.localizedName == "Atenas") then
        return tostring("Ducado" .. " de " .. "Atenas"), "Duque", "Señor";
    end
        
    if(factionStruct.capital.localizedName == "Neopatras") then
        return tostring("Ducado" .. " de " .. "Neopatras"), "Duque", "Señor";
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.capital.localizedName == "Nasso") then
        return tostring("Ducado del Archipiélago"), "Duque", "Señor";
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.croatia:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("croatia");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta croata", "Líder rebelde", "Comandante general"
    end
        
        
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Constantinople").isCapital)
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Imperium Romaniae", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 29) then
        return factional_Titles[factionStruct.name].empire .. " de Dalmacia e Iliria", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and M2TW.campaign:getSettlementByName("Knin").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Split").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de Croacia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
        
    if(factionStruct.settlementsNum > 10) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.hungary:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("hungary");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta húngara", "Líder rebelde", "Comandante"
    end
        
        
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Constantinople").isCapital)
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Novus Imperium Romaniae", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 39
    and M2TW.campaign:getSettlementByName("Buda").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Pest").ownerFaction.name == factionStruct.name) then
        return factional_Titles[factionStruct.name].empire .. " de Hungría", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 5
    and M2TW.campaign:getSettlementByName("Buda").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Pest").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de Hungría"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
        
    if(factionStruct.settlementsNum > 10) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.bohemia:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("bohemia");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta bohemia", "Líder rebelde", "Comandante general"
    end
        
        
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Constantinople").isCapital)
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Sacrum Romanum Imperium", "Imperator Romanorum", factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 19
    and M2TW.campaign:getSettlementByName("Ceske_Budejovice").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Brunn").ownerFaction.name == factionStruct.name) then
        return factional_Titles[factionStruct.name].empire .. " bohemio", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and M2TW.campaign:getSettlementByName("Prague").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Opava").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Ceske_Budejovice").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Brunn").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de Bohemia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
        
    if(factionStruct.settlementsNum > 10) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum >= 1
    and M2TW.campaign:getSettlementByName("Brunn").ownerFaction.name == factionStruct.name) then
        return "Margraviato de Moravia", "Margrave", "Graf";
    end
        
    if(factionStruct.settlementsNum >= 1) then
        return "Ducado de Bohemia", factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.austria:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("austria");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta alemana", "Líder rebelde", "Comandante general"
    end
        
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Constantinople").isCapital)
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Sacrum Romanum Imperium", "Imperator Romanorum", factional_Titles[factionStruct.name].emperorHeir
    end
        
    if((M2TW.campaign:getSettlementByName("Wien").ownerFaction.name == factionStruct.name)
    and M2TW.campaign:getSettlementByName("Strassburg").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Munchen").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Stuttgart").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Augsburg").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Verona").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Trient").ownerFaction.name == factionStruct.name) then
        return "Sacrum Romanum Imperium", "Imperator Romanorum", factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 29
    and M2TW.campaign:getSettlementByName("Wien").ownerFaction.name == factionStruct.name) then
        return factional_Titles[factionStruct.name].empire .. " de Austria", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 14
    and M2TW.campaign:getSettlementByName("Wien").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Gratz").isCapital) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de Austria"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 3
    and M2TW.campaign:getSettlementByName("Wien").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Gratz").isCapital) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de Austria"), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and M2TW.campaign:getSettlementByName("Ceske_Budejovice").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Ceske_Budejovice").isCapital
    and M2TW.campaign:getSettlementByName("Brunn").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de Bohemia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
        
    if(factionStruct.settlementsNum > 10) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum >= 1
    and M2TW.campaign:getSettlementByName("Brunn").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Brunn").isCapital) then
        return "Margraviato de Moravia", "Margrave", "Graf";
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.bavaria:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("bavaria");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta bávara", "Líder rebelde", "Comandante general"
    end
        
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Constantinople").isCapital)
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Sacrum Romanum Imperium", "Imperator Romanorum", factional_Titles[factionStruct.name].emperorHeir
    end
        
    if((M2TW.campaign:getSettlementByName("Wien").ownerFaction.name == factionStruct.name)
    and M2TW.campaign:getSettlementByName("Strassburg").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Munchen").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Stuttgart").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Augsburg").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Verona").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Trient").ownerFaction.name == factionStruct.name) then
        return "Sacrum Romanum Imperium", "Imperator Romanorum", factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 29
    and( M2TW.campaign:getSettlementByName("Munchen").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Straubing").ownerFaction.name)) then
        return factional_Titles[factionStruct.name].empire .. " de Baviera", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 14
    and( M2TW.campaign:getSettlementByName("Munchen").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Straubing").ownerFaction.name)) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and( M2TW.campaign:getSettlementByName("Munchen").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Straubing").ownerFaction.name)) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de Baviera"), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and M2TW.campaign:getSettlementByName("Ceske_Budejovice").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Ceske_Budejovice").isCapital
    and M2TW.campaign:getSettlementByName("Brunn").ownerFaction.name == factionStruct.name) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de Bohemia"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 10) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum >= 1
    and M2TW.campaign:getSettlementByName("Brunn").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Brunn").isCapital) then
        return "Margraviato de Moravia", "Margrave", "Graf";
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.switzerland:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("switzerland");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta cantonal", "Líder rebelde", "Comandante general"
    end
        
    if((M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
         and M2TW.campaign:getSettlementByName("Constantinople").isCapital)
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Sacrum Romanum Imperium", "Imperator Romanorum", factional_Titles[factionStruct.name].emperorHeir
    end
        
    if((M2TW.campaign:getSettlementByName("Wien").ownerFaction.name == factionStruct.name)
    and M2TW.campaign:getSettlementByName("Strassburg").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Munchen").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Stuttgart").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Augsburg").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Verona").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Trient").ownerFaction.name == factionStruct.name) then
        return "Sacrum Romanum Imperium", "Imperator Romanorum", factional_Titles[factionStruct.name].emperorHeir
    end
        
   if(factionStruct.settlementsNum > 39
    and M2TW.campaign:getSettlementByName("Bern").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Luzern").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Zurich").ownerFaction.name == factionStruct.name) then
        return factional_Titles[factionStruct.name].empire .. " suizo", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
   if(factionStruct.settlementsNum > 39) then
        return factional_Titles[factionStruct.name].empire .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 19
    and M2TW.campaign:getSettlementByName("Bern").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Luzern").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Zurich").ownerFaction.name == factionStruct.name) then
        return factional_Titles[factionStruct.name].kingdom .. " Suiza", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 19) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and (M2TW.campaign:getSettlementByName("Bern").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Luzern").ownerFaction.name == factionStruct.name
         or M2TW.campaign:getSettlementByName("Zurich").ownerFaction.name == factionStruct.name)) then
        return factional_Titles[factionStruct.name].duchy .. " Suiza", factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.albania:determineTitle()
    local factionStruct = M2TW.campaign:getFaction("albania");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta albanesa", "Líder rebelde", "Comandante"
    end
        
    --- UNIQUE TITLES --
    if (M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name
    or M2TW.campaign:getSettlementByName("Rome").ownerFaction.name == factionStruct.name) then
        return "Imperio Romano", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if (M2TW.campaign:getSettlementByName("Salonica").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Salonica").isCapital) then
        return "Despotado de Tesalónica", factional_Titles[factionStruct.name].king,
            factional_Titles[factionStruct.name].kingHeir;
    end
        
    if ((M2TW.campaign:getSettlementByName("Ioannina").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Ioannina").isCapital)
    or (M2TW.campaign:getSettlementByName("Lepanto").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Lepanto").isCapital)) then
        return "Despotado de Epiro", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if (M2TW.campaign:getSettlementByName("Mystras").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Mystras").isCapital) then
        return "Despotado de Morea", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
        
        
    ----------
        
   if(factionStruct.settlementsNum > 29
    and(M2TW.campaign:getSettlementByName("Kruje").ownerFaction.name == factionStruct.name
        or M2TW.campaign:getSettlementByName("Valona").ownerFaction.name == factionStruct.name)) then
        return factional_Titles[factionStruct.name].empire .. " de Albania", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
   if(factionStruct.settlementsNum > 29) then
        return factional_Titles[factionStruct.name].empire .. " de " .. factionStruct.capital.localizedName, factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 14
    and(M2TW.campaign:getSettlementByName("Kruje").ownerFaction.name == factionStruct.name
        or M2TW.campaign:getSettlementByName("Valona").ownerFaction.name == factionStruct.name)) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de Albania"), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 14) then
        return tostring(factional_Titles[factionStruct.name].kingdom .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(factionStruct.settlementsNum > 1
    and(M2TW.campaign:getSettlementByName("Kruje").ownerFaction.name == factionStruct.name
        or M2TW.campaign:getSettlementByName("Valona").ownerFaction.name == factionStruct.name)) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de Albania"), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1
    and(M2TW.campaign:getSettlementByName("Kruje").ownerFaction.name == factionStruct.name
        or M2TW.campaign:getSettlementByName("Valona").ownerFaction.name == factionStruct.name)) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de Albania"), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
function factional_Titles.rhodes:determineTitle()
        
    return "Caballeros de San Juan", "Gran Maestre", "Gran Comendador"
end
        
        
function factional_Titles.papal_states:determineTitle()
        
    return "Estados Pontificios", "Papa", "Comandante general"
end
        
        
function factional_Titles.timurids:determineTitle()
        
    return "Imperio Timúrida", "Amir", "Beg"
end
        
        
function factional_Titles.shadow_serbia:determineTitle()
        
    local factionStruct = M2TW.campaign:getFaction("shadow_serbia");
        
    if factionStruct.settlementsNum < 1 then
        return "Revuelta serbia", "Líder rebelde", "Comandante"
    end
        
    --- UNIQUE TITLES --
    if(M2TW.campaign:getSettlementByName("Constantinople").ownerFaction.name == factionStruct.name) then
        return "Zarato de los Serbios y Romanos", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir
    end
        
    if(factionStruct.settlementsNum > 16) then
        return "Segundo Zarato de Serbia", factional_Titles[factionStruct.name].emperor, factional_Titles[factionStruct.name].emperorHeir;
    end
        
    if(factionStruct.settlementsNum > 9) then
        return tostring("Despotado de Serbia"), "Déspota", "Knez";
    end    
        
    if((M2TW.campaign:getSettlementByName("Ioannina").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Ioannina").isCapital)
    or (M2TW.campaign:getSettlementByName("Lepanto").ownerFaction.name == factionStruct.name
        and M2TW.campaign:getSettlementByName("Lepanto").isCapital)) then
        return "Despotado de Epiro", factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Salonica").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Salonica").isCapital) then
        return tostring("Despotado" .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Larissa").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Larissa").isCapital) then
        return tostring("Despotado" .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
        
    if(M2TW.campaign:getSettlementByName("Kastoria").ownerFaction.name == factionStruct.name
    and M2TW.campaign:getSettlementByName("Kastoria").isCapital) then
        return tostring("Despotado" .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].king, factional_Titles[factionStruct.name].kingHeir;
    end
    ----------
        
    if(factionStruct.settlementsNum > 1) then
        return tostring(factional_Titles[factionStruct.name].duchy .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].duke, factional_Titles[factionStruct.name].dukeHeir;
    end
        
    if(factionStruct.settlementsNum == 1) then
        return tostring(factional_Titles[factionStruct.name].county .. " de " .. factionStruct.capital.localizedName), factional_Titles[factionStruct.name].count, factional_Titles[factionStruct.name].countHeir;
    end
end
        
        
        
        
        
        
        
function factional_Titles:changeFactionRank(factionName, factionNewName, LeaderRank, HeirRank)
    M2TWEOP.logGame("ENTERED changeFactionRank for " .. factionName);
    if factionName == nil or factionNewName == nil then 
        M2TWEOP.logGame("Faction name is nil, aborting changeFactionRank");
        return;
    end
        
    if LeaderRank == nil or HeirRank == nil then
        M2TWEOP.logGame("Leader or Heir rank is nil, aborting changeFactionRank");
        return;
    end
    M2TWEOP.logGame(factionName .. " " .. factionNewName .. " " .. LeaderRank .. " " .. HeirRank);
        
    local factionStruct = M2TW.campaign:getFaction(factionName);
        
    M2TWEOP.logGame("1");
    --change faction's name and update Context.factionLeader.title
    factionStruct.localizedName = factionNewName;
    if(M2TW.campaign:getFactionByOrder(0).name == factionName) then
        Context.factionLeader.title = LeaderRank;
    end
        
    if(LeaderRank == nil) then --do nothing
    --else Change the titles of the leader and heir
    elseif(factionStruct.religion == 5 and (LeaderRank == "Bey" or LeaderRank == "Aga")) then                   --for muslim minor ranking factions, title goes after name
        M2TWEOP.setExpandedString("EMT_" .. factionName:upper() .. "_FACTION_LEADER_NAME", "%S " .. LeaderRank);
        
        M2TWEOP.setExpandedString("EMT_" .. factionName:upper() .. "_FACTION_HEIR_NAME", "%S " .. HeirRank);
    elseif(factionStruct.name == "tatars") then                                                                 --titles always after name
        M2TWEOP.setExpandedString("EMT_" .. factionName:upper() .. "_FACTION_LEADER_NAME", "%S " .. LeaderRank);
        
        M2TWEOP.setExpandedString("EMT_" .. factionName:upper() .. "_FACTION_HEIR_NAME", "%S " .. HeirRank);
    else                                                                                                        --else title goes before name
        M2TWEOP.setExpandedString("EMT_" .. factionName:upper() .. "_FACTION_LEADER_NAME", LeaderRank .. " %S");
        
        M2TWEOP.setExpandedString("EMT_" .. factionName:upper() .. "_FACTION_HEIR_NAME", HeirRank .. " %S");
    end
        
    M2TWEOP.logGame("2");
        
    --Refresh faction leader and heir to apply changes (ONLY FOR PLAYER FACTION!!!)
    if (factionStruct.name == M2TW.campaign:getFactionByOrder(0).name) then
        --print(factionStruct.name .. " is " .. M2TW.campaign:getFactionByOrder(0).name)
        
        if (factionStruct.settlementsNum > 0 or factionStruct.armiesNum > 0) then
            ---@type characterRecord
            local factionLeader = nil;
            ---@type characterRecord
            local factionHeir = nil;
        
            for i = 0, factionStruct.numOfCharacters - 1 do
                local char = factionStruct:getCharacter(i);
                local charRec = char.characterRecord
                if Context.debugMode then
                    M2TWEOP.logGame("searching for leader: " .. char.characterRecord.fullName);
                end
                if charRec == nil then break end
                if (charRec:isLeader()) then
                    factionLeader = charRec;
                    M2TWEOP.logGame("Leader found: " .. factionLeader.fullName);
                    if (charRec:isHeir()) then
                        factionHeir = charRec
                        M2TWEOP.logGame("Heir found: " .. factionHeir.fullName);
                    end
                end
            end
        
            M2TWEOP.logGame("3");
        
        
            if factionLeader and factionLeader.fullName and factionLeader.fullName ~= "" then
                --factionStruct:setLeader(factionLeader, true);
                factionLeader.localizedDisplayName = factionLeader.localizedDisplayName
            else
                print("faction Leader for " .. factionName .. " is nil or invalid")
            end
        
            M2TWEOP.logGame("4");
        
            if factionHeir and factionHeir.fullName and factionHeir.fullName ~= "" then
                --factionHeir:setAsHeir(true);
                factionHeir.localizedDisplayName = factionHeir.localizedDisplayName
            else
                print("faction Heir for " .. factionName .. " is nil or invalid")
            end
        end
    end
        
    M2TWEOP.logGame("EXIT changeFactionRank");
end
        
        
        
function factional_Titles:determineAllFactionTitles()
    for factionName, _ in pairs(factional_Titles) do
        local factionStruct = M2TW.campaign:getFaction(factionName);
        if factionStruct ~= nil then
            local title, leaderRank, heirRank = factional_Titles[factionName]:determineTitle();
            factional_Titles:changeFactionRank(factionName, title, leaderRank, heirRank);
        end
    end
end
        
        
return factional_Titles;
