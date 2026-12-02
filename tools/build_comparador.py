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
            "FRO": "Islas Feroe", "KAZ": "Kazajistán", "CYM": "Islas Caimán", "SVN": "Eslovenia", "BIH": "Bosnia y Herzegovina", "KHM": "Camboya"}

def flag(iso2):
    if not iso2 or len(iso2) != 2 or not iso2.isalpha():
        return "🏳️"
    return "".join(chr(0x1F1E6 + ord(c) - 65) for c in iso2.upper())

rows = []
for iso, c in countries.items():
    usd, y1 = latest("pib_usd", iso)
    ppa, y2 = latest("pib_ppa", iso)
    price = None
    if usd and ppa:
        y = min(y1, y2)
        su, sp = series["pib_usd"][iso], series["pib_ppa"][iso]
        common = [yy for yy in su if yy in sp and yy >= 2018]
        if common:
            yy = max(common); price = round(su[yy] / sp[yy], 3); price_year = yy
    hs_ = {y: v for y, v in series["homicidios"].get(iso, {}).items() if y >= 2012}
    last5 = sorted(hs_)[-5:]
    hom = sum(hs_[y] for y in last5) / len(last5) if last5 else None
    hy = (f"{last5[0]}–{last5[-1]}" if len(last5) > 1 else str(last5[0])) if last5 else None
    nyears = len(last5)
    net, ny = latest("internet", iso)
    inf, iy = latest("inflacion", iso)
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
rows.sort(key=lambda r: r["n"])
print(len(rows), "países;", sum(1 for r in rows if r["p"]), "con precios;", sum(r["v"] for r in rows), "visitados")

tpl = open(os.path.join(os.path.dirname(__file__), "comparador.html.tpl"), encoding="utf-8").read()
out = tpl.replace("/*DATA*/[]", json.dumps(rows, ensure_ascii=False, separators=(",", ":")))
open(os.path.join(ROOT, "comparador.html"), "w", encoding="utf-8").write(out)
