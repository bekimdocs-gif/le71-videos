# LE 71 Flash News — données géographiques réelles pour la charte « jaune » (déc. 2026)
#
#  - contours exacts des communes du 71 ............ geo.api.gouv.fr (IGN Admin Express, Licence Ouverte)
#  - tracé des routes (A6, RCEA, N, D…) ............. IGN BD TOPO, Géoplateforme (Licence Ouverte 2.0)
#  - photo aérienne du lieu .......................... IGN BD ORTHO, Géoplateforme (Licence Ouverte 2.0)
#  - photo de la commune ............................. Wikidata (image officielle) + Wikimedia Commons,
#                                                       seulement sous licence libre, auteur crédité à l'écran
# Tout est mis en cache dans ~/.cache/le71_geo : un nouveau rendu ne retélécharge rien.
import json, math, os, re, subprocess, unicodedata, urllib.parse, urllib.request, hashlib, html

CACHE = os.path.join(os.path.expanduser("~"), ".cache", "le71_geo")
UA = "LE71FlashNews/1.0 (https://github.com/bekimdocs-gif/le71-videos)"
GEOPF = "https://data.geopf.fr"


def _get(url, timeout=60, binary=False, essais=5):
    import time, urllib.error
    for k in range(essais):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            return data if binary else data.decode("utf-8")
        except urllib.error.HTTPError as e:
            # Wikimedia limite les requêtes trop rapprochées (429) : on attend puis on réessaie
            if e.code not in (429, 502, 503, 504) or k == essais - 1: raise
            time.sleep(4 * 2 ** k)


def _cached(name, fetch):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name)
    if not os.path.exists(p):
        data = fetch()
        with open(p + ".part", "wb") as f:
            f.write(data if isinstance(data, bytes) else data.encode("utf-8"))
        os.replace(p + ".part", p)
    return p


def _h(*a):
    return hashlib.sha1("|".join(map(str, a)).encode()).hexdigest()[:16]


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s.replace("’", "'")).strip("-")


# ---------- communes ----------
_COM = None
def communes():
    """les 563 communes du 71 : nom, code INSEE, centre, contour exact"""
    global _COM
    if _COM is None:
        p = _cached("communes71.geojson", lambda: _get(
            "https://geo.api.gouv.fr/departements/71/communes?format=geojson&geometry=contour&fields=nom,code,centre", 90))
        _COM = []
        for f in json.load(open(p, encoding="utf-8"))["features"]:
            g = f["geometry"]
            rings = g["coordinates"] if g["type"] == "Polygon" else [r for poly in g["coordinates"] for r in poly]
            xs = [q[0] for r in rings for q in r]; ys = [q[1] for r in rings for q in r]
            _COM.append(dict(nom=f["properties"]["nom"], code=f["properties"]["code"], rings=rings,
                             bbox=(min(xs), min(ys), max(xs), max(ys))))
    return _COM


def commune(nom):
    k = norm(nom)
    for c in communes():
        if norm(c["nom"]) == k:
            return c
    return None


def inside(pt, rings):
    x, y = pt; ok = False
    for r in rings[:1]:
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                ok = not ok
    return ok


def centroid(c):
    r = max(c["rings"], key=len)
    a = cx = cy = 0.0
    for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]):
        k = x1 * y2 - x2 * y1; a += k; cx += (x1 + x2) * k; cy += (y1 + y2) * k
    if abs(a) < 1e-12:
        b = c["bbox"]; return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    return (cx / (3 * a), cy / (3 * a))


# ---------- routes (IGN BD TOPO) ----------
def routes(bbox, importance=("1", "2", "3")):
    """tronçons de route dans bbox (lon0, lat0, lon1, lat1) : [{"num": "A6", "imp": "1", "pts": [(lon, lat)…]}]"""
    lon0, lat0, lon1, lat1 = bbox
    imp = ",".join(f"'{i}'" for i in importance)
    q = urllib.parse.urlencode({
        "SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature", "TYPENAMES": "BDTOPO_V3:troncon_de_route",
        "OUTPUTFORMAT": "application/json", "COUNT": "5000", "PROPERTYNAME": "cpx_numero,importance,nature,geometrie",
        "CQL_FILTER": f"importance IN ({imp}) AND BBOX(geometrie,{lat0:.5f},{lon0:.5f},{lat1:.5f},{lon1:.5f},'urn:ogc:def:crs:EPSG::4326')"})
    p = _cached("routes_" + _h(bbox, importance) + ".json", lambda: _get(GEOPF + "/wfs/ows?" + q, 90))
    out = []
    for f in json.load(open(p, encoding="utf-8"))["features"]:
        g = f["geometry"]
        lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        for ln in lines:
            out.append(dict(num=(f["properties"].get("cpx_numero") or ""), imp=f["properties"].get("importance", "5"),
                            pts=[(round(q[0], 6), round(q[1], 6)) for q in ln]))
    return out


def route_match(num, wanted):
    a, b = norm(num).replace("-", ""), norm(wanted).replace("-", "")
    return bool(a) and a == b


def nearest_on(lines, pt):
    """point le plus proche de pt sur un ensemble de polylignes (distances en mètres approchées)"""
    k = math.cos(math.radians(pt[1]))
    best, bd = None, 1e18
    for ln in lines:
        for (x1, y1), (x2, y2) in zip(ln, ln[1:]):
            ax, ay = (x1 - pt[0]) * k, y1 - pt[1]; bx, by = (x2 - pt[0]) * k, y2 - pt[1]
            dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
            u = 0 if L == 0 else max(0, min(1, -(ax * dx + ay * dy) / L))
            px, py = ax + u * dx, ay + u * dy; d = px * px + py * py
            if d < bd:
                bd = d; best = (pt[0] + px / k, pt[1] + py)
    return best


# ---------- photo aérienne (IGN BD ORTHO) ----------
def ortho(bbox, w, h):
    """photo aérienne IGN de bbox, en PNG w×h px (projection plate, comme la carte du moteur)"""
    lon0, lat0, lon1, lat1 = bbox
    q = urllib.parse.urlencode({"SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "LAYERS": "ORTHOIMAGERY.ORTHOPHOTOS",
                                "STYLES": "", "CRS": "EPSG:4326", "BBOX": f"{lat0:.6f},{lon0:.6f},{lat1:.6f},{lon1:.6f}",
                                "WIDTH": str(w), "HEIGHT": str(h), "FORMAT": "image/jpeg"})
    name = "ortho_" + _h(bbox, w, h)
    jpg = _cached(name + ".jpg", lambda: _get(GEOPF + "/wms-r?" + q, 90, binary=True))
    return _png(jpg)


def _png(src):
    dst = os.path.splitext(src)[0] + ".png"
    if not os.path.exists(dst):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, dst], check=True)
    return dst


# ---------- photo de la commune (Wikidata → Wikimedia Commons, licences libres seulement) ----------
LIBRES = ("cc0", "public domain", "domaine public", "pd", "cc by", "cc-by")

def _commons_info(title):
    title = title if title.startswith("File:") else "File:" + title
    q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": title, "prop": "imageinfo",
                                "iiprop": "url|size|extmetadata"})
    d = json.loads(_get("https://commons.wikimedia.org/w/api.php?" + q, 30))
    page = next(iter(d["query"]["pages"].values()))
    if "imageinfo" not in page:
        return None
    ii = page["imageinfo"][0]; m = ii.get("extmetadata", {})
    lic = html.unescape(re.sub("<[^>]+>", "", m.get("LicenseShortName", {}).get("value", ""))).strip()
    art = html.unescape(re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", ""))).strip()
    art = re.sub(r"\s+", " ", art)[:60] or "auteur inconnu"
    return dict(url=ii["url"], w=ii["width"], h=ii["height"], licence=lic, auteur=art, titre=page["title"])


def _thumb(info):
    # Wikimedia refuse les gros téléchargements répétés : on prend une vignette de taille standard
    url = info["url"].split("?")[0]; w = info["w"]
    for size in (1280, 960):
        if w > size:
            m = re.match(r"(https://upload\.wikimedia\.org/wikipedia/commons)/(\w)/(\w\w)/(.+)$", url)
            if m:
                return f"{m.group(1)}/thumb/{m.group(2)}/{m.group(3)}/{m.group(4)}/{size}px-{m.group(4)}"
    # image plus petite que 960 px : Wikimedia sert quand même la vignette 960 px (agrandie), plus fiable que l'original
    m = re.match(r"(https://upload\.wikimedia\.org/wikipedia/commons)/(\w)/(\w\w)/(.+)$", url)
    return f"{m.group(1)}/thumb/{m.group(2)}/{m.group(3)}/{m.group(4)}/960px-{m.group(4)}" if m else url


def photo_commune(code, fichier=None):
    """(chemin PNG, crédit) de l'image officielle de la commune sur Wikidata, ou d'un fichier Commons choisi"""
    try:
        if not fichier:
            sparql = f'SELECT ?img WHERE {{ ?c wdt:P374 "{code}". ?c wdt:P18 ?img }} LIMIT 1'
            d = json.loads(_get("https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": sparql, "format": "json"}), 30))
            b = d["results"]["bindings"]
            if not b:
                return None
            fichier = urllib.parse.unquote(b[0]["img"]["value"].rsplit("/", 1)[1])
        info = _commons_info(fichier)
        if not info or not info["licence"].lower().startswith(LIBRES):
            print("photo de la commune écartée (licence non libre) :", fichier, info and info["licence"])
            return None
        ext = os.path.splitext(info["url"])[1].lower() or ".jpg"
        src = _cached("photo_" + _h(info["url"]) + ext, lambda: _get(_thumb(info), 60, binary=True))
        return _png(src), f"Photo : {info['auteur']} · Wikimedia Commons · {info['licence']}"
    except Exception as e:
        print("photo de la commune indisponible :", repr(e)[:200])
        return None


# ---------- adresse précise (géocodage IGN) ----------
def geocode(q, citycode=None):
    """(lon, lat, libellé) d'une adresse ou d'un lieu, limité à la commune si citycode est donné"""
    par = {"q": q, "limit": "1"}
    if citycode: par["citycode"] = citycode
    d = json.loads(_get(GEOPF + "/geocodage/search?" + urllib.parse.urlencode(par), 30))
    if not d.get("features"): return None
    f = d["features"][0]
    if f["properties"].get("score", 0) < .45: return None
    lon, lat = f["geometry"]["coordinates"][:2]
    return lon, lat, f["properties"].get("label", q)


# ---------- préparation d'un sujet ----------
def _expand(b, k, aspect=None):
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    kx = math.cos(math.radians(cy))
    w, h = (b[2] - b[0]) * kx * k, (b[3] - b[1]) * k
    if aspect:
        if w / h < aspect: w = h * aspect
        else: h = w / aspect
    return (cx - w / kx / 2, cy - h / 2, cx + w / kx / 2, cy + h / 2)


def box_around(pt, largeur_m, aspect):
    kx = math.cos(math.radians(pt[1]))
    dlon = largeur_m / 111320 / kx / 2; dlat = largeur_m / aspect / 111320 / 2
    return (pt[0] - dlon, pt[1] - dlat, pt[0] + dlon, pt[1] + dlat)


def simplify(ring, tol):
    """Douglas-Peucker léger (tol en degrés)"""
    if len(ring) < 4: return ring
    keep = [ring[0]]
    for q in ring[1:]:
        if abs(q[0] - keep[-1][0]) + abs(q[1] - keep[-1][1]) > tol: keep.append(q)
    return keep


def prepare(it, aspect, ortho_px=(1800, 1080)):
    """ajoute it["_geo"] : contours, routes, point précis, photo aérienne, photo de la commune"""
    c = commune(it["commune"])
    if c is None:
        print("!! commune introuvable dans le 71 (contours) :", it["commune"]); return
    g = dict(nom=c["nom"], code=c["code"])
    if it.get("adresse") and not it.get("point"):
        try:
            r = geocode(it["adresse"], c["code"])
            if r:
                it["point"] = [r[0], r[1]]
                print(f"lieu précis : {it['adresse']} -> {r[2]} ({r[0]:.5f}, {r[1]:.5f}) — À VÉRIFIER sur l'aperçu")
            else:
                print("!! adresse introuvable, centre de la commune utilisé :", it["adresse"])
        except Exception as e:
            print("géocodage IGN indisponible :", repr(e)[:200])
    centre = tuple(it.get("point") or centroid(c))
    # vue « commune » : la commune et ses voisines
    vb = _expand(c["bbox"], 1.9, aspect)
    g["vue_commune"] = vb
    g["commune"] = [[(round(x, 5), round(y, 5)) for x, y in simplify(r, 0.0004)] for r in c["rings"]]
    vois = []
    for o in communes():
        b = o["bbox"]
        if o is c or b[2] < vb[0] or b[0] > vb[2] or b[3] < vb[1] or b[1] > vb[3]: continue
        vois.append(dict(nom=o["nom"], pt=centroid(o),
                         rings=[[(round(x, 5), round(y, 5)) for x, y in simplify(r, 0.0006)] for r in o["rings"]]))
    g["voisines"] = vois
    # routes principales et route du sujet
    try:
        rs = routes(_expand(vb, 1.15))
    except Exception as e:
        print("routes IGN indisponibles :", repr(e)[:200]); rs = []
    sujet = [r["pts"] for r in rs if it.get("route") and route_match(r["num"], it["route"])]
    g["routes"] = [dict(num=r["num"], imp=r["imp"], pts=simplify(r["pts"], 0.00008)) for r in rs if r["imp"] in ("1", "2", "3")]
    g["route_sujet"] = [simplify(p, 0.00005) for p in sujet]
    if it.get("route") and not sujet:
        print("!! route", it["route"], "introuvable autour de", c["nom"])
    pt = centre
    if sujet and not it.get("point"):
        pt = nearest_on(sujet, centre)          # l'endroit de la route le plus proche du centre de la commune
    g["pt"] = pt
    # photo aérienne : ~2,4 km de large autour du point, le zoom de la scène va jusqu'à ~1 km
    larg = float(it.get("largeur_vue_m", 2400))
    ob = box_around(pt, larg, aspect)
    g["vue_aerienne"] = ob
    try:
        g["ortho"] = ortho(ob, *ortho_px)
    except Exception as e:
        print("photo aérienne IGN indisponible :", repr(e)[:200])
    # photo de la commune (désactivable : "photo_lieu": false ; ou un fichier Commons précis : "photo_lieu": "File:…")
    if it.get("photo_lieu", True) is not False and not it.get("photo"):
        r = photo_commune(c["code"], it["photo_lieu"] if isinstance(it.get("photo_lieu"), str) else None)
        if r:
            g["photo"], g["photo_credit"] = r
    it["_geo"] = g
    return g
