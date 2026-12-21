# LE 71 Flash News — charte « jaune » (décembre 2026), style média social
#
# Activée par  "charte": "jaune"  dans l'épisode. Sans ce champ, le moteur garde la charte sombre de novembre.
#  - fond noir, un seul accent jaune (#FFD60A), rouge réservé aux alertes
#  - titres en Anton, textes en Inter gras
#  - nouveau logo : tuile jaune « 71 » penchée + FLASH NEWS
#  - barres de progression façon story, coupes rapides (plus de volets « breaking news »)
#  - sujet : carte 3D du 71 (vraies frontières) → zoom sur la commune (contours réels, routes IGN)
#            → photo aérienne IGN du lieu exact → photo de la commune animée (Wikimedia, crédit à l'écran)
#  - sous-titres mot à mot (le mot prononcé est surligné en jaune)
import math, os, cairo

L = None          # module le71 (donné par le moteur au moment du plan)
EP = {}

BG = (0.043, 0.043, 0.047)
CARD = (0.110, 0.110, 0.118)
CARD2 = (0.082, 0.082, 0.090)
Y = (1.0, 0.839, 0.039)
YD = (0.42, 0.35, 0.0)
WHITE = (1, 1, 1)
GREY = (0.682, 0.682, 0.698)
GREY2 = (0.557, 0.557, 0.576)
LINEC = (0.23, 0.23, 0.24)
REDA = (1.0, 0.231, 0.188)
ANTON = "Anton"
INTER = "Inter"

CX0, CY0, CW, CH = 40, 200, 1000, 740        # carte du sujet (la « card » de la maquette)


# ---------- petits outils ----------
def T(ctx, s, x, y, size, col, fam=INTER, align="l", alpha=1.0, bold=True):
    return L.text(ctx, s, x, y, fam, size, col, align, italic=False, bold=bold if fam == INTER else False, alpha=alpha)

def wrapj(ctx, s, size, maxw, fam=ANTON):
    return L.wrap(ctx, s, fam, size, maxw, italic=False, bold=(fam == INTER))

def width(ctx, s, size, fam=ANTON):
    L.font(ctx, fam, size, False, fam == INTER); return L.tw(ctx, s)

def rr(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2); ctx.new_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

def rrect(ctx, x, y, w, h, r, col, a=1.0):
    rr(ctx, x, y, w, h, r); ctx.set_source_rgba(*col, a); ctx.fill()

def pill(ctx, s, x, y, size, bg, fg, a=1.0, padx=None, fam=INTER):
    """pastille arrondie ; (x, y) = coin haut-gauche ; renvoie la largeur"""
    padx = padx or size * .75
    w = width(ctx, s, size, fam) + 2 * padx; h = size * 1.9
    rrect(ctx, x, y, w, h, h / 2, bg, a)
    T(ctx, s, x + padx, y + h / 2 + size * .36, size, fg, fam, alpha=a)
    return w

def tuile(ctx, x, y, s, a=1.0, le=True):
    """logo : tuile jaune penchée « 71 » ; (x, y) = centre ; s = côté en px"""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(-5))
    ctx.push_group()
    rrect(ctx, -s / 2, -s / 2, s, s, s * .2, Y)
    if le and s >= 90:
        T(ctx, "71", s * .02, s * .37, s * .70, BG, ANTON, "c")
        T(ctx, "LE", -s / 2 + s * .1, -s / 2 + s * .19, s * .11, BG, INTER)
    else:
        T(ctx, "71", 0, s * .30, s * .78, BG, ANTON, "c")
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def pin(ctx, x, y, s=1.0, a=1.0):
    """repère rouge à pointe en (x, y)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(0, 0)
    ctx.curve_to(-7, -14, -24, -30, -24, -48); ctx.arc(0, -48, 24, math.pi, 2 * math.pi)
    ctx.curve_to(24, -30, 7, -14, 0, 0); ctx.close_path()
    ctx.set_source_rgba(*REDA, a); ctx.fill_preserve(); ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(4); ctx.stroke()
    L.circ(ctx, 0, -48, 9, WHITE, a); ctx.restore()

def pin_icon(ctx, x, y, s, col):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.new_path()
    ctx.move_to(0, 9); ctx.curve_to(-3, 5, -8, 1, -8, -3); ctx.arc(0, -3, 8, math.pi, 2 * math.pi); ctx.curve_to(8, 1, 3, 5, 0, 9)
    ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill(); ctx.restore()

def fond(ctx):
    L.rect(ctx, 0, 0, L.W, L.H, BG)

def entree(ctx, t, dur):
    """coupe franche : bref fondu au noir en début et fin de scène"""
    a = 1 - L.eo(L.prog(t, 0, .18))
    if a > 0: L.rect(ctx, 0, 0, L.W, L.H, BG, a)
    b = L.prog(t, dur - .14, dur - 1 / L.FPS)
    if b > 0: L.rect(ctx, 0, 0, L.W, L.H, BG, b)

PARTS = []        # clés des parties affichées dans les barres de progression
def barres(ctx, key, t, dur):
    if key not in PARTS: return
    n = len(PARTS); i = PARTS.index(key); gap = 12; x0 = 40; w = (L.W - 80 - gap * (n - 1)) / n
    for k in range(n):
        x = x0 + k * (w + gap)
        rrect(ctx, x, 46, w, 8, 4, (0.23, 0.23, 0.24))
        f = 1 if k < i else (L.clamp(t / dur) if k == i else 0)
        if f > 0: rrect(ctx, x, 46, max(8, w * f), 8, 4, WHITE)

def highlight_words(ctx, lines, x, y, size, lh, col, words, alpha=1.0, align="l", maxw=None):
    """lignes en Anton ; les mots de `words` (minuscules) sur fond jaune"""
    ws = [w.lower() for w in (words or [])]
    for ln in lines:
        L.font(ctx, ANTON, size, False, False)
        lw = L.tw(ctx, ln); cx = x - lw / 2 if align == "c" else x
        for wd in ln.split(" "):
            ww = L.tw(ctx, wd); sp = L.tw(ctx, " ")
            hit = wd.lower().strip(",.;:!?«»") in ws
            if hit:
                rrect(ctx, cx - size * .1, y - size * .97, ww + size * .2, size * 1.12, size * .14, Y, alpha)
                T(ctx, wd, cx, y, size, BG, ANTON, alpha=alpha)
            else:
                T(ctx, wd, cx, y, size, col, ANTON, alpha=alpha)
            cx += ww + sp
        y += lh
    return y


# ---------- géographie ----------
_DEP = None
def dep_lonlat():
    """contour exact du 71 en (lon, lat), déduit de d71.json"""
    global _DEP
    if _DEP is None:
        m = L.M(); _DEP = [((px / m["sc"] + m["x0"]) / m["k"], -(py / m["sc"] + m["y0"])) for px, py in m["pts"]]
    return _DEP

def dep_bbox():
    d = dep_lonlat(); xs = [p[0] for p in d]; ys = [p[1] for p in d]
    return (min(xs), min(ys), max(xs), max(ys))

def fit_view(b, aspect, k=1.0):
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; kx = math.cos(math.radians(cy))
    w, h = (b[2] - b[0]) * kx * k, (b[3] - b[1]) * k
    if w / h < aspect: w = h * aspect
    else: h = w / aspect
    return (cx, cy, w)          # centre + largeur « au sol » (en degrés de latitude équivalents)

def lerp_view(a, b, u):
    """zoom de la vue a vers la vue b : la largeur varie en logarithme et le centre converge vers b
    au rythme du zoom, si bien que le lieu visé reste à l'écran pendant tout le mouvement"""
    w = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * u)
    k = 0.0 if a[2] == b[2] else (w - b[2]) / (a[2] - b[2])
    return (b[0] + (a[0] - b[0]) * k, b[1] + (a[1] - b[1]) * k, w)

def camera(view, x, y, w, h):
    cx, cy, vw = view; kx = math.cos(math.radians(cy)); s = w / vw
    return lambda lon, lat: (x + w / 2 + (lon - cx) * kx * s, y + h / 2 - (lat - cy) * s)

def path_ll(ctx, f, pts, close=True):
    ctx.new_path(); first = True
    for q in pts:
        X, Yy = f(q[0], q[1])
        (ctx.move_to if first else ctx.line_to)(X, Yy); first = False
    if close: ctx.close_path()

def map3d_j(ctx, cx, cy, w, t, grow=1.0, ky=.6, sway=True, villes=True, maxx=None):
    """carte 3D du 71 (contour exact), en jaune ; renvoie lon,lat -> écran"""
    m = L.M(); hh = m["h"]; g = L.clamp(grow)
    ws = w * (.84 + .16 * g)
    a = math.radians(-5 + (4 * math.sin(t * .7) if sway else 0)); ca, sa = math.cos(a), math.sin(a)
    D = w * .075 * g
    def f(px, py, lift=0.0):
        u, v = px - .5, py - hh / 2
        u, v = u * ca - v * sa, u * sa + v * ca
        k = 1 + v * .30
        return (cx + u * ws * k, cy + v * ws * ky * k - lift)
    to_xy = lambda lon, lat: f(*L.proj(lon, lat), D)
    if g <= 0: return to_xy
    pts = m["pts"]
    def path(lift, step=1):
        P = pts[::step]; ctx.new_path(); ctx.move_to(*f(P[0][0], P[0][1], lift))
        for q in P[1:]: ctx.line_to(*f(q[0], q[1], lift))
        ctx.close_path()
    ctx.push_group()
    path(-22, 4); ctx.set_source_rgba(0, 0, 0, .55); ctx.fill()
    n = max(1, int(D / 3))
    for i in range(n + 1):
        k = i / n; path(D * k, 3); ctx.set_source_rgb(.30 + .35 * k, .24 + .30 * k, 0.0); ctx.fill()
    path(D)
    lg = cairo.LinearGradient(cx, cy - ws * .3, cx, cy + ws * .3)
    lg.add_color_stop_rgb(0, 1, .90, .30); lg.add_color_stop_rgb(1, *Y)
    ctx.set_source(lg); ctx.fill_preserve()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_source_rgb(1, .95, .62); ctx.set_line_width(max(3, w * .005)); ctx.stroke()
    if villes and g > .9:
        for nom, lon, lat in L.MAINV:
            x, y = to_xy(lon, lat)
            if maxx and x + 12 + width(ctx, nom, 24, INTER) > maxx - 10: continue
            L.circ(ctx, x, y, 6, BG)
            wn = width(ctx, nom, 24, INTER)
            rrect(ctx, x + 6, y - 15, wn + 14, 32, 8, Y, .9)       # fond jaune : lisible même hors de la carte
            T(ctx, nom, x + 13, y + 9, 24, BG)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(L.clamp(g * 1.8))
    return to_xy

_IMG = {}
def img(path):
    if path not in _IMG:
        _IMG[path] = cairo.ImageSurface.create_from_png(path)
    return _IMG[path]

def cover_img(ctx, path, x, y, w, h, z=1.0, px=0.0, py=0.0, a=1.0):
    """image en mode « cover » dans le rectangle, zoom z et décalage (px, py) en fraction"""
    s = img(path); iw, ih = s.get_width(), s.get_height()
    k = max(w / iw, h / ih) * z
    ctx.save(); rr(ctx, x, y, w, h, 0); ctx.clip()
    ctx.translate(x + (w - iw * k) / 2 + px * w, y + (h - ih * k) / 2 + py * h); ctx.scale(k, k)
    ctx.set_source_surface(s, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint_with_alpha(a); ctx.restore()


# ---------- la séquence carte d'un sujet ----------
def seq_times(dur):
    k = L.clamp(dur / 12.0, .62, 1.0)
    return 1.5 * k, 3.4 * k, 6.2 * k          # fin carte 3D, fin zoom commune, fin photo aérienne

def draw_lieu(ctx, t, dur, it):
    g = it.get("_geo") or {}
    x, y, w, h = CX0, CY0, CW, CH
    aspect = w / h
    tA, tB, tC = seq_times(dur)
    has_photo = bool(it.get("photo") and os.path.exists(it["photo"])) or bool(g.get("photo") and os.path.exists(g.get("photo", "")))
    if not g: tB = tC = dur + 1
    ctx.save(); rr(ctx, x, y, w, h, 44); ctx.clip()
    L.rect(ctx, x, y, w, h, CARD2)
    pt = tuple(g.get("pt") or it["lonlat"])
    # A — carte 3D du département
    aA = 1 - L.prog(t, tA - .3, tA + .1)
    if aA > 0:
        ctx.push_group()
        to_xy = map3d_j(ctx, x + w / 2 - 10, y + h / 2 + 30, 720, t, L.eo(L.prog(t, 0, .8)), villes=True, maxx=x + w)
        pp = L.prog(t, .55, 1.0)
        if pp > 0:
            sx, sy = to_xy(*pt)
            rp = (t * .9) % 1
            ctx.save(); ctx.translate(sx, sy); ctx.scale(1, .6); ctx.new_path()
            ctx.set_source_rgba(*REDA, 1 - rp); ctx.set_line_width(6); ctx.arc(0, 0, 14 + rp * 60, 0, 2 * math.pi); ctx.stroke(); ctx.restore()
            pin(ctx, sx, sy - 140 * (1 - L.eback(pp)), 1.2)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(aA)
    # B / C — vue à plat : zoom du département vers la commune, puis photo aérienne
    if t > tA - .3 and g:
        vd = fit_view(dep_bbox(), aspect, 1.08)
        vc = fit_view(g["vue_commune"], aspect)
        va = fit_view(g["vue_aerienne"], aspect)
        vz = (va[0], va[1], va[2] * .62)                       # zoom final, au plus près du lieu
        if t < tB - .8: view = lerp_view(vd, vc, L.eio(L.prog(t, tA - .3, tB - .8)))
        elif t < tB + .2: view = lerp_view(vc, va, L.eio(L.prog(t, tB - .8, tB + .2)))
        else: view = lerp_view(va, vz, L.eo(L.prog(t, tB + .2, tC if has_photo else dur)))
        f = camera(view, x, y, w, h)
        aB = L.prog(t, tA - .3, tA + .1)
        ctx.push_group()
        L.rect(ctx, x, y, w, h, CARD2)
        # département et communes voisines
        path_ll(ctx, f, dep_lonlat()); ctx.set_source_rgb(*CARD); ctx.fill_preserve()
        ctx.set_source_rgba(*Y, .7); ctx.set_line_width(3); ctx.stroke()
        zv = L.prog(t, tA, tB - .6)
        if zv > 0:
            for v in g.get("voisines", []):
                for r in v["rings"]:
                    path_ll(ctx, f, r); ctx.set_source_rgba(0.29, 0.29, 0.30, zv); ctx.set_line_width(1.6); ctx.stroke()
        # routes principales
        for r in g.get("routes", []):
            if r["imp"] not in ("1", "2"): continue
            path_ll(ctx, f, r["pts"], False); ctx.set_source_rgba(0.40, 0.40, 0.42, zv); ctx.set_line_width(4 if r["imp"] == "1" else 2.5); ctx.stroke()
        # commune du sujet
        fz = 1 - L.prog(t, tB - .8, tB - .1)            # le remplissage s'efface quand on plonge vers le lieu
        for r in g.get("commune", []):
            path_ll(ctx, f, r); ctx.set_source_rgba(*Y, (.30 * zv + .1) * fz); ctx.fill_preserve()
            ctx.set_source_rgba(*Y, 1); ctx.set_line_width(4); ctx.stroke()
        # photo aérienne IGN
        aC = L.eo(L.prog(t, tB, tB + .5))
        if aC > 0 and g.get("ortho") and os.path.exists(g["ortho"]):
            b = g["vue_aerienne"]; (X0, Y0), (X1, Y1) = f(b[0], b[3]), f(b[2], b[1])
            s = img(g["ortho"]); ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
            ctx.translate(X0, Y0); ctx.scale((X1 - X0) / s.get_width(), (Y1 - Y0) / s.get_height())
            ctx.set_source_surface(s, 0, 0); ctx.get_source().set_filter(cairo.FILTER_GOOD); ctx.paint_with_alpha(aC); ctx.restore()
            L.rect(ctx, x, y, w, h, BG, .18 * aC)
            for r in g.get("commune", []):
                path_ll(ctx, f, r); ctx.set_source_rgba(*Y, .9 * aC); ctx.set_line_width(4); ctx.set_dash([14, 10]); ctx.stroke(); ctx.set_dash([])
        # route du sujet (A6, RCEA…) en jaune
        if g.get("route_sujet"):
            ar = L.prog(t, tA + .4, tB - .4)
            for ln in g["route_sujet"]:
                path_ll(ctx, f, ln, False); ctx.set_source_rgba(*BG, .6 * ar); ctx.set_line_width(16); ctx.stroke()
                path_ll(ctx, f, ln, False); ctx.set_source_rgba(*Y, ar); ctx.set_line_width(9); ctx.stroke()
        # nom de la commune (vue commune)
        nl = L.prog(t, tA + .6, tA + 1.0) * (1 - aC)
        if nl > 0:
            cxp, cyp = f(*pt)
            nm = it.get("label_carte", g.get("nom", it["commune"]))
            wl = width(ctx, nm, 36, INTER) + 36
            rrect(ctx, cxp + 36, cyp - 70, wl, 60, 14, WHITE, nl); T(ctx, nm, cxp + 54, cyp - 28, 36, BG, alpha=nl)
        # repère
        px_, py_ = f(*pt)
        pin(ctx, px_, py_, 1.1, a=L.prog(t, tA - .05, tA + .1))
        # étiquette du lieu précis + crédit IGN
        if aC > 0:
            lab = it.get("lieu_precis") or " · ".join(s for s in (it.get("route"), it.get("sens")) if s) or g.get("nom", "")
            if lab:
                wl = width(ctx, lab.upper(), 30, INTER) + 40
                lx = L.clamp(px_ - wl / 2, x + 20, x + w - 20 - wl); ly = py_ + 22
                if ly + 58 > y + h - 60: ly = py_ - 140
                rrect(ctx, lx, ly, wl, 58, 14, BG, .88 * aC); T(ctx, lab.upper(), lx + 20, ly + 40, 30, Y, alpha=aC)
            T(ctx, "Photo aérienne © IGN – BD ORTHO", x + 24, y + h - 22, 20, WHITE, alpha=.85 * aC)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(aB)
    # D — photo du lieu, animée (photo de terrain, sinon photo libre de la commune)
    if has_photo and t > tC - .5:
        path = it["photo"] if it.get("photo") and os.path.exists(it["photo"]) else g["photo"]
        aD = L.eo(L.prog(t, tC - .5, tC + .2))
        u = L.prog(t, tC - .5, dur)
        cover_img(ctx, path, x, y, w, h, z=1.06 + .12 * u, px=-.03 + .05 * u, py=.02 - .03 * u, a=aD)
        g2 = cairo.LinearGradient(0, y + h - 180, 0, y + h)
        g2.add_color_stop_rgba(0, 0, 0, 0, 0); g2.add_color_stop_rgba(1, 0, 0, 0, .75 * aD)
        ctx.set_source(g2); ctx.rectangle(x, y + h - 180, w, 180); ctx.fill()
        nm = it.get("label_photo") or g.get("nom", it["commune"])
        pill(ctx, nm.upper(), x + 24, y + 24, 24, BG, Y, a=aD * .92)
        cred = it.get("photo_credit") if it.get("photo") else g.get("photo_credit", "")
        if cred: T(ctx, cred, x + 24, y + h - 22, 20, WHITE, alpha=.85 * aD)
    ctx.restore()


# ---------- sous-titres mot à mot ----------
def _chunks(words, maxw, ctx, size):
    out, cur = [], []
    for i, wd in enumerate(words):
        test = " ".join([w for _, w in cur] + [wd])
        if cur and (len(cur) >= 7 or width(ctx, test, size, INTER) > maxw * 1.9):
            out.append(cur); cur = []
        cur.append((i, wd))
        if wd.endswith((".", "!", "?")) and len(cur) >= 3:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def sous_titres(ctx, t, dur, voix, x, y, maxw, size=50):
    """le mot prononcé est surligné ; minutage estimé d'après la longueur des mots (voix sur [0,15 s ; dur - 0,4 s])"""
    if not voix or not EP.get("sous_titres", True): return
    words = voix.split()
    lens = [len(w) + 2.5 + (6 if w.endswith((".", "!", "?", ":")) else 2 if w.endswith(",") else 0) for w in words]
    tot = sum(lens); t0, t1 = .15, max(.6, dur - .4)
    u = L.clamp((t - t0) / (t1 - t0)) * tot
    acc, cur = 0.0, len(words) - 1
    for i, l in enumerate(lens):
        if acc + l > u: cur = i; break
        acc += l
    ch = next((c for c in _chunks(words, maxw, ctx, size) if c[0][0] <= cur <= c[-1][0]), None)
    if not ch: return
    # mise en lignes du morceau
    lines, ln = [], []
    for i, wd in ch:
        test = " ".join([w for _, w in ln] + [wd])
        if ln and width(ctx, test, size, INTER) > maxw: lines.append(ln); ln = []
        ln.append((i, wd))
    if ln: lines.append(ln)
    lh = size * 1.32
    for li, ln in enumerate(lines[:2]):
        cx = x; yy = y + li * lh
        for i, wd in ln:
            ww = width(ctx, wd, size, INTER); sp = width(ctx, " ", size, INTER)
            if i == cur:
                rrect(ctx, cx - 8, yy - size * .86, ww + 16, size * 1.12, 12, Y)
                T(ctx, wd, cx, yy, size, BG)
            else:
                L.rect(ctx, cx - 4, yy - size * .86, ww + sp + 4, size * 1.12, BG, .55)
                T(ctx, wd, cx, yy, size, WHITE if i < cur else (0.86, 0.86, 0.88))
            cx += ww + sp


# ---------- scènes ----------
def fmt_label():
    if EP.get("label"): return EP["label"]
    return {"matin": "LE RÉVEIL 71", "soir": "LE 20H DU 71", "special": "FLASH SPÉCIAL", "meteo": "LA MÉTÉO DU 71",
            "alerte": "ALERTE 71", "debat": "LE GRAND DÉBAT"}.get(EP.get("format"), "FLASH NEWS")

def mini_logo(ctx, x, y, a=1.0):
    tuile(ctx, x + 40, y + 40, 80, a, le=False)
    T(ctx, "FLASH NEWS", x + 104, y + 38, 40, WHITE, ANTON, alpha=a)
    T(ctx, (fmt_label() + " · " + EP.get("date_label", "")).upper(), x + 106, y + 74, 22, Y, alpha=a)

def scene_intro(ctx, t, dur):
    """générique identique (1,5 s) puis l'accroche du jour"""
    fond(ctx)
    acc = EP.get("accroche")
    k = L.eio(L.prog(t, 1.4, 1.8)) if acc else 0.0
    # générique : la tuile tombe, FLASH NEWS glisse, SAÔNE-ET-LOIRE apparaît
    ga = 1 - k
    if ga > 0:
        p = L.eback(L.prog(t, .05, .5)); s = 300 * max(p, .01)
        ctx.save(); ctx.translate(0, -60 * k)
        tuile(ctx, 300, 860, s, ga)
        b = L.eo(L.prog(t, .35, .8))
        T(ctx, "FLASH", 490 - 80 * (1 - b), 840, 150, WHITE, ANTON, alpha=b * ga)
        T(ctx, "NEWS", 490 - 80 * (1 - b), 980, 150, WHITE, ANTON, alpha=b * ga)
        c = L.prog(t, .7, 1.0)
        L.circ(ctx, 172, 1102, 12, REDA, c * ga); T(ctx, "SAÔNE-ET-LOIRE", 198, 1114, 40, Y, alpha=c * ga)
        ctx.restore()
    if acc and k > 0:
        mini_logo(ctx, 60, 200, k)
        tag = EP.get("accroche_tag", "À LA UNE")
        L.circ(ctx, 0, 0, 0, BG)
        wt = width(ctx, tag, 30, INTER) + 90
        rrect(ctx, 60 - 200 * (1 - k), 420, wt, 62, 31, REDA, k)
        L.circ(ctx, 60 - 200 * (1 - k) + 34, 451, 8, WHITE, k)
        T(ctx, tag, 60 - 200 * (1 - k) + 54, 463, 30, WHITE, alpha=k)
        size = 150
        lines = wrapj(ctx, acc.upper(), size, L.SAFE_R - 80)
        while (len(lines) > 4 or any(width(ctx, l, size) > L.SAFE_R - 80 for l in lines)) and size > 90:
            size -= 8; lines = wrapj(ctx, acc.upper(), size, L.SAFE_R - 80)
        yy = 540 + size * .9
        for i, ln in enumerate(lines):
            lp = L.eo(L.prog(t, 1.55 + i * .1, 1.9 + i * .1))
            highlight_words(ctx, [ln], 60 + 50 * (1 - lp), yy, size, size, WHITE, EP.get("surligne"), lp); yy += size * 1.2
        sous_titres(ctx, t, dur, EP["voix"]["intro"], 60, min(yy + 80, 1460), L.SAFE_R - 80)
    entree(ctx, t, dur)

def scene_ouverture(ctx, t, dur):
    fond(ctx); barres(ctx, "ouverture", t, dur)
    mini_logo(ctx, 60, 100)
    f = dict(L.FORMATS[EP["format"]])
    if EP.get("titre"): f["title"] = EP["titre"]
    p = L.eo(L.prog(t, .1, .5)); yy = 330
    for ln in f["title"]:
        T(ctx, ln, 60 - 60 * (1 - p), yy, 130, WHITE, ANTON, alpha=p); yy += 128
    T(ctx, "AU SOMMAIRE", 62, yy - 40, 26, GREY2, alpha=L.prog(t, .4, .7))
    items = EP.get("sommaire_items") or EP["items"]
    yy += 20
    for i, it in enumerate(items):
        rp = L.eo(L.prog(t, .6 + i * .25, .95 + i * .25))
        if rp <= 0: yy += 92; continue
        T(ctx, str(i + 1), 62 + 80 * (1 - rp), yy + 18, 64, Y, ANTON, alpha=rp)
        s = wrapj(ctx, it.get("short", it["title"]), 40, L.SAFE_R - 180, INTER)[0]
        T(ctx, s, 130 + 80 * (1 - rp), yy + 10, 40, WHITE, alpha=rp)
        yy += 92
    top = yy + 10; mw = 880
    avail = L.SAFE_B - 40 - top
    if L.map3d_h(mw) > avail: mw *= avail / L.map3d_h(mw)
    to_xy = map3d_j(ctx, 500, top + L.map3d_h(mw) / 2 + mw * .05, mw, t, L.eo(L.prog(t, .6, 1.4)), villes=False)
    seen = set(); k = 0
    for it in EP["items"]:
        lbl = it.get("label_carte", it["commune"])
        if lbl in seen: continue
        seen.add(lbl)
        pp = L.prog(t, 1.4 + k * .2, 1.8 + k * .2)
        if pp > 0:
            x0, y0 = to_xy(*tuple((it.get("_geo") or {}).get("pt") or it["lonlat"]))
            pin(ctx, x0, y0 - 120 * (1 - L.eback(pp)), .9)
            wl = width(ctx, lbl, 30, INTER) + 32
            lx = L.clamp(x0 + 24, 20, L.SAFE_R - wl); lb = L.eo(L.prog(t, 1.6 + k * .2, 1.9 + k * .2))
            rrect(ctx, lx, y0 - 92, wl, 52, 14, BG, .9 * lb); T(ctx, lbl, lx + 16, y0 - 56, 30, WHITE, alpha=lb)
        k += 1
    entree(ctx, t, dur)

def scene_item(ctx, t, dur, it, idx, total, key):
    fond(ctx); barres(ctx, key, t, dur)
    # pastille du lieu
    g = it.get("_geo") or {}
    lab = (it.get("label_carte") or g.get("nom") or it["commune"]).upper()
    if it.get("route"): lab += " · " + it["route"].upper()
    wl = width(ctx, lab, 28, INTER) + 84
    rrect(ctx, 40, 104, wl, 60, 30, Y); pin_icon(ctx, 74, 132, 1.6, BG); T(ctx, lab, 96, 144, 28, BG)
    T(ctx, f"SUJET {idx}/{total}", 40 + wl + 22, 144, 26, GREY)
    draw_lieu(ctx, t, dur, it)
    # titre
    TW = L.SAFE_R - 60
    size = 92
    lines = wrapj(ctx, it["title"].upper(), size, TW)
    while (len(lines) > 3 or any(width(ctx, l, size) > TW for l in lines)) and size > 60:
        size -= 6; lines = wrapj(ctx, it["title"].upper(), size, TW)
    tp = L.eo(L.prog(t, .25, .7))
    yy = CY0 + CH + 70 + size * .86
    yy = highlight_words(ctx, lines, 60, yy + 30 * (1 - tp), size, size * 1.2, WHITE, it.get("surligne"), tp)
    band = it.get("band", "")
    info = " · ".join(s for s in (band.upper(), ) if s)
    yy += -size * 1.2 + 64
    if info: T(ctx, info, 62, yy, 28, Y, alpha=L.prog(t, .5, .9)); yy += 46
    if it.get("source"):
        T(ctx, "Source : " + it["source"], 62, yy, 24, GREY2, alpha=L.prog(t, .6, 1.0)); yy += 30
    sous_titres(ctx, t, dur, it.get("voix", ""), 60, min(max(yy + 100, 1330), 1460), TW)
    entree(ctx, t, dur)

def scene_meteo_carte(ctx, t, dur, key="meteo_jour"):
    mt = EP["meteo"]
    fond(ctx); barres(ctx, key, t, dur)
    mini_logo(ctx, 60, 100)
    p = L.eo(L.prog(t, .1, .5))
    T(ctx, mt.get("titre1", "LA MÉTÉO"), 60 - 60 * (1 - p), 360, 140, WHITE, ANTON, alpha=p)
    T(ctx, mt.get("titre2", "DE LA SEMAINE" if EP["format"] == "meteo" else "DU JOUR"), 60 - 60 * (1 - p), 500, 140, Y, ANTON, alpha=p)
    if mt.get("periode"): pill(ctx, mt["periode"].upper(), 62, 540, 28, WHITE, BG, a=L.prog(t, .4, .8))
    to_xy = map3d_j(ctx, 490, 1060, 880, t, L.eo(L.prog(t, .5, 1.4)), ky=.9, sway=False, villes=False)
    anc = [to_xy(*v["lonlat"]) for v in mt["villes"]]
    pos = [[x + v.get("decal", [0, 0])[0], y + v.get("decal", [0, 0])[1]] for (x, y), v in zip(anc, mt["villes"])]
    BW, BH = 150, 210
    for _ in range(80):
        moved = False
        for a in range(len(pos)):
            for b in range(a + 1, len(pos)):
                dx = pos[b][0] - pos[a][0]; dy = pos[b][1] - pos[a][1]
                ox = BW - abs(dx); oy = BH - abs(dy)
                if ox > 0 and oy > 0:
                    moved = True
                    if ox * 1.6 < oy or abs(dx) > abs(dy):
                        s_ = (1 if dx >= 0 else -1) * (ox / 2 + 2); pos[a][0] -= s_; pos[b][0] += s_
                    else:
                        s_ = (1 if dy >= 0 else -1) * (oy / 2 + 2); pos[a][1] -= s_; pos[b][1] += s_
        for q in pos: q[0] = min(max(q[0], 90), L.SAFE_R - 80)
        if not moved: break
    for i, v in enumerate(mt["villes"]):
        pp = L.eback(L.prog(t, 1.4 + i * .18, 1.8 + i * .18))
        if pp <= 0: continue
        (ax, ay), (x0, y0) = anc[i], pos[i]
        if abs(x0 - ax) + abs(y0 - ay) > 12:
            ctx.save(); ctx.set_source_rgba(1, 1, 1, .85 * min(pp, 1)); ctx.set_line_width(4)
            ctx.move_to(ax, ay); ctx.line_to(x0, y0 + 4); ctx.stroke(); ctx.restore()
            L.circ(ctx, ax, ay, 9, BG, min(pp, 1))
        ctx.save(); ctx.translate(x0, y0); ctx.scale(pp, pp)
        rrect(ctx, -70, -112, 140, 196, 24, BG, .92)
        L.wx_icon(ctx, 0, -66, 1.0, v["ciel"], t)
        T(ctx, v.get("label", v["nom"]), 0, 8, 26, WHITE, align="c")
        T(ctx, f"{v['tmax']}°", 0, 74, 60, Y, ANTON, "c")
        ctx.restore()
    T(ctx, "Source : " + mt.get("source", "Météo-France"), 60, 1540, 24, GREY2)
    entree(ctx, t, dur)

def scene_meteo_semaine(ctx, t, dur):
    mt = EP["meteo"]
    fond(ctx); barres(ctx, "semaine", t, dur)
    mini_logo(ctx, 60, 100)
    T(ctx, "JOUR PAR JOUR", 60, 340, 120, WHITE, ANTON)
    T(ctx, mt.get("sous_titre", "Températures max / min en Saône-et-Loire"), 62, 400, 30, GREY)
    days = mt["jours"]; n = len(days); rh = (L.SAFE_B - 450) / n; RW = L.SAFE_R - 60
    for i, d in enumerate(days):
        rp = L.eo(L.prog(t, .4 + i * .2, .8 + i * .2))
        if rp <= 0: continue
        yy = 450 + i * rh; dx = 160 * (1 - rp)
        rrect(ctx, 60 + dx, yy, RW, rh - 16, 22, CARD, rp)
        T(ctx, d["jour"].upper(), 92 + dx, yy + rh / 2 + 6, 40, WHITE, alpha=rp)
        ctx.save(); ctx.translate(dx, 0); L.wx_icon(ctx, 470, yy + rh / 2 - 14, 1.1, d["ciel"], t); ctx.restore()
        T(ctx, f"{d['tmax']}°", 740 + dx, yy + rh / 2 + 22, 72, Y, ANTON, "r", alpha=rp)
        T(ctx, f"{d['tmin']}°", 880 + dx, yy + rh / 2 + 18, 52, GREY, ANTON, "r", alpha=rp)
    entree(ctx, t, dur)

def scene_fin(ctx, t, dur):
    fond(ctx); barres(ctx, "fin", t, dur)
    q = L.eo(L.prog(t, .1, .5))
    T(ctx, "À VOUS LA PAROLE", 62, 250, 30, Y, alpha=q)
    if EP.get("question"):
        size = 120; lines = wrapj(ctx, EP["question"].upper(), size, L.SAFE_R - 80)
        while len(lines) > 4 and size > 80: size -= 8; lines = wrapj(ctx, EP["question"].upper(), size, L.SAFE_R - 80)
        yy = 290 + size * .9
        yy = highlight_words(ctx, lines, 60 - 40 * (1 - q), yy, size, size * 1.2, WHITE, EP.get("surligne_question"), q)
        T(ctx, "Répondez en commentaire", 62, yy + 20, 36, GREY, alpha=L.prog(t, .4, .8))
    b = L.eo(L.prog(t, .6, 1.0)); by = 1000 + 40 * (1 - b)
    tuile(ctx, 140, by + 80, 170, b)
    T(ctx, "FLASH NEWS", 260, by + 76, 64, WHITE, ANTON, alpha=b)
    T(ctx, "@flashnews71000", 262, by + 122, 30, GREY, alpha=b)
    c = L.eo(L.prog(t, .9, 1.3)); bounce = abs(math.sin(t * math.pi)) * 10
    ab = pill(ctx, "+  Abonnez-vous", 60, 1240 - bounce, 40, WHITE, BG, a=c)
    T(ctx, EP.get("partage", "Partagez autour de vous"), 62, 1390, 34, WHITE, alpha=L.prog(t, 1.1, 1.5))
    nxt = EP.get("fin_ecran") or {"matin": "Rendez-vous ce soir à 20h", "soir": "Rendez-vous demain matin", "meteo": "Bonne semaine à tous",
                                  "special": "Rendez-vous au prochain flash", "alerte": "Restez prudents",
                                  "debat": "Rendez-vous au prochain débat"}.get(EP["format"], "")
    if nxt:
        a = L.prog(t, 1.3, 1.7); wn = width(ctx, nxt, 30, INTER) + 48
        rrect(ctx, 60, 1450, wn, 70, 18, CARD, a); T(ctx, nxt, 84, 1496, 30, WHITE, alpha=a)
    entree(ctx, t, dur)

def scene_alerte(ctx, t, dur):
    on = int(t * 4) % 2
    L.rect(ctx, 0, 0, L.W, L.H, REDA); L.rect(ctx, 0, 0, L.W, L.H, (.6, .05, .04), .3 if on else 0)
    tuile(ctx, 160, 300, 160)
    p = L.eback(L.prog(t, .1, .45))
    ctx.save(); ctx.translate(60, 760); ctx.scale(max(p, .01), max(p, .01))
    T(ctx, "ALERTE", 0, 0, 260, WHITE, ANTON); T(ctx, "INFO 71", 0, 240, 200, BG, ANTON); ctx.restore()
    it = EP["items"][0]; r = L.eo(L.prog(t, .5, .9))
    for i, ln in enumerate(wrapj(ctx, it.get("short", it["title"]).upper(), 90, L.SAFE_R - 80)[:3]):
        T(ctx, ln, 62, 1200 + i * 96 + 30 * (1 - r), 90, WHITE, ANTON, alpha=r)
    T(ctx, (EP.get("date_label", "") + "  ·  " + it.get("commune", "")).upper(), 62, 1530, 32, WHITE, alpha=r)
    entree(ctx, t, dur)

def scene_couverture(ctx, t=0, dur=0):
    """1re image (TikTok) : titre = info principale ; coin bas-gauche (compteur de vues) laissé vide"""
    cv = EP.get("couverture") or {}
    if not isinstance(cv, dict): cv = {}
    it = (EP.get("items") or [{}])[0]; g = it.get("_geo") or {}
    alerte = EP["format"] == "alerte"
    titre = cv.get("titre") or (it.get("title") if alerte else EP.get("accroche")) or it.get("short") or it.get("title") or fmt_label()
    lieu = cv.get("lieu", it.get("commune", "Saône-et-Loire"))
    fond(ctx)
    # visuel : photo de terrain > photo de la commune > photo aérienne > carte 3D
    photo = cv.get("photo") or it.get("photo")
    if not (photo and os.path.exists(photo)):
        # fait de route : la photo aérienne du lieu exact ; sinon la photo de la commune
        cands = [g.get("ortho"), g.get("photo")] if it.get("route") else [g.get("photo"), g.get("ortho")]
        photo = next((c for c in cands if c and os.path.exists(c)), None)
    vy, vh = 240, 760
    perso = cv.get("photo") or it.get("photo")
    if sat_actif() and not (perso and os.path.exists(perso)):
        sat_couverture(ctx, it if it.get("_sat") and cv.get("carte") != "departement" else None, vy, vh)
    elif photo:
        cover_img(ctx, photo, 0, vy, L.W, vh)
    else:
        map3d_j(ctx, L.W / 2, vy + vh / 2 + 40, 900, 0, 1.0, sway=False, villes=False)
    gr = cairo.LinearGradient(0, vy + vh - 260, 0, vy + vh)
    gr.add_color_stop_rgba(0, *BG, 0); gr.add_color_stop_rgba(1, *BG, 1)
    ctx.set_source(gr); ctx.rectangle(0, vy + vh - 260, L.W, 260); ctx.fill()
    tuile(ctx, 106, vy + 86, 92, le=False)
    pill(ctx, fmt_label(), 172, vy + 58, 28, REDA if alerte else WHITE, WHITE if alerte else BG)
    # titre : le plus gros possible, 2 à 3 lignes
    top, bot = vy + vh - 40, 1490
    best = None
    for size in range(200, 92, -6):
        ls = wrapj(ctx, titre.upper(), size, 980)
        if len(ls) <= 3 and all(width(ctx, l, size) <= 980 for l in ls) and (len(ls) - 1) * size * 1.2 + size * .9 <= bot - top:
            best = (size, ls); break
    size, ls = best or (92, wrapj(ctx, titre.upper(), 92, 980)[:3])
    yy = top + size * .9
    highlight_words(ctx, ls, 50, yy, size, size * 1.2, WHITE, cv.get("surligne") or EP.get("surligne"))
    # bande du bas : à droite le lieu et la date, à gauche RIEN
    L.rect(ctx, 0, 1500, L.W, 420, BG)
    if lieu:
        s = 56
        while width(ctx, lieu, s, INTER) > L.W - 440 - 60 and s > 30: s -= 4
        pin_icon(ctx, L.W - 60 - width(ctx, lieu, s, INTER) - 34, 1592, 1.9, Y)
        T(ctx, lieu, L.W - 50, 1606, s, WHITE, align="r")
    T(ctx, EP.get("date_label", ""), L.W - 50, 1656, 30, GREY, align="r")
    T(ctx, "@flashnews71000", L.W / 2, 1800, 34, GREY2, align="c")


# ====================================================================================================
# STYLE « SATELLITE » (demande de l'éditeur, 21 déc. 2026) — style par défaut de TOUTES les vidéos, en charte jaune
#   une seule caméra au-dessus des vraies photos aériennes IGN, qui vole d'une commune à l'autre sans coupure ;
#   commune(s) en relief jaune, tracé réel de la route ; fiche : titre surligné + 2 ou 3 points calés sur la voix.
#   Champs d'un sujet : "points": [["Titre court", "précision", "mot de la voix"], …]  (3e élément facultatif)
#                       "communes": ["Blanzy", "Torcy"]  (sujet entre plusieurs communes)
# Sans OpenCV ou sans images IGN, le moteur revient aux scènes jaunes précédentes (message dans la console).
# ====================================================================================================
_KX, _KM = math.cos(math.radians(46.65)), 111.32
DEPV = (4.54, 46.66)
_TIL = {}

def _sm(x):
    x = L.clamp(x); return x * x * x * (x * (6 * x - 15) + 10)

def sat_actif():
    if not (EP.get("_sat_dep")): return False
    try:
        import cv2, numpy  # noqa
        return True
    except ImportError:
        return False

def _tuile_sat(path):
    import cv2
    if path not in _TIL:
        im = cv2.imread(path); _TIL[path] = None if im is None else cv2.GaussianBlur(im, (0, 0), .7)
    return _TIL[path]

def sat_ground(ctx, v, dim, tiles):
    """peint les photos aériennes pour la vue v = (lon, lat, largeur km, y écran du centre)"""
    import cv2, numpy as np
    cv2.setNumThreads(1)
    lon, lat, w, fy = v; s = L.W / w; todo = []
    for k, clon, clat, path in sorted(tiles, key=lambda a: a[0]):          # de la plus fine à la plus large
        hw, hh = k * s / 2, k * 16 / 9 * s / 2
        cx, cy = L.W / 2 + (clon - lon) * _KX * _KM * s, fy - (clat - lat) * _KM * s
        a = L.clamp(min(hw - cx, hh - cy, cx + hw - L.W, cy + hh - L.H) / 90)
        if k == EP["_sat_dep"][-1][0]: a = 1.0
        if a <= 0: continue
        im = _tuile_sat(path)
        if im is None: continue
        todo.append((im, a, cx - hw, cy - hh, 2 * hw / im.shape[1]))
        if a >= 1: break
    out = None
    for im, a, x0, y0, z in reversed(todo):
        g = cv2.warpAffine(im, np.float32([[z, 0, x0], [0, z, y0]]), (L.W, L.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        out = g if out is None else cv2.addWeighted(g, a, out, 1 - a, 0)
    if out is None: fond(ctx); return
    buf = cv2.cvtColor(cv2.convertScaleAbs(out, alpha=dim), cv2.COLOR_BGR2BGRA)
    sf = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_RGB24, L.W, L.H, L.W * 4)
    ctx.set_source_surface(sf, 0, 0); ctx.paint(); ctx.set_source_rgb(0, 0, 0); sf.finish()
    for y0, y1, a in ((0, 300, .7), (L.H, 1350, .75)):
        lg = cairo.LinearGradient(0, y0, 0, y1); lg.add_color_stop_rgba(0, 0, 0, 0, a); lg.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.set_source(lg); ctx.paint()
    T(ctx, "Images aériennes : IGN", L.W - 40, 76, 24, WHITE, align="r", alpha=.75, bold=False)

def sat_xy(v):
    lon, lat, w, fy = v; s = L.W / w
    return lambda a, b: (L.W / 2 + (a - lon) * _KX * _KM * s, fy - (b - lat) * _KM * s)

def vol(A, B, u):
    """vue entre A et B (u de 0 à 1) ; la caméra prend de la hauteur si les deux lieux sont éloignés"""
    e = _sm(u); d = math.hypot((B[0] - A[0]) * _KX, B[1] - A[1]) * _KM
    haut = max(0.0, math.log(max(d * 1.7, 1e-6) / math.sqrt(A[2] * B[2]))) if max(A[2], B[2]) < d * 1.7 else 0.0
    w = math.exp(math.log(A[2]) * (1 - e) + math.log(B[2]) * e + haut * math.sin(math.pi * e))
    k = _sm((u - .15) / .7) if haut or abs(A[2] - B[2]) < 1e-6 else 1 - (w - B[2]) / (A[2] - B[2])
    return (A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k, w, A[3] + (B[3] - A[3]) * e)

def relief(ctx, f, rings, a, h, op=.88):
    if a <= 0: return
    ctx.push_group(); ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    P = [[f(q[0], q[1]) for q in r] for r in rings]
    def path(dy):
        ctx.new_path()
        for r in P:
            for i, (x, y) in enumerate(r): (ctx.line_to if i else ctx.move_to)(x, y - dy)
            ctx.close_path()
    path(-h * .7); ctx.set_source_rgba(0, 0, 0, .45); ctx.fill()
    n = max(1, int(h / 2))
    for i in range(n):
        k = i / n; path(h * k); ctx.set_source_rgb(.38 + .3 * k, .30 + .26 * k, 0); ctx.fill()
    path(h); ctx.set_source_rgb(*Y); ctx.fill_preserve(); ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(4); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a * op)

def etiquette(ctx, s, x, y, a=1.0, size=34):
    if a <= 0: return
    w = width(ctx, s, size, INTER) + 32; x = L.clamp(x, w / 2 + 16, L.W - w / 2 - 16)
    rrect(ctx, x - w / 2, y, w, size * 1.6, 10, BG, a * .92); T(ctx, s, x, y + size * 1.16, size, WHITE, align="c", alpha=a)

def panneau(ctx, num, x, y, a):
    dep = num.upper().startswith("D"); w = width(ctx, num, 44, ANTON) + 40
    rrect(ctx, x - w / 2, y - 32, w, 64, 12, Y if dep else (.78, .07, .10), a); T(ctx, num, x, y + 16, 44, BG if dep else WHITE, ANTON, "c", alpha=a)

def _anton_fit(ctx, s, maxw, sizes, maxl):
    import re
    s = re.sub(r"(\d) (?=(?:km|kilom|euros?|€|%|ans?|m²|degrés|morts?|bless)\b|[€%])", "\\1\u00a0", " ".join(s.split(" ")), flags=re.I)   # « 119 km/h » jamais coupé
    s = re.sub(r" (?=[?!:;»])", "\u00a0", s)
    for size in sizes:
        ls = wrapj(ctx, s, size, maxw)
        if len(ls) <= maxl and all(width(ctx, l, size) <= maxw for l in ls):
            for m in range(int(maxw), int(maxw * .5), -20):          # lignes équilibrées (pas de mot seul à la fin)
                l2 = wrapj(ctx, s, size, m)
                if len(l2) != len(ls) or any(width(ctx, l, size) > m for l in l2): break
                ls = l2
            return size, ls
    return sizes[-1], wrapj(ctx, s, sizes[-1], maxw)[:maxl]

def titre_surligne(ctx, lines, x, y, size, t, t0, lh=1.36):
    """le surlignage jaune balaie le titre, ligne par ligne"""
    for n, ln in enumerate(lines):
        w = width(ctx, ln, size); u = L.eio(L.prog(t, t0 + n * .28, t0 + .4 + n * .28))
        T(ctx, ln, x, y, size, WHITE, ANTON)
        if u > 0:
            ctx.save(); ctx.rectangle(x - 16, y - size * 1.25, (w + 32) * u, size * 1.7); ctx.clip()
            rrect(ctx, x - 14, y - size * 1.04, w + 28, size * 1.26, 10, Y); T(ctx, ln, x, y, size, BG, ANTON); ctx.restore()
        y += size * lh
    return y

def _source(s):
    s = s.strip()
    while s.lower().startswith("source"): s = s.split(":", 1)[1].strip() if ":" in s else s[6:].strip()
    return s

def points_de(it):
    """[(titre, précision, instant 0..1)] ; à défaut de "points", la phrase "desc" """
    vx = (it.get("voix") or "").lower(); pts = it.get("points") or []; out = []
    for i, p in enumerate(pts[:3]):
        p = [p] if isinstance(p, str) else list(p)
        u = .22 + .56 * i / max(1, len(pts[:3]) - 1) if len(pts) > 1 else .3
        if len(p) > 2 and p[2]:
            j = vx.find(p[2].lower())
            if j >= 0: u = j / max(1, len(vx))
            else: print("!! mot absent de la voix (point calé automatiquement) :", p[2])
        out.append((p[0], p[1] if len(p) > 1 else "", u))
    us = sorted(u for *_, u in out)                          # les points apparaissent toujours dans l'ordre 1, 2, 3
    return [(p, q, u) for (p, q, _), u in zip(out, us)]

def fiche(ctx, t, dur, it, idx, total, t0):
    a = L.eo(L.prog(t, t0, t0 + .35)) * (1 - L.prog(t, dur - .3, dur - .06))
    if a <= 0: return
    size, lines = _anton_fit(ctx, it["title"], 800, (74, 70, 66, 62), 2)
    if len(wrapj(ctx, it["title"], size, 800)) > 2: size, lines = _anton_fit(ctx, it["title"], 800, (62, 58, 54, 50), 3)
    pts = points_de(it); desc = [] if pts else wrapj(ctx, it.get("desc", ""), 34, 790, INTER)[:3]
    tet = 80 + size * .9 + 10; ht = len(lines) * size * 1.36
    h = tet + ht + (len(pts) * 90 if pts else len(desc) * 48) + 66
    x, y, w = 40, 1440 - h + (1 - a) * 60, 880
    lab = it.get("kicker") or " – ".join(it.get("communes") or [it.get("label_carte") or it["commune"]])
    if it.get("route") and it["route"].upper() not in lab.upper(): lab = it["route"] + " · " + lab
    if it.get("sens"): lab += " · " + it["sens"]
    if it.get("band"): lab += " · " + it["band"]
    ctx.push_group()
    rrect(ctx, x, y, w, h, 28, BG, .96); rrect(ctx, x, y + 28, 8, h - 56, 4, Y)
    ks = 26; lab = lab.upper()
    while width(ctx, lab, ks, INTER) > 740 and ks > 18: ks -= 1
    T(ctx, lab, x + 40, y + 54, ks, Y)
    if total > 1: T(ctx, f"{idx}/{total}", x + w - 36, y + 54, 26, GREY, align="r")
    yy = titre_surligne(ctx, lines, x + 40, y + tet, size, t, t0 + .35) - size * .9 + 32
    for n, (p, q, u) in enumerate(pts):
        ti = max(t0 + .7 + .25 * n, .15 + (dur - .5) * u - .1); b = L.eo(L.prog(t, ti, ti + .35))
        if b > 0:
            ox = -30 * (1 - b); rrect(ctx, x + 40 + ox, yy - 36, 56, 56, 14, Y, b); T(ctx, str(n + 1), x + 68 + ox, yy + 7, 36, BG, ANTON, "c", alpha=b)
            for s, dy, z, col, bo in ((p, -6, 38, WHITE, True), (q, 30, 27, GREY, False)):
                while width(ctx, s, z, INTER) > 720 and z > 20: z -= 1
                T(ctx, s, x + 118 + ox, yy + dy, z, col, alpha=b, bold=bo)
        yy += 90
    for n, ln in enumerate(desc): T(ctx, ln, x + 40, yy + n * 48, 34, WHITE, alpha=L.prog(t, t0 + .9, t0 + 1.3), bold=False)
    if it.get("source"): T(ctx, "Source : " + _source(it["source"]), x + 40, y + h - 24, 24, GREY, bold=False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---------- scènes ----------
VOL = 1.9                                                    # durée d'un vol (s)
def _dep(w): return (DEPV[0], DEPV[1], w * 1.07, 655)
def _derive(v, k): return (v[0], v[1], v[2] * k, v[3])
def _vue(it): return tuple(it["_sat"]["vue"])
def _fin_vue(it):
    s = it["_sat"]; return _derive(tuple(s["vue2"]) if s.get("vue2") else _vue(it), .97)
def _tiles(*its): return list(EP["_sat_dep"]) + [q for it in its if it for q in it["_sat"]["tiles"]]

def sat_couverture(ctx, it, vy, vh):
    """visuel de la couverture : la commune du sujet n°1 en relief sur la vue satellite"""
    ctx.save(); ctx.rectangle(0, vy, L.W, vh); ctx.clip()
    if it:
        s = it["_sat"]; v = (s["vue"][0], s["vue"][1], s["vue"][2] * 1.05, vy + vh * .46); f = sat_xy(v); sat_ground(ctx, v, .6, _tiles(it))
        for c in s["communes"]: relief(ctx, f, c["rings"], 1, 24, .9)
        if s.get("route"):
            ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for wd, col in ((28, (0, 0, 0)), (17, WHITE)):
                ctx.new_path()
                for ln in s["route"]:
                    for k, q in enumerate(ln): (ctx.line_to if k else ctx.move_to)(*f(*q))
                ctx.set_source_rgb(*col); ctx.set_line_width(wd); ctx.stroke()
        for c in s["communes"]: x, y = f(*c["centre"]); pin(ctx, x, y - 24, 1.3)
    else:
        v = _dep(175); sat_ground(ctx, v, .6, _tiles()); relief(ctx, sat_xy(v), [dep_lonlat()[::3]], 1, 26, .9)
    ctx.restore()

def sat_intro(ctx, t, dur):
    v = _dep(168 + 47 * (1 - L.eo(L.prog(t, 0, 2.2))) + 3 * (1 - t / dur)); sat_ground(ctx, v, .62, _tiles())
    relief(ctx, sat_xy(v), [dep_lonlat()[::3]], 1, 26 * L.eo(L.prog(t, -.4, .5)), .9)
    a = 1 - L.prog(t, dur - .25, dur - .03)
    if EP.get("villes_intro"):                               # toutes les communes de l'épisode pointées dès l'accroche
        f = sat_xy(v)
        P = [(*f(*it["_sat"]["communes"][0]["centre"]), it.get("label_carte", it["commune"]), L.prog(t, .5 + k * .15, .8 + k * .15) * a) for k, it in enumerate(EP["items"])]
        for x, y, n, p in P:
            if p > 0: pin(ctx, x, y - 26 - 70 * (1 - L.eback(p)), .8, p)
        for x, y, n, p in P:                                 # étiquette au-dessus du repère si une autre commune est juste dessous
            haut = any(0 < y2 - y < 100 and abs(x2 - x) < 150 for x2, y2, *_ in P); etiquette(ctx, n, x, y - 26 - 104 if haut else y - 18, p, 25)
    ctx.push_group()
    tuile(ctx, 130, 200, 140); T(ctx, "FLASH NEWS", 226, 196, 62, WHITE, ANTON)
    T(ctx, (fmt_label() + " · " + EP.get("date_label", "")).upper(), 228, 242, 28, Y)
    acc = EP.get("accroche") or fmt_label()
    size, ls = _anton_fit(ctx, acc.upper(), 820, range(150, 82, -6), 3)
    y = 1420 - (len(ls) - 1) * size * 1.36
    k = 1 + .05 * (1 - L.eo(L.prog(t, 0, .5))); ctx.translate(60, 1300); ctx.scale(k, k); ctx.translate(-60, -1300)
    for ln in ls: rrect(ctx, 46, y - size * 1.04, width(ctx, ln, size) + 28, size * 1.26, 12, BG, .92); y += size * 1.36
    titre_surligne(ctx, ls, 60, 1420 - (len(ls) - 1) * size * 1.36, size, t + .3, 0)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    if a >= 1: sous_titres(ctx, t, dur, EP["voix"]["intro"], 60, 1506, 820, 40)

def sat_ouverture(ctx, t, dur):
    v = _dep(168 - 4 * t / dur); f = sat_xy(v); sat_ground(ctx, v, .62, _tiles())
    relief(ctx, f, [dep_lonlat()[::3]], 1, 26, .9)
    tuile(ctx, 130, 200, 140); T(ctx, "AU SOMMAIRE", 226, 222, 70, WHITE, ANTON, alpha=L.prog(t, 0, .3))
    vus = set(); k = 0; labs = []
    for it in EP["items"]:
        lb = it.get("label_carte", it["commune"])
        if lb in vus: continue
        vus.add(lb); p = L.prog(t, .3 + k * .3, .7 + k * .3); k += 1
        if p <= 0: continue
        x, y = f(*(it["_sat"]["pt"])); y -= 26; pin(ctx, x, y - 90 * (1 - L.eback(p)), .95, p)
        ly = y + 10
        while any(abs(ly - q[1]) < 56 and abs(x - q[0]) < 300 for q in labs): ly += 58
        labs.append((x, ly, lb, p))
    for x, ly, lb, p in labs: etiquette(ctx, lb, x, ly, p, 28)
    items = EP.get("sommaire_items") or EP["items"]; y = 1420 - (len(items) - 1) * 108; a = 1 - L.prog(t, dur - .25, dur - .03)
    for i, it in enumerate(items):
        p = L.eo(L.prog(t, .4 + i * .3, .8 + i * .3)) * a
        if p > 0:
            ox = 60 * (1 - p); rrect(ctx, 40 + ox, y - 62, 880, 92, 20, BG, .95 * p); rrect(ctx, 56 + ox, y - 46, 60, 60, 14, Y, p)
            T(ctx, str(i + 1), 86 + ox, y, 40, BG, ANTON, "c", alpha=p); s = it.get("short", it.get("title", "")); z = 40
            while width(ctx, s, z, INTER) > 750 and z > 24: z -= 1
            T(ctx, s, 138 + ox, y - 2, z, WHITE, alpha=p)
        y += 108
    if a >= 1: sous_titres(ctx, t, dur, EP["voix"]["sommaire"], 60, 1510, 820, 40)

def sat_item(ctx, t, dur, it, idx, total, prec, depart):
    s = it["_sat"]; B = _vue(it); t2 = max(VOL + 2.6, dur * .55) if s.get("vue2") else None
    def cam(x):
        if x < VOL: return vol(depart, _derive(B, 1.0), x / VOL)
        if t2 and x > t2: return _derive(vol(B, tuple(s["vue2"]), (x - t2) / 1.5), 1 - .03 * L.prog(x, t2, dur))
        return _derive(B, 1.0 if t2 else 1 - .03 * L.prog(x, VOL, dur))
    v = cam(t); f = sat_xy(v)
    r0 = VOL * .72; foc = L.prog(t, r0, r0 + .5) * (1 - L.prog(t, dur - .3, dur)); pr2 = L.prog(t, t2 + .5, t2 + 1.2) if t2 else 0
    first = prec is None; d0 = .62 if first else 1.0
    sat_ground(ctx, v, L.clamp(d0 + (1 - d0) * L.prog(t, 0, .6) - .52 * foc * (1 - .75 * pr2), .3, 1), _tiles(prec, it))
    if first: relief(ctx, f, [dep_lonlat()[::3]], 1 - L.prog(t, .2, .8), 26, .9)
    path_ll(ctx, f, dep_lonlat()); ctx.set_source_rgba(*Y, .9 * (1 - foc) * (L.prog(t, .2, .8) if first else 1)); ctx.set_line_width(5); ctx.stroke()
    out = 1 - L.prog(t, dur - .3, dur - .03); a = L.prog(t, r0, r0 + .4) * out; h = 22 * L.eo(L.prog(t, r0, r0 + .5))
    for c in s["communes"]: relief(ctx, f, c["rings"], a * (1 - pr2), h, .86)
    if pr2 > 0:
        for c in s["communes"]:
            for r in c["rings"]: path_ll(ctx, f, r); ctx.set_source_rgba(*Y, pr2 * out); ctx.set_line_width(5); ctx.stroke()
    if a > 0 and s.get("route"):
        ctx.save(); ctx.rectangle(0, 0, L.W, L.H * L.eio(L.prog(t, r0 + .15, r0 + 1.05))); ctx.clip()
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND); op = a * (1 - .45 * pr2)
        for wd, col, al in ((26, (0, 0, 0), .9), (15, WHITE, 1)):
            ctx.new_path()
            for ln in s["route"]:
                for k, q in enumerate(ln): (ctx.line_to if k else ctx.move_to)(*f(*q))
            ctx.set_source_rgba(*col, al * op); ctx.set_line_width(wd); ctx.stroke()
        ctx.restore()
    C = [f(*c["centre"]) for c in s["communes"]]; C = [(x, y - h) for x, y in C]
    b = L.prog(t, r0 + .4, r0 + .75) * a * (1 - pr2)
    if len(C) > 1 and b > 0:                                 # simple trait de liaison entre deux communes (pas un itinéraire)
        for (x1, y1), (x2, y2) in zip(C, C[1:]):
            u = L.eio(L.prog(t, r0 + .4, r0 + 1.2)); mx, my = (x1 + x2) / 2 - (y1 - y2) * .28, (y1 + y2) / 2 + (x1 - x2) * .28
            ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.new_path()
            for k in range(41):
                z = u * k / 40; ctx.line_to((1 - z) ** 2 * x1 + 2 * z * (1 - z) * mx + z * z * x2, (1 - z) ** 2 * y1 + 2 * z * (1 - z) * my + z * z * y2)
            p = ctx.copy_path(); ctx.set_source_rgba(0, 0, 0, .95 * b); ctx.set_line_width(14); ctx.stroke()
            ctx.append_path(p); ctx.set_source_rgba(1, 1, 1, b); ctx.set_line_width(6); ctx.set_dash([16, 16], -t * 60); ctx.stroke(); ctx.restore()
    for (x, y), c in zip(C, s["communes"]):
        if b > 0: pin(ctx, x, y - 60 * (1 - b), 1.05, b); etiquette(ctx, c["nom"].upper(), x, y + 12, b)
    if s.get("route") and b > 0:
        q = min((q for ln in s["route"] for q in ln), key=lambda q: abs(f(*q)[1] - 300) + (0 if 60 < f(*q)[0] < 1020 else 9999)); x, y = f(*q)
        if 0 < x < L.W and 0 < y < 800: panneau(ctx, it["route"].upper(), x, y, b)
    if pr2 > 0:
        x, y = f(*s["pt"]); pin(ctx, x, y - 60 * (1 - pr2), 1.25, pr2 * out); etiquette(ctx, it.get("lieu_precis") or it.get("adresse") or s["communes"][0]["nom"], x, y + 12, pr2 * out)
    tuile(ctx, 92, 150, 88, L.prog(t, .4, .8) if first else 1, le=False)
    if it.get("photo") and os.path.exists(it["photo"]):      # vraie photo de terrain, si l'éditeur en a une
        ph = L.prog(t, dur * .5, dur * .5 + .4) * out
        if ph > 0: cover_img(ctx, it["photo"], 0, 0, L.W, 800, z=1 + .05 * t / dur, a=ph)
    fiche(ctx, t, dur, it, idx, total, r0 + .3)
    if t < dur - .1: sous_titres(ctx, t, dur, it.get("voix", ""), 66, 1500, 820, 42)

def sat_fin(ctx, t, dur, prec, depart):
    v = vol(depart, _dep(172), t / 1.6) if t < 1.6 else _dep(172 - 4 * L.prog(t, 1.6, dur)); n = L.prog(t, .9, 1.5)
    if prec is None: n = 1
    sat_ground(ctx, v, 1 - .4 * n, _tiles(prec)); f = sat_xy(v)
    path_ll(ctx, f, dep_lonlat()); ctx.set_source_rgba(*Y, 1 - n); ctx.set_line_width(5); ctx.stroke()
    relief(ctx, f, [dep_lonlat()[::3]], n, 26 * n, .9)
    a = L.eo(L.prog(t, .15, .55))
    tuile(ctx, 130, 200, 140, a); T(ctx, "FLASH NEWS", 226, 196, 62, WHITE, ANTON, alpha=a); T(ctx, "@flashnews71000", 228, 242, 28, Y, alpha=a)
    y = 1130
    if EP.get("question"):
        size, ls = _anton_fit(ctx, EP["question"].upper().replace(" ?", "\u00a0?"), 820, range(104, 58, -4), 3); y = 1290 - (len(ls) - 1) * size * 1.36
        ctx.push_group(); yy = y
        for ln in ls: rrect(ctx, 46, yy - size * 1.04, width(ctx, ln, size) + 28, size * 1.26, 12, BG, .92); yy += size * 1.36
        titre_surligne(ctx, ls, 60, y, size, t, .5); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
        T(ctx, "Répondez en commentaire", 62, 1362, 34, WHITE, alpha=a)
    c = L.eo(L.prog(t, 1.0, 1.4)); pill(ctx, "+  Abonnez-vous", 60, 1396 - abs(math.sin(t * math.pi)) * 8, 38, Y, BG, a=c)
    nxt = EP.get("fin_ecran") or {"matin": "Rendez-vous ce soir à 20h", "soir": "Rendez-vous demain matin", "meteo": "Bonne semaine à tous",
                                  "special": "Rendez-vous au prochain flash", "alerte": "Restez prudents"}.get(EP["format"], "")
    z = 30
    while width(ctx, nxt, z, INTER) > 440 and z > 18: z -= 1
    T(ctx, nxt, 480, 1444, z, WHITE, alpha=c)

def sat_meteo(fn):
    """page météo de la charte jaune, posée sur la vue satellite du département"""
    def g(ctx, t, dur):
        global fond, entree, barres
        sv = fond, entree, barres
        fond = lambda c: sat_ground(c, _dep(240 - 6 * t / dur), .45, _tiles()); entree = lambda *a: None; barres = lambda *a: None
        try: fn(ctx, t, dur)
        finally: fond, entree, barres = sv
    return g

def sat_plan():
    sc = []; fm = EP["format"]; its = EP.get("items", []) if fm != "meteo" else []
    if fm == "alerte": sc.append(("alerte", scene_alerte, EP["voix"]["intro"], .3))
    else: sc.append(("intro", sat_intro, EP["voix"]["intro"], .35))
    if fm == "meteo":
        sc.append(("carte", sat_meteo(lambda c, t, d: scene_meteo_carte(c, t, d, "carte")), EP["voix"]["carte"], .3))
        sc.append(("semaine", sat_meteo(scene_meteo_semaine), EP["voix"]["semaine"], .3))
    elif fm != "alerte":
        if EP["voix"].get("sommaire") and len(its) > 1: sc.append(("ouverture", sat_ouverture, EP["voix"]["sommaire"], .3))
        if EP.get("meteo") and EP["voix"].get("meteo"): sc.append(("meteo_jour", sat_meteo(scene_meteo_carte), EP["voix"]["meteo"], .3))
    prec, dep = None, _dep(164 if any(k == "ouverture" for k, *_ in sc) else 168)
    for i, it in enumerate(its):
        sc.append((f"sujet{i+1}", (lambda it, i, p, d0: (lambda c, t, d: sat_item(c, t, d, it, i + 1, len(its), p, d0)))(it, i, prec, dep), it["voix"], .3))
        prec, dep = it, _fin_vue(it)
    sc.append(("fin", (lambda p, d0: (lambda c, t, d: sat_fin(c, t, d, p, d0)))(prec, dep), EP["voix"]["fin"], .9))
    return sc

# ---------- préparation : photos aériennes emboîtées, contours, route ----------
def sat_prepare(ep):
    import le71_geo as G
    from concurrent.futures import ThreadPoolExecutor
    ep.pop("_sat_dep", None)
    def tuile_ign(k, lon, lat):
        dx, dy = k / _KM / _KX / 2, k * 16 / 9 / _KM / 2
        import urllib.parse
        q = urllib.parse.urlencode(dict(SERVICE="WMS", VERSION="1.3.0", REQUEST="GetMap", LAYERS="ORTHOIMAGERY.ORTHOPHOTOS", STYLES="", CRS="EPSG:4326",
            BBOX=f"{lat-dy:.6f},{lon-dx:.6f},{lat+dy:.6f},{lon+dx:.6f}", WIDTH=2000, HEIGHT=3556, FORMAT="image/jpeg"))
        def tel():
            d = G._get(G.GEOPF + "/wms-r?" + q, 120, binary=True)
            if d[:2] != b"\xff\xd8": raise ValueError("réponse IGN invalide")
            return d
        return (k, lon, lat, G._cached("sat_" + G._h(q) + ".jpg", tel))
    try:
        base = [tuile_ign(k, 4.54, 46.62) for k in (170, 330)]
        for it in ep.get("items", []):
            g = it.get("_geo") or {}; noms = it.get("communes") or [it["commune"]]; cs = [c for c in map(G.commune, noms) if c]
            if not cs: raise ValueError("commune introuvable : " + ", ".join(noms))
            b = (min(c["bbox"][0] for c in cs), min(c["bbox"][1] for c in cs), max(c["bbox"][2] for c in cs), max(c["bbox"][3] for c in cs))
            w = max(6.0, (b[2] - b[0]) * _KX * _KM / .78, (b[3] - b[1]) * _KM * L.W / 560)
            vue = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, w, 450)
            precis = bool(it.get("point")); pt = tuple(it["point"]) if precis else G.centroid(cs[0])
            s = dict(vue=vue, pt=pt, tiles=[], communes=[dict(nom=c["nom"], centre=G.centroid(c), rings=[[(round(x, 5), round(y, 5)) for x, y in r] for r in c["rings"]]) for c in cs])
            mini = w; todo = [(k, vue[0], vue[1] - .42 * k / _KM) for k in (90, 46, 24, 12) if k * 1.0 >= w * .97]
            if precis:
                w2 = float(it.get("largeur_vue_m", 2600)) / 1000; s["vue2"] = (pt[0], pt[1], w2, 450)
                todo += [(k, pt[0], pt[1] - .42 * k / _KM) for k in (12, 6, 3, 1.5) if k >= w2 * .97 and k < w * 1.9]
            with ThreadPoolExecutor(3) as ex: s["tiles"] = list(ex.map(lambda a: tuile_ign(*a), todo))
            if it.get("route"):
                r = it["route"].upper().replace(" ", ""); imp = ("1", "2") if r[0] in "AN" else ("1", "2", "3", "4")
                hx, hy = w * .75 / _KM / _KX, w * 1.5 / _KM
                try: s["route"] = [G.simplify(q["pts"], .00008) for q in G.routes((vue[0] - hx, vue[1] - hy, vue[0] + hx, vue[1] + hy * .5), imp) if G.route_match(q["num"], r)]
                except Exception as e: print("route IGN indisponible :", repr(e)[:150])
                s["route"] = s.get("route") or g.get("route_sujet") or []
                if not s["route"]: print("!! route", it["route"], "introuvable dans la vue de", noms)
            it["_sat"] = s
        ep["_sat_dep"] = base
    except Exception as e:
        print("ATTENTION : style satellite indisponible, scènes jaunes classiques utilisées :", repr(e)[:250])


# ---------- plan ----------
def plan(le71, ep):
    global L, EP, PARTS
    L, EP = le71, ep
    if sat_actif():
        PARTS = []
        return sat_plan()
    item = lambda it, i, n, k: (lambda c, t, d: scene_item(c, t, d, it, i + 1, n, k))
    sc = []
    if EP["format"] == "alerte":
        sc.append(("alerte", scene_alerte, EP["voix"]["intro"], .3))
        n = len(EP["items"])
        for i, it in enumerate(EP["items"]):
            sc.append((f"sujet{i+1}", item(it, i, n, f"sujet{i+1}"), it["voix"], .25))
        sc.append(("fin", scene_fin, EP["voix"]["fin"], .8))
    elif EP["format"] == "meteo":
        sc.append(("intro", scene_intro, EP["voix"]["intro"], .35))
        sc.append(("carte", lambda c, t, d: scene_meteo_carte(c, t, d, "carte"), EP["voix"]["carte"], .3))
        sc.append(("semaine", scene_meteo_semaine, EP["voix"]["semaine"], .3))
        sc.append(("fin", scene_fin, EP["voix"]["fin"], .9))
    else:
        sc.append(("intro", scene_intro, EP["voix"]["intro"], .35))
        sc.append(("ouverture", scene_ouverture, EP["voix"]["sommaire"], .3))
        if EP.get("meteo") and EP["voix"].get("meteo"):
            sc.append(("meteo_jour", scene_meteo_carte, EP["voix"]["meteo"], .3))
        n = len(EP["items"])
        for i, it in enumerate(EP["items"]):
            sc.append((f"sujet{i+1}", item(it, i, n, f"sujet{i+1}"), it["voix"], .25))
        sc.append(("fin", scene_fin, EP["voix"]["fin"], .9))
    PARTS = [k for k, *_ in sc if k not in ("intro", "alerte")]
    return sc

def cover(le71, ep):
    global L, EP
    L, EP = le71, ep
    return scene_couverture

def prepare(le71, ep):
    global L, EP
    L, EP = le71, ep
    _prepare_geo(ep)
    try:
        import cv2  # noqa
    except ImportError:
        ep.pop("_sat_dep", None); print("ATTENTION : OpenCV absent (bash setup.sh), style satellite indisponible"); return
    sat_prepare(ep)

def _prepare_geo(ep):
    """avant le rendu : contours, routes, photo aérienne et photo de chaque sujet (mis en cache)"""
    import le71_geo as G
    for it in ep.get("items", []):
        if it.get("_geo"): continue
        try:
            G.prepare(it, CW / CH)
        except Exception as e:
            print("!! préparation géographique impossible pour", it.get("commune"), ":", repr(e)[:200])
