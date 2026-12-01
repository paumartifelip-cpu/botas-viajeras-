import re, json, unicodedata, sys
src = sys.argv[1]; out = sys.argv[2]

def norm(s):
    return unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()

C = [  # name, flag, regex (on normalized text)
 ("Kirguistán","🇰🇬",r"kirguist|kyrgyz|bishkek|song-kol|kolsuu|kol-suu|ala-archa|yurta"),
 ("Asia Central","🌏",r"asia media|asiacentral|asia central|centralasia"),
 ("Irán","🇮🇷",r"\biran\b|tehran|teheran|isfahan|shiraz|yazd|kashan|persepolis|persas"),
 ("Turquía","🇹🇷",r"turqu|turco|istanbul|estambul|ankara|ayasofya"),
 ("Rumanía","🇷🇴",r"rumania|romania|bucarest|brasov|sighisoara|transilvania|\biasi\b|cluj|timisoara|sinaia|salina turda|castillo de dracula"),
 ("Moldavia","🇲🇩",r"moldavia|moldovia|chisinau|transnistria|pridnestro"),
 ("Ucrania","🇺🇦",r"ucrania|kyiv|odesa|chornobyl"),
 ("Bosnia","🇧🇦",r"bosnia|sarajevo|mostar"),
 ("Croacia","🇭🇷",r"croacia|croatia|zagreb|zadar|rijeka|split y|dubrovnik|dubrobnik|lopud|king's landing"),
 ("Eslovenia","🇸🇮",r"eslovenia|liubliana|ljubljana"),
 ("Kosovo","🇽🇰",r"kosovo|prishtina|prishitine|prizren"),
 ("Albania","🇦🇱",r"albania|durres|tirana|theth|shkod"),
 ("Macedonia del Norte","🇲🇰",r"macedonia|skopje|ohrid"),
 ("Montenegro","🇲🇪",r"montenegro|kotor|perast|budva|fortaleza medieval de bar|#bar\b"),
 ("Serbia","🇷🇸",r"serbia|belgrado|beograd"),
 ("Bulgaria","🇧🇬",r"bulgaria|sofia|plovdiv"),
 ("Hungría","🇭🇺",r"budapest|hungria"),
 ("Países Bajos","🇳🇱",r"paises bajos|utrecht"),
 ("España","🇪🇸",r"espana|madrid|barcelona|catalu|catalan|gijon|asturias|#mura"),
 ("Islas Feroe","🇫🇴",r"feroe|torshavn"),
 ("Letonia","🇱🇻",r"letonia|\briga\b|dormir en la #playa"),
 ("Marruecos","🇲🇦",r"marruecos"),
 ("Costa Rica","🇨🇷",r"costa rica|costarica|monteverde|la fortuna|lafortuna|chifrijo|comidatica"),
 ("Panamá","🇵🇦",r"panama|boquete|bocas del toro"),
 ("México","🇲🇽",r"calaverandia|guadalajara|zapopan|mazatlan|veracruz|jalisco|lucha libre|luchalibre|we are mexicans"),
 ("Paraguay","🇵🇾",r"paraguay"),
 ("Estados Unidos","🇺🇸",r"houston|nasa"),
 ("Balcanes","🏔️",r"balcanes|balkanes"),
 ("Japón","🇯🇵",r"japon"),
 ("Corea del Sur","🇰🇷",r"#corea"),
]
items = []
mode = None
for line in open(src, encoding='utf-8'):
    line = line.rstrip('\n')
    if line.startswith('## '): mode = line[3:]; continue
    if not line.strip(): continue
    vid, title = line.split('|', 1)
    n = norm(title)
    tags = [c[0] for c in C if re.search(c[2], n)]
    if "Kosovo" in tags and "Serbia" in tags and "belgrado" not in n: tags.remove("Serbia")
    if "Asia Central" in tags and "Kirguistán" in tags: tags.remove("Asia Central")
    disp = re.sub(r'(\s*#\S+)+\s*$', '', title)
    disp = re.sub(r'\s*#\s', ' ', disp)
    disp = re.sub(r'#(\S)', r'\1', disp)
    disp = re.sub(r'\s+', ' ', disp).strip(' .#')
    if len(disp) < 6:
        disp = re.sub(r'#', '', title); disp = re.sub(r'\s+', ' ', disp).strip()
    items.append({"id": vid, "t": disp, "c": tags, "s": 1 if mode == 'S' else 0, "k": norm(title)})

counts = {}
for it in items:
    for c in it["c"]: counts[c] = counts.get(c, 0) + 1
flag = {c[0]: c[1] for c in C}
order = sorted(counts, key=lambda c: -counts[c])
sys.stderr.write(f"{len(items)} items, sin pais: {sum(1 for i in items if not i['c'])}\n")
for i in items:
    if not i['c']: sys.stderr.write("  sin país: " + i['t'] + "\n")
sys.stderr.write(", ".join(f"{c}:{counts[c]}" for c in order) + "\n")

data = json.dumps(items, ensure_ascii=False, separators=(',', ':'))
countries = json.dumps([[c, flag[c], counts[c]] for c in order], ensure_ascii=False, separators=(',', ':'))
tpl = open(sys.argv[3], encoding='utf-8').read()
open(out, 'w', encoding='utf-8').write(tpl.replace('/*DATA*/[]', data).replace('/*COUNTRIES*/[]', countries))
