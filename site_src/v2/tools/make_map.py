"""OpenStreetMap 데이터(osm xml)로 '오시는 길' 지도 SVG 조각을 만든다.

usage: python3 make_map.py map.osm > ../map.svg
  map.osm: https://api.openstreetmap.org/api/0.6/map?bbox=127.0425,37.7345,127.0515,37.7410
지도 데이터 © OpenStreetMap contributors (ODbL)
"""
import math, sys
import xml.etree.ElementTree as ET

W, H = 800, 600
LON0, LON1 = 127.04535, 127.04995
LAT1 = 37.73905
LAT0 = LAT1 - (LON1 - LON0) * H / W * math.cos(math.radians(37.738))

def P(lat, lon):
    return ((lon - LON0) / (LON1 - LON0) * W, (LAT1 - lat) / (LAT1 - LAT0) * H)

EXIT6 = (37.7381613, 127.0466335)
SHOP = (37.7372832, 127.0484299)
STATION = (37.7377035, 127.0460501)
# 6번 출구 → 핫터 도보 경로 (OSM 도보 경로 기준, 지하 통로 구간은 단순화)
ROUTE = [EXIT6, (37.738069, 127.046731), (37.738050, 127.047068), (37.738066, 127.04725),
         (37.737921, 127.047493), (37.737991, 127.047658), (37.738001, 127.047879),
         (37.737847, 127.047888), (37.737847, 127.048491), SHOP]

r = ET.parse(sys.argv[1]).getroot()
N = {n.get("id"): (float(n.get("lat")), float(n.get("lon"))) for n in r.iter("node")}

def path(pts, close=False):
    s = " ".join(("M" if i == 0 else "L") + f"{x:.1f} {y:.1f}" for i, (x, y) in enumerate(P(*p) for p in pts))
    return s + (" Z" if close else "")

def inside(pts):
    return any(-60 < x < W + 60 and -60 < y < H + 60 for x, y in (P(*p) for p in pts))

ROAD = {"secondary": "r1", "secondary_link": "r1", "tertiary": "r2", "tertiary_link": "r2",
        "residential": "r3", "unclassified": "r3", "living_street": "r3", "pedestrian": "r3", "service": "r4"}
blds, roads, rails = [], {k: [] for k in ("r1", "r2", "r3", "r4")}, []
named = {}
for w in r.iter("way"):
    t = {x.get("k"): x.get("v") for x in w.iter("tag")}
    pts = [N[n.get("ref")] for n in w.iter("nd") if n.get("ref") in N]
    if len(pts) < 2 or not inside(pts):
        continue
    if "building" in t and t.get("layer", "0") >= "0":
        blds.append(path(pts, True))
    elif t.get("highway") in ROAD and t.get("tunnel") != "yes" and t.get("layer", "0")[:1] != "-":
        roads[ROAD[t["highway"]]].append(path(pts))
        if t.get("name") in ("평화로", "시민로", "시민로122번길", "평화로493번길", "신흥로"):
            named.setdefault(t["name"], []).extend(zip(pts, pts[1:]))
    elif t.get("railway") in ("rail", "light_rail") and t.get("tunnel") != "yes":
        rails.append(path(pts))

def label(name, prefer=None):
    segs = named.get(name, [])
    best = None
    for a, b in segs:
        (x1, y1), (x2, y2) = P(*a), P(*b)
        L = math.hypot(x2 - x1, y2 - y1)
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        if not (60 < cx < W - 60 and 30 < cy < H - 30):
            continue
        score = L - (math.hypot(cx - prefer[0], cy - prefer[1]) * 0.5 if prefer else 0)
        if best is None or score > best[0]:
            best = (score, cx, cy, math.degrees(math.atan2(y2 - y1, x2 - x1)))
    if not best:
        return ""
    _, cx, cy, ang = best
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    return f'<text class="rn" transform="translate({cx:.0f} {cy:.0f}) rotate({ang:.0f})" dy="4">{name}</text>'

ex, ey = P(*EXIT6); sx, sy = P(*SHOP); tx, ty = P(*STATION)
route = path(ROUTE)
out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="mapt"><title id="mapt">의정부역 6번 출구에서 핫터까지 걸어오는 길</title>',
       '<g class="bld">' + "".join(f'<path d="{d}"/>' for d in blds) + "</g>"]
for k in ("r4", "r3", "r2", "r1"):
    out.append(f'<g class="road {k}">' + "".join(f'<path d="{d}"/>' for d in roads[k]) + "</g>")
out.append('<g class="rail">' + "".join(f'<path d="{d}"/>' for d in rails) + "</g>")
out.append(label("평화로", (380, 470)) + label("시민로", (650, 380)))
out.append(f'<text class="stn" x="{tx - 10:.0f}" y="{ty + 70:.0f}" text-anchor="middle">의정부역 · 1호선</text>')
out.append(f'<path id="route" class="route" d="{route}"/>')
out.append(f'<g class="pin from"><circle cx="{ex:.1f}" cy="{ey:.1f}" r="7"/><text x="{ex - 14:.0f}" y="{ey - 16:.0f}" text-anchor="end">6번 출구</text></g>')
out.append(f'<g class="pin to"><circle class="halo" cx="{sx:.1f}" cy="{sy:.1f}" r="22"/><circle cx="{sx:.1f}" cy="{sy:.1f}" r="9"/>'
           f'<text class="big" x="{sx + 18:.0f}" y="{sy + 10:.0f}">HOTTER</text></g>')
out.append('<circle class="walker" r="6"><animateMotion dur="5s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.8;1" calcMode="linear">'
           '<mpath href="#route"/></animateMotion></circle>')
out.append(f'<text class="dist" x="{W - 24}" y="{H - 24}" text-anchor="end">약 300m · 도보 5분</text>')
out.append(f'<text class="osm" x="16" y="{H - 14}">© OpenStreetMap</text></svg>')
print("\n".join(out))
