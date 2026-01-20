# Column X boundaries (left_x, right_x) for each of 4 columns
COLUMN_BOUNDS = [
    (40, 421),      # Column 0
    (421, 805),     # Column 1
    (805, 1190),    # Column 2
    (1190, 1555),   # Column 3
]

# Detection type per column: 'checkbox' or 'text'
COLUMN_DETECTION_TYPE = {
    0: 'checkbox',  # Column 0 - allergen checkboxes
    1: 'checkbox',  # Column 1 - checkboxes
    2: 'checkbox',  # Column 2 - checkboxes
    3: 'checkbox',  # Column 3 - checkboxes
}

# Width of checkbox area from right edge of each column
CHECKBOX_AREA_WIDTH = 77

# Vertical margin to add above and below each row for better checkbox detection
# Helps compensate for minor positioning differences
ROW_MARGIN = 8

# ============================================================================
# ROW POSITIONS - rucne
# ============================================================================

ROW_POSITIONS = {
    0: [  # Column 0
        75, 113, 143, 173, 203, 233, 263, 293, 327, 357,
        387, 417, 447, 477, 507, 539, 570, 602, 632, 665,
        697, 727, 759, 790, 822, 850, 882, 912, 946, 977,
        1005, 1037, 1067, 1097, 1130, 1160, 1190, 1225, 1256, 1288,
        1318, 1348, 1378, 1408, 1438, 1470, 1500, 1530, 1563, 1595, 1625,
        1655, 1685, 1717, 1750, 1780, 1810, 1840, 1870, 1905, 1935,
        1965, 1997, 2027, 2057, 2090, 2122
    ],
    1: [  # Column 1
        75, 113, 143, 173, 203, 233, 263, 293, 327, 357,
        387, 417, 447, 477, 507, 539, 570, 602, 632, 665,
        697, 727, 759, 790, 822, 850, 882, 912, 946, 977,
        1005, 1037, 1067, 1097, 1130, 1160, 1190, 1225, 1256, 1288,
        1318, 1348, 1378, 1408, 1438, 1470, 1500, 1530, 1563, 1595,
        1655, 1685, 1717, 1750, 1780, 1810, 1840, 1870, 1905, 1935,
        1965, 1997, 2027, 2057, 2090, 2122
    ],
    2: [  # Column 2
        75, 113, 143, 173, 203, 233, 263, 293, 327, 357,
        387, 417, 447, 477, 507, 539, 570, 602, 632, 665,
        697, 727, 759, 790, 822, 850, 882, 912, 946, 977,
        1005, 1037, 1067, 1097, 1130, 1160, 1190, 1225, 1256, 1288,
        1318, 1348, 1378, 1408, 1438, 1470, 1500, 1530, 1595, 1625,
        1655, 1685, 1717, 1750, 1780, 1810, 1840, 1870, 1905, 1935,
        1965, 1997, 2027, 2057, 2090, 2122
    ],
    3: [  # Column 3
        75, 113, 143, 173, 203, 233, 263, 293, 327, 357,
        387, 417, 447, 477, 507, 539, 570, 602, 632, 665,
        697, 727, 759, 790, 822, 850, 882, 912, 946, 977,
        1037, 1097, 1130, 1160, 1190, 1225, 1256, 1288,
        1318, 1348, 1408, 1438, 1470, 1500, 1530, 1563
    ],
}

# ============================================================================
# ALLERGEN NAMES
# ============================================================================

ALLERGEN_NAMES = {
   0: {0: "Header - DOMÁCÍ PROSTŘEDÍ",
    1: "D1 - Dermatophagoides pteron",
    2: "A310 - nDer p 1",
    3: "A316 - nDer p 2",
    4: "D205 - rDer p 10 (tropomyosin)",
    5: "D2 - Dermatophagoides farinae",
    6: "A295 - nDer f1",
    7: "A302 - nDer f2",
    8: "H1 - domácí prach"
},

1: {0: "Header - HMYZ",
    1: "I1 - včela medonosná",
    2: "I208 - rApi m 1 (fosfolipáza A2)",
    3: "I214 - rApi m 2 (hyaluronidáza)",
    4: "I216 - rApi m 5",
    5: "I217 - rApi m 10",
    6: "I3 - vosa obecná",
    7: "I211 - rVes v 1 (fosfolipáza A1)",
    8: "I209 - rVes v 5",
    9: "I6 - šváb/rus domácí",
    10: "I71 - komár",
    11: "I75 - sršeň",
    12: "I77 - vosík",
    13: "I205 - čmelák"
},

2: {0: "Header - ZVÍŘATA EPITELIE/SRST",
    1: "E1 - kočka",
    2: "A345 - nFel d 1",
    3: "E2 - pes - epitelie",
    4: "E3 - kůň",
    5: "E4 - kráva",
    6: "E5 - pes - srst",
    7: "A174 - nCan f1",
    8: "E6 - morče",
    9: "E81 - ovce",
    10: "E82 - králík",
    11: "E84 - křeček",
    12: "E87 - krysa",
    13: "E88 - myš"
},

3: {0: "Header - ZVÍŘATA PEŘÍ",
    1: "E70 - husa",
    2: "E77 - andulka - trus",
    3: "E78 - andulka - peří",
    4: "E86 - kachna",
    5: "E91 - papoušek",
    6: "E201 - kanár"
},

4: {0: "Header - PLÍSNĚ",
    1: "M1 - Penicillium notatum",
    2: "M2 - Cladosporium herbarum",
    3: "M3 - Aspergillus fumigatus",
    4: "M4 - Mucor racemosus",
    5: "M5 - Candida albicans",
    6: "M6 - Alternaria alternata",
    7: "M209 - rAlt a 1",
    8: "M207 - Aspergillus niger"
},

5: {0: "Header - TRÁVY",
    1: "G1 - tomka vonná",
    2: "G2 - troskot",
    3: "G3 - srha laločnatá",
    4: "G4 - kostřava luční",
    5: "G5 - jílek vytrvalý",
    6: "G6 - bojínek luční",
    7: "G205 - rPhl p 1",
    8: "G206 - rPhl p 2",
    9: "G207 - rPhl p 4",
    10: "G215 - rPhl p 5 b",
    11: "G210 - rPhl p 7",
    12: "G212 - rPhl p 12 (profilin)",
    13: "G8 - lipnice luční",
    14: "G12 - žito",
    15: "G13 - medyněk vlnatý",
    16: "G14 - oves",
    17: "G15 - pšenice",
    18: "G201 - ječmen",
    19: "G202 - kukuřice"
},

6: {0: "Header - STROMY",
    1: "T1 - javor",
    2: "T2 - olše",
    3: "T3 - bříza",
    4: "A208 - nBet v 1 (PR-10)",
    5: "T212 - rBet v 2 (profilin)",
    6: "T220 - rBet v 4",
    7: "T225 - rBet v 6",
    8: "T214 - líska",
    9: "T7 - dub",
    10: "T8 - jilm",
    11: "T9 - olivovník",
    12: "T10 - ořešák vlašský",
    13: "T11 - platan",
    14: "T12 - vrba",
    15: "T208 - jasan",
    16: "T17 - cedr",
    17: "T19 - akát",
    18: "T96 - topol",
    19: "T205 - bez černý",
    20: "T208 - lípa",
    21: "T209 - habr"
},

7: {0: "Header - PLEVELY, BYLINY, KVĚTINY",
    1: "W1 - ambrózie peřenolistá",
    2: "W5 - pelyněk pravý",
    3: "W6 - pelyněk černobýl",
    4: "A753 - nArt v 1",
    5: "W233 - nArt v 3 (LTP)",
    6: "W8 - smetánka lékařská",
    7: "W9 - jitrocel kopinatý",
    8: "W10 - merlík bílý",
    9: "W15 - lebeda obecná",
    10: "W19 - drnavec",
    11: "W20 - kopřiva dvoudomá",
    12: "W203 - řepka olejka",
    13: "W206 - heřmánek pravý",
    14: "W209 - ambrózie směs druhů"
},

8: {0: "Header - POTRAVINY"},

9: {0: "Header - MLÉKO",
    1: "F2 - mléko kravské čerstvé",
    2: "F76 - nBos d 4 (α-lactalbumin)",
    3: "F77 - nBos d 5 (β-lactoglobulin)",
    4: "F204 - nBos d 6 (hovězí sérový albumin)",
    5: "F78 - nBos d 8 (kasein)",
    6: "F231 - mléko kravské svařené",
    7: "F300 - mléko kozí",
    8: "F360 - jogurt"
},

10: {0: "Header - VEJCE",
     1: "F1 - vejce - bílek",
     2: "F75 - vejce - žloutek",
     3: "F233 - nGal d 1 (ovomucoid)",
     4: "F232 - nGal d 2 (ovalbumin)",
     5: "F323 - nGal d 3 (conalbumin)"
},

11: {0: "Header - MOUKA, PŘÍLOHY",
     1: "F4 - pšeničná",
     2: "F343 - nTri a 14 (LTP)",
     3: "F416 - rTri a 19 (ω-5-gliadin)",
     4: "F79 - gliadin (gluten, lepek)",
     5: "F5 - žitná",
     6: "F6 - ječná",
     7: "F7 - ovesná",
     8: "F8 - kukuřice",
     9: "F9 - rýže",
     10: "F11 - pohanka",
     11: "F14 - sója",
     12: "F225 - rGly m 4 (PR-10)",
     13: "F431 - nGly m 5 (β-conglycin)",
     14: "F432 - nGly m 6 (glycinin)",
     15: "F335 - lupina"
},

12: {0: "Header - OŘECHY, SEMENA",
     1: "F10 - semínko sezamové",
     2: "F13 - burský ořech",
     3: "F424 - rAra h 1",
     4: "F423 - rAra h 2",
     5: "F424 - rAra h 3",
     6: "F352 - rAra h 8 (PR-10)",
     7: "F427 - rAra h 9 (LTP)",
     8: "F17 - lískové ořechy",
     9: "F428 - rCor a 1 (PR-10)",
    10: "F425 - rCor a 8 (LTP)",
    11: "F430 - rCor a 9",
    12: "F439 - rCor a 14",
    13: "F18 - para ořechy",
    14: "F20 - mandle",
    15: "F36 - kokos",
     16: "K84 - semínko slunečnicové",
     17: "F202 - kešu",
     18: "F443 - rAna o 3",
     19: "F203 - pistácie",
     20: "F226 - semínko tykvové (dýň.)",
     21: "F256 - vlašské ořechy",
     22: "F441 - rJug r 1",
     23: "F442 - rJug r 3 (LTP)",
     24: "F333 - semínko lněné"
},

13: {0: "Header - RYBY, VODNÍ ŽIVOČICHOVÉ",
     1: "F13 - treska",
     2: "F462 - rGad c 1",
     3: "F24 - kreveta",
     4: "F351 - rPen a 1 (tropomyosin)",
     5: "F40 - tuňák",
     6: "F41 - losos",
     7: "F204 - pstruh"
},

14: {0: "Header - MASO",
     1: "F26 - vepřové maso",
     2: "F27 - hovězí maso",
     3: "F204 - nBos d 6 (hovězí sérový albumin)",
     4: "F283 - drůbeží (kuřecí) maso",
     5: "F284 - krůtí maso",
     6: "F215 - alpha-gal"
},

15: {0: "Header - POCHUTINY",
     1: "F90 - pivo - slad",
     2: "F93 - kakao",
     3: "F105 - čokoláda",
     4: "F221 - káva"
},

16: {0: "Header - OVOCE, ZELENINA",
    1: "F12 - hrášek",
    2: "F15 - fazole",
    3: "F25 - rajče",
    4: "F30 - mrkev",
    5: "F33 - pomeranč",
    6: "F35 - brambor",
    7: "F44 - jahoda",
    8: "F47 - česnek",
    9: "F48 - cibule",
    10: "F49 - jablko",
    11: "F434 - rMal d 1 (PR-10)",
    12: "F435 - rMal d 3 (LTP)",
    13: "F84 - kiwi",
    14: "F430 - rAct d 8 (PR-10)",
    15: "F85 - celer",
    16: "F86 - petržel",
    17: "F91 - mango",
    18: "F92 - banán",
    19: "F94 - hruška",
    20: "F95 - broskev",
    21: "F96 - avokádo",
    22: "F208 - citron",
    23: "F210 - ananas",
    24: "F224 - mák",
    25: "F235 - čočka",
    26: "F237 - meruňka",
    27: "F244 - okurka",
    28: "F259 - hrozny",
    29: "F260 - brokolice",
    30: "F263 - paprika",
    31: "F291 - květák",
    32: "F302 - mandarinka",
    33: "F343 - maliny"
},

17: {0: "Header - KOŘENÍ",
     1: "F218 - paprika",
     2: "F274 - majoránka",
     3: "F287 - pepř černý"
},

18: {0: "Header - ÚPRAVA POTRAVIN - ADITIVA",
     1: "F45 - E408 kvasnice pekařské (řádově)",
     2: "F46 - E412 guarová guma",
     3: "F340 - E120 karmín, košenila"
},

19: {0: "Header - LÉKY",
     1: "C1 - Penicillin G",
     2: "C2 - Penicillin V",
     3: "C5 - Ampicillin",
     4: "C6 - Amoxicillin",
     5: "C7 - Cefaclor"
},

20: {0: "Header - PROFESNÍ A KONTAKTNÍ ALERGENY",
     1: "K82 - latex",
     2: "K215 - rHev b 1",
     3: "K220 - rHev b 6.02"
},

21: {0: "Header - OSTATNÍ",
     1: "0214 - MUXF3 (CCD)"
}
}

# ============================================================================
# CATEGORY MAPPING
# ============================================================================
# Maps (col_idx, row_idx) from form positions to (category_idx, item_idx) 
# in ALLERGEN_NAMES above.

CATEGORY_MAPPING = {
    
    # Category 0: DOMÁCÍ PROSTŘEDÍ (9 items: rows 0-8)
    (0, 0): (0, 0),   # Header - DOMÁCÍ PROSTŘEDÍ
    (0, 1): (0, 1),   # D1 - Dermatophagoides pteron
    (0, 2): (0, 2),   # A310 - nDer p 1
    (0, 3): (0, 3),   # A316 - nDer p 2
    (0, 4): (0, 4),   # D205 - rDer p 10 (tropomyosin)
    (0, 5): (0, 5),   # D2 - Dermatophagoides farinae
    (0, 6): (0, 6),   # A295 - nDer f1
    (0, 7): (0, 7),   # A302 - nDer f2
    (0, 8): (0, 8),   # H1 - domácí prach
    
    # Category 1: HMYZ (14 items: rows 9-22)
    (0, 9): (1, 0),   # Header - HMYZ
    (0, 10): (1, 1),  # I1 - včela medonosná
    (0, 11): (1, 2),  # I208 - rApi m 1 (fosfolipáza A2)
    (0, 12): (1, 3),  # I214 - rApi m 2 (hyaluronidáza)
    (0, 13): (1, 4),  # I216 - rApi m 5
    (0, 14): (1, 5),  # I217 - rApi m 10
    (0, 15): (1, 6),  # I3 - vosa obecná
    (0, 16): (1, 7),  # I211 - rVes v 1 (fosfolipáza A1)
    (0, 17): (1, 8),  # I209 - rVes v 5
    (0, 18): (1, 9),  # I6 - šváb/rus domácí
    (0, 19): (1, 10), # I71 - komár
    (0, 20): (1, 11), # I75 - sršeň
    (0, 21): (1, 12), # I77 - vosík
    (0, 22): (1, 13), # I205 - čmelák
    
    # Category 2: ZVÍŘATA EPITELIE/SRST (14 items: rows 23-36)
    (0, 23): (2, 0),  # Header - ZVÍŘATA EPITELIE/SRST
    (0, 24): (2, 1),  # E1 - kočka
    (0, 25): (2, 2),  # A345 - nFel d 1
    (0, 26): (2, 3),  # E2 - pes - epitelie
    (0, 27): (2, 4),  # E3 - kůň
    (0, 28): (2, 5),  # E4 - kráva
    (0, 29): (2, 6),  # E5 - pes - srst
    (0, 30): (2, 7),  # A174 - nCan f1
    (0, 31): (2, 8),  # E6 - morče
    (0, 32): (2, 9),  # E81 - ovce
    (0, 33): (2, 10), # E82 - králík
    (0, 34): (2, 11), # E84 - křeček
    (0, 35): (2, 12), # E87 - krysa
    (0, 36): (2, 13), # E88 - myš
    
    # Category 3: ZVÍŘATA PEŘÍ (7 items: rows 37-43)
    (0, 37): (3, 0),  # Header - ZVÍŘATA PEŘÍ
    (0, 38): (3, 1),  # E70 - husa
    (0, 39): (3, 2),  # E77 - andulka - trus
    (0, 40): (3, 3),  # E78 - andulka - peří
    (0, 41): (3, 4),  # E86 - kachna
    (0, 42): (3, 5),  # E91 - papoušek
    (0, 43): (3, 6),  # E201 - kanár
    
    # Category 4: PLÍSNĚ (9 items: rows 44-52)
    (0, 44): (4, 0),  # Header - PLÍSNĚ
    (0, 45): (4, 1),  # M1 - Penicillium notatum
    (0, 46): (4, 2),  # M2 - Cladosporium herbarum
    (0, 47): (4, 3),  # M3 - Aspergillus fumigatus
    (0, 48): (4, 4),  # M4 - Mucor racemosus
    (0, 49): (4, 5),  # M5 - Candida albicans
    (0, 50): (4, 6),  # M6 - Alternaria alternata
    (0, 51): (4, 7),  # M209 - rAlt a 1
    (0, 52): (4, 8),  # M207 - Aspergillus niger
    
    # Category 5: TRÁVY (first 13 of 20 items: rows 53-65)
    (0, 53): (5, 0),  # Header - TRÁVY
    (0, 54): (5, 1),  # G1 - tomka vonná
    (0, 55): (5, 2),  # G2 - troskot
    (0, 56): (5, 3),  # G3 - srha laločnatá
    (0, 57): (5, 4),  # G4 - kostřava luční
    (0, 58): (5, 5),  # G5 - jílek vytrvalý
    (0, 59): (5, 6),  # G6 - bojínek luční
    (0, 60): (5, 7),  # G205 - rPhl p 1
    (0, 61): (5, 8),  # G206 - rPhl p 2
    (0, 62): (5, 9),  # G207 - rPhl p 4
    (0, 63): (5, 10), # G215 - rPhl p 5 b
    (0, 64): (5, 11), # G210 - rPhl p 7
    (0, 65): (5, 12), # G212 - rPhl p 12 (profilin)
    
    # ==========================================================================
    # COLUMN 1 (65 rows: 0-64)
    # ==========================================================================
    
    # Category 5: TRÁVY (remaining 7 items: rows 0-6)
    (1, 0): (5, 13),  # G8 - lipnice luční
    (1, 1): (5, 14),  # G12 - žito
    (1, 2): (5, 15),  # G13 - medyněk vlnatý
    (1, 3): (5, 16),  # G14 - oves
    (1, 4): (5, 17),  # G15 - pšenice
    (1, 5): (5, 18),  # G201 - ječmen
    (1, 6): (5, 19),  # G202 - kukuřice
    
    # Category 6: STROMY (22 items: rows 7-28)
    (1, 7): (6, 0),   # Header - STROMY
    (1, 8): (6, 1),   # T1 - javor
    (1, 9): (6, 2),   # T2 - olše
    (1, 10): (6, 3),  # T3 - bříza
    (1, 11): (6, 4),  # A208 - nBet v 1 (PR-10)
    (1, 12): (6, 5),  # T212 - rBet v 2 (profilin)
    (1, 13): (6, 6),  # T220 - rBet v 4
    (1, 14): (6, 7),  # T225 - rBet v 6
    (1, 15): (6, 8),  # T214 - líska
    (1, 16): (6, 9),  # T7 - dub
    (1, 17): (6, 10), # T8 - jilm
    (1, 18): (6, 11), # T9 - olivovník
    (1, 19): (6, 12), # T10 - ořešák vlašský
    (1, 20): (6, 13), # T11 - platan
    (1, 21): (6, 14), # T12 - vrba
    (1, 22): (6, 15), # T208 - jasan
    (1, 23): (6, 16), # T17 - cedr
    (1, 24): (6, 17), # T19 - akát
    (1, 25): (6, 18), # T96 - topol
    (1, 26): (6, 19), # T205 - bez černý
    (1, 27): (6, 20), # T208 - lípa
    (1, 28): (6, 21), # T209 - habr
    
    # Category 7: PLEVELY, BYLINY, KVĚTINY (15 items: rows 29-43)
    (1, 29): (7, 0),  # Header - PLEVELY, BYLINY, KVĚTINY
    (1, 30): (7, 1),  # W1 - ambrózie peřenolistá
    (1, 31): (7, 2),  # W5 - pelyněk pravý
    (1, 32): (7, 3),  # W6 - pelyněk černobýl
    (1, 33): (7, 4),  # A753 - nArt v 1
    (1, 34): (7, 5),  # W233 - nArt v 3 (LTP)
    (1, 35): (7, 6),  # W8 - smetánka lékařská
    (1, 36): (7, 7),  # W9 - jitrocel kopinatý
    (1, 37): (7, 8),  # W10 - merlík bílý
    (1, 38): (7, 9),  # W15 - lebeda obecná
    (1, 39): (7, 10), # W19 - drnavec
    (1, 40): (7, 11), # W20 - kopřiva dvoudomá
    (1, 41): (7, 12), # W203 - řepka olejka
    (1, 42): (7, 13), # W206 - heřmánek pravý
    (1, 43): (7, 14), # W209 - ambrózie směs druhů
    
    # Category 8: POTRAVINY (1 item: row 44)
    (1, 44): (8, 0),  # Header - POTRAVINY
    
    # Category 9: MLÉKO (9 items: rows 45-53)
    (1, 45): (9, 0),  # Header - MLÉKO
    (1, 46): (9, 1),  # F2 - mléko kravské čerstvé
    (1, 47): (9, 2),  # F76 - nBos d 4 (α-lactalbumin)
    (1, 48): (9, 3),  # F77 - nBos d 5 (β-lactoglobulin)
    (1, 49): (9, 4),  # F204 - nBos d 6 (hovězí sérový albumin)
    (1, 50): (9, 5),  # F78 - nBos d 8 (kasein)
    (1, 51): (9, 6),  # F231 - mléko kravské svařené
    (1, 52): (9, 7),  # F300 - mléko kozí
    (1, 53): (9, 8),  # F360 - jogurt
    
    # Category 10: VEJCE (6 items: rows 54-59)
    (1, 54): (10, 0), # Header - VEJCE
    (1, 55): (10, 1), # F1 - vejce - bílek
    (1, 56): (10, 2), # F75 - vejce - žloutek
    (1, 57): (10, 3), # F233 - nGal d 1 (ovomucoid)
    (1, 58): (10, 4), # F232 - nGal d 2 (ovalbumin)
    (1, 59): (10, 5), # F323 - nGal d 3 (conalbumin)
    
    # Category 11: MOUKA, PŘÍLOHY (first 5 of 16 items: rows 60-64)
    (1, 60): (11, 0), # Header - MOUKA, PŘÍLOHY
    (1, 61): (11, 1), # F4 - pšeničná
    (1, 62): (11, 2), # F343 - nTri a 14 (LTP)
    (1, 63): (11, 3), # F416 - rTri a 19 (ω-5-gliadin)
    (1, 64): (11, 4), # F79 - gliadin (gluten, lepek)
    
    # ==========================================================================
    # COLUMN 2 (65 rows: 0-64)
    # ==========================================================================
    
    # Category 11: MOUKA, PŘÍLOHY (remaining 11 items: rows 0-10)
    (2, 0): (11, 5),  # F5 - žitná
    (2, 1): (11, 6),  # F6 - ječná
    (2, 2): (11, 7),  # F7 - ovesná
    (2, 3): (11, 8),  # F8 - kukuřičná
    (2, 4): (11, 9),  # F9 - rýže
    (2, 5): (11, 10), # F11 - pohanka
    (2, 6): (11, 11), # F14 - sója
    (2, 7): (11, 12), # F225 - rGly m 4 (PR-10)
    (2, 8): (11, 13), # F431 - nGly m 5 (β-conglycin)
    (2, 9): (11, 14), # F432 - nGly m 6 (glycinin)
    (2, 10): (11, 15), # F335 - lupina
    
    # Category 12: OŘECHY, SEMENA (25 items: rows 11-35)
    (2, 11): (12, 0), # Header - OŘECHY, SEMENA
    (2, 12): (12, 1), # F10 - semínko sezamové
    (2, 13): (12, 2), # F13 - burský ořech
    (2, 14): (12, 3), # F424 - rAra h 1
    (2, 15): (12, 4), # F423 - rAra h 2
    (2, 16): (12, 5), # F424 - rAra h 3
    (2, 17): (12, 6), # F352 - rAra h 8 (PR-10)
    (2, 18): (12, 7), # F427 - rAra h 9 (LTP)
    (2, 19): (12, 8), # F17 - lískové ořechy
    (2, 20): (12, 9), # F428 - rCor a 1 (PR-10)
    (2, 21): (12, 10), # F425 - rCor a 8 (LTP)
    (2, 22): (12, 11), # F430 - rCor a 9
    (2, 23): (12, 12), # F439 - rCor a 14
    (2, 24): (12, 13), # F18 - para ořechy
    (2, 25): (12, 14), # F20 - mandle
    (2, 26): (12, 15), # F36 - kokos
    (2, 27): (12, 16), # K84 - semínko slunečnicové
    (2, 28): (12, 17), # F202 - kešu
    (2, 29): (12, 18), # F443 - rAna o 3
    (2, 30): (12, 19), # F203 - pistácie
    (2, 31): (12, 20), # F226 - semínko tykvové (dýň.)
    (2, 32): (12, 21), # F256 - vlašské ořechy
    (2, 33): (12, 22), # F441 - rJug r 1
    (2, 34): (12, 23), # F442 - rJug r 3 (LTP)
    (2, 35): (12, 24), # F333 - semínko lněné
    
    # Category 13: RYBY, VODNÍ ŽIVOČICHOVÉ (8 items: rows 36-43)
    (2, 36): (13, 0), # Header - RYBY, VODNÍ ŽIVOČICHOVÉ
    (2, 37): (13, 1), # F13 - treska
    (2, 38): (13, 2), # F462 - rGad c 1
    (2, 39): (13, 3), # F24 - kreveta
    (2, 40): (13, 4), # F351 - rPen a 1 (tropomyosin)
    (2, 41): (13, 5), # F40 - tuňák
    (2, 42): (13, 6), # F41 - losos
    (2, 43): (13, 7), # F204 - pstruh
    
    # Category 14: MASO (7 items: rows 44-50)
    (2, 44): (14, 0), # Header - MASO
    (2, 45): (14, 1), # F26 - vepřové maso
    (2, 46): (14, 2), # F27 - hovězí maso
    (2, 47): (14, 3), # F204 - nBos d 6 (hovězí sérový albumin)
    (2, 48): (14, 4), # F283 - drůbeží (kuřecí) maso
    (2, 49): (14, 5), # F284 - krůtí maso
    (2, 50): (14, 6), # F215 - alpha-gal
    
    # Category 15: POCHUTINY (5 items: rows 51-55)
    (2, 51): (15, 0), # Header - POCHUTINY
    (2, 52): (15, 1), # F90 - pivo - slad
    (2, 53): (15, 2), # F93 - kakao
    (2, 54): (15, 3), # F105 - čokoláda
    (2, 55): (15, 4), # F221 - káva
    
    # Category 16: OVOCE, ZELENINA (first 9 of 34 items: rows 56-64)
    (2, 56): (16, 0), # Header - OVOCE, ZELENINA
    (2, 57): (16, 1), # F12 - hrášek
    (2, 58): (16, 2), # F15 - fazole
    (2, 59): (16, 3), # F25 - rajče
    (2, 60): (16, 4), # F30 - mrkev
    (2, 61): (16, 5), # F33 - pomeranč
    (2, 62): (16, 6), # F35 - brambor
    (2, 63): (16, 7), # F44 - jahoda
    (2, 64): (16, 8), # F47 - česnek
    
    # ==========================================================================
    # COLUMN 3 (45 rows: 0-44)
    # ==========================================================================
    
    # Category 16: OVOCE, ZELENINA (remaining 25 items: rows 0-24)
    (3, 0): (16, 9), # F48 - cibule
    (3, 1): (16, 10), # F49 - jablko
    (3, 2): (16, 11), # F434 - rMal d 1 (PR-10)
    (3, 3): (16, 12), # F435 - rMal d 3 (LTP)
    (3, 4): (16, 13), # F84 - kiwi
    (3, 5): (16, 14), # F430 - rAct d 8 (PR-10)
    (3, 6): (16, 15), # F85 - celer
    (3, 7): (16, 16), # F86 - petržel
    (3, 8): (16, 17), # F91 - mango
    (3, 9): (16, 18), # F92 - banán
    (3, 10): (16, 19), # F94 - hruška
    (3, 11): (16, 20), # F95 - broskev
    (3, 12): (16, 21), # F96 - avokádo
    (3, 13): (16, 22), # F208 - citron
    (3, 14): (16, 23), # F210 - ananas
    (3, 15): (16, 24), # F224 - mák
    (3, 16): (16, 25), # F235 - čočka
    (3, 17): (16, 26), # F237 - meruňka
    (3, 18): (16, 27), # F244 - okurka
    (3, 19): (16, 28), # F259 - hrozny
    (3, 20): (16, 29), # F260 - brokolice
    (3, 21): (16, 30), # F263 - paprika
    (3, 22): (16, 31), # F291 - květák
    (3, 23): (16, 32), # F302 - mandarinka
    (3, 24): (16, 33), # F343 - maliny
    
    # Category 17: KOŘENÍ (4 items: rows 25-28)
    (3, 25): (17, 0), # Header - KOŘENÍ
    (3, 26): (17, 1), # F218 - paprika
    (3, 27): (17, 2), # F274 - majoránka
    (3, 28): (17, 3), # F287 - pepř černý
    
    # Category 18: ÚPRAVA POTRAVIN - ADITIVA (4 items: rows 29-32)
    (3, 29): (18, 0), # Header - ÚPRAVA POTRAVIN - ADITIVA
    (3, 30): (18, 1), # F45 - E408 kvasnice pekařské (řádově)
    (3, 31): (18, 2), # F46 - E412 guarová guma
    (3, 32): (18, 3), # F340 - E120 karmín, košenila
    
    # Category 19: LÉKY (6 items: rows 33-38)
    (3, 33): (19, 0), # Header - LÉKY
    (3, 34): (19, 1), # C1 - Penicillin G
    (3, 35): (19, 2), # C2 - Penicillin V
    (3, 36): (19, 3), # C5 - Ampicillin
    (3, 37): (19, 4), # C6 - Amoxicillin
    (3, 38): (19, 5), # C7 - Cefaclor
    
    # Category 20: PROFESNÍ A KONTAKTNÍ ALERGENY (4 items: rows 39-42)
    (3, 39): (20, 0), # Header - PROFESNÍ A KONTAKTNÍ ALERGENY
    (3, 40): (20, 1), # K82 - latex
    (3, 41): (20, 2), # K215 - rHev b 1
    (3, 42): (20, 3), # K220 - rHev b 6.02
    
    # Category 21: OSTATNÍ (2 items: rows 43-44)
    (3, 43): (21, 0), # Header - OSTATNÍ
    (3, 44): (21, 1), # 0214 - MUXF3 (CCD)
}