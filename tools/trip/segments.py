# The trip's sections in driving order: id, he, en, road, from-via, to-via, flags.
# from/to are names in data/vias.json; the mile ranges come from the route.
SEGMENTS = [
    ("nyc",          "ניו יורק: תחילת הטיול",                    "New York City",                  "95", "New York", None, {}),
    ("mid_atlantic", "פילדלפיה, בולטימור ו-וושינגטון",            "Philadelphia, Baltimore & Washington DC", "95", "New York", "Richmond", {}),
    ("carolinas",    "וירג׳יניה והקרוליינות",                     "Virginia & the Carolinas",       "95", "Richmond", "Savannah", {}),
    ("ga_fl_coast",  "סוואנה, ג׳קסונוויל וסנט אוגוסטין",          "Savannah, Jacksonville & St. Augustine", "95", "Savannah", "Daytona Beach", {}),
    ("fl_east",      "חוף פלורידה המזרחי: דייטונה → מיאמי",       "Florida's East Coast",           "95", "Daytona Beach", "Miami", {}),
    ("miami",        "מיאמי, אוורגליידס והקיז",                   "Miami, Everglades & the Keys",   "1",  "Miami", None, {}),
    ("florida_north", "מרכז וצפון פלורידה: אורלנדו → טלהאסי",     "Central & North Florida",        "75", "Miami", "Tallahassee", {}),
    ("gulf",         "חוף המפרץ: פנהנדל פלורידה, אלבמה ומיסיסיפי", "The Gulf Coast",                "10", "Tallahassee", "New Orleans", {"isnew": 1}),
    ("louisiana",    "ניו אורלינס, לואיזיאנה ויוסטון",             "New Orleans, Louisiana & Houston", "10", "New Orleans", "Houston", {"isnew": 1}),
    ("dallas",       "טקסס: יוסטון, אוסטין ודאלאס",                "Texas: Houston → Dallas–Fort Worth", "35", "Houston", "Fort Worth", {"isnew": 1}),
    ("nm_tx_north",  "צפון טקסס וניו מקסיקו: אמרילו → אלבקרקי → סנטה פה", "North Texas & New Mexico", "25", "Fort Worth", "Denver", {"isnew": 1}),
    ("colorado",     "דנבר, לאבלנד (סקי) והרוקיז",                "Denver, Loveland & the Rockies", "70", "Denver", "Vail", {}),
    ("moab",         "מערב קולורדו ומואב",                        "Western Colorado & Moab",        "70", "Vail", "Green River", {}),
    ("utah_north",   "צפון יוטה → סולט לייק סיטי",                "Northern Utah",                  "6",  "Green River", "Salt Lake City", {}),
    ("nevada80",     "נבדה: סולט פלטס → רינו",                    "Nevada on I-80",                 "80", "Salt Lake City", "Reno", {}),
    ("tahoe_sac",    "לייק טאהו וסקרמנטו → סן פרנסיסקו",          "Tahoe & Sacramento",             "80", "Reno", "San Francisco", {}),
    ("sf",           "סן פרנסיסקו ואזור המפרץ",                   "San Francisco Bay Area",         "101", "San Francisco", None, {}),
    ("hwy1",         "כביש החוף 1: חלופה נופית ל-I-5",           "Pacific Coast Highway (alt.)",   "1",  "San Francisco", "Los Angeles",
     {"note": "המסלול הרגיל נוסע ב-I-5 (כ-6 שעות). כביש 1 לאורך החוף יפה בהרבה ומוסיף בערך 3 שעות."}),
    ("la",           "לוס אנג׳לס וסביבתה",                        "Greater Los Angeles",            "405", "Los Angeles", None, {}),
    ("la2lv",        "המדבר: לוס אנג׳לס → לאס וגאס",              "Mojave Desert",                  "15", "Los Angeles", "Las Vegas", {}),
    ("vegas",        "לאס וגאס והסביבה",                          "Las Vegas",                      "15", "Las Vegas", None, {}),
    ("utah",         "סטייה מווגאס: ציון, בריס ודרום יוטה",       "Detour: Southern Utah",          "9",  None, None,
     {"note": "לא על המסלול. ציון נמצא בערך 2.5 שעות מלאס וגאס, ובריס בערך 4 שעות."}),
    ("phoenix",      "לאס וגאס → פיניקס (כביש 93): סוף הטיול",    "Las Vegas → Phoenix",            "93", "Las Vegas", "Phoenix", {}),
    ("arizona",      "סטייה מפיניקס: גרנד קניון, סדונה, פייג׳",   "Detour: Northern Arizona",       "89", None, None,
     {"note": "לא על המסלול. סדונה בערך שעתיים מפיניקס, והגרנד קניון בערך 3.5 שעות."}),
    # the previous route (Atlanta → St. Louis → Kansas); kept for reference, far from the road now
    ("georgia",      "ג׳ורג׳יה: I-75 עד אטלנטה",                  "Georgia on I-75",                "75", None, None, {"old": 1}),
    ("tennessee",    "טנסי: צ׳טנוגה → נאשוויל",                   "Chattanooga → Nashville",        "24", None, None, {"old": 1}),
    ("ky_il",        "קנטקי, אילינוי וסנט לואיס",                 "Kentucky, Illinois & St. Louis", "64", None, None, {"old": 1}),
    ("missouri",     "מיזורי: I-70 עד קנזס סיטי",                "Missouri on I-70",               "70", None, None, {"old": 1}),
    ("kansas",       "קנזס ומישורי קולורדו",                     "Kansas & the Plains",            "70", None, None, {"old": 1}),
]
OLD_NOTE = "רחוק מהמסלול. נשאר כאן מהגרסה הקודמת."
COLORS = ["var(--neon)", "var(--park)", "var(--route)", "var(--mile)"]
# sections whose road changed: their "how far from the route" is computed again
RECALC = {"florida_north", "gulf", "louisiana", "dallas", "nm_tx_north", "arizona", "utah", "colorado",
          "georgia", "tennessee", "ky_il", "missouri", "kansas"}
