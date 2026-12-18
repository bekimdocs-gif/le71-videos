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
            highlight_words(ctx, [ln], 60 + 50 * (1 - lp), yy, size, size, WHITE, EP.get("surligne"), lp); yy += size * 1.02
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
    yy = highlight_words(ctx, lines, 60, yy + 30 * (1 - tp), size, size * 1.04, WHITE, it.get("surligne"), tp)
    band = it.get("band", "")
    info = " · ".join(s for s in (band.upper(), ) if s)
    yy += -size * 1.04 + 64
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
    T(ctx, mt.get("titre2", "DU JOUR"), 60 - 60 * (1 - p), 500, 140, Y, ANTON, alpha=p)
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
        yy = highlight_words(ctx, lines, 60 - 40 * (1 - q), yy, size, size * 1.04, WHITE, EP.get("surligne_question"), q)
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
    if photo:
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
        if len(ls) <= 3 and all(width(ctx, l, size) <= 980 for l in ls) and (len(ls) - 1) * size * 1.04 + size * .9 <= bot - top:
            best = (size, ls); break
    size, ls = best or (92, wrapj(ctx, titre.upper(), 92, 980)[:3])
    yy = top + size * .9
    highlight_words(ctx, ls, 50, yy, size, size * 1.04, WHITE, cv.get("surligne") or EP.get("surligne"))
    # bande du bas : à droite le lieu et la date, à gauche RIEN
    L.rect(ctx, 0, 1500, L.W, 420, BG)
    if lieu:
        s = 56
        while width(ctx, lieu, s, INTER) > L.W - 440 - 60 and s > 30: s -= 4
        pin_icon(ctx, L.W - 60 - width(ctx, lieu, s, INTER) - 34, 1592, 1.9, Y)
        T(ctx, lieu, L.W - 50, 1606, s, WHITE, align="r")
    T(ctx, EP.get("date_label", ""), L.W - 50, 1656, 30, GREY, align="r")
    T(ctx, "@flashnews71000", L.W / 2, 1800, 34, GREY2, align="c")


# ---------- plan ----------
def plan(le71, ep):
    global L, EP, PARTS
    L, EP = le71, ep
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
    """avant le rendu : contours, routes, photo aérienne et photo de chaque sujet (mis en cache)"""
    import le71_geo as G
    for it in ep.get("items", []):
        if it.get("_geo"): continue
        try:
            G.prepare(it, CW / CH)
        except Exception as e:
            print("!! préparation géographique impossible pour", it.get("commune"), ":", repr(e)[:200])
