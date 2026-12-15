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
    ("nm_tx_north",  "צפון טקסס וניו מקסיקו: אמרילו → אלבקרקי",   "North Texas & New Mexico",       "40", "Fort Worth", "Gallup", {"isnew": 1}),
    ("arizona",      "צפון אריזונה: פלגסטף, גרנד קניון וסדונה",   "Northern Arizona",               "40", "Gallup", "Phoenix", {"isnew": 1}),
    ("phoenix",      "פיניקס → לאס וגאס (כביש 93)",               "Phoenix → Las Vegas",            "93", "Phoenix", "Las Vegas", {}),
    ("vegas",        "לאס וגאס והסביבה",                          "Las Vegas",                      "15", "Las Vegas", None, {}),
    ("utah",         "סטייה מווגאס: ציון, בריס ודרום יוטה",       "Detour: Southern Utah",          "9",  None, None,
     {"note": "לא על המסלול. ציון נמצא בערך 2.5 שעות מלאס וגאס, ובריס בערך 4 שעות."}),
    ("la2lv",        "המדבר: לאס וגאס → לוס אנג׳לס",              "Mojave Desert",                  "15", "Las Vegas", "Los Angeles", {}),
    ("la",           "לוס אנג׳לס וסביבתה",                        "Greater Los Angeles",            "405", "Los Angeles", None, {}),
    ("hwy1",         "כביש החוף 1: חלופה נופית ל-I-5",           "Pacific Coast Highway (alt.)",   "1",  "Los Angeles", "San Francisco",
     {"note": "המסלול הרגיל נוסע ב-I-5 (כ-6 שעות). כביש 1 לאורך החוף יפה בהרבה ומוסיף בערך 3 שעות."}),
    ("sf",           "סן פרנסיסקו ואזור המפרץ",                   "San Francisco Bay Area",         "101", "San Francisco", None, {}),
    ("tahoe_sac",    "סן פרנסיסקו → סקרמנטו ולייק טאהו",          "Sacramento & Tahoe",             "80", "San Francisco", "Reno", {}),
    ("nevada80",     "נבדה: רינו → סולט פלטס",                    "Nevada on I-80",                 "80", "Reno", "Salt Lake City", {}),
    ("utah_north",   "סולט לייק סיטי → צפון יוטה",                "Northern Utah",                  "6",  "Salt Lake City", "Green River", {}),
    ("moab",         "מואב ומערב קולורדו",                        "Moab & Western Colorado",        "70", "Green River", "Vail", {}),
    ("colorado",     "הרוקיז, לאבלנד (סקי) ודנבר: סוף הטיול",     "The Rockies, Loveland & Denver", "70", "Vail", "Denver", {}),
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
RECALC = {"florida_north", "gulf", "louisiana", "dallas", "nm_tx_north", "arizona", "utah",
          "georgia", "tennessee", "ky_il", "missouri", "kansas"}
