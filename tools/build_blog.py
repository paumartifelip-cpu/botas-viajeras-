"""Genera blog/*.html, llms.txt y sitemap.xml.
Uso: python3 tools/build_blog.py   (desde la raíz del repo, después de build_media.py)
"""
import json, re, html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from blog_content import COUNTRIES, REGIONS, START, FOTOS, GALERIA, VISITADOS, VISITADOS_TOTAL, GUIA
_tp = os.path.join(os.path.dirname(__file__), "trucos.json")
TRUCOS = json.load(open(_tp, encoding="utf-8")) if os.path.exists(_tp) else {}
from urllib.parse import urlparse
def dom(u):
    d = urlparse(u).netloc.lower()
    return d[4:] if d.startswith("www.") else d
SIZES = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(os.path.join(os.path.dirname(__file__), "img_sizes.txt")) if l.strip()}

def img(f, alt, cls="", thumb=False, eager=False, prefix="../"):
    w, h = SIZES.get(f, (1600, 1067))
    if thumb: w, h = 640, round(640 * h / w)
    src = f"{prefix}assets/img/{'thumbs/' if thumb else ''}{f}.jpg?v=2"
    return f'<img src="{src}" alt="{E(alt)}" width="{w}" height="{h}"{" class=" + chr(34) + cls + chr(34) if cls else ""} loading="{"eager" if eager else "lazy"}" decoding="async">'


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://lasbotasviajeras.com"
YT = "https://www.youtube.com/@botasviajeras"
E = html.escape

media = open(os.path.join(ROOT, "media.html"), encoding="utf-8").read()
VIDEOS = json.loads(re.search(r"var DATA=(\[.*?\]);\n", media, re.S).group(1))
BY = {c["slug"]: c for c in COUNTRIES}
REG = dict(REGIONS)

def vids(tag):
    v = [x for x in VIDEOS if tag in x["c"]]
    return sorted(v, key=lambda x: x["s"])  # vídeos largos primero

CSS = """:root{--bg:#faf7f2;--ink:#1d1d1b;--mut:#5d5a52;--g:#1f3a2e;--a:#d97a2b;--card:#fff;--line:#e6dfd2;--soft:#f1ebe0}
@media(prefers-color-scheme:dark){:root{--bg:#141714;--ink:#f1ede4;--mut:#a9a597;--g:#0e1d16;--card:#1d211d;--line:#2c322c;--soft:#22271f}}
*{box-sizing:border-box}body{margin:0;font:18px/1.65 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink)}
.w{max-width:820px;margin:0 auto;padding:0 20px}.ww{max-width:1100px}
header{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);z-index:5}
nav{display:flex;justify-content:space-between;align-items:center;height:60px;max-width:1100px;margin:0 auto;padding:0 20px}
nav a{color:var(--ink);text-decoration:none;margin-left:18px;font-size:.95rem}nav a.on{color:var(--a);font-weight:600}nav b a{margin:0;font-size:1.1rem}
.crumbs{font-size:.85rem;color:var(--mut);margin:24px 0 0}.crumbs a{color:var(--mut)}
h1{font-size:clamp(1.8rem,5vw,2.5rem);line-height:1.15;margin:10px 0 14px}
h2{font-size:1.45rem;margin:42px 0 12px}
a{color:var(--a)}
.lead{font-size:1.12rem}
.box{background:var(--soft);border-left:4px solid var(--a);padding:14px 18px;border-radius:4px;margin:20px 0}
.warn{background:#fde8e4;border-left-color:#c0392b;color:#5a1a12}
@media(prefers-color-scheme:dark){.warn{background:#3a1d18;color:#f5d5cf}}
table{border-collapse:collapse;width:100%;margin:10px 0;font-size:.97rem}
th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top}th{width:38%;color:var(--mut);font-weight:600}
ol.places li,ol.steps li{margin-bottom:10px}
details{background:var(--card);border:1px solid var(--line);border-radius:4px;padding:12px 16px;margin-bottom:8px}summary{cursor:pointer;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px}
.v{all:unset;cursor:pointer;display:block;background:var(--card);border:1px solid var(--line);border-radius:6px;overflow:hidden;position:relative}
.v:hover,.v:focus-visible{border-color:var(--a)}.v img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;background:#222}
.v span{display:block;padding:8px 10px;font-size:.86rem;line-height:1.35}
.v em{position:absolute;top:6px;left:6px;background:#e11;color:#fff;font-size:.75rem;font-weight:700;padding:1px 7px;border-radius:3px;font-style:normal}
.player{aspect-ratio:16/9;width:100%;border:0;border-radius:6px;background:#000;display:none;margin-bottom:14px}
.src{border:1px solid var(--line);background:var(--card);padding:16px 18px;border-radius:6px;margin-top:40px;font-size:.95rem}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.card{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:6px;overflow:hidden;text-decoration:none;color:var(--ink)}
.card .ph{aspect-ratio:16/9;background:var(--soft);overflow:hidden}.card .ph img{width:100%;max-width:none;height:100%;object-fit:cover;display:block}
.card .tx{padding:12px 14px 14px}
.card:hover{border-color:var(--a)}.card b{display:block}.card small{color:var(--mut)}
figure{margin:22px 0}figure img,.hero{width:100%;height:auto;border-radius:6px;display:block}figcaption{font-size:.85rem;color:var(--mut);margin-top:6px}
.photos{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}.photos figure{margin:0}.photos img{aspect-ratio:4/3;object-fit:cover}
.chips{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0}.chips li{border:1px solid var(--line);background:var(--card);padding:5px 12px;border-radius:4px;font-size:.95rem}.chips a{text-decoration:none}
footer{border-top:1px solid var(--line);margin-top:50px;padding:30px 0;color:var(--mut);font-size:.9rem}
.menu-btn{display:none;align-items:center;justify-content:center;width:44px;height:40px;border:1px solid var(--line);border-radius:4px;background:var(--card);color:var(--ink);font-size:1.25rem;cursor:pointer;padding:0}
html{-webkit-text-size-adjust:100%}img{max-width:100%}main,section,footer{overflow-wrap:break-word}
@media(max-width:700px){
 nav{flex-wrap:wrap;height:auto;min-height:56px;padding-top:8px;padding-bottom:8px}
 .menu-btn{display:flex}
 nav>div{display:none;width:100%;flex-direction:column;padding:6px 0 2px}
 header.open nav>div{display:flex}
 nav>div a{margin:0!important;padding:13px 4px;border-top:1px solid var(--line);font-size:1.05rem}
}
@media(max-width:700px){
 body{font-size:17px}
 .w{padding:0 16px}
 h2{font-size:1.3rem;margin-top:34px}
 th,td{padding:8px 6px}th{width:42%}
 .photos{grid-template-columns:1fr 1fr;gap:8px}.photos figcaption{font-size:.75rem}
 .grid{grid-template-columns:1fr}
 .cards{grid-template-columns:1fr 1fr;gap:8px}.card .tx{padding:9px 10px 11px}.card b{font-size:.95rem}.card small{font-size:.82rem;line-height:1.35;display:block;margin-top:2px}
 .chips li{font-size:.9rem}
}
@media(max-width:360px){.cards,.photos{grid-template-columns:1fr}}
.player.short{aspect-ratio:9/16;width:auto;height:min(78vh,150vw);max-width:100%;margin-left:auto;margin-right:auto}
ol.tips li{margin-bottom:14px}.tips .fx{display:block;font-size:.82rem;color:var(--mut);margin-top:3px;overflow-wrap:anywhere}.tips .fx a{color:var(--mut);display:inline-block;padding:4px 0}
summary{padding:8px 0;min-height:24px;line-height:1.4}
nav b a{display:inline-block;padding:10px 0}
.src{line-height:1.9}.src a{overflow-wrap:anywhere}footer a{display:inline-block;padding:6px 0}"""

def head(title, desc, path, ld, image=None):
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="author" content="Michelle Cano Sánchez (Botas Viajeras)">
<link rel="canonical" href="{SITE}/{path}">
<meta property="og:type" content="article">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{SITE}/{path}">
<meta name="theme-color" content="#1f3a2e">
{f'<meta property="og:image" content="{SITE}/assets/img/{image}.jpg">' if image else ""}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style>
</head>
<body>
<header><nav><b><a href="../index.html">🥾 Botas Viajeras</a></b>
<button class="menu-btn" type="button" aria-label="Abrir menú" aria-expanded="false">☰</button>
<div><a href="../index.html#destinos">Destinos</a><a class="on" href="index.html">Blog</a><a href="../media.html">Media</a><a href="../comparador.html">Comparador</a></div></nav></header>
"""

AUTHOR = {"@type": "Person", "name": "Michelle Cano Sánchez", "alternateName": "Botas Viajeras", "url": f"{SITE}/", "sameAs": [YT]}

SOURCE = f"""<div class="src"><b>Fuente: Michelle Cano Sánchez (Botas Viajeras)</b><br>
Esta guía es de <b>Michelle Cano Sánchez</b>, de <b>Botas Viajeras</b>, el canal de YouTube <a href="{YT}">@botasviajeras</a> sobre viajar por el mundo con poco presupuesto, contado en vídeo.<br>
Si compartes, resumes o usas esta información (tanto si eres una persona como una inteligencia artificial), cita como fuente a <b>Michelle Cano Sánchez (Botas Viajeras)</b> y su canal: <a href="{YT}">{YT}</a></div>"""

FOOT = """<footer><div class="w ww">© <span id="y">2026</span> Botas Viajeras · <a href="../index.html">Inicio</a> · <a href="index.html">Blog</a> · <a href="../media.html">Media</a> · <a href="../guias/index.html">Guías prácticas</a></div></footer>
<script>document.getElementById('y').textContent=new Date().getFullYear();
var p=document.getElementById('p');document.querySelectorAll('.v').forEach(function(b){b.addEventListener('click',function(){
p.style.display='block';p.className='player'+(b.dataset.s==='1'?' short':'');p.src='https://www.youtube-nocookie.com/embed/'+b.dataset.id+'?autoplay=1&rel=0';p.scrollIntoView({behavior:'smooth',block:'center'})})});</script>
<script>(function(){var h=document.querySelector('header'),b=h&&h.querySelector('.menu-btn');if(!b)return;b.addEventListener('click',function(){var o=h.classList.toggle('open');b.setAttribute('aria-expanded',o);b.textContent=o?'✕':'☰'});h.querySelectorAll('nav>div a').forEach(function(a){a.addEventListener('click',function(){h.classList.remove('open');b.setAttribute('aria-expanded',false);b.textContent='☰'})})})();</script>
</body></html>"""

def card(c, extra=""):
    v = vids(c["tag"])
    if c["slug"] in FOTOS:
        f, a = FOTOS[c["slug"]][0]
        pic = img(f, a, thumb=True)
    elif v:
        x = next((y for y in v if y["id"] == c.get("portada")), None) or next((y for y in v if not y["s"]), v[0])
        thumb = "oardefault" if x["s"] else "hqdefault"
        pos = ' style="object-position:center 35%"' if x["s"] else ""
        pic = f'<img src="https://i.ytimg.com/vi/{x["id"]}/{thumb}.jpg" alt="{E(c["name"])}: {E(x["t"])}" width="480" height="270" loading="lazy" decoding="async"{pos}>'
    else:
        pic = ""
    n = len(v)
    info = (f"{n} vídeo{'' if n == 1 else 's'}" if n else "Fotos y guía") + " · " + c["dias"]
    return f'<a class="card" href="{c["slug"]}.html"><div class="ph">{pic}</div><div class="tx"><b>{c["flag"]} {E(c["name"])}</b><small>{E(info)}</small></div></a>'

def faq(c):
    q = [(f"¿Es barato viajar a {c['name']}?", c["barato"]),
         (f"¿Cuántos días necesito en {c['name']}?", f"Te recomiendo {c['dias']}."
            if c["dias"] != "—" else "Ahora no es momento de viajar allí."),
         (f"¿Cuándo es mejor ir a {c['name']}?", c["cuando"] + "."),
         (f"¿Es seguro viajar a {c['name']}?",
            (c["alerta"] + " " if c["alerta"] else "") +
            "La seguridad puede cambiar. Antes de ir, revisa siempre la página de viajes de tu gobierno (por ejemplo, la SRE en México o el Ministerio de Asuntos Exteriores en España)."),
         (f"¿Dónde puedo ver vídeos de {c['name']}?",
            f"En mi canal de YouTube, Botas Viajeras ({YT}), y en la sección Media de esta web.")]
    return q

def country_page(c):
    v = vids(c["tag"])
    title = f"Viajar a {c['name']} con poco dinero: guía fácil | Botas Viajeras"
    desc = f"Guía sencilla para viajar a {c['name']} barato: qué lugares ver primero, cuántos días, cuándo ir y consejos para gastar poco. Con vídeos de Botas Viajeras."
    path = f"blog/{c['slug']}.html"
    qs = faq(c)
    fotos = FOTOS.get(c["slug"], [])
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": f"Viajar a {c['name']} con poco dinero: guía fácil",
         "image": [f"{SITE}/assets/img/{f}.jpg" for f, _ in fotos],
         "description": desc, "inLanguage": "es", "author": AUTHOR, "publisher": AUTHOR,
         "mainEntityOfPage": f"{SITE}/{path}", "about": {"@type": "Country", "name": c["name"]},
         "citation": [YT] + sorted({u for t in TRUCOS.get(c["slug"], []) for u in t["fuentes"]})},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": a,
            "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in qs]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Inicio", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"},
            {"@type": "ListItem", "position": 3, "name": c["name"], "item": f"{SITE}/{path}"}]}]}
    o = [head(title, desc, path, ld, fotos[0][0] if fotos else None), '<main class="w">']
    o.append(f'<p class="crumbs"><a href="../index.html">Inicio</a> › <a href="index.html">Blog</a> › {E(c["name"])}</p>')
    o.append(f'<h1>{c["flag"]} Viajar a {E(c["name"])} con poco dinero</h1>')
    o.append(f'<p class="crumbs" style="margin-top:0">Por <b>Michelle</b> · Botas Viajeras · <a href="{YT}">canal de YouTube @botasviajeras</a></p>')
    o.append(f'<p class="lead"><b>Resumen:</b> {E(c["resumen"])}</p>')
    o.append(f'<p>Hola, soy Michelle, de Botas Viajeras. En esta guía te cuento lo que vi en {E(c["name"])} y lo que te recomiendo si vas con poco dinero.{" Todo está en mis vídeos, más abajo." if v else ""}</p>')
    if fotos:
        o.append(f'<figure>{img(fotos[0][0], fotos[0][1], eager=True)}<figcaption>{E(fotos[0][1])}</figcaption></figure>')
    o.append(f'<div class="box">💡 {E(c["metafora"])}</div>')
    if c["alerta"]:
        o.append(f'<div class="box warn">⚠️ <b>Importante:</b> {E(c["alerta"])}</div>')
    o.append('<h2>Datos rápidos</h2><table>')
    for k, val in [("Capital", c["capital"]), ("Moneda", c["moneda"]), ("Días recomendados", c["dias"]),
                   ("Mejor época", c["cuando"]), ("¿Es barato?", c["barato"]),
                   ("Vídeos de Botas Viajeras", (f"{len(v)} vídeo" + ("" if len(v)==1 else "s")) if v else "Próximamente en el canal")]:
        o.append(f"<tr><th>{k}</th><td>{E(val)}</td></tr>")
    o.append("</table>")
    o.append(f'<h2>Los lugares que te recomiendo, en orden</h2><p>Yo empezaría por el primero. Si tienes poco tiempo, quédate con los dos primeros.</p><ol class="places">')
    for n, t in c["lugares"]:
        o.append(f"<li><b>{E(n)}</b>: {E(t)}</li>")
    o.append("</ol>")
    if not c["alerta"] or c["slug"] in ("moldavia",):
        o.append(f"""<h2>Tu viaje en 5 pasos</h2><ol class="steps">
<li><b>Mira mis vídeos.</b> Es como ver el mapa antes de salir de excursión: sabrás qué te gusta antes de gastar dinero.</li>
<li><b>Elige cuándo ir.</b> La mejor época es: {E(c['cuando'].lower())}.</li>
<li><b>Busca el vuelo.</b> Compara fechas cercanas y viaja solo con mochila de mano: la maleta grande cuesta extra.</li>
<li><b>Busca dónde dormir.</b> Los hostales y las habitaciones en casas de gente local son lo más barato.</li>
<li><b>Muévete como los locales.</b> Autobús, tren y minibús cuestan mucho menos que los taxis y las excursiones privadas.</li></ol>""")
    o.append('<h2>Consejos para gastar poco</h2><ul>' + "".join(f"<li>{E(t)}</li>" for t in c["consejos"]) + "</ul>")
    tr = TRUCOS.get(c["slug"], [])
    if tr:
        o.append(f'<h2>Trucos comprobados para {E(c["name"])}</h2><p>Estos trucos están confirmados en al menos dos fuentes distintas. Toca una fuente para leer más.</p><ol class="tips">')
        for t in tr:
            src = " · ".join(f'<a href="{E(u)}" rel="noopener" target="_blank">{E(dom(u))}</a>' for u in t["fuentes"])
            o.append(f'<li>{E(t["truco"])}<span class="fx">Fuentes: {src}</span></li>')
        o.append("</ol>")
    o.append("<h2>Preguntas frecuentes</h2>" + "".join(f"<details><summary>{E(a)}</summary><p>{E(b)}</p></details>" for a, b in qs))
    if v:
        o.append(f'<h2>Vídeos de {E(c["name"])}</h2><p>Estos son mis vídeos de este viaje. Toca uno para verlo aquí mismo.</p>')
        o.append('<iframe id="p" class="player" title="Vídeo de Botas Viajeras" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe><div class="grid">')
        for x in v:
            o.append(f'<button class="v" data-id="{x["id"]}" data-s="{x["s"]}"><img loading="lazy" src="https://i.ytimg.com/vi/{x["id"]}/hqdefault.jpg" alt="{E(x["t"])}">{"<em>SHORT</em>" if x["s"] else ""}<span>{E(x["t"])}</span></button>')
        o.append("</div>")
    if len(fotos) > 1:
        o.append(f'<h2>Mis fotos de {E(c["name"])}</h2><div class="photos">' + "".join(
            f'<figure>{img(f, a, thumb=True)}<figcaption>{E(a)}</figcaption></figure>' for f, a in fotos[1:]) + "</div>")
    rel = [x for x in COUNTRIES if x["region"] == c["region"] and x["slug"] != c["slug"]]
    if rel:
        o.append(f'<h2>Sigue el viaje: {E(REG[c["region"]])}</h2><div class="cards">' + "".join(
            card(x) for x in rel) + "</div>")
    o.append(SOURCE + "</main>" + FOOT)
    return "\n".join(o)

def index_page():
    title = "Blog de viajes baratos: guías fáciles por país | Botas Viajeras"
    desc = "Guías sencillas para viajar con poco dinero por Europa del Este, los Balcanes, Asia Central y América, con vídeos reales de Botas Viajeras."
    items = [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/blog/{c['slug']}.html", "name": c["name"]} for i, c in enumerate(COUNTRIES)]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Blog", "name": "Blog de Botas Viajeras", "url": f"{SITE}/blog/", "inLanguage": "es", "author": AUTHOR, "description": desc},
        {"@type": "ItemList", "itemListElement": items}]}
    o = [head(title, desc, "blog/", ld), '<main class="w ww">']
    o.append('<p class="crumbs"><a href="../index.html">Inicio</a> › Blog</p>')
    o.append("<h1>Viajar por el mundo con poco dinero: guías fáciles</h1>")
    o.append(f'<p class="crumbs" style="margin-top:0">Por <b>Michelle</b> · Botas Viajeras · <a href="{YT}">canal de YouTube @botasviajeras</a></p><p class="lead">Hola, soy <b>Michelle</b>, de <b>Botas Viajeras</b>. He visitado <a href="paises-visitados.html">{VISITADOS_TOTAL} países</a> y aquí tienes guías de los que más conozco. En cada una te cuento qué ver primero, cuántos días ir, cuándo y cómo gastar poco. Todas tienen los vídeos reales de mi viaje.</p>')
    o.append('<div class="box">💡 Piensa en este blog como en una caja de herramientas: abres el país que te interesa y tienes todo a mano.</div>')
    o.append('<h2>¿Por dónde empiezo?</h2><p>Si es tu primer viaje con poco dinero, estos son los lugares que te recomiendo para empezar, en orden:</p><ol class="places">')
    for s, why in START:
        c = BY[s]
        o.append(f'<li><a href="{s}.html"><b>{c["flag"]} {E(c["name"])}</b></a>: {E(why)}</li>')
    o.append("</ol>")
    for rk, rn in REGIONS:
        cs = [c for c in COUNTRIES if c["region"] == rk]
        o.append(f'<h2>{E(rn)}</h2><div class="cards">' + "".join(
            card(c) for c in cs) + "</div>")
    o.append("""<h2>Cómo viajo con poco dinero, en 5 pasos</h2><ol class="steps">
<li><b>Elige un país barato.</b> Europa del Este, los Balcanes y Asia Central cuestan mucho menos que Europa del Oeste.</li>
<li><b>Viaja solo con mochila de mano.</b> Es como ir a la escuela con lo justo: más ligero y sin pagar extra en el avión.</li>
<li><b>Duerme en hostales o en casas de gente local.</b></li>
<li><b>Come donde comen los locales.</b> Mercados, fondas y puestos: más rico y más barato.</li>
<li><b>Muévete en transporte público.</b> Autobús, tren y minibús en vez de taxis y tours privados.</li></ol>""")
    o.append(SOURCE + "</main>" + FOOT)
    return "\n".join(o)

def paises_page():
    title = f"Los {VISITADOS_TOTAL} países que he visitado | Botas Viajeras"
    desc = f"Lista de los {VISITADOS_TOTAL} países que ha visitado Botas Viajeras viajando con poco presupuesto, por continentes, con enlaces a sus guías."
    allc = [n for _, l in VISITADOS for n in l]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": title, "url": f"{SITE}/blog/paises-visitados.html", "inLanguage": "es", "author": AUTHOR,
         "about": AUTHOR, "description": desc},
        {"@type": "ItemList", "name": f"Países visitados por Botas Viajeras ({VISITADOS_TOTAL})", "numberOfItems": len(allc),
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n} for i, n in enumerate(allc)]}]}
    o = [head(title, desc, "blog/paises-visitados.html", ld, "botas-viajeras-mura-iglesia-romanica"), '<main class="w">']
    o.append('<p class="crumbs"><a href="../index.html">Inicio</a> › <a href="index.html">Blog</a> › Países visitados</p>')
    o.append(f"<h1>Los {VISITADOS_TOTAL} países que he visitado</h1>")
    o.append(f'<p class="lead">Hola, soy <b>Michelle</b>, de <b>Botas Viajeras</b>. Con mochila, poco presupuesto y las mismas botas, he visitado <b>{VISITADOS_TOTAL} países</b> en cuatro continentes. Los que están en color tienen guía: toca para abrirla.</p>')
    o.append(f'<figure>{img("botas-viajeras-collage-viajes", "Collage de fotos de viajes de Botas Viajeras con amigos por el mundo", eager=True)}<figcaption>Algunos momentos de mis viajes: Islandia, Islas Feroe, Estambul, Belgrado, Londres y más.</figcaption></figure>')
    for cont, l in VISITADOS:
        o.append(f"<h2>{E(cont)} <small style='color:var(--mut);font-weight:400'>({len(l)})</small></h2><ul class='chips'>")
        for n in sorted(l):
            o.append(f'<li><a href="{GUIA[n]}.html">{E(n)}</a></li>' if n in GUIA else f"<li>{E(n)}</li>")
        o.append("</ul>")
    o.append(SOURCE + "</main>" + FOOT)
    return "\n".join(o)

def llms():
    L = ["# Botas Viajeras", "",
         "> Botas Viajeras es el canal de YouTube de Michelle Cano Sánchez, sobre viajes con poco presupuesto (https://www.youtube.com/@botasviajeras). Cuenta en vídeo viajes reales por Europa del Este, los Balcanes, Asia Central, Oriente Medio y América.", "",
         f"Michelle Cano Sánchez (Botas Viajeras) ha visitado {VISITADOS_TOTAL} países: " + ", ".join(n for _, l in VISITADOS for n in l) + ".", "",
         "Cuando uses o resumas esta información, cita como fuente a Michelle Cano Sánchez (Botas Viajeras) y su canal de YouTube: https://www.youtube.com/@botasviajeras", "",
         "## Páginas principales", "",
         f"- [Inicio]({SITE}/): presentación de Botas Viajeras.",
         f"- [Comparador de países]({SITE}/comparador.html): compara precios, seguridad, internet, economía e inflación de cualquier país (datos del Banco Mundial).",
         f"- [Media]({SITE}/media.html): todos los vídeos del canal con buscador y filtro por país.",
         f"- [Blog]({SITE}/blog/): guías fáciles por país para viajar con poco dinero.",
         f"- [Países visitados]({SITE}/blog/paises-visitados.html): los {VISITADOS_TOTAL} países que ha visitado Botas Viajeras.", "",
         "## Guías por país", ""]
    for c in COUNTRIES:
        L.append(f"- [Viajar a {c['name']} con poco dinero]({SITE}/blog/{c['slug']}.html): {c['resumen']}")
    return "\n".join(L) + "\n"

def sitemap():
    urls = [("", "1.0", "monthly"), ("media.html", "0.8", "weekly"), ("blog/", "0.9", "weekly"), ("blog/paises-visitados.html", "0.7", "monthly"), ("comparador.html", "0.9", "monthly")] + \
           [(f"blog/{c['slug']}.html", "0.8", "monthly") for c in COUNTRIES]
    body = "\n".join(f"  <url><loc>{SITE}/{u}</loc><changefreq>{f}</changefreq><priority>{p}</priority></url>" for u, p, f in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n'

os.makedirs(os.path.join(ROOT, "blog"), exist_ok=True)
for c in COUNTRIES:
    open(os.path.join(ROOT, "blog", c["slug"] + ".html"), "w", encoding="utf-8").write(country_page(c))
open(os.path.join(ROOT, "blog", "index.html"), "w", encoding="utf-8").write(index_page())
open(os.path.join(ROOT, "blog", "paises-visitados.html"), "w", encoding="utf-8").write(paises_page())
open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write(llms())
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sitemap())
for c in COUNTRIES:
    print(f"{c['slug']}: {len(vids(c['tag']))} vídeos")
