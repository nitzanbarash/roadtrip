#!/usr/bin/env python3
"""Fuel prices -> docs/fuel.json for the app's fuel tab.

1. AAA daily state averages (blocks GitHub's servers since Dec 2026, so usually skipped).
2. Fallback: EIA weekly retail prices (U.S. government open data). EIA gives 9 states
   directly; every other state gets its region's price (PADD).
If both fail, the old file stays and the job ends with a warning, not a failure.
Run by .github/workflows/fuel.yml once a day.
"""
import json, os, re, sys, urllib.request
from datetime import datetime, timezone

OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/fuel.json"
AAA = "https://gasprices.aaa.com/state-gas-price-averages/"
EIA = "https://www.eia.gov/dnav/pet/pet_pri_gnd_a_%s_pte_dpgal_w.htm"
EIA_GRADES = {"regular": "epmr", "mid": "epmm", "premium": "epmp", "diesel": "epd2d"}
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/129.0 Safari/537.36")
GRADES = ("regular", "mid", "premium", "diesel")

NAMES = dict(AL="Alabama", AK="Alaska", AZ="Arizona", AR="Arkansas", CA="California", CO="Colorado",
             CT="Connecticut", DE="Delaware", DC="District of Columbia", FL="Florida", GA="Georgia",
             HI="Hawaii", ID="Idaho", IL="Illinois", IN="Indiana", IA="Iowa", KS="Kansas", KY="Kentucky",
             LA="Louisiana", ME="Maine", MD="Maryland", MA="Massachusetts", MI="Michigan", MN="Minnesota",
             MS="Mississippi", MO="Missouri", MT="Montana", NE="Nebraska", NV="Nevada", NH="New Hampshire",
             NJ="New Jersey", NM="New Mexico", NY="New York", NC="North Carolina", ND="North Dakota",
             OH="Ohio", OK="Oklahoma", OR="Oregon", PA="Pennsylvania", RI="Rhode Island",
             SC="South Carolina", SD="South Dakota", TN="Tennessee", TX="Texas", UT="Utah", VT="Vermont",
             VA="Virginia", WA="Washington", WV="West Virginia", WI="Wisconsin", WY="Wyoming")
# EIA region (PADD) of each state; 5X = West Coast except California
PADD = {"1A": "CT ME MA NH RI VT", "1B": "DE DC MD NJ NY PA", "1C": "FL GA NC SC VA WV",
        "2": "IL IN IA KS KY MI MN MO NE ND SD OH OK TN WI", "3": "AL AR LA MS NM TX",
        "4": "CO ID MT UT WY", "5X": "AK AZ HI NV OR WA", "5": "CA"}
REGION = {st: p for p, sts in PADD.items() for st in sts.split()}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml",
                                               "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def text(cell):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&nbsp;", " ", cell)).strip()


# ---------- AAA (daily, every state) ----------
def from_aaa():
    html = get(AAA)
    states = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        m = re.search(r"state=([A-Z]{2})[^>]*>\s*([^<]+?)\s*<", row)
        if not m:
            continue
        nums = [float(x) for x in re.findall(r"\$\s*([0-9]+\.[0-9]+)", row)][:4]
        if len(nums) < 4:
            continue
        states[m.group(1)] = dict(name=m.group(2).strip(), **dict(zip(GRADES, nums)))
    if len(states) < 40:
        raise ValueError("parse failed: %d states, %d bytes" % (len(states), len(html)))
    m = re.search(r"Price as of\s*([0-9/]+)", html)
    return states, (m.group(1) if m else None), "AAA", AAA


# ---------- EIA (weekly, regions + 9 states) ----------
def eia_page(code):
    """{area name: (latest, previous week)} and the latest week's date.
    The page's HTML is loose, so read its text: "<area> 4.153 ... 3.464 1990-2026"."""
    t = text(get(EIA % code))
    head = t.split("View History")[0]
    dates = re.findall(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", head)
    body = t[len(head) + len("View History"):]
    rows = {}
    for chunk in re.split(r"\s\d{4}-\d{4}\b", body):
        toks = chunk.split()
        vals = []
        while toks and re.fullmatch(r"\d+\.\d+|NA|W|--", toks[-1]):
            vals.insert(0, toks.pop())
        nums = [float(v) for v in vals if re.fullmatch(r"\d+\.\d+", v)]
        name = " ".join(toks)
        if len(nums) >= 2 and re.search(r"[A-Za-z]", name) and len(name) < 60:
            rows[name] = (nums[-1], nums[-2])
    if len(rows) < 8:
        raise ValueError("%s parse failed: %d rows. Text: %s" % (code, len(rows), t[:1500]))
    return rows, (dates[-1] if dates else None)


def pick(rows, keys):
    """Exact area name, or "~part" to match part of a region's name."""
    for k in keys:
        for name, v in rows.items():
            if (k[1:].lower() in name.lower()) if k.startswith("~") else name.lower() == k.lower():
                return v
    return None


def from_eia():
    pages, asof = {}, None
    for g, code in EIA_GRADES.items():
        pages[g], d = eia_page(code)
        asof = asof or d
    states = {}
    for st, name in NAMES.items():
        reg = REGION[st]
        keys = [name] + (["~less California", "~Except California", "~(PADD 5)"] if reg == "5X"
                         else ["~(PADD %s)" % reg, "~(PADD%s)" % reg])
        cur, prev = {}, {}
        for g in GRADES:
            v = pick(pages[g], keys) or pick(pages[g], ["U.S."])
            if v:
                cur[g], prev[g] = v
        if len(cur) == 4:
            states[st] = dict(name=name, prev=prev, **cur)
    if len(states) < 40:
        raise ValueError("mapping failed: %d states. Regular rows: %s" % (len(states), list(pages["regular"])))
    return states, asof, "EIA (weekly, by region)", EIA % "epmr"


def main():
    old = {}
    if os.path.exists(OUT):
        try:
            old = json.load(open(OUT))
        except Exception:
            old = {}
    states = None
    for src in (from_aaa, from_eia):
        try:
            states, asof, source, url = src()
            break
        except Exception as e:
            print("%s: %s" % (src.__name__, e))
    if not states:
        print("::warning::No fuel source worked today; keeping the previous prices (%s)." % old.get("asof"))
        return
    if source == "AAA":
        # carry the previous day's prices; on a same-day re-run keep the older `prev`
        olds, same = old.get("states", {}), old.get("asof") == asof
        for k, v in states.items():
            o = olds.get(k)
            if o:
                v["prev"] = o.get("prev") if same and o.get("prev") else {g: o.get(g) for g in GRADES}
    nat = {g: round(sum(s[g] for s in states.values()) / len(states), 3) for g in GRADES}
    out = {"source": source, "url": url, "asof": asof,
           "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "avg_states": nat, "states": states}
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    json.dump(out, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
    print("ok: %s, %d states, as of %s, AZ regular %.3f" % (source, len(states), asof, states["AZ"]["regular"]))


if __name__ == "__main__":
    main()
