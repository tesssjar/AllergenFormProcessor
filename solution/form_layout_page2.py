# Column X boundaries (left_x, right_x) for each of 4 columns
COLUMN_BOUNDS = [
    (40, 1230),  # Column 0
    (40, 421),      
    (421, 805),     
    (805, 1190),
    (1230, 1555),
    (40, 1075)
]

# Detection type per column: 'checkbox' or 'text'
COLUMN_DETECTION_TYPE = {
    0: 'checkbox',  # Column 0 - allergen checkboxes
    1: 'checkbox',  # Column 1 - checkboxes
    2: 'checkbox',  # Column 2 - checkboxes
    3: 'checkbox',  # Column 3 - checkboxes
    4: 'checkbox',  # Column 4 - checkboxes
    5: 'text'       # Column 5 - text/form fields
}

# Width of checkbox area from right edge of each column
CHECKBOX_AREA_WIDTH = 90

# Vertical margin to add above and below each row for better checkbox detection
ROW_MARGIN = 8

# ============================================================================
# ROW POSITIONS - Page 2
# ============================================================================

ROW_POSITIONS = {
    0: [  # Column 0
        837, 905, 940, 1000,
1030, 1060, 1090, 1120, 1152, 1183, 1215, 1245, 1277, 1310, 1343, 1375, 1405, 1465, 1495, 1525, 1555, 1587
    ],
    1: [  # Column 1
        1675, 1705, 1735, 1767, 1800
    ],
    2: [  # Column 2
        1643, 1675, 1705, 1735
    ],
    3: [  # Column 3
        1643, 1675, 1705
    ],
    4: [  # Column 4
        837, 905, 940,
    ],
    5: [  # Column 4
        250, 300, 360, 420, 510, 565,625, 685
    ]
    
}

# ============================================================================
# ALLERGEN NAMES - Page 2
# ============================================================================

ALLERGEN_NAMES = {
    0: {
        0: "G2 troskut, G6 bojínek, T3 bříza, T17 cedr, W1 ambrózie pelyňkolistá, W9 jitrocel, W19 drnavec, E1 kočka epitel, E5 pes srst, M1 Penicillium notatum, M6 Alternaria tenuis, D1 Dermatophagoides pteronyssinus",
        1: "F1 vaječný bílek, F2 kravské mléko, F3 treska, F4 pšenice, F13 burský ořech, F14 sójový bob",
        2: "D1, D2, D3 Derm. microc., D71 Leipidoglyphus, D72 Tyrophagus, D73 Glycophagus, D74 Euroglyphus, D201 Blomia",
        3: "H1 domácí prach, D1 Derm. pteron., D2 Derm. farinae, I6 šváb",
        4: "E1 kočka epitel, E3 kůň srst, E4 kráva srst, E5 pes srst",
        5: "E6 morče, E82 králík, E84 křeček, E87 krysa, E88 myš",
        6: "E70 husa, E85 kuře, E86 kachna, E89 krocan",
        7: "E78 andulka, E91 papoušek, E201 kanárek",
        8: "F13 burský ořech, F17 lískový ořech, F18 para ořech, F20 mandle, F36 kokosový ořech",
        9: "F3 treska, F24 kreveta, F37 slávka, F40 tuňák, F41 losos",
        10: "F4 pšenice, F7 oves, F8 kukuřice, F10 sezam, F11 pohanka",
        11: "F33 pomeranč, F49 jablko, F92 banán, F95 broskev",
        12: "F25 rajče, F31 mrkev, F35 brambora, F47 česnek, F89 hořčice",
        13: "F27 hovězí, F83 kuřecí, F88 jehněčí, F26 vepřové",
        14: "G3 srha, G4 kostřava, G5 jílek, G6 bojínek, G8 lipnice",
        15: "G1 tomka, G5 jílek, G6 bojínek, G12 žito, G13 medyněk",
        16: "M1 Penicillium notatum, M2 Cladospororium herb., M3 Aspergillus fumig., M5 Candida alb., M6 Alternaria tenuis",
        17: "T1 javor, T10 ořešák, T3 bříza, T5 buk, T7 dub, T8 jilm",
        18: "T2 olše, T4 líska, T8 jilm, T12 vrba, T14 topol",
        19: "T2 olše, T3 bříza, T4 líska, T7 dub, T12 vrba",
        20: "W1 ambrózie pelyňkolistá , W6 pelyněk černobýl, W9 jitrocel, W10 merlík, W11 slanobýl"
    },
    1: {
        0: "I1 - včela",
        1: "I3 - vosa",
        2: "T3 - bříza",
        3: "G6 - bojínek"
    },
    2: {
        0: "IgE celkové",
        1: "ECP",
        2: "Diaminooxidáza (hladina DAO)"
    },
    3: {
        0: "I1 - včela",
        1: "I3 - vosa"
    },
    4: {
        0: "AlaTOP-inhalační",
        1: "Fp5 - potraviny 5"
    }
    # TODO: Add allergen categories for page 2
}

# ============================================================================
# CATEGORY MAPPING - Page 2
# ============================================================================

CATEGORY_MAPPING = {
    # Column 0: 22 rows (indices 0-21) → Category 0 (items 0-20)
    (0, 0): (0, 0),   # Row 0 → G2 troskut, G6 bojínek, T3 bříza...
    (0, 1): (0, 1),   # Row 1 → F1 vaječný bílek, F2 kravské mléko...
    (0, 2): (0, 2),   # Row 2 → D1, D2, D3 Derm. microc...
    (0, 3): (0, 3),   # Row 3 → H1 domácí prach, D1 Derm. pteron...
    (0, 4): (0, 4),   # Row 4 → E1 kočka epitel, E3 kůň srst...
    (0, 5): (0, 5),   # Row 5 → E6 morče, E82 králík...
    (0, 6): (0, 6),   # Row 6 → E70 husa, E85 kuře...
    (0, 7): (0, 7),   # Row 7 → E78 andulka, E91 papoušek...
    (0, 8): (0, 8),   # Row 8 → F13 burský ořech, F17 lískový ořech...
    (0, 9): (0, 9),   # Row 9 → F3 treska, F24 kreveta...
    (0, 10): (0, 10), # Row 10 → F4 pšenice, F7 oves...
    (0, 11): (0, 11), # Row 11 → F33 pomeranč, F49 jablko...
    (0, 12): (0, 12), # Row 12 → F25 rajče, F31 mrkev...
    (0, 13): (0, 13), # Row 13 → F27 hovězí, F83 kuřecí...
    (0, 14): (0, 14), # Row 14 → G3 srha, G4 kostřava...
    (0, 15): (0, 15), # Row 15 → G1 tomka, G5 jílek...
    (0, 16): (0, 16), # Row 16 → M1 Penicillium notatum...
    (0, 17): (0, 17), # Row 17 → T1 javor, T10 ořešák...
    (0, 18): (0, 18), # Row 18 → T2 olše, T4 líska...
    (0, 19): (0, 19), # Row 19 → T2 olše, T3 bříza...
    (0, 20): (0, 20), # Row 20 → W1 ambrózie pelyňkolistá...
    (0, 21): (0, 20), # Row 21 → (extra row, map to last item)
    
    # Column 1: 5 rows (indices 0-4) → Category 1 (items 0-3)
    (1, 0): (1, 0),   # Row 0 → I1 - včela
    (1, 1): (1, 1),   # Row 1 → I3 - vosa
    (1, 2): (1, 2),   # Row 2 → T3 - bříza
    (1, 3): (1, 3),   # Row 3 → G6 - bojínek
    (1, 4): (1, 3),   # Row 4 → (extra row, map to last item)
    
    # Column 2: 4 rows (indices 0-3) → Category 2 (items 0-2)
    (2, 0): (2, 0),   # Row 0 → IgE celkové
    (2, 1): (2, 1),   # Row 1 → ECP
    (2, 2): (2, 2),   # Row 2 → Diaminooxidáza (hladina DAO)
    (2, 3): (2, 2),   # Row 3 → (extra row, map to last item)
    
    # Column 3: 3 rows (indices 0-2) → Category 3 (items 0-1)
    (3, 0): (3, 0),   # Row 0 → I1 - včela
    (3, 1): (3, 1),   # Row 1 → I3 - vosa
    (3, 2): (3, 1),   # Row 2 → (extra row, map to last item)
    
    # Column 4: 3 rows (indices 0-2) → Category 4 (items 0-1)
    (4, 0): (4, 0),   # Row 0 → AlaTOP-inhalační
    (4, 1): (4, 1),   # Row 1 → Fp5 - potraviny 5
    (4, 2): (4, 1),   # Row 2 → (extra row, map to last item)
}
