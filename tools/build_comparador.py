"""Comparador de países (comparador.html) con datos abiertos del Banco Mundial (CC BY 4.0).
Uso: python3 tools/build_comparador.py [--refresh]
Con --refresh descarga de nuevo los datos a tools/data/wb/ (si no, usa la copia guardada).
"""
import json, os, sys, urllib.request, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(os.path.dirname(__file__), "data", "wb")
os.makedirs(DATA, exist_ok=True)
SITE = "https://lasbotasviajeras.com"
YT = "https://www.youtube.com/@botasviajeras"

IND = {
    "pib_usd": "NY.GDP.PCAP.CD",      # PIB por persona, US$ corrientes
    "pib_ppa": "NY.GDP.PCAP.PP.CD",   # PIB por persona, PPA (dólares internacionales)
    "homicidios": "VC.IHR.PSRC.P5",   # homicidios por 100.000 hab.
    "internet": "IT.NET.USER.ZS",     # % de personas que usan internet
    "inflacion": "FP.CPI.TOTL.ZG",    # inflación anual %
    "poblacion": "SP.POP.TOTL",
}

def get(url, path):
    if "--refresh" in sys.argv or not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "botas-viajeras-site"})
        open(path, "wb").write(urllib.request.urlopen(req, timeout=60).read())
    return json.loads(open(path, encoding="utf-8-sig").read())

countries = get("https://api.worldbank.org/v2/es/country?format=json&per_page=400", os.path.join(DATA, "countries_es.json"))[1]
countries = {c["id"]: c for c in countries if c["region"]["id"] != "NA" and c["region"]["value"].strip() != "Agregados"}

series = {}
for k, ind in IND.items():
    d = get(f"https://api.worldbank.org/v2/country/all/indicator/{ind}?format=json&per_page=20000&date=2010:2025",
            os.path.join(DATA, f"{ind}.json"))[1]
    s = {}
    for r in d:
        iso, v, y = r["countryiso3code"], r["value"], int(r["date"])
        if iso in countries and v is not None:
            s.setdefault(iso, {})[y] = v
    series[k] = s

def latest(k, iso, min_year=2018):
    s = series[k].get(iso, {})
    ys = [y for y in s if y >= min_year]
    return (s[max(ys)], max(ys)) if ys else (None, None)

VISITED = set("DEU AND AUT BEL BIH BGR HRV DNK SVK SVN ESP EST FIN FRA HUN GBR ISL FRO ITA XKX LVA LTU LUX MKD MDA MNE NOR NLD POL CZE ROU RUS SRB SWE CHE UKR ALB AZE KHM IRN KAZ KGZ LAO MYS THA TUR UZB VNM MAR ARG BRA CAN COL CRI USA CYM JAM MEX PAN PRY URY".split())
GUIDES = {"KGZ": "kirguistan", "IRN": "iran", "TUR": "turquia", "ROU": "rumania", "MDA": "moldavia", "UKR": "ucrania", "HUN": "hungria",
          "BGR": "bulgaria", "LVA": "letonia", "BIH": "bosnia", "HRV": "croacia", "SVN": "eslovenia", "XKX": "kosovo", "ALB": "albania",
          "MKD": "macedonia-del-norte", "MNE": "montenegro", "SRB": "serbia", "ESP": "espana", "NLD": "paises-bajos", "FRO": "islas-feroe",
          "MEX": "mexico", "CRI": "costa-rica", "PAN": "panama", "USA": "estados-unidos", "UZB": "uzbekistan", "KAZ": "kazajistan",
          "ARG": "argentina", "GBR": "reino-unido", "MAR": "marruecos", "LAO": "laos", "VNM": "vietnam", "MYS": "malasia", "KHM": "camboya"}
NAME_FIX = {"XKX": "Kosovo", "USA": "Estados Unidos", "GBR": "Reino Unido", "IRN": "Irán", "KGZ": "Kirguistán", "LAO": "Laos",
            "RUS": "Rusia", "KOR": "Corea del Sur", "PRK": "Corea del Norte", "VNM": "Vietnam", "EGY": "Egipto", "SYR": "Siria",
            "VEN": "Venezuela", "BOL": "Bolivia", "TZA": "Tanzania", "CZE": "Chequia", "SVK": "Eslovaquia", "MKD": "Macedonia del Norte",
            "TUR": "Turquía", "YEM": "Yemen", "COD": "R. D. del Congo", "COG": "Congo", "GMB": "Gambia", "BHS": "Bahamas",
            "FSM": "Micronesia", "HKG": "Hong Kong", "MAC": "Macao", "PSE": "Palestina", "KNA": "San Cristóbal y Nieves",
            "LCA": "Santa Lucía", "VCT": "San Vicente y las Granadinas", "STP": "Santo Tomé y Príncipe", "MDA": "Moldavia",
            "FRO": "Islas Feroe", "BHR": "Baréin", "BLR": "Bielorrusia", "BEN": "Benín", "BWA": "Botsuana", "BRN": "Brunéi", "CUW": "Curazao", "CIV": "Costa de Marfil", "DJI": "Yibuti", "FJI": "Fiyi", "IRQ": "Irak", "KEN": "Kenia", "LSO": "Lesoto", "NRU": "Nauru", "NZL": "Nueva Zelanda", "PRI": "Puerto Rico", "SOM": "Somalia", "ROU": "Rumanía", "RWA": "Ruanda", "SXM": "Sint Maarten", "MAF": "San Martín (Francia)", "SUR": "Surinam", "TLS": "Timor Oriental", "VIR": "Islas Vírgenes de EE. UU.", "PNG": "Papúa Nueva Guinea", "SAU": "Arabia Saudí", "KAZ": "Kazajistán", "CYM": "Islas Caimán", "SVN": "Eslovenia", "BIH": "Bosnia y Herzegovina", "KHM": "Camboya"}

def flag(iso2):
    if not iso2 or len(iso2) != 2 or not iso2.isalpha():
        return "🏳️"
    return "".join(chr(0x1F1E6 + ord(c) - 65) for c in iso2.upper())

INF_YEAR = max(y for v in series["inflacion"].values() for y in v)
rows = []
for iso, c in countries.items():
    usd, y1 = latest("pib_usd", iso, 2023)
    ppa, y2 = latest("pib_ppa", iso, 2023)
    price = None
    if usd and ppa:
        y = min(y1, y2)
        su, sp = series["pib_usd"][iso], series["pib_ppa"][iso]
        common = [yy for yy in su if yy in sp and yy >= 2023]
        if common:
            yy = max(common); price = round(su[yy] / sp[yy], 3); price_year = yy
    hs_ = {y: v for y, v in series["homicidios"].get(iso, {}).items() if y >= 2012}
    last5 = sorted(hs_)[-5:]
    hom = sum(hs_[y] for y in last5) / len(last5) if last5 else None
    hy = (f"{last5[0]}–{last5[-1]}" if len(last5) > 1 else str(last5[0])) if last5 else None
    nyears = len(last5)
    net, ny = latest("internet", iso, 2021)
    inf, iy = latest("inflacion", iso, INF_YEAR)
    pop, py = latest("poblacion", iso)
    if price is None and hom is None and net is None:
        continue
    name = NAME_FIX.get(iso, c["name"].strip())
    import math
    clamp = lambda v: max(0, min(100, round(v)))
    ps = clamp((1.25 - price) / (1.25 - 0.15) * 100) if price else None
    hrel = bool(hom is not None and pop and pop >= 1_000_000 and nyears >= 3)
    hsc = clamp(100 * (1 - math.log(max(hom, 0.05) / 0.5) / math.log(100))) if hom is not None else None
    wsc = clamp(net) if net is not None else None
    gsc = clamp(100 * math.log(max(ppa, 1000) / 1000) / math.log(120)) if ppa else None
    xsc = clamp(100 - abs(inf - 2) * 4) if inf is not None else None
    parts = [v for v in (ps, hsc if hrel else None, wsc, gsc, xsc) if v is not None]
    nota = round(sum(parts) / len(parts)) if len(parts) >= 3 else None
    rows.append({"ps": ps, "hs": hsc, "hr": 1 if hrel else 0, "ws": wsc, "gs": gsc, "xs": xsc, "nt": nota, "i": iso, "n": name, "f": flag(c["iso2Code"]), "r": c["region"]["value"].strip(),
                 "p": price, "py": price_year if price else None,
                 "g": round(ppa) if ppa else None, "gy": y2,
                 "h": round(hom, 1) if hom is not None else None, "hy": hy, "hn": nyears,
                 "w": round(net) if net is not None else None, "wy": ny,
                 "x": round(inf, 1) if inf is not None else None, "xy": iy,
                 "o": round(pop) if pop else None,
                 "v": 1 if iso in VISITED else 0, "s": GUIDES.get(iso)})
import unicodedata
# ---------- Visa (Passport Index dataset, MIT) ----------
import csv, collections
VCSV = os.path.join(os.path.dirname(__file__), "data", "visa", "passport-index-tidy-iso3.csv")
if "--refresh" in sys.argv or not os.path.exists(VCSV):
    open(VCSV, "wb").write(urllib.request.urlopen("https://raw.githubusercontent.com/ilyankou/passport-index-dataset/master/passport-index-tidy-iso3.csv", timeout=60).read())
CODE = {"visa free": "f", "visa on arrival": "a", "e-visa": "e", "eta": "t", "visa required": "r", "no admission": "n", "-1": "o"}
visa = collections.defaultdict(dict)
keep = {r["i"] for r in rows} | {"KOS" if False else "XKX"}
for r in csv.DictReader(open(VCSV, encoding="utf-8")):
    a_, b_, v = r["Passport"], r["Destination"], r["Requirement"].strip()
    a_ = "XKX" if a_ == "XKX" else a_
    if a_ in keep and b_ in keep:
        visa[a_][b_] = int(v) if v.isdigit() else CODE.get(v, "?")
# Cambios verificados después de la fecha del dataset (fuentes oficiales, ver guías)
OVERRIDES = {("MEX", "THA"): "r"}  # Tailandia exige visa a mexicanos desde el 15-09-2026 (mexico.thaiembassy.org)
for (a_, b_), v in OVERRIDES.items():
    visa[a_][b_] = v
os.makedirs(os.path.join(ROOT, "assets", "data"), exist_ok=True)
json.dump(visa, open(os.path.join(ROOT, "assets", "data", "visa.json"), "w"), separators=(",", ":"))
# ---------- Aeropuertos (OurAirports, dominio público) ----------
ACSV = os.path.join(os.path.dirname(__file__), "data", "airports", "airports.csv")
if "--refresh" in sys.argv or not os.path.exists(ACSV):
    open(ACSV, "wb").write(urllib.request.urlopen("https://davidmegginson.github.io/ourairports-data/airports.csv", timeout=120).read())
AIR = collections.Counter(r["iso_country"] for r in csv.DictReader(open(ACSV, encoding="utf-8"))
                          if r["scheduled_service"] == "yes" and r["type"] in ("large_airport", "medium_airport", "small_airport"))
# ---------- OpenStreetMap (ODbL): hostales y estaciones ----------
OSMF = os.path.join(os.path.dirname(__file__), "data", "osm", "counts.json")
OSM = json.load(open(OSMF)) if os.path.exists(OSMF) else {}
ISO2 = {c["id"]: c["iso2Code"] for c in countries.values()}
import math
cl = lambda v: max(0, min(100, round(v)))
for r in rows:
    a = AIR.get(ISO2.get(r["i"], ""), 0)
    o = OSM.get(r["i"], {})
    r["ap"] = a
    r["hn_"] = o.get("hostels") if o.get("ok") else None
    r["st"] = o.get("stations") if o.get("ok") else None
    r["as"] = cl(100 * math.log10(r["hn_"] + 1) / math.log10(2001)) if r["hn_"] is not None else None
    air = cl(100 * math.log10(a + 1) / math.log10(41))
    rail = cl(100 * math.log10(r["st"] + 1) / math.log10(1001)) if r["st"] is not None else None
    r["ts"] = round((air + rail) / 2) if rail is not None else air
    parts = [v for v in (r["ps"], r["hs"] if r["hr"] else None, r["as"], r["ts"], r["ws"]) if v is not None]
    r["nt"] = round(sum(parts) / len(parts)) if len(parts) >= 3 else None
print("visa:", len(visa), "pasaportes; aeropuertos:", len(AIR), "países; OSM:", sum(1 for v in OSM.values() if v.get("ok")))
rows.sort(key=lambda r: unicodedata.normalize("NFD", r["n"]).encode("ascii", "ignore").decode().lower())
print(len(rows), "países;", sum(1 for r in rows if r["p"]), "con precios;", sum(r["v"] for r in rows), "visitados")

tpl = open(os.path.join(os.path.dirname(__file__), "comparador.html.tpl"), encoding="utf-8").read()
out = tpl.replace("/*DATA*/[]", json.dumps(rows, ensure_ascii=False, separators=(",", ":")))
open(os.path.join(ROOT, "comparador.html"), "w", encoding="utf-8").write(out)
