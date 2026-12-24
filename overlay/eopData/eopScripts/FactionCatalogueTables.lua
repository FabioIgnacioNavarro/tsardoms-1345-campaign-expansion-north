local textureSetsTable = require('TextureSets.TextureSetsTable');
local DecisionLists = require('Decisions.FactionDecisionLists');

--FACTIONS MAY USE PLACEHOLDER TEXTURES AND DECISION TABLES

local FactionCatalogueTable = {
    kantakouzenos = {
        decisionsList = DecisionLists.byzantiumDCList,
        textureSet = textureSetsTable.GreekTextureSet,
    },
    byzantium = {
        decisionsList = DecisionLists.byzantiumDCList,
        textureSet = textureSetsTable.GreekTextureSet,
    },
    aydin = {
        decisionsList = DecisionLists.turkishDCList,
        textureSet = textureSetsTable.Middle_EasternTextureSet,
    },
    ottoman = {
        decisionsList = DecisionLists.turkishDCList,
        textureSet = textureSetsTable.Middle_EasternTextureSet,
    },
    karaman = {
        decisionsList = DecisionLists.turkishDCList,
        textureSet = textureSetsTable.Middle_EasternTextureSet,
    },
    tatars = {
        decisionsList = DecisionLists.turkishDCList,
        textureSet = textureSetsTable.Middle_EasternTextureSet,
    },
    moldova = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.Eastern_EuropeanTextureSet,
    },
    wallachia = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.Eastern_EuropeanTextureSet,
    },
    bulgaria = {
        decisionsList = DecisionLists.bulgariaDCList,
        textureSet = textureSetsTable.SlavicTextureSet,
    },
    serbia = {
        decisionsList = DecisionLists.serbiaDCList,
        textureSet = textureSetsTable.SlavicTextureSet,
    },
    albania = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.SlavicTextureSet,
    },
    ragusa = {
        decisionsList = DecisionLists.merchant_republicsDCList,
        textureSet = textureSetsTable.Southern_EuropeanTextureSet,
    },
    bosnia = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.SlavicTextureSet,
    },
    croatia = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.Northern_EuropeanTextureSet,
    },
    hungary = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.Northern_EuropeanTextureSet,
    },
    austria = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.Northern_EuropeanTextureSet,
    },
    bavaria = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.Northern_EuropeanTextureSet,
    },
    bohemia = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.Northern_EuropeanTextureSet,
    },
    poland = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.Eastern_EuropeanTextureSet,
    },
    switzerland = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.Northern_EuropeanTextureSet,
    },
    milan = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.Southern_EuropeanTextureSet,
    },
    venice = {
        decisionsList = DecisionLists.merchant_republicsDCList,
        textureSet = textureSetsTable.Southern_EuropeanTextureSet,
    },
    genoa = {
        decisionsList = DecisionLists.merchant_republicsDCList,
        textureSet = textureSetsTable.Southern_EuropeanTextureSet,
    },
    florence = {
        decisionsList = DecisionLists.merchant_republicsDCList,
        textureSet = textureSetsTable.Southern_EuropeanTextureSet,
    },
    papal_states = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.MediterraneanTextureSet,
    },
    naples = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.MediterraneanTextureSet,
    },
    trinacria = {
        decisionsList = DecisionLists.genericDCList,
        textureSet = textureSetsTable.MediterraneanTextureSet,
    },
    achaia = {
        decisionsList = DecisionLists.frankishDCList,
        textureSet = textureSetsTable.MediterraneanTextureSet,
    },
    rhodes = {
        decisionsList = DecisionLists.frankishDCList,
        textureSet = textureSetsTable.MediterraneanTextureSet,
    },


}




-----------------------------------------------
--------------- FUNCTIONS ---------------------
-----------------------------------------------


function FactionCatalogueTable:getFactionTable(factionName)
    if FactionCatalogueTable.factionName == nil then
        print("No faction decision or texture list found, ottoman lists loaded instead, CHECK FactionCatalogueTable.lua");
        M2TWEOP.logGame("No faction decision or texture list found, ottoman lists loaded instead, CHECK FactionCatalogueTable.lua");
        return FactionCatalogueTable[factionName];
    end
    return FactionCatalogueTable[factionName]
end


return FactionCatalogueTable;
