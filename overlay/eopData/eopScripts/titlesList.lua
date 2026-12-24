--This table stores the internal names of settlements and their respective assigned ancillaries, along with filepaths for the associated .tga
--The format is as follows: ["factionName"] = {["settlement"] = {"ancName", tgaPath"}} 
require('ancmap2')


ancTable = {
    ["Pozega"] = {Title:new{anc = "zhupan_of_pozega",reqs = {excludereligion = {"islam", "heretic"}} },
	Title:new{anc = "sanjakbey_of_pojega",reqs = {religion = {"islam"}} } }, 
	
	["Bihac"] = {Title:new{anc = "knez_of_bihac",reqs = {excludereligion = {"islam", "heretic"}} } }, 
	
	["Knin"] = {Title:new{anc = "knez_of_knin",reqs = {excludereligion = {"islam", "heretic"}} },
	Title:new{anc = "sanjakbey_of_knin",reqs = {religion = {"islam"}} } },
	
	["Zadar"] = {Title:new{anc = "knez_of_zadar",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"greek"}} },
	Title:new{anc = "kephale_of_iadera",reqs = {culture = {"greek"}} } },
	
	["Split"] = {Title:new{anc = "knez_of_split",reqs = {excludereligion = {"islam", "heretic"}, excludeculture = {"greek"}} },
	Title:new{anc = "dux_of_spalatum",reqs = {culture = {"greek"}} } },
	
	["Ston"] = {Title:new{anc = "knez_of_ston",reqs = {excludereligion = {"islam", "heretic"}, excludeculture = {"greek"}} },
	Title:new{anc = "kephale_of_ston",reqs = {culture = {"greek"}} } }, 
	
	["Ragusa"] = {Title:new{anc = "rector_of_ragusa_foreign",reqs = {excludereligion = {"islam", "heretic", "orthodox", "sorthodox", "borthodox", "krstjani"}, excludefaction = {"ragusa"}}},
	Title:new{anc = "dux_of_ragusa",reqs = {culture = {"greek"}} } },
	
	["Blagaj"] = {Title:new{anc = "grand_voivode_of_hum",reqs = {excludereligion = {"islam", "heretic"}}},
	Title:new{anc = "sanjakbey_of_herzegovina",reqs = {religion = {"islam"}} } }, 
	
	["Jajce"] = {Title:new{anc = "grand_voivode_of_donj_kraji",reqs = {excludereligion = {"islam", "heretic"}} } },
	
	["Doboj"] = {Title:new{anc = "ban_of_usora",reqs = {excludereligion = {"islam", "heretic"}}} }, 
	
	["Srebrenik"] = {Title:new{anc = "ban_of_soli",reqs = {excludereligion = {"islam", "heretic"}}} },
	
	["Bobovac"] = {Title:new{anc = "ban_of_bosnia",reqs = {excludeculture = {"middle_eastern"},excludefaction = {"bosnia"}} } }, 
	
	["Kotor"] = {Title:new{anc = "knez_of_kotor",reqs = {excludereligion = {"islam", "heretic"}, excludeculture = {"greek"}} },
	Title:new{anc = "kephale_of_dekatera",reqs = {culture = {"greek"}} } },
	
	["Skadar"] = {Title:new{anc = "despot_of_zeta",reqs = {excludereligion = {"islam", "heretic"}, excludeculture = {"greek"}} },
	Title:new{anc = "kephale_of_scutari",reqs = {culture = {"greek"}} } }, 
	
	["Uzice"] = {Title:new{anc = "kephale_of_uzice",reqs = {excludereligion = {"islam","heretic", "hussite"}}},
	Title:new{anc = "alaybey_of_uzice", reqs = {religion = {"islam"}}} },
	
	["Prizren"] = {Title:new{anc = "kephale_of_petrizen",reqs = {culture = {"greek"}} } },
	
	["Novo_Brdo"] = {Title:new{anc = "kephale_of_novo_brdo",reqs = {excludeculture = {"islam", "heretic"}}} }, 
	
	["Nis"] = {Title:new{anc = "kephale_of_nis",reqs = {excludereligion = {"islam", "heretic"}, excludeculture = {"greek"}} },
	Title:new{anc = "kephale_of_naissos",reqs = {culture = {"greek"}} } },
	
	["Skopje"] = {Title:new{anc = "kephale_of_skopje",reqs = {excludereligion = {"islam","heretic"}}},
	Title:new{anc = "sanjakbey_of_uskup",reqs = {religion = {"islam"}} } }, 
	
	["Ohrid"] = {Title:new{anc = "sevastokrator_of_ohrid",reqs = {excludereligion = {"islam", "heretic"}, excludeculture = {"greek"}} },
	Title:new{anc = "kephale_of_achrida",reqs = {culture = {"greek"}} } },
	
	["Prilep"] = {Title:new{anc = "kephale_of_prilep",reqs = {excludereligion = {"islam","heretic"}} } }, 
	
	["Stip"] = {Title:new{anc = "despot_of_velbazhd",reqs = {excludereligion = {"islam", "heretic"}, excludeculture = {"greek"}} },
	Title:new{anc = "kephale_of_estipeon",reqs = {culture = {"greek"}} } },
	
	["Rudnik"] = {Title:new{anc = "kephale_of_rudnik",reqs = {excludereligion = {"islam","heretic"}}},
	Title:new{anc = "alaybey_of_rudnik_kaza", reqs = {religion = {"islam"}}} }, 
	
	["Branicevo"] = {Title:new{anc = "despot_of_branicevo",reqs = {excludereligion = {"islam","heretic"}}},
	Title:new{anc = "alaybey_of_branicevo_kaza", reqs = {religion = {"islam"}}} },
	
	["Nandorfehervar"] = {Title:new{anc = "ban_of_macso",reqs = {excludereligion = {"islam", "heretic"}, excludeculture = {"greek"}}} }, 
	
	["Bdin"] = {Title:new{anc = "despot_of_vidin",reqs = {excludereligion = {"islam", "heretic", "hussite", "catholic"}}},
	Title:new{anc = "ban_of_vidin",reqs = {excludereligion = {"islam", "heretic","orthodox"}, excludeculture = {"slavic"}}},
	Title:new{anc = "sanjakbey_of_vidin",reqs = {religion = {"islam"}} } },
	
	["Sredets"] = {Title:new{anc = "sebast_of_sredets",reqs = {excludereligion = {"islam", "heretic", "hussite", "catholic"}}, excludeculture = {"greek"} },
	Title:new{anc = "sevastokrator_of_serdica",reqs = {culture = {"greek"}} },
	Title:new{anc = "sanjakbey_of_sofya",reqs = {religion = {"islam"}} } }, 
	
	["Tsepina"] = {Title:new{anc = "kefaliya_of_tsepina",reqs = {excludereligion = {"catholic","hussite","islam","heretic"}, excludeculture = {"greek"}}},
	Title:new{anc = "kephale_of_tzepaina",reqs = {culture = {"greek"}} },
	Title:new{anc = "alaybey_of_tsepina_kaza",reqs = {religion = {"islam"}} } },
	
	["Plovdiv"] = {Title:new{anc = "sebast_of_plovdiv",reqs = {excludereligion = {"catholic","hussite","islam","heretic"}, excludeculture = {"greek"}}},
	Title:new{anc = "sevastokrator_of_philippopolis",reqs = {culture = {"greek"}} },
	Title:new{anc = "duke_of_phillipopolis", reqs = {excludereligion = {"orthodox","islam","heretic"}, excludeculture = {"slavic"}}},
	Title:new{anc = "sanjakbey_of_filibe",reqs = {religion = {"islam"}} } }, 
	
	["Lovets"] = {Title:new{anc = "kefaliya_of_lovets",reqs = {excludereligion = {"catholic","hussite","islam","heretic"}, excludeculture = {"greek"}}},
	Title:new{anc = "kephale_of_hisarya",reqs = {culture = {"greek"}} },
	Title:new{anc = "alaybey_of_lovets_kaza",reqs = {religion = {"islam"}} } },
	
	["Nikopol"] = {Title:new{anc = "kefaliya_of_nikopol",reqs = {excludereligion = {"catholic","hussite","islam","heretic"}, excludeculture = {"greek"}}},
	Title:new{anc = "kephale_of_nicopolis",reqs = {culture = {"greek"}} },
	Title:new{anc = "sanjakbey_of_nigbolu",reqs = {religion = {"islam"}} } }, 
	
	["Tarnovo"] = {Title:new{anc = "kephale_of_tarnovo",reqs = {culture = {"greek"}}},
	Title:new{anc = "alaybey_of_tarnovo_kaza",reqs = {religion = {"islam"}} } },
	
	["Drastar"] = {Title:new{anc = "sebast_of_drastar",reqs = {excludereligion = {"islam","heretic","hussite","catholic"}}},
 	Title:new{anc = "sanjakbey_of_silistre",reqs = {religion = {"islam"}} }}, 
	
	["Karvuna"] = {Title:new{anc = "despot_of_dorbrudja",reqs = {excludereligion = {"islam","heretic","hussite","catholic"},excludeculture = {"greek"}}},
	Title:new{anc = "kephale_of_krounoi", reqs = {culture = {"greek"}}},
	Title:new{anc = "alaybey_of_karvuna",reqs = {religion = {"islam"}} } },
	
	["Varna"] = {Title:new{anc = "sebast_of_varna",reqs = {excludereligion = {"catholic","hussite","islam","heretic"}, excludeculture = {"greek"}}},
	Title:new{anc = "kephale_of_odessos",reqs = {culture = {"greek"}} },
	Title:new{anc = "alaybey_of_varna",reqs = {religion = {"islam"}} } }, 
	
	["Nesebar"] = {Title:new{anc = "kefaliya_of_nesebar",reqs = {excludereligion = {"catholic","hussite","islam","heretic"}, excludeculture = {"greek"}}},
	Title:new{anc = "kephale_of_nesebar",reqs = {culture = {"greek"}} },
	Title:new{anc = "alaybey_of_nesebar",reqs = {religion = {"islam"}} } },
	
	["Galata"] = {Title:new{anc = "kephale_of_pera",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}}},
	Title:new{anc = "duke_of_galata", reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "sanjakbey_of_pera", reqs = {religion = {"islam"}}} }, 
	
	["Constantinople"] = {Title:new{anc = "podesta_of_constantinople",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "kephalatikeuon_of_constantinople",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}}} },
	
	["Raidestos"] = {Title:new{anc = "baron_of_rodosto",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "kephale_of_raidestos",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}}},
	Title:new{anc = "alaybey_of_tekfurtagi", reqs = {religion = {"islam"}}} }, 
	
	["Kallipolis"] = {Title:new{anc = "baron_of_gallipoli",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "kephale_of_kallipolis",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}}},
	Title:new{anc = "sanjakbey_of_gelibolu", reqs = {religion = {"islam"}}} },
	
	["Didymoteichon"] = {Title:new{anc = "baron_of_didymoteichon",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "kephale_of_didymoteichon",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}}},
	Title:new{anc = "sanjakbey_of_dimetoka", reqs = {religion = {"islam"}}} }, 
	
	["Adrianople"] = {Title:new{anc = "baron_of_adrianople",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "kephale_of_hadrianoupolis",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}, excludeculture = {"greek"}}},
	Title:new{anc = "sanjakbey_of_edirne", reqs = {religion = {"islam"}}} },
	
	["Christoupolis"] = {Title:new{anc = "baron_of_kavala",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "kephale_of_christoupolis",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}}},
	Title:new{anc = "sanjakbey_of_kavala", reqs = {religion = {"islam"}}}  }, 
	
	["Serrai"] = {Title:new{anc = "despot_of_serres", reqs = {excludereligion= {"islam", "heretic"}}} },
	
	["Salonica"] = {Title:new{anc = "despot_of_thessalonica",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}}},
	Title:new{anc = "king_of_thessalonica",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "sanjakbey_of_selanik", reqs = {religion = {"islam"}}} }, 
	
	["Berroia"] = {Title:new{anc = "kephale_of_berroia",reqs = {excludereligion = {"islam","heretic","catholic","hussite"}}} },

	["Kastoria"] = {Title:new{anc = "kephale_of_kastoria",reqs = {excludereligion = {"islam","heretic","catholic","hussite"}}} }, 
	
	["Kruje"] = {Title:new{anc = "lord_of_mat",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"greek"}}},
	Title:new{anc = "kephale_of_lissos",reqs = {culture = {"greek"}} } },
	
	["Durazzo"] = {Title:new{anc = "duke_of_durazzo",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"greek"}}} }, 
	
	["Valona"] = {Title:new{anc = "despot_of_valona",reqs = {excludereligion = {"islam", "heretic"}}} },
	
	["Lepanto"] = {Title:new{anc = "despot_of_angelokastron",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Larissa"] = {Title:new{anc = "kephale_of_great_vlachia",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_larissa",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}} },
	Title:new{anc = "sanjakbey_of_tirhala",reqs = {religion = {"islam"}} } }, 
	
	["Neopatria"] = {Title:new{anc = "sebastokrator_of_thessaly",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "duke_of_neopatria",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}} },
	Title:new{anc = "alaybey_of_ypati_kaza",reqs = {religion = {"islam"}} } },
	
	["Athens"] = {Title:new{anc = "kephale_of_athinai",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}, excludeculture = {"greek"}} },
	Title:new{anc = "duke_of_athens",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}} },
	Title:new{anc = "sanjakbey_of_agriboz",reqs = {religion = {"islam"}} }}, 
	
	["Corinth"] = {Title:new{anc = "kephale_of_corinth",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_corinth",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}} } },
	
	["Patras"] = {Title:new{anc = "kephale_of_patras",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_patras",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_balibadra",reqs = {religion = {"islam"}} }}, 
	
	["Andreville"] = {Title:new{anc = "kephale_of_andravida",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "sanjakbey_of_gastouni",reqs = {religion = {"islam"}} } },
	
	["Modon"] = {Title:new{anc = "kephale_of_modon",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_kalamata",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_moton",reqs = {religion = {"islam"}} }}, 
	
	["Mystras"] = {Title:new{anc = "baron_of_geraki",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_mezistre",reqs = {religion = {"islam"}} }},
	
	["Buda"] = {Title:new{anc = "castellan_of_buda",reqs = {excludereligion = {"islam","heretic","orthodox","krstjani"}}} }, 
	
	["Pest"] = {Title:new{anc = "ispan_of_pest",reqs = {excludereligion = {"islam","heretic","orthodox","krstjani"}} },
	Title:new{anc = "sanjakbey_of_budin",reqs = {religion = {"islam"}} } },
	
	["Pozsony"] = {Title:new{anc = "zupan_of_pozsony",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "ispan_of_pozsony",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox","krstjani"}} } }, 
	
	["Veszprem"] = {Title:new{anc = "ispan_of_veszprem",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox","krstjani"}} },
	Title:new{anc = "sanjakbey_of_pespirim",reqs = {religion = {"islam"}} } },
	
	["Pecs"] = {Title:new{anc = "ispan_of_baranyia",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox","krstjani"}} },
	Title:new{anc = "sanjakbey_of_pecuy",reqs = {religion = {"islam"}} } }, 
	
	["Ujlak"] = {Title:new{anc = "zupan_of_syrmia",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "ispan_of_syrmia",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox","krstjani"}} },
	Title:new{anc = "sanjakbey_of_sirem",reqs = {religion = {"islam"}} } },
	
	["Temesvar"] = {Title:new{anc = "ispan_of_temes",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox","krstjani"}} },
	Title:new{anc = "zupan_of_temes",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "sanjakbey_of_temesvar", reqs = {religion = {"islam"}} } }, 
	
	["Varad"] = {Title:new{anc = "ispan_of_bihar",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox","krstjani"}} },
	Title:new{anc = "zupan_of_bihar",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "sanjakbey_of_varat", reqs = {religion = {"islam"}} } },
	
	["Debrecen"] = {Title:new{anc = "ispan_of_hadju",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox","krstjani"}}},
	Title:new{anc = "sanjakbey_of_debrecin", reqs = {religion = {"islam"}}} }, 
	
	["Kassa"] = {Title:new{anc = "ispan_of_abauj",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox","krstjani"}}} },
	
	["Beszterce"] = {Title:new{anc = "comes_of_nosnerland",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Fagaras"] = {Title:new{anc = "duke_of_fagaras",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Kronstadt"] = {Title:new{anc = "comes_of_burzenland",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Severin"] = {Title:new{anc = "ban_of_severin",reqs = {excludereligion = {"islam","heretic"}} },
	Title:new{anc = "alaybey_of_severin_kaza",reqs = {religion = {"islam"}} } },	
	
	["Craiova"] = {Title:new{anc = "ban_of_craiova",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european","mediterranean"}}},
	Title:new{anc = "bey_of_turnu_nibayet",reqs = {religion = {"islam"}} } },
	
	["Targoviste"] = {Title:new{anc = "parcalab_of_dambovita",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european", "mediterranean"}, excludefaction = {"austria", "switzerland"}}},
	Title:new{anc = "sanjakbey_of_eflak",reqs = {religion = {"islam"}} } },
	
	["Giurgiu"] = {Title:new{anc = "parcalab_of_vlasca",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european", "mediterranean"}, excludefaction = {"austria", "switzerland"}}},
	Title:new{anc = "alaybey_of_yergogu_kaza",reqs = {religion = {"islam"}} } }, 
	
	["Braila"] = {Title:new{anc = "parcalab_of_braila",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european", "mediterranean"}, excludefaction = {"austria", "switzerland"}}},
	Title:new{anc = "alaybey_of_ibrail_kaza",reqs = {religion = {"islam"}} } },
	
	["Chilia"] = {Title:new{anc = "parcalab_of_chilia",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european", "mediterranean"}, excludefaction = {"austria", "switzerland"}}},
	Title:new{anc = "alaybey_of_kiliya_kaza",reqs = {religion = {"islam"}} } }, 
	
	["Cetatea_Alba"] = {Title:new{anc = "parcalab_of_cetatea_alba",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european", "mediterranean"}, excludefaction = {"austria", "switzerland"}}},
	Title:new{anc = "alaybey_of_akkerman_kaza",reqs = {religion = {"islam"}} } },
	
	["Iasi"] = {Title:new{anc = "lord_of_the_moldova_lowland",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european", "mediterranean"}, excludefaction = {"austria", "switzerland"}}} }, 
	
	["Targu_Neamt"] = {Title:new{anc = "lord_of_the_moldova_highland",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european", "mediterranean"}, excludefaction = {"austria", "switzerland"}} } },
	
	["Hotin"] = {Title:new{anc = "parcalab_of_hotin",reqs = {excludereligion = {"islam","heretic"}, excludeculture = {"southern_european", "mediterranean"}, excludefaction = {"austria", "switzerland"}}},
	Title:new{anc = "alaybey_of_hotin_kaza",reqs = {religion = {"islam"}} } },
	
	["Halicz"] = {Title:new{anc = "knyaz_of_halych",reqs = {excludeculture = {"southern_european","mediterranean","middle_eastern"}, excludefaction = {"austria","switzerland"}}},
	Title:new{anc = "alaybey_of_halych_kaza",reqs = {religion = {"islam"}} } }, 
	
	["Kamianets"] = {Title:new{anc = "voivode_of_podolia",reqs = {excludeculture = {"southern_european","mediterranean","middle_eastern"}, excludefaction = {"austria","switzerland"}}} },
	
	["Bratzlav"] = {Title:new{anc = "voivode_of_bratslav",reqs = {excludeculture = {"southern_european","mediterranean","middle_eastern"}, excludefaction = {"austria","switzerland"}}},
	Title:new{anc = "sanjakbey_of_podolie",reqs = {religion = {"islam"}} } }, 
	
	["Ozu-Cale"] = {Title:new{anc = "knyaz_of_ochakiv",reqs = {excludeculture = {"southern_european","mediterranean","middle_eastern"}, excludefaction = {"austria","switzerland"}}} },
	
	["Oleski"] = {Title:new{anc = "voivode_of_oleski",reqs = {excludeculture = {"southern_european","mediterranean","middle_eastern"}, excludefaction = {"austria","switzerland"}}},
	Title:new{anc = "alaybey_of_oleski_kaza",reqs = {religion = {"islam"}} } }, 
	
	["Qirim"] = {Title:new{anc = "katepano_of_cherson",reqs = {culture = {"greek"}}},
	Title:new{anc = "alaybey_of_qirim_kaza",reqs = {religion = {"islam"}} } },
	
	["Caffa"] = {Title:new{anc = "strategos_of_sougdaia",reqs = {culture = {"mediterranean", "southern_european"}, excludefaction = {"rhodes","slave","athens"}}},
	Title:new{anc = "podesta_of_caffa", reqs = {excludeculture = {"southern_european","mediterranean","greek","middle_eastern"}, excludefaction = {"austria", "switzerland"}}},
	Title:new{anc = "kephale_of_theodosia", reqs = {culture = {"greek"}}},
	Title:new{anc = "beylerbey_of_kefe",reqs = {religion = {"islam"}} } }, 
	
	["Theodoro"] = {Title:new{anc = "prince_of_theodoro",reqs = {culture = {"greek"}}},
	Title:new{anc = "lord_of_theodoro", reqs = {excludeculture = {"greek","middle_eastern"}}},
	Title:new{anc = "sanjakbey_of_mangup",reqs = {religion = {"islam"}} } },
	
	["Pola"] = {Title:new{anc = "kephale_of_pola",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "marquis_of_istria",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox","krstjani"}} } }, 
	
	["Udine"] = {Title:new{anc = "duke_of_friuli",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Treviso"] = {Title:new{anc = "signore_of_treviso",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Padova"] = {Title:new{anc = "signore_of_padova",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Verona"] = {Title:new{anc = "signore_of_verona",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Brescia"] = {Title:new{anc = "podesta_of_brescia",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Como"] = {Title:new{anc = "podesta_of_como",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Asti"] = {Title:new{anc = "marquis_of_montferrat",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Parma"] = {Title:new{anc = "signore_of_parma",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Modena"] = {Title:new{anc = "signore_of_modena",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Ferrara"] = {Title:new{anc = "signore_of_ferrara",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Ravenna"] = {Title:new{anc = "signore_of_ravenna",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Bologna"] = {Title:new{anc = "signore_of_bologna",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Lucca"] = {Title:new{anc = "signore_of_lucca",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Pisa"] = {Title:new{anc = "podesta_of_pisa",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Siena"] = {Title:new{anc = "podesta_of_pisa",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Arezzo"] = {Title:new{anc = "signore_of_arezzo",reqs = {excludereligion = {"islam","heretic"}}},
	Title:new{anc = "podesta_of_arezzo",reqs = {faction = {"florence"}}} }, 
	
	["Urbino"] = {Title:new{anc = "duke_of_urbino",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Ancona"] = {Title:new{anc = "rector_of_ancona",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Perugia"] = {Title:new{anc = "podesta_of_perugia",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Spoleto"] = {Title:new{anc = "duke_of_spoleto",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Roma"] = {Title:new{anc = "",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Aquila"] = {Title:new{anc = "giustiziaro_of_abruzzo",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Salerno"] = {Title:new{anc = "giustiziaro_of_terra_beneventana",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["San_Severo"] = {Title:new{anc = "giustiziaro_of_capitanata",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Bari"] = {Title:new{anc = "giustiziaro_of_bari",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Taranto"] = {Title:new{anc = "prince_of_taranto",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Lecce"] = {Title:new{anc = "count_of_lecce",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Potenza"] = {Title:new{anc = "giustiziaro_of_basilicata",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Cosenza"] = {Title:new{anc = "giustiziaro_of_calabria",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Gorz"] = {Title:new{anc = "count_of_gorizia",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox"}} } }, 
	
	["Laibach"] = {Title:new{anc = "duke_of_carniola",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox"}} } },
	
	["Cilli"] = {Title:new{anc = "count_of_cilli",reqs = {excludereligion = {"islam","heretic"}}} }, 
	
	["Sankt_Veit"] = {Title:new{anc = "duke_of_carinthia",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox"}} } },
	
	["Gratz"] = {Title:new{anc = "duke_of_styria",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox"}} } }, 
	
	["Wien"] = {Title:new{anc = "duke_of_austria",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } },
	
	["Linz"] = {Title:new{anc = "count_of_schaunberg",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } }, 
	
	["Salzburg"] = {Title:new{anc = "prince_bishop_of_salzburg",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } },
	
	["Innsbruck"] = {Title:new{anc = "count_of_tyrol",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } }, 
	
	["Trient"] = {Title:new{anc = "prince_bishop_of_trient",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } },
	
	["Chur"] = {Title:new{anc = "schultheiss_of_chur",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } }, 
	
	["Zurich"] = {Title:new{anc = "schultheiss_of_zurich",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } },
	
	["Luzern"] = {Title:new{anc = "schultheiss_of_lucerne",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } }, 
	
	["Bern"] = {Title:new{anc = "schultheiss_of_bern",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } },
	
	["Kyiv"] = {Title:new{anc = "voivode_of_kiev",reqs = {excludeculture = {"middle_eastern"}, excludefaction = {"kiev"}}} },
	
	["Krakow"] = {Title:new{anc = "voivode_of_krakow",reqs = {excludeculture = {"middle_eastern"}}} },
	
	["Lwow"] = {Title:new{anc = "voivode_of_ruthenia",reqs = {excludeculture = {"middle_eastern"}} } },
	
	["Prague"] = {Title:new{anc = "burgrave_of_prague",reqs = {excludereligion = {"islam","orthodox","krstjani","heretic"}} } },
	
	["Opava"] = {Title:new{anc = "duke_of_silesia",reqs = {excludereligion = {"islam","orthodox","krstjani","heretic"}} } },
    ["Cremnicia"] = {Title:new{anc = "ispan_of_cremnicia",reqs = {excludereligion = {"islam", "heretic", "orthodox", "krstjani"}} } }, 
	
	["Cherkasy"] = {Title:new{anc = "starosta_of_cherkasy",reqs = {excludeculture = {"southern_european","mediterranean","middle_eastern"}}} },
	
	["Krzemieniec"] = {Title:new{anc = "voivode_of_volhynia",reqs = {excludeculture = {"middle_eastern"}}} },
	
	["Pilzno"] = {Title:new{anc = "voivode_of_sandomierz",reqs = {excludeculture = {"middle_eastern"}} } }, 
	
	["Nurnberg"] = {Title:new{anc = "burgrave_of_nurnberg",reqs = {excludereligion = {"islam","heretic"}} } },
	
	["Urach"] = {Title:new{anc = "count_of_urach",reqs = {excludereligion = {"islam","orthodox","krstjani","heretic"}}} } ,
	["Frankfurt"] = {Title:new{anc = "reichsschultheiss_of_frankfurt",reqs = {excludereligion = {"islam","heretic"}}} },
	
	["Brunn"] = {Title:new{anc = "margrave_of_moravia",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } }, 
	
	["Ceske_Budejovice"] = {Title:new{anc = "burgrave_of_budweis",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } },
	
	["Straubing"] = {Title:new{anc = "duke_of_bavaria_straubing",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } }, 
	
	["Munchen"] = {Title:new{anc = "duke_of_bavaria_munich",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } },
	
	["Ingolstadt"] = {Title:new{anc = "duke_of_bavaria_ingolstadt",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } }, 
	
	["Augsburg"] = {Title:new{anc = "stadtpfleger_of_augsburg",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } },
	
	["Konstanz"] = {Title:new{anc = "vogt_of_constance",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } }, 
	
	["Freiburg"] = {Title:new{anc = "count_of_freiburg",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } },
	
	["Stuttgart"] = {Title:new{anc = "count_of_wurttemberg",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } }, 
	
	["Strassburg"] = {Title:new{anc = "stettmeister_of_strassburg",reqs = {excludereligion = {"islam","heretic","orthodox","sorthodox","borthodox", "krstjani"}} } },
	
	["Uskudar"] = {Title:new{anc = "kephale_of_skoutarion",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "duke_of_skoutarion",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_uskudar",reqs = {religion = {"islam"}} } }, 
	
	["Iznikmid"] = {Title:new{anc = "kephale_of_nicomedia",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "duke_of_nicomedia",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_koceali",reqs = {religion = {"islam"}} } },
	
	["Iznik"] = {Title:new{anc = "kephale_of_nikaia",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "duke_of_nicaea",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_iznik",reqs = {religion = {"islam"}} } }, 
	
	["Eskisehir"] = {Title:new{anc = "kephale_of_dorylaion",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "duke_of_dorylaeum",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_sultamonu",reqs = {religion = {"islam"}} } },
	
	["Bursa"] = {Title:new{anc = "kephale_of_prousa",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_prusa",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_bursa",reqs = {religion = {"islam"}} } }, 
	
	["Balik_Hisar"] = {Title:new{anc = "kephale_of_palaeokastron",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_palaeokastron",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_karasi",reqs = {religion = {"islam"}} } },
	
	["Pegai"] = {Title:new{anc = "kephale_of_pegai",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_pegai",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_biga",reqs = {religion = {"islam"}} } }, 
	
	["Bergama"] = {Title:new{anc = "kephale_of_pergamon",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_pergamon",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_southern_karesi",reqs = {religion = {"islam"}} } },
	
	["Manisa"] = {Title:new{anc = "kephale_of_magnesia",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_magnesia",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_saruhan",reqs = {religion = {"islam"}} } }, 
	
	["Smyrna"] = {Title:new{anc = "kephale_of_smyrna",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_smyrna",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_smyrna",reqs = {religion = {"islam"}} } },
	
	["Guzelhisar"] = {Title:new{anc = "kephale_of_tralles",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_tralles",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_aydin",reqs = {religion = {"islam"}} } }, 
	
	["Milas"] = {Title:new{anc = "kephale_of_mylasa",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_milas",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_mentese",reqs = {religion = {"islam"}} } },
	
	["Beskaza"] = {Title:new{anc = "kephale_of_telmessos",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_telmessos",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_beskaza",reqs = {religion = {"islam"}} } }, 
	
	["Adalia"] = {Title:new{anc = "kephale_of_attalea",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "duke_of_attalea",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_teke",reqs = {religion = {"islam"}} } },
	
	["Alaiye"] = {Title:new{anc = "kephale_of_korakesion",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "duke_of_coracesium",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_alaiye",reqs = {religion = {"islam"}} } }, 
	
	["Karaman"] = {Title:new{anc = "kephale_of_laranda",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_karaman",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_larende",reqs = {religion = {"islam"}} } },
	
	["Philadelphia"] = {Title:new{anc = "kephale_of_philadelphia",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_philadelphia",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_alasehir",reqs = {religion = {"islam"}} } }, 
	
	["Ladik"] = {Title:new{anc = "kephale_of_laodikeia",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_laodicea",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_ladik",reqs = {religion = {"islam"}} } },
	
	["Burdur"] = {Title:new{anc = "kephale_of_polydorion",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_polydorion",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "alaybey_of_isparta_kaza",reqs = {religion = {"islam"}} } }, 
	
	["Aksehir"] = {Title:new{anc = "kephale_of_philomelion",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_philomelium",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_aksehir",reqs = {religion = {"islam"}} } },
	
	["Konya"] = {Title:new{anc = "despot_of_ikonion",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "duke_of_iconium",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "beylerbey_of_konya",reqs = {religion = {"islam"}} } }, 
	
	["Usak"] = {Title:new{anc = "kephale_of_ousakeion",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_ousakeion",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_germiyan",reqs = {religion = {"islam"}} } },
	
	["Kutahya"] = {Title:new{anc = "kephale_of_kotyaion",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_cotyaeum",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "beylerbey_of_kutahya",reqs = {religion = {"islam"}} } }, 
	
	["Kara_Hissar"] = {Title:new{anc = "kephale_of_nikopolis",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_nicopolis",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_kara_hissar",reqs = {religion = {"islam"}} } },
	
	["Angora"] = {Title:new{anc = "kephale_of_ankyra",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_angora",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_angora",reqs = {religion = {"islam"}} } }, 
	
	["Kangri"] = {Title:new{anc = "kephale_of_germanikopolis",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_kangri",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_kangri",reqs = {religion = {"islam"}} } },
	
	["Bolu"] = {Title:new{anc = "kephale_of_hadrianopolisa",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_hadrianopolis",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_bolu",reqs = {religion = {"islam"}} } }, 
	
	["Amastri"] = {Title:new{anc = "kephale_of_amastris",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_amastri",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_amastri",reqs = {religion = {"islam"}} } },
	
	["Kastamonu"] = {Title:new{anc = "kephale_of_kastamone",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baron_of_kastamone",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_kastamonu",reqs = {religion = {"islam"}} } }, 
	
	["Corfu"] = {Title:new{anc = "kephale_of_corfu",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baillo_of_corfu",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} },
	
	["Candia"] = {Title:new{anc = "kephale_of_chandax",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}},excludeculture = {"greek"} },
	Title:new{anc = "duke_of_candia",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "kephale_megalo_kastro",reqs = {culture = {"greek"}} },
	Title:new{anc = "sanjakbey_of_kandiye",reqs = {religion = {"islam"}} } }, 
	
	["Rhodes"] = {Title:new{anc = "kephale_of_rhodos",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baillo_of_rhodes",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_rodos",reqs = {religion = {"islam"}} } },
	
	["Kos"] = {Title:new{anc = "kephale_of_kos",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "baillo_of_kos",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "alaybey_of_istankoy",reqs = {religion = {"islam"}} } }, 
	
	["Nasso"] = {Title:new{anc = "kephale_of_cyclades",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "duke_of_naxos",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_naksa",reqs = {religion = {"islam"}} } },
	
	["Negroponte"] = {Title:new{anc = "kephale_of_euboea",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "triarch_of_negroponte",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "sanjakbey_of_egriboz",reqs = {religion = {"islam"}} } }, 
	
	["Chio"] = {Title:new{anc = "kephale_of_chios",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "signore_of_chio",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "sanjakbey_of_sakiz",reqs = {religion = {"islam"}} } },
	
	["Mytilene"] = {Title:new{anc = "archon_of_lesbos",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "lord_of_lesbos",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "sanjakbey_of_midilli",reqs = {religion = {"islam"}} } }, 
	
	["Limnos"] = {Title:new{anc = "kephale_of_lemnos",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "lord_of_lemnos",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} ,
	Title:new{anc = "mutesellim_of_lemno",reqs = {religion = {"islam"}} } },
	
	["Nicosie"] = {Title:new{anc = "doux_of_kyprou",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "king_of_cyprus",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "beylerbey_of_kibris",reqs = {religion = {"islam"}} } }, 
	
	["Messina"] = {Title:new{anc = "kephale_of_messina",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "vicar_of_val_di_demone",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "wali_of_maysina",reqs = {religion = {"islam"}} } },
	
	["Palermo"] = {Title:new{anc = "kephale_of_palermo",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "vicar_of_val_di_mazara",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "wali_of_balarm",reqs = {religion = {"islam"}} } }, 
	
	["Siracusa"] = {Title:new{anc = "kephale_of_siracusa",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "vicar_of_val_di_noto",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}},
	Title:new{anc = "wali_of_sirakuz",reqs = {religion = {"islam"}} } },
	
	["Cagliari"] = {Title:new{anc = "archon_of_sardinia",reqs = {excludereligion = {"islam","catholic","hussite","heretic"}} },
	Title:new{anc = "giudice_of_cagliari",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} }, 
	
	["Bonifacio"] = {Title:new{anc = "count_of_corsica",reqs = {excludereligion = {"islam","orthodox","sorthodox","borthodox","krstjani","heretic"}}} }
}



	
	
	
	
	
	
	
	
	
	
	
	
	
	
	
