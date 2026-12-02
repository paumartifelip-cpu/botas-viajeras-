"""Cuenta hostales (tourism=hostel) y estaciones de tren (railway=station) por país en OpenStreetMap (ODbL).
Guarda el progreso en tools/data/osm/counts.json y se puede relanzar: continúa donde lo dejó."""
import json, os, time, urllib.request, urllib.parse
HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, "data", "osm", "counts.json")
countries = json.load(open(os.path.join(HERE, "data", "wb", "countries_es.json"), encoding="utf-8-sig"))[1]
isos = [(c["id"], c["iso2Code"]) for c in countries if c["region"]["id"] != "NA" and len(c["iso2Code"]) == 2 and c["iso2Code"].isalpha()]
done = json.load(open(OUT)) if os.path.exists(OUT) else {}
for iso3, iso2 in isos:
    if iso3 in done and done[iso3].get("ok"):
        continue
    q = f'[out:json][timeout:240];area["ISO3166-1"="{iso2}"][admin_level=2]->.a;nwr["tourism"="hostel"](area.a);out count;nwr["railway"="station"](area.a);out count;'
    for attempt in range(3):
        try:
            req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "botas-viajeras-comparador/1.0 (country stats)"})
            d = json.loads(urllib.request.urlopen(req, timeout=300).read())
            els = d.get("elements", [])
            if len(els) == 2:
                done[iso3] = {"ok": 1, "hostels": int(els[0]["tags"]["total"]), "stations": int(els[1]["tags"]["total"]), "date": time.strftime("%Y-%m-%d")}
            else:
                done[iso3] = {"ok": 0, "err": "no area"}
            break
        except Exception as e:
            done[iso3] = {"ok": 0, "err": str(e)[:80]}
            time.sleep(30 * (attempt + 1))
    json.dump(done, open(OUT, "w"), indent=0)
    print(iso3, done[iso3], flush=True)
    time.sleep(3)
print("FIN", sum(1 for v in done.values() if v.get("ok")), "de", len(isos))
