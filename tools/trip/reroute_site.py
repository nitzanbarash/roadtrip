#!/usr/bin/env python3
"""Move the built app (docs/index.html) onto a new route without the heavy build inputs.

Reads data/route.json + data/route_pch.json (from tools/trip/osrm_route.py) and the section
table in tools/trip/segments.py, then rewrites inside the page:
  - the route line, mile marks and stops (NAV, BASE)
  - every attraction's mile and, where the road changed, its distance from the route
  - the sections: order, mile ranges, "far from the route" notes
  - the "New York → <last stop>" titles
and gives the service worker a new version so phones pick it up.

    python3 tools/trip/reroute_site.py      # from the repo root; needs numpy + shapely
"""
import hashlib, json, math, os, re, sys

import numpy as np
from shapely.geometry import LineString

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from segments import SEGMENTS, OLD_NOTE, COLORS, RECALC  # noqa: E402

PAGE = os.path.join(ROOT, "docs", "index.html")
SWF = os.path.join(ROOT, "docs", "sw.js")


def js(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def enc(coords, prec):
    out, plat, plon = [], 0, 0
    for lon, lat in coords:
        ilat, ilon = int(round(lat * prec)), int(round(lon * prec))
        for v in (ilat - plat, ilon - plon):
            v = ~(v << 1) if v < 0 else (v << 1)
            while v >= 0x20:
                out.append(chr((0x20 | (v & 0x1f)) + 63))
                v >>= 5
            out.append(chr(v + 63))
        plat, plon = ilat, ilon
    return "".join(out)


def simp(pts, tol, nd=None):
    cs = LineString([(p[1], p[0]) for p in pts]).simplify(tol).coords
    return [(round(x, nd), round(y, nd)) for x, y in cs] if nd else list(cs)


def fmt_h(h):
    if h < 0.75:
        return "+%d דק׳" % max(10, int(round(h * 60 / 5.0) * 5))
    hh = int(h)
    mm = int(round((h - hh) * 60 / 10.0) * 10)
    if mm == 60:
        hh, mm = hh + 1, 0
    return "+%d:%02d שעות" % (hh, mm) if mm else ("+%d שעות" % hh if hh > 1 else "+שעה")


class Nearest:
    """nearest route point (equirectangular, fine at these distances), in blocks to keep memory low"""
    def __init__(self, pts):
        a = np.array(pts, dtype=float)
        self.lat, self.lon = np.radians(a[:, 0]), np.radians(a[:, 1])

    def __call__(self, lat, lon):
        la, lo = math.radians(lat), math.radians(lon)
        x = (self.lon - lo) * math.cos(la)
        y = self.lat - la
        d2 = x * x + y * y
        j = int(np.argmin(d2))
        return j, 6371.0 * math.sqrt(d2[j])


def blobs(page):
    """position of each `NAME=<json>` the template wrote on the `var DATA=...` line"""
    dec, out = json.JSONDecoder(), {}
    pos = page.index("var DATA=")
    for name in ("DATA", "BASE", "BZ", "STYLE", "FONTS", "SPRITE", "NAV"):
        pos = page.index(name + "=", pos) + len(name) + 1
        obj, end = dec.raw_decode(page, pos)
        out[name] = (pos, end, obj)
        pos = end
    return out


def main():
    route = json.load(open(os.path.join(ROOT, "data", "route.json")))
    pch = json.load(open(os.path.join(ROOT, "data", "route_pch.json")))
    page = open(PAGE, encoding="utf-8").read()
    B = blobs(page)
    data, base, nav = B["DATA"][2], B["BASE"][2], B["NAV"][2]
    pts, mi = route["pts"], route["mi"]

    # ---- miles at each via
    vm = {}
    for leg in route["legs"]:
        vm.setdefault(leg["from"], mi[leg["start"]])
    vm[route["vias"][-1]["name"]] = mi[-1]
    start_of = {l["from"]: l["start"] for l in route["legs"]}

    # ---- sections
    old = {s["id"]: s for s in data["segments"]}
    segs = []
    for i, (sid, he, en, road, a, b, fl) in enumerate(SEGMENTS):
        s = {"id": sid, "he": he, "en": en, "road": road, "color": COLORS[i % 4]}
        if a and b:
            s["mile"] = "%s–%s" % (format(int(round(vm[a], -1)), ","), format(int(round(vm[b], -1)), ","))
            ps = pch["pts"] if sid == "hwy1" else pts[start_of[a]:start_of.get(b, len(pts) - 1) + 1]
            s["bb"] = [[min(p[0] for p in ps), min(p[1] for p in ps)], [max(p[0] for p in ps), max(p[1] for p in ps)]]
        else:
            s["mile"] = format(int(round(vm[a], -1)), ",") if a else ""
        for k in ("isnew", "old"):
            if fl.get(k):
                s[k] = 1
        if fl.get("old"):
            s["note"] = OLD_NOTE
        if fl.get("note"):
            s["note"] = fl["note"]
        segs.append(s)
    missing = set(old) - {s["id"] for s in segs}
    if missing:
        raise SystemExit("sections in the page but not in segments.py: %s" % sorted(missing))
    data["segments"] = segs

    # ---- attractions: mile on the route, distance from it where the road changed
    near_r, near_p = Nearest(pts), Nearest(pch["pts"])
    for it in data["items"]:
        if it.get("g") is None:
            continue
        j, d = (near_p if it["s"] == "hwy1" else near_r)(it["g"], it["n"])
        if it["s"] != "hwy1" and d < 60:
            it["mi"] = int(round(mi[j] / 5.0) * 5)
        else:
            it.pop("mi", None)
        if it["s"] in RECALC:
            h = 0.0 if d < 4 else d * 1.2 / 100 + 0.1
            it["dh"] = round(h, 2)
            it["d"] = "על המסלול" if h < 0.2 else ("≈ " + fmt_h(h) + " מהמסלול")
    order = {s[0]: i for i, s in enumerate(SEGMENTS)}
    data["items"].sort(key=lambda x: (order[x["s"]], -x["w"], x["dh"]))

    # ---- the line, stops and mile marks (same simplification as basemap.py / build3.nav)
    marks, nxt = [], 100
    for (lat, lon), m in zip(pts, mi):
        if m >= nxt:
            marks.append([round(lat, 4), round(lon, 4), nxt])
            nxt += 100
    base.update({"route": enc(simp(pts, 0.0006, 4), 1e4), "pch": enc(simp(pch["pts"], 0.0006, 4), 1e4), "marks": marks,
                 "stops": [[v["lat"], v["lon"], v.get("he", v["name"]), v["name"]] for v in route["vias"] if v.get("stop")],
                 "total": round(mi[-1])})
    step = 3 if len(pts) < 30000 else 4
    keep = list(range(0, len(pts), step))
    if keep[-1] != len(pts) - 1:
        keep.append(len(pts) - 1)
    stops = []
    for leg in route["legs"][1:]:
        v = next(v for v in route["vias"] if v["name"] == leg["from"])
        stops.append([v.get("he") or v["name"], round(mi[leg["start"]], 1)])
    last = route["vias"][-1]
    stops.append([last.get("he") or last["name"], round(mi[-1], 1)])
    nav.update({"pts": [[round(pts[i][0], 5), round(pts[i][1], 5), round(mi[i], 2)] for i in keep], "stops": stops,
                "total": round(mi[-1]), "r": enc(simp(pts, 0.00002), 1e5), "p": enc(simp(pch["pts"], 0.00002), 1e5)})

    # ---- write the blobs back (from the end, so earlier positions stay valid)
    for name in ("NAV", "BASE", "DATA"):
        a, b, obj = B[name]
        page = page[:a] + js(obj) + page[b:]

    # ---- titles: "New York → <last stop>"
    end = route["vias"][-1].get("he") or route["vias"][-1]["name"]
    for pat, rep in ((r"(<title>מסלול ניו יורק → )[^<·]*?(</title>| ·)", r"\g<1>%s\g<2>"),
                     (r"(ניו יורק <span>→ )[^<]*(</span>)", r"\g<1>%s\g<2>"),
                     (r"(\(מיאמי → )[^)<]*(\))", r"\g<1>%s\g<2>"),
                     (r"(מערב: מיאמי → )[^\"<]*(\")", r"\g<1>%s\g<2>")):
        page = re.sub(pat, rep % end, page)

    v = hashlib.sha1(re.sub(r'"v":"[0-9a-f]{10}"', "", page).encode()).hexdigest()[:10]
    page = re.sub(r'("sw":"sw\.js","v":")[0-9a-f]{10}"', lambda m: m.group(1) + v + '"', page)
    open(PAGE, "w", encoding="utf-8").write(page)
    sw = open(SWF, encoding="utf-8").read()
    open(SWF, "w", encoding="utf-8").write(re.sub(r"var V='rt-[0-9a-f]{10}'", "var V='rt-%s'" % v, sw))
    on = sum(1 for it in data["items"] if it.get("mi") is not None)
    print("route %d mi, %d stops, %d/%d attractions within 60 km, site version %s"
          % (round(mi[-1]), len(base["stops"]), on, len(data["items"]), v))


if __name__ == "__main__":
    main()
