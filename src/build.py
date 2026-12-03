# Builds index.html from app.html + routes_raw.json (KMB open data stops, OSRM road lines).
import json, math, os
D = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(D, "routes_raw.json")))
NICE = {"GO PARK SAI SHA": "GO PARK Sai Sha", "Ma On Shan Plaza ( On Chun Street)": "Ma On Shan Plaza (On Chun Street)", "SHA TIN TOWN HALL": "Sha Tin Town Hall",
        "PAK SHEK KOK (FO YIN ROAD)": "Pak Shek Kok (Fo Yin Road)", "WAN TAU TONG ESTATE": "Wan Tau Tong Estate, Tai Po", "FANLING STATION BBI - FANLING STATION (C1)": "Fanling Station (Exit C)",
        "CHOI PIK HOUSE CHOI PO COURT": "Choi Po Court, Sheung Shui", "MEI YU STREET": "Mei Yu Street, Sai Kung", "PopWalk": "PopWalk, Tseung Kwan O",
        "The Royal Garden Kowloon East": "Royal Garden Kowloon East, Tseung Kwan O", "The ANGLE, Kwan Tong": "The ANGLE, Kwun Tong", "KAI TAK (MUK YUEN STREET)": "Kai Tak (AIRSIDE)",
        "HONG KONG PALACE MUSEUM": "Hong Kong Palace Museum, West Kowloon", "CENTRE STREET": "Centre Street, Sai Ying Pun", "LUNG WO ROAD, CENTRAL": "Lung Wo Road, Central",
        "WAN CHAI HARBOUR PROMENADE": "Wan Chai Harbour Promenade", "Hyatt Centric Victoria Harbour Hong Kong": "Hyatt Centric, North Point", "NORTH POINT GOVERNMENT PRIMARY SCHOOL": "North Point Government Primary School, Quarry Bay",
        "MANSION STREET": "Mansion Street, Quarry Bay", "Taikoo Shing (Kornhill Plaza)": "Kornhill Plaza, Tai Koo", "TSUEN WAN STATION": "Tsuen Wan Station", "SHAM TSENG": "Sham Tseng",
        "GOLDEN BEACH": "Golden Beach, Gold Coast", "TUEN MUN STATION(V City)": "Tuen Mun Station (V City)", "YOHO MALL (YUEN LONG)": "YOHO Mall, Yuen Long", "NAM CHEONG STATION (V WALK)": "Nam Cheong Station (V Walk)",
        "SPCA TSING YI": "SPCA Tsing Yi", "MA WAN(PAK YAN ROAD)": "Ma Wan (Pak Yan Road)", "DB NORTH PLAZA": "DB North Plaza, Discovery Bay", "DISCOVERY BAY PLAZA": "Discovery Bay Plaza"}
META = {
 "PB1": dict(color="#C8553D", hub="GO PARK Sai Sha", end="Sheung Shui", vehicle="Coach", ret="11:30", wkonly=["Ma On Shan Plaza", "Fanling Station"]),
 "PB2": dict(color="#1B7F8C", hub="GO PARK Sai Sha", end="West Kowloon", vehicle="Coach", ret="12:00", wkonly=["Hong Kong Palace Museum"], wkend="Kai Tak"),
 "PB3": dict(color="#7A5BA8", hub="West Kowloon", end="Tai Koo", vehicle="Coach", ret="11:00", wkonly=["Kornhill Plaza"], wkend="Quarry Bay"),
 "PB4": dict(color="#C28A12", hub="West Kowloon", end="Yuen Long", vehicle="Double-decker or coach", ret="11:45", wkonly=["Sham Tseng", "Golden Beach"]),
 "PB5": dict(color="#3B8B4A", hub="West Kowloon", end="Discovery Bay", vehicle="Double-decker or coach", ret="11:35", wkonly=[]),
}
def dist(a, b):
    return math.hypot((a[0] - b[0]) * 111000, (a[1] - b[1]) * 102000)
def simplify(pts, tol=12.0):                       # Douglas-Peucker, tolerance in metres
    if len(pts) < 3: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop(); ax, ay = pts[a][1] * 102000, pts[a][0] * 111000; bx, by = pts[b][1] * 102000, pts[b][0] * 111000
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) or 1e-9; best, bi = 0, None
        for i in range(a + 1, b):
            px, py = pts[i][1] * 102000, pts[i][0] * 111000
            d = abs((px - ax) * dy - (py - ay) * dx) / L if L > 1e-6 else math.hypot(px - ax, py - ay)
            if d > best: best, bi = d, i
        if bi is not None and best > tol:
            keep[bi] = True; st += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]
routes = []
for rid, m in META.items():
    r = raw[rid]; stops = []
    for i, s in enumerate(r["outbound"]):
        nm = NICE[s["en"]]
        stops.append(dict(en=nm, tc=s["tc"].replace("埸", "場"), lat=s["lat"], lng=s["lng"], dir="both", wk=any(nm.startswith(w) for w in m["wkonly"])))
    out_ids = {s["id"] for s in r["outbound"]}
    for s in r["inbound"]:                         # stops used only on the way back
        if s["id"] in out_ids: continue
        near = min(stops, key=lambda o: dist((o["lat"], o["lng"]), (s["lat"], s["lng"])))
        if dist((near["lat"], near["lng"]), (s["lat"], s["lng"])) < 250 and NICE[s["en"]] == near["en"]:
            continue                               # the same place, other side of the road
        if dist((near["lat"], near["lng"]), (s["lat"], s["lng"])) < 250:
            near["dir"] = "out"
        stops.append(dict(en=NICE[s["en"]], tc=s["tc"].replace("埸", "場"), lat=s["lat"], lng=s["lng"], dir="in", wk=False))
    routes.append(dict(id=rid, color=m["color"], hub=m["hub"], end=m["end"], vehicle=m["vehicle"], ret=m["ret"], wkend=m.get("wkend"),
                       km=r["outbound_km"], stops=stops, line=simplify(r["outbound_line"])))
    print(rid, len(stops), "stops", len(r["outbound_line"]), "->", len(routes[-1]["line"]), "line points")
html = open(os.path.join(D, "app.html"), encoding="utf-8").read().replace("/*ROUTES*/[]", json.dumps(routes, ensure_ascii=False, separators=(",", ":")))
open(os.path.join(D, "..", "index.html"), "w", encoding="utf-8").write(html)
print("BUILT", round(len(html.encode()) / 1024), "KB")
