#!/usr/bin/env python3
"""Road route through the trip's via points (OSRM, OpenStreetMap roads).

    python3 tools/trip/osrm_route.py data/vias.json data/route.json
    python3 tools/trip/osrm_route.py data/vias_pch.json data/route_pch.json

Output: {"pts": [[lat, lon], ...], "mi": [miles from the start per point],
         "legs": [{"from", "to", "start"}], "vias": [...], "hours": driving hours}
Run by .github/workflows/route.yml (needs internet).
"""
import json, math, sys, time, urllib.request

OSRM = "https://router.project-osrm.org/route/v1/driving/%s,%s;%s,%s?overview=full&geometries=geojson"


def miles(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 3958.8 * 2 * math.asin(math.sqrt(h))


def leg(a, b):
    url = OSRM % (a["lon"], a["lat"], b["lon"], b["lat"])
    req = urllib.request.Request(url, headers={"User-Agent": "roadtrip-app-route-builder"})
    for n in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.load(r)
            rt = d["routes"][0]
            return [[round(lat, 5), round(lon, 5)] for lon, lat in rt["geometry"]["coordinates"]], rt["duration"]
        except Exception as e:
            print("  retry %s → %s: %s" % (a["name"], b["name"], e))
            time.sleep(3 * (n + 1))
    raise SystemExit("no route %s → %s" % (a["name"], b["name"]))


def main(src, out):
    vias = json.load(open(src))
    pts, mi, legs, secs = [], [], [], 0.0
    for a, b in zip(vias, vias[1:]):
        ps, dur = leg(a, b)
        secs += dur
        if pts:
            ps = ps[1:]  # shared point with the previous leg
        legs.append({"from": a["name"], "to": b["name"], "start": max(0, len(pts) - 1)})
        for p in ps:
            mi.append(mi[-1] + miles(pts[-1], p) if pts else 0.0)
            pts.append(p)
        print("%-20s → %-20s %7.1f mi" % (a["name"], b["name"], mi[-1]))
        time.sleep(1)  # be gentle with the public server
    json.dump({"pts": pts, "mi": [round(m, 3) for m in mi], "legs": legs, "vias": vias, "hours": round(secs / 3600, 1)},
              open(out, "w"), ensure_ascii=False, separators=(",", ":"))
    print("total %.0f mi, %.1f h, %d points" % (mi[-1], secs / 3600, len(pts)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
