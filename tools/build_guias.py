"""Guías prácticas (páginas SEO) en guias/*.html.
Es el script completo: regenera el blog (importando build_blog) y luego crea
las guías y las añade a sitemap.xml y llms.txt.
Uso: python3 tools/build_guias.py   (después de build_media.py)
"""
import os, re, sys, json
sys.path.insert(0, os.path.dirname(__file__))
import build_blog as B
from build_blog import E, SITE, YT, AUTHOR, SOURCE, TRUCOS, COUNTRIES, VIDEOS, img, dom

ROOT = B.ROOT
BY = {c["slug"]: c for c in COUNTRIES}
OUT = os.path.join(ROOT, "guias")
os.makedirs(OUT, exist_ok=True)

CSS_EXTRA = """<style>.tip-c{font-weight:600}.tip-c a{color:var(--ink)}.toc{columns:2;column-gap:24px;padding-left:18px}@media(max-width:700px){.toc{columns:1}}
.tbl th{width:auto}@media(max-width:700px){.tbl tr:first-child{display:none}.tbl tr{display:block;border-bottom:1px solid var(--line);padding:8px 0}.tbl td{display:block;border:0;padding:2px 0}.tbl td:first-child{font-weight:600}}</style>"""

def head(title, desc, path, ld, image=None):
    h = B.head(title, desc, path, ld, image)
    h = h.replace('<a class="on" href="index.html">Blog</a>', '<a href="../blog/index.html">Blog</a>')
    return h.replace("</head>", CSS_EXTRA + "\n</head>")

FOOT = B.FOOT.replace('<a href="index.html">Blog</a>', '<a href="../blog/index.html">Blog</a>')

def page(slug, title, h1, desc, lead, body, faqs, image=None, related=()):
    path = f"guias/{slug}.html"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": h1, "description": desc, "inLanguage": "es", "author": AUTHOR,
         "publisher": AUTHOR, "mainEntityOfPage": f"{SITE}/{path}",
         **({"image": f"{SITE}/assets/img/{image}.jpg"} if image else {})},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in faqs]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Inicio", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Guías prácticas", "item": f"{SITE}/guias/"},
            {"@type": "ListItem", "position": 3, "name": h1, "item": f"{SITE}/{path}"}]}]}
    o = [head(title, desc, path, ld, image), '<main class="w">',
         f'<p class="crumbs"><a href="../index.html">Inicio</a> › <a href="index.html">Guías prácticas</a> › {E(h1)}</p>',
         f"<h1>{E(h1)}</h1>",
         f'<p class="crumbs" style="margin-top:0">Por <b>Michelle</b> · Botas Viajeras · <a href="{YT}">canal de YouTube @botasviajeras</a></p>',
         f'<p class="lead">{lead}</p>']
    if image:
        o.append(f"<figure>{img(image, h1, eager=True)}</figure>")
    o.append(body)
    o.append("<h2>Preguntas frecuentes</h2>" + "".join(f"<details><summary>{E(q)}</summary><p>{a}</p></details>" for q, a in faqs))
    rel = [r for r in related if r in GUIAS_META]
    if rel:
        o.append('<h2>Sigue leyendo</h2><ul>' + "".join(f'<li><a href="{r}.html">{E(GUIAS_META[r][0])}</a></li>' for r in rel) + "</ul>")
    o.append(SOURCE + "</main>" + FOOT)
    open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write("\n".join(o))

def clink(slug):
    c = BY[slug]
    return f'<a href="../blog/{slug}.html">{c["flag"]} {E(c["name"])}</a>'

def video_grid(ids):
    vs = {v["id"]: v for v in VIDEOS}
    items = [vs[i] for i in ids if i in vs]
    if not items:
        return ""
    return ('<iframe id="p" class="player" title="Vídeo de Botas Viajeras" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe><div class="grid">'
            + "".join(f'<button class="v" data-id="{x["id"]}" data-s="{x["s"]}"><img loading="lazy" src="https://i.ytimg.com/vi/{x["id"]}/hqdefault.jpg" alt="{E(x["t"])}">{"<em>SHORT</em>" if x["s"] else ""}<span>{E(x["t"])}</span></button>' for x in items)
            + "</div>")

def tips_by(pattern, exclude=None):
    out = []
    for slug, ts in TRUCOS.items():
        if slug not in BY:
            continue
        for t in ts:
            if re.search(pattern, t["truco"], re.I) and not (exclude and re.search(exclude, t["truco"], re.I)):
                out.append((slug, t))
    order = [c["slug"] for c in COUNTRIES]
    return sorted(out, key=lambda x: order.index(x[0]))

def tips_html(items):
    o = ['<ol class="tips">']
    for slug, t in items:
        src = " · ".join(f'<a href="{E(u)}" rel="noopener" target="_blank">{E(dom(u))}</a>' for u in t["fuentes"])
        o.append(f'<li><span class="tip-c">{clink(slug)}:</span> {E(t["truco"])}<span class="fx">Fuentes: {src}</span></li>')
    return "\n".join(o) + "</ol>"

def countries_list(slugs, field="resumen"):
    return "<ul>" + "".join(f'<li>{clink(s)}: {E(BY[s][field])}</li>' for s in slugs if s in BY) + "</ul>"

GUIAS_META = {}  # slug -> (título corto, descripción)
def meta(slug, short, desc):
    GUIAS_META[slug] = (short, desc)

# ---------- Guías basadas en trucos verificados ----------
meta("del-aeropuerto-al-centro-barato", "Cómo ir del aeropuerto al centro sin pagar taxi", "Bus, tren o metro baratos desde los aeropuertos de muchos países, comprobados en dos fuentes.")
meta("museos-y-lugares-gratis", "Museos y lugares gratis en el mundo", "Días y horas de entrada gratis a museos y lugares famosos, comprobados.")
meta("transporte-publico-barato", "Cómo moverte barato en transporte público", "Tarjetas, apps y trucos de transporte en cada país.")
meta("webs-falsas-visas", "Visas y tarjetas de llegada: evita webs falsas", "Webs oficiales para visas electrónicas y trámites de entrada, y cómo no pagar de más.")
meta("registro-de-extranjeros", "Registro de extranjeros: países donde es obligatorio", "Países donde tienes que estar registrado en tus primeros días para evitar multas.")
# ---------- Guías basadas en los datos de cada país ----------
meta("paises-baratos-para-viajar", "Países baratos para viajar", "Los países más baratos que he visitado, con guía de cada uno.")
meta("paises-baratos-de-europa", "Países baratos de Europa", "Europa del Este y los Balcanes con poco dinero.")
meta("destinos-poco-conocidos", "Países poco conocidos que vale la pena visitar", "Destinos donde casi no van turistas.")
meta("mejor-epoca-para-viajar", "Cuándo viajar a cada país: mejor época", "Tabla con la mejor época y los días recomendados para cada país.")
# ---------- Guías generales ----------
meta("se-puede-viajar-sin-dinero", "¿Se puede viajar por el mundo sin dinero?", "Lo que de verdad se puede hacer para viajar gastando muy poco.")
meta("como-empezar-a-viajar-con-poco-dinero", "Cómo empezar a viajar con poco dinero", "Los primeros pasos, fáciles, para tu primer viaje barato.")
meta("viajar-sola-por-primera-vez", "Viajar sola por primera vez: consejos", "Consejos sencillos para tu primer viaje sola.")
meta("que-llevar-en-la-mochila-de-viaje", "Qué llevar en la mochila de viaje", "Lista simple de lo que de verdad necesitas.")
meta("viajar-solo-con-equipaje-de-mano", "Cómo viajar solo con equipaje de mano", "Ahorra en vuelos viajando ligero.")

LEAD = "Hola, soy Michelle, de Botas Viajeras. "

# 1 Aeropuertos
it = tips_by(r"aeropuerto", exclude=r"Országbérlet|todos los taxis con licencia|Sofía no hace falta|Tourist Travel Card")
page("del-aeropuerto-al-centro-barato", "Del aeropuerto al centro barato: bus, tren y metro | Botas Viajeras",
     "Cómo ir del aeropuerto al centro sin pagar taxi",
     "Cómo ir del aeropuerto al centro de la ciudad gastando poco en muchos países: bus, tren, metro y apps. Trucos comprobados en dos fuentes.",
     LEAD + "Lo primero que gastas al llegar a un país suele ser el taxi del aeropuerto, y casi siempre es lo más caro. Aquí tienes, país por país, la forma barata de llegar al centro.",
     "<h2>La regla de oro</h2><ol class=\"steps\"><li><b>Antes de aterrizar,</b> mira cómo se llega al centro en transporte público.</li><li><b>Ten internet o la app de taxis</b> lista antes de salir del avión.</li><li><b>Ignora a quien te ofrezca taxi</b> en la puerta: suele ser lo más caro.</li></ol>"
     f"<h2>País por país ({len(it)} trucos)</h2>" + tips_html(it),
     [("¿Es siempre más barato el transporte público que el taxi?", "Casi siempre, sobre todo si viajas sola o en pareja. Si sois tres o cuatro, compara: a veces una app de taxi compartida sale parecido."),
      ("¿Qué hago si llego de noche?", "Revisa antes el horario del último bus o tren. Si ya no hay, pide el coche con una app oficial dentro del aeropuerto en vez de aceptar ofertas en la puerta.")],
     related=["transporte-publico-barato", "webs-falsas-visas"])

# 2 Museos gratis
it = tips_by(r"gratis", exclude=r"aeropuerto|transporte|bus |buses|tranv|metro|bici|ferry|tren|registro|visa|tarjeta de llegada|MDAC|QazETA")
page("museos-y-lugares-gratis", "Museos gratis y lugares gratis en el mundo | Botas Viajeras",
     "Museos y lugares gratis en el mundo",
     "Días y horas en que la entrada es gratis en museos y lugares famosos de España, Argentina, Estados Unidos, Bulgaria, Letonia, Rumanía y más.",
     LEAD + "Muchos museos famosos tienen un día o unas horas gratis. Si lo sabes antes, te ahorras mucho dinero. Estos datos están comprobados en al menos dos fuentes.",
     f"<h2>Lista por país ({len(it)} lugares)</h2>" + tips_html(it) +
     "<div class=\"box\">💡 Los horarios gratis cambian a veces. Abre la fuente antes de ir para confirmarlo.</div>",
     [("¿Qué día suelen ser gratis los museos?", "Depende del museo. Muchos son gratis un domingo al mes (el primero o el último) o en las últimas horas del día."),
      ("¿Hay que reservar la entrada gratis?", "En algunos sí, como el Museu Picasso de Barcelona. Por eso vale la pena mirar la web del museo antes.")],
     related=["paises-baratos-para-viajar", "transporte-publico-barato"])

# 3 Transporte
it = tips_by(r"bus|metro|tranv|tren|bici|ferry|tarjeta|taxi|app", exclude=r"^(Del|Desde el|Al llegar al|Para ir del) aeropuerto|\\bvisa\\b|registr|Museo|no funcionan, ni en tiendas|pase de Angkor|Cataratas del Iguazú|tarjeta de llegada|MDAC")
page("transporte-publico-barato", "Transporte público barato en cada país: tarjetas y apps | Botas Viajeras",
     "Cómo moverte barato en transporte público",
     "Tarjetas de transporte, apps de taxi y trucos para moverte barato en Europa, Asia y América. Comprobado en dos fuentes.",
     LEAD + "Moverte como los locales es una de las formas más fáciles de ahorrar. Es como tener la llave de la ciudad: con la tarjeta o la app correcta, pagas mucho menos.",
     f"<h2>Trucos de transporte ({len(it)})</h2>" + tips_html(it),
     [("¿Conviene comprar una tarjeta de transporte?", "Si vas a hacer varios viajes, casi siempre sí: suele dar transbordos gratis o más baratos."),
      ("¿Puedo pagar con mi tarjeta bancaria?", "En muchas ciudades sí (Países Bajos, Sofía, Houston, Saigón…). Revisa las comisiones de tu banco por pagos en el extranjero.")],
     related=["del-aeropuerto-al-centro-barato", "museos-y-lugares-gratis"])

# 4 Visas y webs falsas
it = tips_by(r"\b(visa|e-visa|visas)\b|tarjeta de llegada|MDAC|e-Arrival|QazETA|viñeta", exclude=r"Mastercard")
page("webs-falsas-visas", "Visas electrónicas y webs falsas: cómo no pagar de más | Botas Viajeras",
     "Visas y tarjetas de llegada: evita webs falsas",
     "Webs oficiales para visas electrónicas, tarjetas de llegada y viñetas en Turquía, Vietnam, Malasia, Camboya, Laos, Kazajistán y más.",
     LEAD + "Muchas páginas copian a las oficiales y te cobran comisiones, o incluso te venden algo que no sirve. La regla es simple: usa solo la web oficial del gobierno.",
     "<h2>Cómo reconocer una web falsa</h2><ol class=\"steps\"><li><b>Mira el final de la dirección:</b> las webs oficiales suelen terminar en <i>.gov</i> o <i>.gov</i> + país (por ejemplo .gov.tr o .gov.vn).</li><li><b>Desconfía de los anuncios</b> que salen primero en el buscador.</li><li><b>Si es gratis en la web oficial,</b> nadie debería cobrarte por ello.</li></ol>"
     f"<h2>País por país ({len(it)})</h2>" + tips_html(it),
     [("¿Las agencias de visas son ilegales?", "No siempre, pero cobran por algo que puedes hacer tú en la web oficial. Algunas son estafas."),
      ("¿Cómo sé si necesito visa?", "Revísalo en la web oficial del país que visitas o en la de tu ministerio de exteriores, según tu pasaporte.")],
     related=["registro-de-extranjeros", "del-aeropuerto-al-centro-barato"])

# 5 Registro
it = tips_by(r"registr(arte|arse|ado|o con)|quedar registrado|estar registrado", exclude=r"bici|viñeta")
page("registro-de-extranjeros", "Registro de extranjeros obligatorio: países y plazos | Botas Viajeras",
     "Registro de extranjeros: países donde es obligatorio",
     "En Bosnia, Macedonia del Norte, Montenegro y Uzbekistán tienes que estar registrado en tus primeros días. Cómo hacerlo y evitar multas.",
     LEAD + "En algunos países, cada extranjero tiene que quedar registrado ante la policía al llegar. Casi siempre lo hace el hotel por ti, pero si duermes en casa de alguien, te toca a ti.",
     f"<h2>Países y plazos ({len(it)})</h2>" + tips_html(it),
     [("¿Quién hace el registro?", "Si duermes en hotel u hostal, normalmente ellos. Pide siempre el comprobante y guárdalo hasta salir del país."),
      ("¿Qué pasa si no me registro?", "Te pueden multar o poner problemas al salir o al volver a entrar.")],
     related=["webs-falsas-visas"])

# 6 Países baratos
baratos = [c["slug"] for c in COUNTRIES if c["barato"].startswith("Sí")]
page("paises-baratos-para-viajar", "Países baratos para viajar: lista con guías | Botas Viajeras",
     "Países baratos para viajar",
     f"{len(baratos)} países baratos para viajar con poco dinero en Asia, Europa del Este, los Balcanes, África y América, con guía de cada uno.",
     LEAD + "Estos son los países más baratos que he visitado. Cada uno tiene su guía con lugares, consejos y trucos comprobados.",
     "".join(f"<h2>{E(rn)}</h2>" + countries_list([s for s in baratos if BY[s]['region'] == rk], "barato")
             for rk, rn in B.REGIONS if any(BY[s]['region'] == rk for s in baratos)),
     [("¿Cuál es el país más barato para viajar?", "Depende de desde dónde salgas. Entre los que he visitado, Laos, Kirguistán, Albania, Moldavia y Camboya están entre los más baratos en el día a día."),
      ("¿Qué gasto pesa más en un viaje barato?", "Normalmente el vuelo. Una vez allí, en estos países comer y dormir cuesta poco.")],
     image="kirguistan-lago-kol-suu-botas-viajeras", related=["paises-baratos-de-europa", "destinos-poco-conocidos", "mejor-epoca-para-viajar"])

# 7 Europa barata
eu = [s for s in baratos if BY[s]["region"] in ("este", "balcanes")]
page("paises-baratos-de-europa", "Países baratos de Europa: Europa del Este y Balcanes | Botas Viajeras",
     "Países baratos de Europa",
     "Los países más baratos de Europa que he visitado: Albania, Bosnia, Kosovo, Macedonia del Norte, Moldavia, Rumanía, Bulgaria y más.",
     LEAD + "Si quieres conocer Europa sin gastar mucho, mira al este. Europa del Este y los Balcanes son como la Europa de siempre, pero a mitad de precio y con menos turistas.",
     countries_list(eu, "barato") +
     "<h2>Una ruta fácil por los Balcanes</h2><ol class=\"steps\"><li><b>Croacia</b> (Zagreb o Split) para empezar.</li><li><b>Bosnia:</b> Mostar y Sarajevo, en tren.</li><li><b>Montenegro:</b> Kotor.</li><li><b>Albania:</b> Tirana, Shkodër y Theth.</li><li><b>Macedonia del Norte:</b> Ohrid y Skopie.</li><li><b>Kosovo:</b> Prizren y Prístina (ojo con el orden de las fronteras si después vas a Serbia).</li></ol>",
     [("¿Cuál es el país más barato de Europa?", "Entre los que he visitado, Moldavia, Kosovo, Albania y Macedonia del Norte son de los más baratos."),
      ("¿Necesito euros en los Balcanes?", "Depende: Montenegro y Kosovo usan el euro; Albania, Bosnia, Serbia y Macedonia del Norte tienen su propia moneda.")],
     image="albania-alpes-albaneses", related=["paises-baratos-para-viajar", "registro-de-extranjeros"])

# 8 Destinos poco conocidos
pc = ["moldavia", "kosovo", "kirguistan", "uzbekistan", "kazajistan", "islas-feroe", "macedonia-del-norte", "laos", "albania"]
page("destinos-poco-conocidos", "Países poco conocidos que vale la pena visitar | Botas Viajeras",
     "Países poco conocidos que vale la pena visitar",
     "Destinos donde casi no van turistas: Moldavia, Kosovo, Kirguistán, Uzbekistán, Islas Feroe, Laos y más, con guías y vídeos reales.",
     LEAD + "Me encantan los lugares a los que casi nadie va. Son como un secreto: menos gente, precios más bajos y gente local con curiosidad por conocerte.",
     countries_list(pc),
     [("¿Es seguro viajar a países poco conocidos?", "Muchos son muy tranquilos. Aun así, revisa siempre la recomendación oficial de tu gobierno antes de ir."),
      ("¿Hay vídeos de estos lugares?", "Sí, en mi canal de YouTube y en la sección Media de esta web.")],
     image="uzbekistan-samarcanda-shah-i-zinda-botas-viajeras", related=["paises-baratos-para-viajar", "mejor-epoca-para-viajar"])

# 9 Mejor época
rows = "".join(f'<tr><td>{clink(c["slug"])}</td><td>{E(c["cuando"])}</td><td>{E(c["dias"])}</td></tr>' for c in COUNTRIES if c["dias"] != "—")
page("mejor-epoca-para-viajar", "Mejor época para viajar a cada país y cuántos días | Botas Viajeras",
     "Cuándo viajar a cada país: mejor época",
     "Tabla con la mejor época para viajar y los días recomendados en más de 30 países de Europa, Asia, África y América.",
     LEAD + "Ir en la época correcta es como llegar a una fiesta a la hora buena: hay buen clima, menos gente y precios más bajos.",
     f'<table class="tbl"><tr><th>País</th><th>Mejor época</th><th>Días</th></tr>{rows}</table>',
     [("¿Cuál es la temporada más barata para viajar?", "Normalmente la temporada media: primavera y otoño en Europa, y el inicio o final de la temporada seca en Asia y América."),
      ("¿Vale la pena viajar en temporada de lluvias?", "Puede ser más barato y más verde, pero algunas rutas o excursiones pueden cerrar. Infórmate antes.")],
     related=["paises-baratos-para-viajar", "destinos-poco-conocidos"])

# 10 Viajar sin dinero
page("se-puede-viajar-sin-dinero", "¿Se puede viajar por el mundo sin dinero? | Botas Viajeras",
     "¿Se puede viajar por el mundo sin dinero?",
     "La verdad sobre viajar sin dinero: qué se puede hacer para gastar muy poco (voluntariados, transporte local, países baratos) y qué no.",
     LEAD + "Es la pregunta que más me hacen. La respuesta honesta: <b>sin nada de dinero, no</b>. Pero con muy poco, sí se puede viajar mucho.",
     """<h2>Lo que sí funciona</h2><ol class="steps">
<li><b>Voluntariados a cambio de alojamiento.</b> Hay plataformas donde ayudas unas horas al día y a cambio duermes (y a veces comes) gratis. Normalmente pagas una cuota anual a la plataforma.</li>
<li><b>Elegir países baratos.</b> Con el mismo dinero de una semana en Europa del Oeste puedes viajar varias semanas en Asia Central o los Balcanes. Mira la <a href="paises-baratos-para-viajar.html">lista de países baratos</a>.</li>
<li><b>Moverte como los locales.</b> Autobús, tren y apps oficiales en vez de taxis y tours. Mira la <a href="transporte-publico-barato.html">guía de transporte</a>.</li>
<li><b>Comer barato con apps contra el desperdicio.</b> En España uso mucho Too Good To Go: restaurantes y supermercados venden lo que les sobra del día en packs sorpresa por mucho menos (comida de unos 15 € por unos 5 €).</li>
<li><b>Aprovechar lo gratis.</b> Museos con días gratis, free tours y caminatas. Mira los <a href="museos-y-lugares-gratis.html">museos y lugares gratis</a>.</li>
<li><b>Viajar ligero.</b> Solo con <a href="viajar-solo-con-equipaje-de-mano.html">equipaje de mano</a> te ahorras la maleta en cada vuelo.</li></ol>
<h2>Lo que no te cuentan</h2><ul><li>Siempre necesitas dinero para el vuelo, el seguro y los imprevistos.</li><li>Los voluntariados también son trabajo: elige bien y lee opiniones.</li></ul>
<h2>Mis vídeos sobre esto</h2>""" + video_grid(["HvU3Xy5voHk", "BEcWY-EqWbE", "tjH1FtnSj2U", "wcxEOGMj8vQ"]),
     [("¿Se puede viajar por el mundo sin dinero?", "Sin nada de dinero, no: siempre hay vuelos, seguro e imprevistos. Pero con voluntariados, países baratos y transporte local se puede viajar gastando muy poco."),
      ("¿Qué son los voluntariados para viajar?", "Plataformas que conectan viajeros con anfitriones: ayudas unas horas al día y a cambio recibes alojamiento y a veces comida."),
      ("¿Cuánto dinero necesito para empezar a viajar?", "Depende del destino. Elegir un país barato y viajar ligero es lo que más reduce el gasto.")],
     image="botas-viajeras-mura-iglesia-romanica",
     related=["como-empezar-a-viajar-con-poco-dinero", "paises-baratos-para-viajar", "viajar-solo-con-equipaje-de-mano"])

# 11 Empezar a viajar
page("como-empezar-a-viajar-con-poco-dinero", "Cómo empezar a viajar con poco dinero: pasos fáciles | Botas Viajeras",
     "Cómo empezar a viajar con poco dinero",
     "Pasos fáciles para tu primer viaje barato: elegir destino, ahorrar en vuelo y alojamiento, moverte como local y aprovechar lo gratis.",
     LEAD + "Empezar a viajar es como aprender a andar en bici: el primer viaje da miedo, pero después ya no quieres parar. Estos son los pasos que yo seguiría.",
     """<h2>Tu primer viaje en 7 pasos</h2><ol class="steps">
<li><b>Elige un país barato y fácil.</b> Por ejemplo <a href="../blog/rumania.html">Rumanía</a> o <a href="../blog/albania.html">Albania</a>. Mira <a href="paises-baratos-para-viajar.html">más países baratos</a>.</li>
<li><b>Mira cuándo ir.</b> La <a href="mejor-epoca-para-viajar.html">mejor época</a> suele ser también más barata.</li>
<li><b>Busca el vuelo con fechas flexibles.</b> Mover el viaje un par de días puede bajar mucho el precio.</li>
<li><b>Viaja ligero.</b> Lee <a href="viajar-solo-con-equipaje-de-mano.html">cómo viajar solo con equipaje de mano</a>.</li>
<li><b>Revisa visas y trámites</b> solo en webs oficiales. Lee <a href="webs-falsas-visas.html">cómo evitar webs falsas</a>.</li>
<li><b>Duerme barato:</b> hostales o casas de gente local.</li>
<li><b>Muévete y come como los locales.</b> Lee la <a href="transporte-publico-barato.html">guía de transporte barato</a>.</li></ol>
<h2>Vídeos para empezar</h2>""" + video_grid(["7mU-Zu90yGA", "Yp-goeCXXSw", "e8ziLWbW1Do", "GGXZQ4OYNio"]),
     [("¿Cómo empiezo a viajar si nunca he viajado?", "Elige un destino barato y fácil, viaja ligero y planea solo lo básico: vuelo, primera noche y cómo llegar del aeropuerto."),
      ("¿Es mejor viajar sola o con alguien la primera vez?", "Las dos funcionan. Viajando sola conoces más gente; acompañada te sientes más segura. Elige lo que te dé más confianza.")],
     image="argentina-iguazu-botas-viajeras",
     related=["se-puede-viajar-sin-dinero", "viajar-sola-por-primera-vez", "que-llevar-en-la-mochila-de-viaje"])

# 12 Viajar sola
page("viajar-sola-por-primera-vez", "Viajar sola por primera vez: consejos fáciles | Botas Viajeras",
     "Viajar sola por primera vez: consejos",
     "Consejos sencillos para tu primer viaje sola: destino, seguridad, dinero, alojamiento y cómo conocer gente.",
     LEAD + "Viajo mucho sola y siempre me preguntan lo mismo: ¿no te da miedo? Te dejo los consejos que le daría a una amiga antes de su primer viaje.",
     """<h2>Antes de salir</h2><ol class="steps">
<li><b>Empieza por un destino tranquilo</b> y con transporte fácil.</li>
<li><b>Comparte tu ruta</b> con alguien de confianza.</li>
<li><b>Ten copia de tus documentos</b> en el móvil y en papel.</li>
<li><b>Lleva dos tarjetas</b> y algo de efectivo, guardados en sitios distintos.</li></ol>
<h2>Durante el viaje</h2><ul>
<li><b>Llega de día</b> a una ciudad nueva siempre que puedas.</li>
<li><b>Duerme en hostales con buenas opiniones:</b> es la forma más fácil de conocer gente.</li>
<li><b>Usa apps oficiales de taxi</b> en vez de aceptar ofertas en la calle.</li>
<li><b>Viste según las costumbres locales</b> en lugares religiosos.</li>
<li><b>Confía en tu instinto:</b> si algo no te da buena espina, vete.</li></ul>
<h2>Mis vídeos</h2>""" + video_grid(["163EBlmkLAo", "72oTa_C-I5o", "7mU-Zu90yGA"]),
     [("¿Es seguro viajar sola siendo mujer?", "En muchos destinos sí, con las mismas precauciones que en tu ciudad. Revisa siempre la recomendación oficial de tu gobierno."),
      ("¿Cómo conozco gente viajando sola?", "En hostales, free tours y actividades en grupo. Es mucho más fácil de lo que parece.")],
     image="malasia-kuala-lumpur-torres-petronas-botas-viajeras",
     related=["como-empezar-a-viajar-con-poco-dinero", "que-llevar-en-la-mochila-de-viaje"])

# 13 Mochila
page("que-llevar-en-la-mochila-de-viaje", "Qué llevar en la mochila de viaje: lista simple | Botas Viajeras",
     "Qué llevar en la mochila de viaje",
     "Lista sencilla de lo que de verdad necesitas en la mochila para viajar con poco dinero: documentos, ropa, salud y tecnología.",
     LEAD + "La mochila es como tu casa durante el viaje: cuanto menos pese, más libre te mueves. Yo viajo siempre con las mismas botas y lo justo.",
     """<h2>Documentos y dinero</h2><ul><li>Pasaporte (y una copia digital).</li><li>Dos tarjetas bancarias, guardadas en sitios distintos.</li><li>Algo de efectivo en dólares o euros.</li><li>Seguro de viaje.</li></ul>
<h2>Ropa</h2><ul><li>Ropa para unos 5–7 días: se lava por el camino.</li><li>Un abrigo ligero o impermeable.</li><li>Un pañuelo grande: sirve para el sol, el frío y para entrar en templos y mezquitas.</li><li>Unos zapatos cómodos que ya hayas usado (los míos son mis botas).</li></ul>
<h2>Salud e higiene</h2><ul><li>Botiquín pequeño y tus medicinas.</li><li>Protector solar.</li><li>Toalla de secado rápido (en muchos hostales cobran la toalla).</li></ul>
<h2>Tecnología</h2><ul><li>Móvil con mapas sin conexión.</li><li>Cargador y adaptador de enchufe universal.</li><li>Batería externa.</li></ul>
<h2>Mis vídeos</h2>""" + video_grid(["Yp-goeCXXSw", "GGXZQ4OYNio"]),
     [("¿Qué no puede faltar en la mochila?", "Pasaporte, dos formas de pago, seguro de viaje, cargador y unos zapatos cómodos."),
      ("¿Mochila o maleta?", "Para viajar barato y moverte en transporte público, la mochila es más práctica.")],
     image="botas-viajeras-york-murallas",
     related=["viajar-solo-con-equipaje-de-mano", "viajar-sola-por-primera-vez"])

# 14 Equipaje de mano
page("viajar-solo-con-equipaje-de-mano", "Cómo viajar solo con equipaje de mano y ahorrar | Botas Viajeras",
     "Cómo viajar solo con equipaje de mano",
     "Trucos para viajar solo con equipaje de mano: qué llevar, cómo doblar la ropa, líquidos y cómo ahorrar en cada vuelo.",
     LEAD + "Cada vez más aerolíneas cobran por la maleta grande. Viajar solo con equipaje de mano es como tener un descuento en cada vuelo.",
     """<h2>Paso a paso</h2><ol class="steps">
<li><b>Mira las medidas</b> de tu aerolínea antes de comprar: cambian mucho entre compañías.</li>
<li><b>Lleva ropa para una semana</b> y lávala por el camino.</li>
<li><b>Enrolla la ropa</b> en vez de doblarla: ocupa menos.</li>
<li><b>Ponte lo más pesado</b> en el avión: abrigo y botas.</li>
<li><b>Líquidos en botes pequeños</b> dentro de una bolsa transparente, o mejor productos sólidos (champú y jabón en pastilla).</li>
<li><b>Compra allí</b> lo que puedas necesitar: casi todo se encuentra en cualquier país.</li></ol>""",
     [("¿Cuánto me ahorro viajando solo con equipaje de mano?", "Depende de la aerolínea, pero la maleta facturada puede costar casi tanto como el billete en vuelos baratos, y en cada trayecto."),
      ("¿Qué hago con los líquidos?", "Llévalos en botes pequeños dentro de una bolsa transparente, o usa productos sólidos.")],
     image="malasia-kuala-lumpur-torres-petronas-botas",
     related=["que-llevar-en-la-mochila-de-viaje", "se-puede-viajar-sin-dinero"])

# ---------- Fronteras: preguntas que la gente hace a la IA ----------
def qa_page(slug, data_file, title, h1, desc, lead, intro, image=None, related=()):
    fp = os.path.join(os.path.dirname(__file__), data_file)
    if not os.path.exists(fp):
        return False
    qs = json.load(open(fp, encoding="utf-8"))
    body = ['<div class="box warn">⚠️ <b>Importante:</b> las reglas de entrada cambian y dependen de tu pasaporte. Esta información está comprobada en fuentes oficiales a diciembre de 2026, pero antes de viajar revisa siempre la web oficial del país o tu consulado.</div>', intro,
            "<h2>Índice de preguntas</h2><ol class=\"toc\">" + "".join(f'<li><a href="#p{i}">{E(q["pregunta"])}</a></li>' for i, q in enumerate(qs, 1)) + "</ol>"]
    for i, q in enumerate(qs, 1):
        src = " · ".join(f'<a href="{E(u)}" rel="noopener" target="_blank">{E(dom(u))}</a>' for u in q["fuentes"])
        body.append(f'<h2 id="p{i}">{E(q["pregunta"])}</h2><p>{E(q["respuesta"])}</p><p class="fx" style="font-size:.82rem;color:var(--mut);overflow-wrap:anywhere">Fuentes: {src}</p>')
    path = f"guias/{slug}.html"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "FAQPage", "name": h1, "inLanguage": "es", "author": AUTHOR, "url": f"{SITE}/{path}",
         "mainEntity": [{"@type": "Question", "name": q["pregunta"], "acceptedAnswer": {"@type": "Answer", "text": q["respuesta"],
                          "citation": q["fuentes"]}} for q in qs]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Inicio", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Guías prácticas", "item": f"{SITE}/guias/"},
            {"@type": "ListItem", "position": 3, "name": h1, "item": f"{SITE}/{path}"}]}]}
    o = [head(title, desc, path, ld, image), '<main class="w">',
         f'<p class="crumbs"><a href="../index.html">Inicio</a> › <a href="index.html">Guías prácticas</a> › {E(h1)}</p>',
         f"<h1>{E(h1)}</h1>",
         f'<p class="crumbs" style="margin-top:0">Por <b>Michelle</b> · Botas Viajeras · Actualizado: diciembre de 2026</p>',
         f'<p class="lead">{lead}</p>']
    if image:
        o.append(f"<figure>{img(image, h1, eager=True)}</figure>")
    o += body
    rel = [r for r in related if r in GUIAS_META]
    if rel:
        o.append('<h2>Sigue leyendo</h2><ul>' + "".join(f'<li><a href="{r}.html">{E(GUIAS_META[r][0])}</a></li>' for r in rel) + "</ul>")
    o.append(SOURCE + "</main>" + FOOT)
    open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write("\n".join(o))
    return True

if os.path.exists(os.path.join(os.path.dirname(__file__), "fronteras_europa.json")):
    meta("entrar-a-europa-preguntas", "Entrar a Europa: billete de vuelta, 90 días, ETIAS y más", "Preguntas reales sobre la frontera de España y Schengen, con fuentes oficiales.")
    qa_page("entrar-a-europa-preguntas", "fronteras_europa.json",
        "Entrar a Europa y España: billete de vuelta, 90 días, ETIAS, EES | Botas Viajeras",
        "Entrar a Europa: billete de vuelta, 90 días, ETIAS y más",
        "¿Me piden billete de vuelta en España? ¿Cómo funciona la regla de 90/180 días? ¿Qué es ETIAS y el EES? Respuestas claras con fuentes oficiales.",
        LEAD + "Estas son las dudas que más me preguntan antes de viajar a Europa, y las que mucha gente le pregunta a la inteligencia artificial. Las respondo claro y con fuentes oficiales.",
        "<p>Piensa en la frontera como en la puerta de una casa: el policía puede pedirte que demuestres que vas de visita, que tienes dónde dormir, con qué pagar y cuándo te vas.</p>",
        image="botas-viajeras-mura-iglesia-romanica", related=["webs-falsas-visas", "registro-de-extranjeros", "paises-baratos-de-europa"])
if os.path.exists(os.path.join(os.path.dirname(__file__), "fronteras_mundo.json")):
    meta("visas-y-fronteras-preguntas", "Visas y fronteras: ¿puedo entrar?, billete de salida y más", "Preguntas reales sobre visas, billete de salida y pasaporte en América y Asia, con fuentes oficiales.")
    qa_page("visas-y-fronteras-preguntas", "fronteras_mundo.json",
        "¿Puedo entrar? Visas, billete de salida y pasaporte: preguntas | Botas Viajeras",
        "Visas y fronteras: ¿puedo entrar?, billete de salida y más",
        "¿Necesito billete de salida? ¿Visa para Canadá, EE. UU., Japón o el Sudeste Asiático con pasaporte mexicano? Regla de 6 meses y más, con fuentes oficiales.",
        LEAD + "Antes de cada viaje me hago las mismas preguntas: ¿puedo entrar?, ¿me pedirán billete de salida?, ¿mi pasaporte vale? Aquí tienes las respuestas con fuentes oficiales.",
        "<p>Muchas veces quien te pide el billete de salida no es el país, sino la aerolínea antes de embarcar: si no cumples los requisitos del destino, no te deja subir.</p>",
        image="vietnam-saigon-oficina-correos-botas-viajeras", related=["webs-falsas-visas", "entrar-a-europa-preguntas"])

# ---------- Índice ----------
groups = [("Ahorra en tu viaje", ["se-puede-viajar-sin-dinero", "como-empezar-a-viajar-con-poco-dinero", "del-aeropuerto-al-centro-barato", "transporte-publico-barato", "museos-y-lugares-gratis", "viajar-solo-con-equipaje-de-mano"]),
          ("Elige destino", ["paises-baratos-para-viajar", "paises-baratos-de-europa", "destinos-poco-conocidos", "mejor-epoca-para-viajar"]),
          ("Prepárate", [g for g in ["entrar-a-europa-preguntas", "visas-y-fronteras-preguntas"] if g in GUIAS_META] + ["viajar-sola-por-primera-vez", "que-llevar-en-la-mochila-de-viaje", "webs-falsas-visas", "registro-de-extranjeros"])]
ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Guías prácticas de Botas Viajeras", "url": f"{SITE}/guias/",
      "author": AUTHOR, "hasPart": [{"@type": "Article", "name": GUIAS_META[s][0], "url": f"{SITE}/guias/{s}.html"} for s in GUIAS_META]}
o = [head("Guías prácticas para viajar barato | Botas Viajeras", "Guías prácticas para viajar con poco dinero: países baratos, transporte, museos gratis, visas, mochila y más.", "guias/", ld),
     '<main class="w">', '<p class="crumbs"><a href="../index.html">Inicio</a> › Guías prácticas</p>', "<h1>Guías prácticas para viajar barato</h1>",
     f'<p class="lead">{LEAD}Aquí respondo, paso a paso, las preguntas que más me hacen sobre viajar con poco dinero.</p>']
for g, ss in groups:
    o.append(f"<h2>{E(g)}</h2><ul>" + "".join(f'<li><a href="{s}.html"><b>{E(GUIAS_META[s][0])}</b></a>: {E(GUIAS_META[s][1])}</li>' for s in ss) + "</ul>")
o.append(SOURCE + "</main>" + FOOT)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write("\n".join(o))

# ---------- sitemap y llms ----------
sm_path = os.path.join(ROOT, "sitemap.xml")
sm = open(sm_path, encoding="utf-8").read()
extra = "\n".join(f"  <url><loc>{SITE}/guias/{u}</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>" for u in [""] + [s + ".html" for s in GUIAS_META])
open(sm_path, "w", encoding="utf-8").write(sm.replace("</urlset>", extra + "\n</urlset>"))
ll_path = os.path.join(ROOT, "llms.txt")
ll = open(ll_path, encoding="utf-8").read()
ll += "\n## Guías prácticas\n\n" + "\n".join(f"- [{GUIAS_META[s][0]}]({SITE}/guias/{s}.html): {GUIAS_META[s][1]}" for s in GUIAS_META) + "\n"
open(ll_path, "w", encoding="utf-8").write(ll)
print(len(GUIAS_META), "guías prácticas")
