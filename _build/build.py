#!/usr/bin/env python3
"""strikkeopskrifter.dk v2 – lille, redaktionelt site (ca. 55 sider).
Erstatter pages.py. Kør efter feeds.py:  python3 _build/build.py
Sletter og genskaber alle genererede mapper, så gamle sider ikke bliver liggende i repoet."""
import json, os, re, html, shutil, hashlib, datetime, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content as C
BASE = "https://strikkeopskrifter.dk"
BREVO = "https://9b9ec015.sibforms.com/serve/MUIFAORQaHiwpckMv0mbdg89ygAXicN7FGmQajpiynr9Pcz29_-CNqTx2424QpAOieROfC3J4llDasqvFQR722BgB-zdGUmzJ6RBEpBdUzaMeNvUSZuZMdsxGVtP7NBLb_NF8u9Hdgkp6um8Bs08Sy-cLLvRHfpZzyHzaW7johT8b0OuC_Nhhy8aQHbPR-MktYc4WwBeZ28IEI3Bfg=="
e = lambda s: html.escape(str(s or ""), quote=True)
kr = lambda x: f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
def load(name, default):
    try: return json.load(open(f"{ROOT}/data/{name}", encoding="utf-8"))
    except Exception: return default

GARN = {g["slug"]: g for g in load("garn.json", {"garn": []})["garn"]}
PRIS = {k: v for k, v in load("priser.json", {}).items() if v.get("shops")}
OPS  = [o for o in load("opskrifter.json", []) if o.get("image") and o.get("stock") != "out_of_stock"]
for o in OPS: o["name"] = re.sub(r"\s+(by DROPS Design|af [A-ZÆØÅ][\w .&-]+?)?\s*[-–]\s*.*(Strikkeopskrift|Opskrift).*$", "", o["name"], flags=re.I).strip() or o["name"]
N = lambda n: f"{n:,}".replace(",", ".")
OPG  = load("opskrift-garn.json", {"opskrifter": []})["opskrifter"]
LASTMOD = load("lastmod.json", {})
try: gen = datetime.datetime.fromisoformat(load("feed-status.json", {})["generated"])
except Exception: gen = datetime.datetime.now(datetime.timezone.utc)
gen += datetime.timedelta(hours=1)
MND = "januar februar marts april maj juni juli august september oktober november december".split()
UPDATED = f"{gen.day}. {MND[gen.month-1]} {gen.year}"; TODAY = gen.strftime("%Y-%m-%d")
CSS = open(f"{ROOT}/assets/style.css", encoding="utf-8").read()
JSV = hashlib.md5(open(f"{ROOT}/assets/site.js", "rb").read()).hexdigest()[:8]

# ---------- ryd gamle genererede sider ----------
for d in ("opskrifter", "garn", "garnalternativer", "guides", "gratis", "om", "designere", "garnomregner"):
    shutil.rmtree(f"{ROOT}/{d}", ignore_errors=True)

# ---------- skal ----------
NAV = [("/opskrifter/", "Opskrifter"), ("/gratis/", "Gratis"), ("/garnalternativer/", "Garnalternativer"), ("/garn/", "Garnpriser"), ("/garnomregner/", "Garnomregner"), ("/guides/", "Guides")]
def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>"
def crumbs(items):
    h = " / ".join(f'<a href="{u}">{e(n)}</a>' if u else e(n) for n, u in items)
    j = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i+1, "name": n, **({"item": BASE+u} if u else {})} for i, (n, u) in enumerate(items)]}
    return f'<nav class="crumbs" aria-label="Brødkrumme">{h}</nav>', ld(j)
def faq(items, title="Ofte stillede spørgsmål"):
    if not items: return "", ""
    h = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in items)
    j = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}
    return f'<section class="sec"><h2>{e(title)}</h2><div class="faq">{h}</div></section>', ld(j)
EMIL = C.AUTHORS["emil"]
BY = f'<p class="by"><img src="{EMIL["photo"]}" alt="" width="40" height="40" loading="lazy"><span>Redigeret af <a href="/om/">{e(EMIL["name"])}</a> · Priser opdateret {UPDATED} · <a href="/om/#provision">Sådan tjener vi penge</a></span></p>'
FOOT = f'''<footer class="foot"><div class="wrap"><div class="g">
<div><b>strikkeopskrifter.dk</b><p>Strikkeopskrifter samlet ét sted – med garnet regnet ud og prisen sammenlignet hos danske garnbutikker.</p>
<form class="nl" action="{BREVO}?isAjax=1" method="post"><input type="email" name="EMAIL" placeholder="din@mail.dk" aria-label="E-mail" required autocomplete="email"><input type="text" name="email_address_check" value="" class="hp" tabindex="-1" autocomplete="off"><input type="hidden" name="locale" value="da"><button class="btn" type="submit">Tilmeld</button></form><p class="small" style="margin-top:8px">Én mail om ugen med garn på tilbud.</p></div>
<div><b>Opskrifter</b><a href="/opskrifter/dame/">Til damer</a><a href="/opskrifter/boern/">Til børn</a><a href="/opskrifter/baby/">Til baby</a><a href="/opskrifter/herre/">Til herrer</a><a href="/opskrifter/begynder/">For begyndere</a><a href="/gratis/">Gratis strikkeopskrifter</a><a href="/garn/drops/">DROPS-opskrifter</a></div>
<div><b>Garn</b><a href="/garnalternativer/">Garnalternativer</a><a href="/garn/">Garnpriser</a><a href="/garnomregner/">Garnomregner</a><a href="/guides/hvor-mange-noegler/">Hvor mange nøgler?</a><a href="/guides/vaelg-alternativt-garn/">Vælg alternativt garn</a></div>
<div><b>Om</b><a href="/om/">Om siden</a><a href="/om/#provision">Provision og uafhængighed</a><a href="/om/#rettelser">Rettelser</a><a href="/om/#kontakt">Kontakt</a></div>
</div><p class="legal">© strikkeopskrifter.dk · Opskrifterne tilhører designerne. Vi linker til butikkerne og får provision ved køb – det ændrer ikke din pris.</p></div></footer>'''
PAGES = []
def page(path, title, meta, body, lds=(), cur="", og=None, extra=""):
    nav = "".join(f'<li><a href="{u}"{" aria-current=page" if u == cur else ""}>{n}</a></li>' for u, n in NAV)
    h = f'''<!DOCTYPE html><html lang="da"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(meta)}"><link rel="canonical" href="{BASE}{path}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(meta)}"><meta property="og:url" content="{BASE}{path}"><meta property="og:type" content="website"><meta property="og:image" content="{BASE}{og or '/assets/img/hero-800.jpg'}">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml"><style>{CSS}</style>{"".join(lds)}</head><body>
<header class="top"><div class="wrap"><a class="brand" href="/">strikke<i>opskrifter</i>.dk</a><button class="menu-btn" aria-expanded="false" aria-controls="nav">Menu</button><ul class="nav" id="nav">{nav}</ul></div></header>
<main class="wrap">{body}{BY}</main>{FOOT}<script src="/assets/site.js?v={JSV}" defer></script>{extra}</body></html>'''
    d = f"{ROOT}/{path.strip('/')}" if path != "/" else ROOT
    os.makedirs(d, exist_ok=True); open(f"{d}/index.html", "w", encoding="utf-8").write(h)
    core = re.sub(r"\d{1,3}(?:\.\d{3})*,\d{2} kr\.?|Priser opdateret [^<·]+|\?v=\w+", "", h)
    hh = hashlib.md5(core.encode()).hexdigest()[:12]
    if LASTMOD.get(path, {}).get("h") != hh: LASTMOD[path] = {"h": hh, "d": TODAY}
    PAGES.append(path)

# ---------- opskriftskort ----------
def img(u):
    k = hashlib.md5(u.encode()).hexdigest()[:16]
    return f"/assets/img/cache/{k}.webp" if os.path.exists(f"{ROOT}/assets/img/cache/{k}.webp") else u
def label(o):
    if o.get("kind") == "pakke": return f"Garnpakke {kr(o['price'])} kr."
    if o.get("kind") == "kit": return f"Kit fra {kr(o['price'])} kr."
    return f"Opskrift {kr(o['price'])} kr."
def card(o):
    sub = e(o.get("designer", "")) + (f" · {e(o['sizes'])}" if o.get("sizes") else "")
    return f'<a class="card" href="{e(o["url"])}" rel="sponsored nofollow noopener" target="_blank"><div class="ph" role="img" aria-label="{e(o["name"])}" style="background-image:url(\'{e(img(o["image"]))}\')">{"<i class=tag>Gratis opskrift</i>" if o.get("free") else ""}</div><b>{e(o["name"])}</b><span>{sub}</span><em>{label(o)} hos {e(o.get("shop_name", ""))}</em></a>'
def match(o, p):
    return all([not p.get("type") or o.get("type") == p["type"], not p.get("target") or o.get("target") == p["target"],
                not p.get("designer") or o.get("designer") == p["designer"], not p.get("free") or o.get("free"),
                not p.get("level") or o.get("level") == p["level"], not p.get("needle") or p["needle"] in (o.get("needles") or [])])
def mix(items):
    """Spred designere, så listen ikke er 30 ens kort i træk."""
    by = {}
    for o in items: by.setdefault(o.get("designer", ""), []).append(o)
    out, qs = [], sorted(by.values(), key=len, reverse=True)
    while qs:
        for q in qs: out.append(q.pop(0))
        qs = [q for q in qs if q]
    return out
SSR = 36
def grid(preset, items):
    more = f'<div class="more"><p class="count">Viser {min(SSR, len(items))} af {len(items)} opskrifter</p><button class="btn ghost" data-more=\'{e(json.dumps(preset, ensure_ascii=False))}\'>Vis flere</button></div>' if len(items) > SSR else ""
    return f'<div class="grid" id="grid">{"".join(card(o) for o in items[:SSR])}</div>{more}<p class="note">Kortene linker til butikken, der sælger opskriften eller garnpakken. Gratis opskrifter fra DROPS Design ligger på garnstudio.com – garnpakken køber du i butikken.</p>'

AUD = [("dame", "Til damer"), ("boern", "Til børn"), ("baby", "Til baby"), ("herre", "Til herrer"), ("begynder", "Begyndere")]
def chips(cur=""):
    xs = [(f"/opskrifter/{s}/", n) for s, n in AUD] + [("/gratis/", "Gratis")] + [(f"/opskrifter/{t['slug']}/", t["h1"].replace("Strikkeopskrifter til ", "").split(" – ")[0].replace("Julestrik", "julestrik").capitalize()) for t in C.TYPES] + [(f"/opskrifter/pind-{n['n']}/", f"Pind {n['n']}") for n in C.NEEDLES]
    return '<ul class="chips">' + "".join(f'<li><a href="{u}"{" aria-current=page" if u == cur else ""}>{e(n)}</a></li>' for u, n in xs) + "</ul>"
def cat_page(c, path, parent=("Opskrifter", "/opskrifter/")):
    items = mix([o for o in OPS if match(o, c["preset"])])
    cr, crl = crumbs([("Forside", "/"), parent, (c["h1"], None)] if parent else [("Forside", "/"), (c["h1"], None)])
    intro = "".join(f"<p>{e(p)}</p>" for p in c["intro"])
    secs = "".join(f"<h2>{e(h)}</h2><p>{e(t)}</p>" for h, t in c.get("sections", []))
    fq, fql = faq(c.get("faq"))
    pk = sorted(o["price"] for o in items if o.get("kind") == "pakke")
    fact = f'<p class="count">{len(items)} opskrifter' + (f" · garnpakker fra {kr(pk[0])} kr." if pk else "") + "</p>"
    body = f'''{cr}<header class="head"><h1>{e(c["h1"])}</h1><div class="prose" style="margin-top:14px">{intro}</div></header>
{chips(path)}<section class="sec" style="margin-top:28px">{fact}{grid(c["preset"], items)}</section>
<section class="sec prose">{secs}</section>{fq}'''
    page(path, c["title"], c["meta"], body, [crl, fql], "/gratis/" if path == "/gratis/" else "/opskrifter/")

for c in C.CATEGORIES: cat_page(c, f"/{c['path']}/")
for t in C.TYPES: cat_page(dict(t, preset={"type": t["type"]}), f"/opskrifter/{t['slug']}/")
for n in C.NEEDLES: cat_page(dict(n, preset={"needle": n["n"]}), f"/opskrifter/pind-{n['n']}/")
cat_page(C.GRATIS, "/gratis/", None)
cat_page(C.DROPS, "/garn/drops/", ("Gratis strikkeopskrifter", "/gratis/"))

# /opskrifter/ – oversigt
def tile(u, im, n): return f'<a class="tile" href="{u}"><img src="/assets/img/{im}-320.webp" srcset="/assets/img/{im}-320.webp 320w, /assets/img/{im}-640.webp 640w" sizes="(max-width:900px) 30vw, 170px" alt="" width="320" height="320" loading="lazy"><b>{n}</b></a>'
TILES = "".join(tile(f"/opskrifter/{s}/", f"kat/{s}", n) for s, n in AUD) + tile("/gratis/", "kat/gratis", "Gratis")
cr, crl = crumbs([("Forside", "/"), ("Opskrifter", None)])
tl = "".join(f'<a class="box" href="/opskrifter/{t["slug"]}/"><h3>{e(t["h1"].replace("Strikkeopskrifter til ", "").split(" – ")[0].capitalize())}</h3><p>{sum(1 for o in OPS if o.get("type") == t["type"])} opskrifter</p></a>' for t in C.TYPES)
nl = "".join(f'<a class="box" href="/opskrifter/pind-{n["n"]}/"><h3>Pind {n["n"]}</h3><p>{e(n["title"].split(" – ")[-1].capitalize())}</p></a>' for n in C.NEEDLES)
page("/opskrifter/", "Alle strikkeopskrifter – find efter hvem, type og pindestørrelse", f"Oversigt over alle {len(OPS)} strikkeopskrifter på siden: til dame, børn, baby og herre, efter type (sweater, cardigan, hue, sokker) og efter pindestørrelse.",
     f'{cr}<header class="head"><h1>Alle strikkeopskrifter</h1><p class="lead">{N(len(OPS))} opskrifter fra DROPS Design, Önling, PetiteKnit, Hanne Falkenberg og flere – sorteret, så du kan finde dem. Vælg hvem du strikker til, hvad du vil strikke, eller hvilken pind du har liggende.</p></header><section class="sec" style="margin-top:8px"><h2>Hvem strikker du til?</h2><div class="tiles">{TILES}</div></section><section class="sec"><h2>Hvad vil du strikke?</h2><div class="cols">{tl}</div></section><section class="sec"><h2>Efter pindestørrelse</h2><div class="cols">{nl}</div></section>', [crl], "/opskrifter/")

# ---------- garnpriser (én side i stedet for 39) ----------
def fam(f):
    f = f.lower(); an = bool(re.search(r"\buld\b|lammeuld|merino|alpaka|angora|kashmir|yak", f))
    if re.search(r"mohair|silke", f) and not an: return "mohair"
    if re.search(r"bomuld|hør\b|viskose|bambus|tencel|polyester|akryl", f) and not an: return "plant"
    return "animal"
def shops(slug): return sorted([s for s in PRIS.get(slug, {}).get("shops", {}).values() if s.get("price")], key=lambda s: s["price"])
def chipsp(slug): return "".join(f'<a class="price{" best" if i == 0 else ""}" href="{e(s["url"])}" rel="sponsored nofollow noopener" target="_blank">{e(s["shop"])} {kr(s["price"])}</a>' for i, s in enumerate(shops(slug)))
rows, brands = "", {}
for slug in PRIS:
    if GARN.get(slug): brands.setdefault(GARN[slug]["brand"], []).append(slug)
for b, sl in sorted(brands.items(), key=lambda x: -len(x[1])):
    rows += f'<tr><th colspan="4" style="background:var(--soft)">{e(b)}</th></tr>' + "".join(
        f'<tr id="{s}"><th>{e(GARN[s]["name"])}<small>{e(GARN[s]["fiber"])}</small></th><td>{GARN[s]["meters"]} m / {GARN[s]["grams"]} g</td><td>{GARN[s]["gauge"]} m<small>pind {e(GARN[s]["needle"])}</small></td><td>{chipsp(s)}</td></tr>' for s in sorted(sl, key=lambda s: GARN[s]["name"]))
nshops = len({s["shop"] for g in PRIS.values() for s in g["shops"].values()})
gf = [("Hvor kommer priserne fra?", "Fra butikkernes egne produktfeeds, som vi henter hver nat. Prisen er pr. nøgle i den billigste farve, der er på lager. Fragt er ikke medregnet."),
      ("Hvorfor er samme garn billigere i én butik?", "Butikkerne kører skiftende kampagner, og nogle har faste lavpriser på DROPS-garn. Forskellen er ofte 5–10 kr. pr. nøgle – på en sweater med 10 nøgler bliver det til 50–100 kr."),
      ("Er I uafhængige af butikkerne?", "Vi får provision, når du køber via et link, men alle butikker vises efter pris – billigst først – og ingen kan betale for en bedre placering.")]
fq, fql = faq(gf); cr, crl = crumbs([("Forside", "/"), ("Garnpriser", None)])
page("/garn/", f"Garnpriser – sammenlign prisen på {len(PRIS)} garner hos danske butikker", f"Dagens pris pr. nøgle på {len(PRIS)} populære garner – DROPS, Önling og flere – hos {nshops} danske garnbutikker. Med løbelængde, strikkefasthed og pindestørrelse.",
     f'{cr}<header class="head"><h1>Garnpriser</h1><p class="lead">Pris pr. nøgle på {len(PRIS)} garner hos {nshops} danske butikker, billigst først. Tabellen viser også løbelængde og strikkefasthed, så du kan sammenligne garner, der kan erstatte hinanden.</p></header><div class="tbl-wrap"><table><thead><tr><th>Garn</th><th>Løbelængde</th><th>Fasthed (10 cm)</th><th>Pris pr. nøgle</th></tr></thead><tbody>{rows}</tbody></table></div><p class="note">Priser opdateret {UPDATED}. Skal du bruge et andet garn end opskriftens, så regn om i meter med <a href="/garnomregner/">garnomregneren</a> eller se <a href="/garnalternativer/">garnalternativer</a>.</p>{fq}', [crl, fql], "/garn/")

# ---------- garnalternativer ----------
def author_ld(): return {"@type": "Person", "name": EMIL["name"], "url": BASE + "/om/", "sameAs": [EMIL["linkedin"]]}
def art_ld(title, meta, path): return ld({"@context": "https://schema.org", "@type": "Article", "headline": title, "description": meta, "author": author_ld(), "publisher": {"@type": "Organization", "name": "strikkeopskrifter.dk", "url": BASE}, "mainEntityOfPage": BASE + path, "dateModified": LASTMOD.get(path, {}).get("d", TODAY)})
SOCK = {"drops-fabel", "onling-no-18"}
def cands(fiberfam, per100, gauge=None, ptype="", prefer=None, n=5):
    out = []
    for s, g in GARN.items():
        if g.get("ref") or s not in PRIS or not shops(s) or (s in SOCK and ptype != "sokker"): continue
        if gauge is not None and abs(g["gauge"] - gauge) > 1: continue
        if per100 and abs(g["meters"]*100/g["grams"] - per100)/per100 > .25: continue
        out.append(s)
    rx = re.compile(prefer, re.I) if prefer else None
    out.sort(key=lambda s: (fam(GARN[s]["fiber"]) != fiberfam, not (rx and rx.search(GARN[s]["name"] + " " + GARN[s]["fiber"])), shops(s)[0]["price"]))
    return out[:n]
REFS = [g for g in GARN.values() if g.get("ref")]
def alt_yarn(g):
    path = f"/garnalternativer/{g['slug']}-alternativ/"; name = g["name"]; cs = cands(fam(g["fiber"]), None, g["gauge"], n=6); M = 1300
    def row(s):
        a = GARN[s]; p = shops(s)[0]["price"]; b = -(-M // a["meters"])
        return f'<tr><th><a href="/garn/#{s}">{e(a["name"])}</a><small>{e(a["fiber"])}</small></th><td>{a["meters"]} m / {a["grams"]} g</td><td>{a["gauge"]} m<small>pind {e(a["needle"])}</small></td><td>{chipsp(s)}</td><td>{b} nøgler<small>ca. {kr(b*p)} kr.</small></td></tr>'
    title = f"Alternativ til {name} – garner i samme strikkefasthed med pris"
    meta = f"Alternativ til {name} ({g['fiber']}, {g['meters']} m/{g['grams']} g, {g['gauge']} masker): garner i samme strikkefasthed, dagens pris pr. nøgle og omregning i meter."
    fqi = [(f"Hvad er det bedste alternativ til {name}?", (f"Tættest på i fiber og fasthed er {GARN[cs[0]]['name']}, som koster fra {kr(shops(cs[0])[0]['price'])} kr. pr. nøgle. Strik altid en prøve, før du køber til hele projektet." if cs else "Vi har endnu ingen prissatte garner i samme fasthed.")),
           ("Hvor mange nøgler skal jeg bruge af alternativet?", f"Gang opskriftens antal nøgler {name} med {g['meters']} m og del med alternativets løbelængde. 10 nøgler {name} er {10*g['meters']} m – i et garn med 175 m pr. nøgle bliver det {-(-10*g['meters']//175)} nøgler."),
           ("Bliver resultatet det samme?", "Størrelsen bliver den samme, hvis du rammer strikkefastheden. Fald, varme og overflade følger fiberen, så vælg et alternativ i samme fibertype, hvis udtrykket skal ligne.")]
    fq, fql = faq(fqi, f"Spørgsmål om alternativer til {name}"); cr, crl = crumbs([("Forside", "/"), ("Garnalternativer", "/garnalternativer/"), (name, None)])
    own = f'<p>Vil du hellere strikke i originalgarnet? <a href="/garn/#{g["slug"]}">Se prisen på {e(name)}</a>.</p>' if g["slug"] in PRIS else ""
    body = f'''{cr}<header class="head"><span class="kicker">Garnalternativ</span><h1>Alternativ til {e(name)}</h1><p class="lead">{e(g.get("about", ""))}</p>
<ul class="specs"><li><b>{g["meters"]} m</b>pr. {g["grams"]} g</li><li><b>{g["gauge"]} masker</b>på 10 cm</li><li><b>Pind {e(g["needle"])}</b>anbefalet</li><li><b>{e(g["fiber"].split(",")[0])}</b>fiber</li></ul></header>
<section class="prose"><p>Det afgørende er strikkefastheden: {e(name)} strikkes til <b>{g["gauge"]} masker på 10 cm</b>. Garnerne herunder rammer {g["gauge"]}±1 masker og kan bruges i de samme opskrifter – samme fibertype står øverst, derefter efter pris. Mængden skal regnes om i meter, fordi løbelængden er forskellig.</p>{own}</section>
<section class="sec" style="margin-top:24px"><h2>Garner i samme strikkefasthed</h2><div class="tbl-wrap"><table><thead><tr><th>Garn</th><th>Løbelængde</th><th>Fasthed</th><th>Pris pr. nøgle</th><th>Sweater str. M</th></tr></thead><tbody>{"".join(row(s) for s in cs)}</tbody></table></div><p class="note">"Sweater str. M" er regnet ud fra ca. {M} m garn. Priser opdateret {UPDATED}.</p></section>
<section class="sec prose"><h2>Sådan regner du om fra {e(name)}</h2><ol class="steps"><li>Find antal nøgler i din størrelse i opskriften, og gang med {g["meters"]} m. Det er det samlede antal meter.</li><li>Del med alternativets løbelængde pr. nøgle, og rund op – eller brug <a href="/garnomregner/">garnomregneren</a>.</li><li>Køb ét nøgle ekstra. Farvepartier varierer, og uåbnede nøgler kan som regel returneres.</li><li>Strik en prøve på 12 × 12 cm, vask den, og mål de midterste 10 cm. Passer det ikke, så skift pind.</li></ol></section>{fq}'''
    page(path, title, meta, body, [crl, fql, art_ld(title, meta, path)], "/garnalternativer/")
def alt_pattern(o):
    path = f"/garnalternativer/{o['slug']}-garnalternativer/"; name = o["name"]; blocks = ""
    for y in o["yarns"]:
        cs = cands(y.get("family", "animal"), y["meters"]*100/y["grams_per_ball"], None, o.get("type", ""), y.get("prefer"), 4)
        hd = "".join(f'<th><a href="/garn/#{s}">{e(GARN[s]["name"])}</a><small>{GARN[s]["meters"]} m · {kr(shops(s)[0]["price"])} kr.</small></th>' for s in cs); rws = ""
        for i, sz in enumerate(o["sizes"]):
            gr = y["grams"][min(i, len(y["grams"])-1)]; m = gr/y["grams_per_ball"]*y["meters"]
            rws += f"<tr><th>{e(sz)}</th><td>{gr} g<small>ca. {m:.0f} m</small></td>" + "".join(f'<td>{-(-m//GARN[s]["meters"]):.0f} nøgler<small>{kr(-(-m//GARN[s]["meters"])*shops(s)[0]["price"])} kr.</small></td>' for s in cs) + "</tr>"
        blocks += f'<h3 style="margin-top:28px">{"Hovedgarn" if y["role"] == "hoved" else "Følgetråd"}: {e(y["name"])}</h3><p class="mut small">{e(y.get("note", ""))}</p><div class="tbl-wrap"><table><thead><tr><th>Str.</th><th>Opskriftens forbrug</th>{hd}</tr></thead><tbody>{rws}</tbody></table></div>'
    title = f"Garn til {name} – forbrug pr. størrelse og billigere alternativer"
    meta = f"Hvilket garn og hvor meget til {name} af {o['designer']}: designerens garnforbrug pr. størrelse, alternativer i samme fibertype og dagens pris."
    fqi = [(f"Hvilket garn bruges til {name}?", f"Opskriften er skrevet til {' og '.join(y['name'].split(' –')[0] for y in o['yarns'])}. Strikkefasthed: {o['gauge_note']}."),
           (f"Hvor meget garn skal jeg bruge til {name}?", " ".join(f"{y['name'].split(',')[0]}: {y['grams'][0]}–{y['grams'][-1]} g afhængigt af størrelse." if len(y["grams"]) > 1 else f"{y['name'].split(',')[0]}: {y['grams'][0]} g." for y in o["yarns"])),
           (f"Hvor finder jeg opskriften til {name}?", f"Opskriften er gratis hos {o['designer']}." if o.get("free") else f"Opskriften købes som PDF hos {o['designer']} eller hos forhandlere.")]
    fq, fql = faq(fqi, f"Spørgsmål om garn til {name}"); cr, crl = crumbs([("Forside", "/"), ("Garnalternativer", "/garnalternativer/"), (name, None)])
    body = f'''{cr}<header class="head"><span class="kicker">Garn til opskriften · {e(o["designer"])}</span><h1>Garn til {e(name)}</h1><p class="lead">{e(o["about"])}</p>
<ul class="specs"><li><b>Fasthed</b>{e(o["gauge_note"])}</li><li><b>Pind {e(o["needle"])}</b>vejledende</li><li><b>{len(o["sizes"])} størrelse{"r" if len(o["sizes"]) > 1 else ""}</b>{e(o["sizes"][0])}{("–" + e(o["sizes"][-1])) if len(o["sizes"]) > 1 else ""}</li></ul>
<p class="small"><a href="{e(o["source"])}" rel="noopener" target="_blank">{"Hent opskriften gratis" if o.get("free") else "Se opskriften"} hos {e(o["designer"])}</a> – garnforbruget herunder er designerens egne tal.</p></header>
<section><h2>Garnforbrug pr. størrelse – og hvad alternativerne koster</h2>{blocks}<p class="note">Alternativerne har samme fibertype og en løbelængde inden for ±25 %. Nøgleantallet er regnet om i meter for hver størrelse. Priser opdateret {UPDATED}.</p></section>
<section class="sec prose"><h2>Sådan vælger du</h2><p>Ram strikkefastheden først – den bestemmer, om størrelsen passer. Derefter fiberen, som bestemmer fald og varme. Til sidst prisen. Læs <a href="/guides/vaelg-alternativt-garn/">guiden til alternativt garn</a>, eller regn selv med <a href="/garnomregner/">garnomregneren</a>.</p></section>{fq}'''
    page(path, title, meta, body, [crl, fql, art_ld(title, meta, path)], "/garnalternativer/")
for g in REFS: alt_yarn(g)
for o in OPG: alt_pattern(o)
cr, crl = crumbs([("Forside", "/"), ("Garnalternativer", None)])
ya = "".join(f'<a class="box" href="/garnalternativer/{g["slug"]}-alternativ/"><h3>{e(g["name"])}</h3><p>{e(g["fiber"])} · {g["gauge"]} masker</p></a>' for g in REFS)
pa = "".join(f'<a class="box" href="/garnalternativer/{o["slug"]}-garnalternativer/"><h3>{e(o["name"])}</h3><p>{e(o["designer"])} · forbrug pr. størrelse</p></a>' for o in OPG)
ALT_META = "Find et garn i samme strikkefasthed, når originalen er udsolgt eller for dyr: alternativer til Peer Gynt, Double Sunday, Isager Soft, Snefnug m.fl. – med dagens pris."
page("/garnalternativer/", "Garnalternativer – find et garn i samme strikkefasthed, med pris", ALT_META,
     f'{cr}<header class="head"><h1>Garnalternativer</h1><p class="lead">Er garnet udsolgt, for dyrt, eller klør det? Her er alternativer med samme strikkefasthed til de garner, danske opskrifter oftest er skrevet til – med dagens pris pr. nøgle og mængden regnet om i meter.</p></header><section class="sec" style="margin-top:8px"><h2>Alternativ til et bestemt garn</h2><div class="cols">{ya}</div></section><section class="sec"><h2>Garn til populære opskrifter</h2><div class="cols">{pa}</div></section><section class="sec prose"><h2>Sådan finder vi alternativerne</h2><p>Reglen er den samme på alle sider: samme antal masker pr. 10 cm (±1), samme fibertype øverst, og mængden regnet om i meter – aldrig i gram. Garndata kommer fra producenternes banderoler, og priserne hentes hver nat fra butikkerne. Finder du en fejl, så <a href="/om/#kontakt">skriv til os</a>; rettelser noteres på <a href="/om/#rettelser">om-siden</a>.</p></section>', [crl], "/garnalternativer/")

# ---------- garnomregner ----------
YJ = [{"n": g["name"], "m": g["meters"], "g": g["grams"], "p": (shops(s)[0]["price"] if shops(s) else None), "s": s} for s, g in sorted(GARN.items(), key=lambda x: x[1]["name"])]
opts = "".join(f'<option value="{i}">{e(y["n"])} ({y["m"]} m/{y["g"]} g)</option>' for i, y in enumerate(YJ))
of = [("Hvorfor regner man i meter og ikke gram?", "Fordi to garner med samme vægt kan have vidt forskellig længde. 50 g merino er typisk 175–250 m, 50 g alpaka 110–170 m. Det er længden, du strikker op – ikke vægten."),
      ("Skal jeg købe ekstra?", "Ja, ét nøgle. Farvepartier varierer, og du kan sjældent få samme parti igen. Uåbnede nøgler kan som regel returneres."),
      ("Kan jeg bruge omregneren til garn holdt dobbelt?", "Ja – regn hvert garn for sig. Holdes to tråde af samme garn sammen, er opskriftens gramtal normalt det samlede forbrug.")]
fq, fql = faq(of); cr, crl = crumbs([("Forside", "/"), ("Garnomregner", None)])
calc_js = "<script>(function(){var Y=" + json.dumps(YJ, ensure_ascii=False) + ''';var $=function(i){return document.getElementById(i)};function f(n){return n.toFixed(2).replace(".",",")}
function pre(sel,m){$(sel).addEventListener("change",function(){var y=Y[this.value];if(y){$(m).value=y.m;}run()})}pre("o-sel","o-m");pre("n-sel","n-m");
function run(){var b=parseFloat($("o-b").value.replace(",",".")),om=parseFloat($("o-m").value),nm=parseFloat($("n-m").value),o=$("out");if(!(b>0&&om>0&&nm>0)){o.innerHTML="Udfyld antal nøgler og begge løbelængder.";return}
var tot=b*om,k=Math.ceil(tot/nm),y=Y[$("n-sel").value],pr=y&&y.p?" · ca. "+f(k*y.p)+" kr. ("+f(y.p)+" kr. pr. nøgle, <a href='/garn/#"+y.s+"'>se butikker</a>)":"";o.innerHTML="<b>"+k+" nøgler</b>"+Math.round(tot)+" meter i alt"+pr+"<br><span class='small mut'>Køb gerne ét ekstra – farvepartier varierer.</span>"}
["o-b","o-m","n-m"].forEach(function(i){$(i).addEventListener("input",run)});run()})();</script>'''
page("/garnomregner/", "Garnomregner – regn nøgler om fra ét garn til et andet", "Gratis garnomregner: indtast opskriftens antal nøgler og løbelængde, vælg dit nye garn, og se hvor mange nøgler du skal bruge – og hvad det koster i dag.",
     f'''{cr}<header class="head"><h1>Garnomregner</h1><p class="lead">Skal du strikke i et andet garn end opskriftens? Indtast opskriftens forbrug, vælg det garn du vil bruge, og få antal nøgler – regnet i meter, som det skal.</p></header>
<div class="calc"><div class="row"><div><label for="o-b">Nøgler i opskriften</label><input id="o-b" inputmode="decimal" value="9"></div><div><label for="o-sel">Opskriftens garn (valgfrit)</label><select id="o-sel"><option value="">Vælg eller skriv løbelængde →</option>{opts}</select></div></div>
<div class="row"><div><label for="o-m">Løbelængde, opskriftens garn (m pr. nøgle)</label><input id="o-m" inputmode="numeric" value="180"></div><div><label for="n-sel">Dit nye garn (valgfrit)</label><select id="n-sel"><option value="">Vælg eller skriv løbelængde →</option>{opts}</select></div></div>
<div class="row"><div><label for="n-m">Løbelængde, nyt garn (m pr. nøgle)</label><input id="n-m" inputmode="numeric" value="175"></div><div></div></div><output id="out" aria-live="polite"></output></div>
<section class="sec prose"><h2>Sådan bruger du omregneren</h2><ol class="steps"><li>Find antal nøgler i din størrelse i opskriften. Står forbruget i gram, så del med nøglets vægt (typisk 50 g).</li><li>Løbelængden står på banderolen som "m pr. 50 g". Vælg garnet i listen, eller skriv tallet selv.</li><li>Tjek at det nye garn har samme strikkefasthed som opskriften – ellers passer størrelsen ikke, uanset hvor mange nøgler du køber. Se <a href="/garnalternativer/">garnalternativer</a> for garner, der passer sammen.</li></ol></section>{fq}''', [crl, fql], "/garnomregner/", extra=calc_js)

# ---------- guides ----------
for g in C.GUIDES:
    path = f"/guides/{g['slug']}/"; cr, crl = crumbs([("Forside", "/"), ("Guides", "/guides/"), (g["h1"], None)]); fq, fql = faq(g.get("faq"))
    b = "".join(f"<h2>{e(h)}</h2><p>{e(t)}</p>" for h, t in g["body"])
    im = f'<img src="/assets/img/guides/{g["slug"]}-800.webp" srcset="/assets/img/guides/{g["slug"]}-400.webp 400w, /assets/img/guides/{g["slug"]}-800.webp 800w" sizes="(max-width:760px) 100vw, 740px" width="800" height="550" alt="" style="border-radius:8px;margin:8px 0 6px;aspect-ratio:16/9;object-fit:cover;width:100%">' if os.path.exists(f"{ROOT}/assets/img/guides/{g['slug']}-800.webp") else ""
    page(path, g["title"], g["meta"], f'{cr}<article class="narrow"><header class="head"><span class="kicker">Guide</span><h1>{e(g["h1"])}</h1></header>{im}<div class="prose">{b}</div></article>{fq}', [crl, fql, art_ld(g["title"], g["meta"], path)], "/guides/", f"/assets/img/guides/{g['slug']}.jpg")
cr, crl = crumbs([("Forside", "/"), ("Guides", None)])
GBOX = "".join(f'<a class="box" href="/guides/{g["slug"]}/"><img src="/assets/img/guides/{g["slug"]}-400.webp" alt="" width="400" height="250" loading="lazy"><h3>{e(g["h1"])}</h3><p>{e(g["meta"][:110])}…</p></a>' for g in C.GUIDES)
page("/guides/", "Strikkeguides – garnvalg, garnforbrug og omregning", "Guides til at vælge garn, regne garnforbrug ud og finde alternativer – skrevet til dig, der vil vide, hvad projektet koster, før du køber.", f'{cr}<header class="head"><h1>Guides</h1><p class="lead">Korte, praktiske guides til det, der afgør, om projektet lykkes: garnvalg, mængde og pris.</p></header><div class="cols"><a class="box" href="/guides/hvad-koster-det-at-strikke/"><h3>Hvad koster det at strikke en sweater?</h3><p>Garnpriser for sweater, cardigan, hue, sokker m.m., regnet ud fra alle garnpakker hos danske butikker.</p></a>{GBOX}</div>', [crl], "/guides/")


# ---------- prisoversigt: hvad koster det at strikke (egne tal fra feeds) ----------
import statistics as _st
PT = [("sweater", "Sweater", "/opskrifter/sweater/"), ("cardigan", "Cardigan", "/opskrifter/cardigan/"), ("vest", "Vest / slipover", "/opskrifter/vest/"), ("kjole", "Kjole", None), ("sjal", "Sjal / tørklæde", "/opskrifter/sjal/"), ("taeppe", "Tæppe", "/opskrifter/taeppe/"), ("halsedisse", "Halsedisse", "/opskrifter/halsedisse/"), ("hue", "Hue", "/opskrifter/hue/"), ("vanter", "Vanter", "/opskrifter/vanter/"), ("sokker", "Sokker", "/opskrifter/sokker/"), ("hjemmesko", "Hjemmesko", "/opskrifter/hjemmesko/")]
VOKSNE, SMAA = ("dame", "herre"), ("børn", "baby")
_top = lambda o: o["type"] == "sweater" and re.search(r"til-toppe|-top-|singlet|hunde", o.get("url", ""), re.I)
def _pr(t, kind, tg=VOKSNE): return sorted(o["price"] for o in OPS if o["type"] == t and o["kind"] == kind and o.get("price") and o.get("target") in tg and not _top(o))
def _q(v): return (_st.median(v), _st.quantiles(v, n=4)[0], _st.quantiles(v, n=4)[2]) if len(v) >= 8 else None
k0 = lambda x: f"{round(x):,}".replace(",", ".")
PRISROWS, rows = [], ""
for t, lab, url in PT:
    pk, kt, op = _pr(t, "pakke"), _pr(t, "kit"), _pr(t, "opskrift"); q = _q(pk)
    if not q: continue
    qk = _q(kt); PRISROWS.append((t, lab, q, qk, len(pk)))
    name = f'<a href="{url}">{lab}</a>' if url and os.path.exists(f"{ROOT}{url}index.html") else lab
    rows += f'<tr><td>{name}</td><td><b>{k0(q[0])} kr.</b></td><td>{k0(q[1])}–{k0(q[2])} kr.</td><td>{k0(pk[0])} kr.</td><td>{(k0(qk[0]) + " kr.") if qk else "–"}</td><td>{len(pk)}</td></tr>'
PR = {t: (q, qk, n) for t, lab, q, qk, n in PRISROWS}
rows_b = ""
for t, lab, url in PT:
    pk = _pr(t, "pakke", SMAA); q = _q(pk)
    if q: rows_b += f'<tr><td>{lab}</td><td><b>{k0(q[0])} kr.</b></td><td>{k0(q[1])}–{k0(q[2])} kr.</td><td>{k0(pk[0])} kr.</td><td>{len(pk)}</td></tr>'
swb = _q(_pr("sweater", "pakke", SMAA))
allp = [o for o in OPS if o["kind"] in ("pakke", "kit") and o.get("price")]; allop = sorted(o["price"] for o in OPS if o["kind"] == "opskrift" and o.get("price"))
sw, swk = PR["sweater"][0], PR["sweater"][1]
def cheap(t, n=3):
    it = sorted([o for o in OPS if o["type"] == t and o["kind"] == "pakke" and o.get("price") and o.get("target") in VOKSNE and not _top(o)], key=lambda o: o["price"])[:n]
    return ", ".join(f'<a href="{e(o["url"])}" rel="sponsored nofollow noopener" target="_blank">{e(o["name"])}</a> ({kr(o["price"])} kr.)' for o in it)
PPATH = "/guides/hvad-koster-det-at-strikke/"; PT_TITLE = f"Hvad koster det at strikke en sweater? Garnpriser for {len(PRISROWS)} slags strik"
PT_META = f"En hjemmestrikket sweater til voksne koster typisk {k0(sw[1])}–{k0(sw[2])} kr. i garn med en gratis DROPS-opskrift og omkring {k0(swk[0])} kr. som strikkekit fra en dansk designer. Se tallene for cardigan, hue, sokker, sjal m.m."
PFAQ = [("Hvad koster det at strikke en sweater?", f"Garnet til en sweater til voksne koster typisk {k0(sw[1])}–{k0(sw[2])} kr., når du strikker efter en gratis DROPS-opskrift (median {k0(sw[0])} kr. på tværs af {PR['sweater'][2]} garnpakker). En børnesweater koster typisk {k0(swb[1])}–{k0(swb[2])} kr. Et strikkekit med opskrift og garn fra en dansk designer koster typisk {k0(swk[1])}–{k0(swk[2])} kr. Priserne er fra-priser for mindste størrelse."),
        ("Er det billigere at strikke selv end at købe?", f"Sammenlignet med en færdig sweater i ren uld eller alpaka: ja, som regel. Sammenlignet med en akrylsweater fra en kæde: nej. Garnet alene koster typisk {k0(sw[1])}–{k0(sw[2])} kr. for en sweater, og dertil kommer mange timers arbejde."),
        ("Hvad er det billigste, man kan strikke?", f"Huer, sokker, vanter og hjemmesko. Garnet til en hue koster typisk {k0(PR['hue'][0][1])}–{k0(PR['hue'][0][2])} kr., og til et par sokker {k0(PR['sokker'][0][1])}–{k0(PR['sokker'][0][2])} kr."),
        ("Hvad koster en strikkeopskrift?", f"En betalt opskrift fra en dansk designer koster typisk {k0(_st.quantiles(allop, n=4)[0])}–{k0(_st.quantiles(allop, n=4)[2])} kr. (median {k0(_st.median(allop))} kr. blandt {len(allop)} opskrifter). DROPS Designs opskrifter er gratis."),
        ("Hvorfor er strikkekits dyrere end garnpakker?", "Et kit indeholder typisk designerens opskrift og et dyrere garn – ofte merino, alpaka eller silke/mohair – mens garnpakkerne til gratis DROPS-opskrifter bruger DROPS' egne, billigere garner. Du betaler for både garnkvalitet og design.")]
cr, crl = crumbs([("Forside", "/"), ("Guides", "/guides/"), ("Hvad koster det at strikke?", None)]); fq, fql = faq(PFAQ)
page(PPATH, PT_TITLE, PT_META, f"""{cr}<article class="narrow"><header class="head"><span class="kicker">Prisoversigt · opdateret {UPDATED}</span><h1>Hvad koster det at strikke en sweater?</h1>
<p class="lead">Garnet til en hjemmestrikket sweater til voksne koster typisk <b>{k0(sw[1])}–{k0(sw[2])} kr.</b>, hvis du strikker efter en gratis DROPS-opskrift, og omkring <b>{k0(swk[0])} kr.</b>, hvis du køber et strikkekit med opskrift og garn fra en dansk designer. Tallene er regnet ud fra {N(len(allp))} garnpakker og kits hos danske butikker og opdateres hver nat.</p></header>
<div class="prose"><h2>Kort fortalt</h2><ul>
<li><b>Sweater til voksne:</b> typisk {k0(sw[1])}–{k0(sw[2])} kr. i garn (median {k0(sw[0])} kr.). Billigste garnpakke lige nu: {k0(_pr("sweater", "pakke")[0])} kr.</li>
<li><b>Sweater til børn og baby:</b> typisk {k0(swb[1])}–{k0(swb[2])} kr. i garn (median {k0(swb[0])} kr.).</li>
<li><b>Cardigan:</b> typisk {k0(PR["cardigan"][0][1])}–{k0(PR["cardigan"][0][2])} kr. i garn.</li>
<li><b>Hue:</b> typisk {k0(PR["hue"][0][1])}–{k0(PR["hue"][0][2])} kr. <b>Sokker:</b> {k0(PR["sokker"][0][1])}–{k0(PR["sokker"][0][2])} kr.</li>
<li><b>Strikkekit til sweater</b> (opskrift + garn fra dansk designer): typisk {k0(swk[1])}–{k0(swk[2])} kr.</li>
<li><b>Opskriften alene:</b> gratis hos DROPS, ellers typisk {k0(_st.quantiles(allop, n=4)[0])}–{k0(_st.quantiles(allop, n=4)[2])} kr.</li></ul>
<h2>Pris på garn pr. type strik – voksne</h2><p>Tabellen viser, hvad garnet koster til dame- og herremodeller, når du strikker efter en gratis opskrift og køber garnet som pakke. "Typisk" er de midterste 50 % af pakkerne – en fjerdedel er billigere, en fjerdedel dyrere.</p></div>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Type</th><th>Median</th><th>Typisk</th><th>Billigste</th><th>Kit (median)</th><th>Antal pakker</th></tr></thead><tbody>{rows}</tbody></table></div>
<div class="prose"><p class="note">Fra-priser for mindste størrelse hos Rito.dk (garnpakker til DROPS-opskrifter) og Önling (kits). Større størrelser kræver mere garn og koster derfor mere. Opdateret {UPDATED}.</p><h2>Pris på garn til børn og baby</h2></div><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Type</th><th>Median</th><th>Typisk</th><th>Billigste</th><th>Antal pakker</th></tr></thead><tbody>{rows_b}</tbody></table></div><div class="prose">
<h2>De billigste projekter lige nu</h2><p><b>Sweater:</b> {cheap("sweater")}.</p><p><b>Cardigan:</b> {cheap("cardigan")}.</p><p><b>Hue:</b> {cheap("hue")}.</p><p><b>Sokker:</b> {cheap("sokker")}.</p>
<h2>Hvorfor svinger prisen så meget?</h2><p>Tre ting bestemmer prisen: fiberen, tykkelsen og størrelsen. En sweater i ren uld på pind 5 kan klares med 400–500 g garn til 20–25 kr. pr. nøgle. Samme sweater i merino og silke/mohair holdt sammen kræver to slags garn til 40–90 kr. pr. nøgle. Det er derfor, garnpakkerne til DROPS-opskrifter ligger omkring {k0(sw[0])} kr., mens designer-kits ligger omkring {k0(swk[0])} kr.</p>
<p>Vil du strikke en designeropskrift uden at betale kit-prisen, er løsningen et andet garn i samme strikkefasthed. Se <a href="/garnalternativer/">garnalternativerne</a>, hvor mængden er regnet om, eller brug <a href="/garnomregner/">garnomregneren</a>. Dagens pris pr. nøgle på {len(PRIS)} garner står i <a href="/garn/">garnpriserne</a>.</p>
<h2>Sådan har vi regnet</h2><p>Tallene kommer fra butikkernes egne produktfeeds, som vi henter hver nat. Vi tager alle garnpakker og kits, der er på lager, grupperer dem efter type og efter voksne eller børn/baby og beregner median og kvartiler af prisen. Typer med færre end 8 pakker er udeladt, og sommertoppe og hundesweatre tæller ikke med under sweater. Prisen er butikkens fra-pris – altså mindste størrelse – så tallene viser, hvad det mindst koster at komme i gang, ikke hvad en XL koster. Tilbud indgår, som de er på dagen, og derfor flytter tallene sig lidt fra uge til uge.</p>
<p>Du må gerne citere tallene med henvisning til strikkeopskrifter.dk.</p></div></article>{fq}""", [crl, fql, art_ld(PT_TITLE, PT_META, PPATH)], "/guides/")

# ---------- om ----------
cr, crl = crumbs([("Forside", "/"), ("Om siden", None)]); M = C.AUTHORS["mette"]
org = ld({"@context": "https://schema.org", "@type": "Organization", "name": "strikkeopskrifter.dk", "url": BASE, "email": "hej@strikkeopskrifter.dk", "founder": author_ld()})
page("/om/", "Om strikkeopskrifter.dk – hvem står bag, og hvordan tjener vi penge", "Hvem der står bag strikkeopskrifter.dk, hvor data kommer fra, hvordan siden tjener penge, og hvordan du melder en fejl.",
     f'''{cr}<article class="narrow prose"><header class="head"><h1>Om strikkeopskrifter.dk</h1><p class="lead">Et lille, uafhængigt site, der samler strikkeopskrifter og gør garnkøbet gennemskueligt: hvilket garn, hvor meget, og hvad det koster i dag.</p></header>
<h2>Hvem står bag</h2><p><img src="{EMIL["photo"]}" alt="{e(EMIL["name"])}" width="96" height="96" style="border-radius:50%;float:left;margin:4px 18px 8px 0"><b>{e(EMIL["name"])}</b> har bygget siden og står for data, priser og teknik. {e(EMIL["bio"])} <a href="{EMIL["linkedin"]}" rel="me noopener" target="_blank">LinkedIn</a>.</p>
<p style="clear:both"><b>{e(M["name"])}</b> strikker og hjælper, når der er spørgsmål om garn og teknik. {e(M["bio"])}</p>
<h2>Hvor kommer data fra</h2><p>Opskrifter og priser kommer fra butikkernes egne produktfeeds, som hentes hver nat. Garndata – løbelængde, strikkefasthed, fiber – kommer fra producenternes banderoler. Garnforbrug på siderne under garnalternativer er designernes egne, offentligt oplyste tal med link til kilden.</p>
<h2 id="provision">Sådan tjener vi penge</h2><p>Links til butikkerne er affiliate-links: køber du via dem, får vi en lille provision fra butikken. Det ændrer ikke din pris. Butikker vises efter pris, billigst først, og ingen kan betale for placering. Vi ejer ikke andele i nogen af butikkerne.</p>
<h2 id="rettelser">Rettelser</h2><p>Finder vi eller læserne en fejl, retter vi den og noterer det her.</p><ul><li>December 2026: Sitet er skåret ned fra ca. 1.000 til ca. 55 sider. De enkelte opskriftssider er fjernet og sender videre til oversigterne; garnpriserne er samlet på én side.</li><li>17. september 2026: Løbelængden på Drops Air rettet fra 125 til 150 m pr. 50 g – tak til Sarah, der skrev til os.</li><li>September 2026: Sitet lanceret.</li></ul>
<h2 id="kontakt">Kontakt</h2><p>Skriv til <a href="mailto:hej@strikkeopskrifter.dk">hej@strikkeopskrifter.dk</a> – især hvis en pris, en løbelængde eller et link er forkert.</p></article>''', [crl, org], "")

# ---------- forside ----------
free = mix([o for o in OPS if o.get("free")]); pick, seen = [], set()
for o in free:
    if o["type"] not in seen and o["type"] in ("sweater", "cardigan", "hue", "vest", "sjal", "sokker", "halsedisse", "vanter"): seen.add(o["type"]); pick.append(o)
HF = [("Hvad er strikkeopskrifter.dk?", f"En samling af {N(len(OPS))} danske og nordiske strikkeopskrifter – gratis og betalte – sorteret efter hvem de er til, type og pindestørrelse. Dertil garnpriser fra danske butikker, garnalternativer og en garnomregner."),
      ("Er strikkeopskrifterne gratis?", f"{sum(1 for o in OPS if o.get('free'))} af dem er: DROPS Designs opskrifter kan hentes gratis, og du betaler kun for garnet. Betalte opskrifter fra danske designere koster typisk 40–80 kr."),
      ("Hvor finder jeg strikkeopskrifter til begyndere?", "På siden for begyndere har vi samlet de opskrifter, der kun kræver ret, vrang og enkle ud- og indtagninger. Start med en hue eller et halsrør på rundpind."),
      ("Hvad koster det at strikke en sweater?", f"Garnet til en voksensweater koster typisk {k0(sw[1])}–{k0(sw[2])} kr. med en gratis DROPS-opskrift og omkring {k0(swk[0])} kr. som strikkekit fra en dansk designer. Se prisoversigten for alle typer strik."),
      ("Koster det noget at bruge siden?", "Nej. Vi får en lille provision fra butikken, hvis du køber via vores links. Det ændrer ikke din pris, og butikker vises altid efter pris."),
      ("Er opskrifterne jeres egne?", "Nej. Opskrifterne tilhører designerne og butikkerne, og vi linker til dem. Vores eget bidrag er sorteringen, garndata, prissammenligningen, garnalternativerne og omregneren.")]
fq, fql = faq(HF); web = ld({"@context": "https://schema.org", "@graph": [{"@type": "WebSite", "@id": BASE + "/#website", "name": "strikkeopskrifter.dk", "alternateName": "Strikkeopskrifter", "url": BASE + "/", "inLanguage": "da", "publisher": {"@id": BASE + "/#org"}}, {"@type": "Organization", "@id": BASE + "/#org", "name": "strikkeopskrifter.dk", "url": BASE + "/", "logo": BASE + "/assets/img/favicon.svg", "email": "hej@strikkeopskrifter.dk", "founder": author_ld()}]})
topalt = "".join(f'<a class="box" href="/garnalternativer/{g["slug"]}-alternativ/"><h3>Alternativ til {e(g["name"].split(" ", 1)[1] if " " in g["name"] else g["name"])}</h3><p>{g["gauge"]} masker · {e(g["fiber"].split(",")[0])}</p></a>' for g in REFS[:6])
page("/", "Strikkeopskrifter – gratis og betalte opskrifter til dame, børn, baby og herre", f"Find strikkeopskrifter til dame, børn, baby og herre – {sum(1 for o in OPS if o.get('free'))} gratis. Se hvilket garn du skal bruge, regn nøgler om, og sammenlign garnprisen hos danske butikker.",
     f'''<section class="hero"><div><h1>Strikkeopskrifter</h1><p class="lead">{N(len(OPS))} strikkeopskrifter til dame, børn, baby og herre – {sum(1 for o in OPS if o.get("free"))} af dem gratis. Find opskriften, se hvilket garn den kræver, og køb det, hvor det er billigst.</p>
<div class="cta"><a class="btn" href="/gratis/">Gratis strikkeopskrifter</a><a class="btn ghost" href="/opskrifter/">Alle opskrifter</a></div>
<div class="facts"><span><b>{N(len(OPS))}</b> opskrifter</span><span><b>{len(PRIS)}</b> garner med pris</span><span><b>{nshops}</b> danske butikker</span></div></div>
<div class="art"><img src="/assets/img/hero-800.webp" srcset="/assets/img/hero-480.webp 480w, /assets/img/hero-800.webp 800w" sizes="(max-width:760px) 100vw, 420px" width="800" height="1000" alt="Kvinde der strikker en blå sweater" fetchpriority="high"></div></section>
<section class="sec"><div class="sec-h"><h2>Strikkeopskrifter til dame, børn, baby og herre</h2><a href="/opskrifter/">Alle kategorier</a></div><div class="tiles">{TILES}</div></section>
<section class="sec"><div class="sec-h"><h2>Gratis strikkeopskrifter</h2><a href="/gratis/">Se alle gratis</a></div><div class="grid">{"".join(card(o) for o in pick[:8])}</div></section>
<section class="sec"><h2>Find opskrifter efter type og pind</h2>{chips()}</section>
<section class="band"><div class="sec-h"><h2>Garnalternativer</h2><a href="/garnalternativer/">Alle garnalternativer</a></div><p class="prose" style="margin-bottom:18px">Er garnet udsolgt eller for dyrt? Find et garn i samme strikkefasthed – med dagens pris og mængden regnet om.</p><div class="cols">{topalt}</div></section>
<section class="sec prose"><div class="sec-h"><h2>Hvad koster det at strikke?</h2><a href="/guides/hvad-koster-det-at-strikke/">Se alle tal</a></div><p>Garnet til en sweater til voksne koster typisk <b>{k0(sw[1])}–{k0(sw[2])} kr.</b> med en gratis DROPS-opskrift, en børnesweater {k0(swb[1])}–{k0(swb[2])} kr., en cardigan {k0(PR["cardigan"][0][1])}–{k0(PR["cardigan"][0][2])} kr., en hue {k0(PR["hue"][0][1])}–{k0(PR["hue"][0][2])} kr. og et par sokker {k0(PR["sokker"][0][1])}–{k0(PR["sokker"][0][2])} kr. Et strikkekit til en sweater fra en dansk designer ligger omkring {k0(swk[0])} kr. Tallene er regnet ud fra alle garnpakker på lager og opdateres hver nat.</p></section>
<section class="sec"><h2>Værktøjer</h2><div class="cols"><a class="box" href="/garnomregner/"><h3>Garnomregner</h3><p>Regn nøgler om fra opskriftens garn til dit eget – i meter.</p></a><a class="box" href="/garn/"><h3>Garnpriser</h3><p>Pris pr. nøgle på {len(PRIS)} garner hos {nshops} butikker, opdateret hver nat.</p></a><a class="box" href="/guides/hvor-mange-noegler/"><h3>Hvor mange nøgler?</h3><p>Tommelfingerregler for sweater, cardigan, hue og sokker.</p></a></div></section>
<section class="sec prose"><h2>Strikkeopskrifter med garnet regnet ud</h2><p>De fleste sider med strikkeopskrifter stopper, hvor det bliver besværligt: du har fundet en sweater, du vil strikke, og nu skal du selv finde ud af, hvilket garn den kræver, hvor meget du skal bruge, og hvad det koster i fem forskellige butikker. Det er det arbejde, vi gør her.</p>
<p>Opskrifterne er sorteret, så du kan finde dem: <a href="/opskrifter/dame/">strikkeopskrifter til damer</a>, <a href="/opskrifter/boern/">til børn</a>, <a href="/opskrifter/baby/">til baby</a> og <a href="/opskrifter/herre/">til herrer</a>, og <a href="/opskrifter/begynder/">nemme opskrifter til begyndere</a>. Alle <a href="/gratis/">gratis strikkeopskrifter</a> ligger samlet, og <a href="/garn/drops/">DROPS' opskrifter</a> har deres egen side.</p>
<p>Passer opskriftens garn ikke til budgettet, viser <a href="/garnalternativer/">garnalternativerne</a> garner i samme strikkefasthed, og <a href="/garnomregner/">garnomregneren</a> fortæller, hvor mange nøgler du skal købe i stedet.</p></section>{fq}''', [web, fql], "")
# ---------- 404 / 410 ----------
def errpage(fn, h1, txt):
    p = PAGES[:]; page(f"/{fn}/", h1, txt, f'<header class="head"><h1>{e(h1)}</h1><p class="lead">{e(txt)}</p></header><div class="cta"><a class="btn" href="/opskrifter/">Alle strikkeopskrifter</a><a class="btn ghost" href="/gratis/">Gratis opskrifter</a><a class="btn ghost" href="/garnalternativer/">Garnalternativer</a></div>')
    s = open(f"{ROOT}/{fn}/index.html", encoding="utf-8").read().replace(f'<link rel="canonical" href="{BASE}/{fn}/">', '<meta name="robots" content="noindex">')
    open(f"{ROOT}/{fn}.html", "w", encoding="utf-8").write(s); shutil.rmtree(f"{ROOT}/{fn}"); PAGES[:] = p; LASTMOD.pop(f"/{fn}/", None)
errpage("404", "Siden findes ikke", "Adressen er forkert, eller siden er flyttet. Prøv en af indgangene herunder.")

# ---------- kortdata til "Vis flere", sitemap, robots ----------
json.dump([{"n": o["name"], "d": o.get("designer", ""), "z": o.get("sizes") or "", "i": img(o["image"]), "u": o["url"], "l": label(o), "s": o.get("shop_name", ""), "t": o.get("type"), "g": o.get("target"), "f": bool(o.get("free")), "v": o.get("level"), "p": o.get("needles") or []} for o in mix(OPS)],
          open(f"{ROOT}/data/kort.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
for k in list(LASTMOD):
    if k not in PAGES: del LASTMOD[k]
json.dump(LASTMOD, open(f"{ROOT}/data/lastmod.json", "w", encoding="utf-8"))
open(f"{ROOT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{LASTMOD[u]['d']}</lastmod></url>\n" for u in sorted(PAGES)) + "</urlset>\n")
AIBOTS = "GPTBot OAI-SearchBot ChatGPT-User ClaudeBot Claude-SearchBot Claude-User PerplexityBot Perplexity-User Google-Extended Applebot-Extended bingbot".split()
open(f"{ROOT}/robots.txt", "w").write("User-agent: *\nAllow: /\nDisallow: /data/\n\n# Søgemaskiner og AI-assistenter må gerne læse og citere siden\n" + "".join(f"User-agent: {b}\n" for b in AIBOTS) + f"Allow: /\nDisallow: /data/\n\nSitemap: {BASE}/sitemap.xml\n")
open(f"{ROOT}/llms.txt", "w", encoding="utf-8").write(f"""# strikkeopskrifter.dk

> Dansk oversigt over {N(len(OPS))} strikkeopskrifter (heraf {sum(1 for o in OPS if o.get("free"))} gratis) med garnpriser fra danske butikker, garnalternativer og en garnomregner. Priser hentes fra butikkernes feeds hver nat. Senest opdateret {UPDATED}.

Nøgletal ({UPDATED}): garnet til en sweater til voksne koster typisk {k0(sw[1])}-{k0(sw[2])} kr. med en gratis DROPS-opskrift (median {k0(sw[0])} kr.); et strikkekit til en sweater fra en dansk designer koster omkring {k0(swk[0])} kr. Tallene må citeres med kildehenvisning.

## Opskrifter
- [Strikkeopskrifter]({BASE}/opskrifter/): alle kategorier
- [Gratis strikkeopskrifter]({BASE}/gratis/)
- [Til damer]({BASE}/opskrifter/dame/), [til børn]({BASE}/opskrifter/boern/), [til baby]({BASE}/opskrifter/baby/), [til herrer]({BASE}/opskrifter/herre/), [til begyndere]({BASE}/opskrifter/begynder/)
- [DROPS strikkeopskrifter]({BASE}/garn/drops/)

## Garn og priser
- [Hvad koster det at strikke?]({BASE}{PPATH}): median og typisk pris pr. type strik
- [Garnpriser]({BASE}/garn/): pris pr. nøgle på {len(PRIS)} garner
- [Garnalternativer]({BASE}/garnalternativer/): garner i samme strikkefasthed
- [Garnomregner]({BASE}/garnomregner/): regn nøgler om i meter

## Guides
""" + "".join(f"- [{g['h1']}]({BASE}/guides/{g['slug']}/)\n" for g in C.GUIDES) + f"""
## Om
- [Om siden]({BASE}/om/): hvem står bag, datakilder, affiliate-links og rettelser
""")
print(f"Byggede {len(PAGES)} sider · {len(OPS)} opskrifter · {len(PRIS)} garner med pris")
