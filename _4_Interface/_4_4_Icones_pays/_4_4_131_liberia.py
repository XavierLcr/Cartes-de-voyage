################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.131 – Liberia                                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from contextlib import contextmanager

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QGradient,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_liberia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Lever de soleil sur la côte du Liberia : un hippopotame pygmée et son petit
    sortent de la rivière sous la cascade de la forêt du Nimba. Un danseur masqué
    dan tournoie en jupe de raphia, le trois-mâts des armoiries aborde la plage de
    Robertsport et le bulbul des jardins, « pepper bird » national, chante dans un
    poivrier, au-dessus d'une frise de patchwork à étoiles.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (40.0, 36.0)

    # 1.1 -- Outils ------------------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(4, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

    def mix(c1, c2, t):
        a, b = QColor(c1), QColor(c2)
        t = max(0.0, min(1.0, t))
        return QColor(
            int(a.red() + (b.red() - a.red()) * t),
            int(a.green() + (b.green() - a.green()) * t),
            int(a.blue() + (b.blue() - a.blue()) * t),
        )

    def trace(depart, *segments, ferme=True):
        """Contour : 2 valeurs = droite, 4 = quadratique, 6 = cubique."""
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            if len(s) == 2:
                path.lineTo(*s)
            elif len(s) == 4:
                path.quadTo(*s)
            else:
                path.cubicTo(*s)
        if ferme:
            path.closeSubpath()
        return path

    def rect(x, y, l, h):
        return trace((x, y), (x + l, y), (x + l, y + h), (x, y + h))

    def degrade(x1, y1, x2, y2, *couleurs):
        g = QLinearGradient(x1, y1, x2, y2)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def remplir(path, couleur):
        painter.fillPath(
            path, QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )

    def trait(path, couleur, epaisseur):
        pen = (
            QPen(QBrush(couleur), epaisseur)
            if isinstance(couleur, QGradient)
            else QPen(QColor(couleur), epaisseur)
        )
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        trait(trace((x1, y1), (x2, y2), ferme=False), couleur, epaisseur)

    def courbe(x1, y1, cx, cy, x2, y2, couleur, epaisseur):
        trait(trace((x1, y1), (cx, cy, x2, y2), ferme=False), couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        painter.setBrush(
            QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )
        painter.drawEllipse(QPointF(x, y), rx, ry)

    def halo(x, y, rx, ry, couleur, alpha=255):
        """Lueur ou ombre aux bords fondus."""
        painter.save()
        painter.translate(x, y)
        painter.scale(rx, ry)
        g = QRadialGradient(QPointF(0, 0), 1)
        g.setColorAt(0, rgba(couleur, alpha))
        g.setColorAt(0.5, rgba(couleur, alpha * 0.55))
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 1, 1, g)
        painter.restore()

    @contextmanager
    def repere(x, y, e=1.0, angle=0.0, sens=1):
        """Repère local : origine en (x, y), échelle, rotation et miroir."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(e * sens, e)
        try:
            yield
        finally:
            painter.restore()

    @contextmanager
    def decoupe(path):
        """Limite le dessin à l'intérieur d'un contour."""
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        try:
            yield
        finally:
            painter.restore()

    def lisser(points, n=10):
        """Courbe de Catmull-Rom passant par tous les points."""
        pts = [points[0], *points, points[-1]]
        sortie = []
        for p0, p1, p2, p3 in zip(pts, pts[1:], pts[2:], pts[3:]):
            for k in range(n):
                t = k / n
                sortie.append(
                    tuple(
                        0.5
                        * (
                            2 * b
                            + (c - a) * t
                            + (2 * a - 5 * b + 4 * c - d) * t**2
                            + (3 * b - a - 3 * c + d) * t**3
                        )
                        for a, b, c, d in zip(p0, p1, p2, p3)
                    )
                )
        return sortie + [points[-1]]

    def ruban(axe, largeurs, de=-1.0, a=1.0):
        """Bande suivant un axe, de demi-largeur variable, entre deux côtés."""
        n, m = len(axe) - 1, len(largeurs) - 1
        bord_1, bord_2 = [], []
        for i, (x, y) in enumerate(axe):
            xa, ya = axe[max(0, i - 1)]
            xb, yb = axe[min(n, i + 1)]
            d = math.hypot(xb - xa, yb - ya) or 1
            nx, ny = -(yb - ya) / d, (xb - xa) / d
            k = min(int(i / n * m), m - 1)
            t = i / n * m - k
            l = largeurs[k] + (largeurs[k + 1] - largeurs[k]) * t
            bord_1.append((x + nx * l * de, y + ny * l * de))
            bord_2.append((x + nx * l * a, y + ny * l * a))
        return trace(bord_1[0], *bord_1[1:], *bord_2[::-1])

    def etoile(x, y, r, creux=0.382, n=5, angle=-90.0):
        pts = []
        for i in range(2 * n):
            a, k = math.radians(angle + i * 180 / n), r if i % 2 == 0 else r * creux
            pts.append((x + k * math.cos(a), y + k * math.sin(a)))
        return trace(*pts)

    def vers_soleil(x, y):
        """Direction unitaire du point vers le soleil."""
        dx, dy = SOLEIL[0] - x, SOLEIL[1] - y
        n = math.hypot(dx, dy) or 1
        return dx / n, dy / n

    def rayons(x, y, n, portee, couleur, alpha):
        """Rayons de lumière en éventail."""
        for i in range(n):
            a, d = math.radians(i * 360 / n + 6), (0.35 + 0.3 * (i % 3)) / n
            remplir(
                trace(
                    (x, y),
                    (x + portee * math.cos(a - d), y + portee * math.sin(a - d)),
                    (x + portee * math.cos(a + d), y + portee * math.sin(a + d)),
                ),
                rgba(couleur, alpha),
            )

    def bouffees(liste, vif, chaud, ombre):
        """Nuage : silhouette à l'ombre, puis volutes gagnées par la lumière."""
        silhouette = QPainterPath()
        silhouette.setFillRule(Qt.FillRule.WindingFill)
        for x, y, r in liste:
            silhouette.addEllipse(QPointF(x, y), r, r * 0.86)
        remplir(silhouette, ombre)
        with decoupe(silhouette):
            for decalage, rayon, couleur, alpha in (
                (0.22, 1.0, chaud, 175),
                (0.46, 0.6, vif, 190),
            ):
                for x, y, r in liste:
                    ux, uy = vers_soleil(x, y)
                    cx, cy = x + ux * r * decalage, y + (uy * 0.6 - 0.4) * r * decalage
                    g = QRadialGradient(QPointF(cx, cy), r * rayon)
                    g.setColorAt(0, rgba(couleur, alpha))
                    g.setColorAt(0.55, rgba(couleur, alpha * 0.72))
                    g.setColorAt(1, rgba(couleur, 0))
                    ovale(cx, cy, r * rayon, r * rayon, g)
            zone = silhouette.boundingRect()
            painter.fillRect(
                zone,
                degrade(
                    0,
                    zone.top(),
                    0,
                    zone.bottom(),
                    rgba(ombre, 0),
                    rgba(ombre, 30),
                    rgba(ombre, 160),
                ),
            )

    def nuage(x, y, l, h, vif, chaud, ombre, alea, n=26):
        """Cumulus à base plate, de demi-largeur l et de hauteur h."""
        n = n if detail else n // 2
        m = max(7, int(5 * l / h) + 2)
        liste = []
        for i in range(m):  # socle continu
            t = -0.88 + 1.76 * i / (m - 1)
            liste.append(
                (
                    x + t * l,
                    y - (0.05 + 0.08 * alea.random()) * h,
                    0.22 + h * (0.07 + 0.36 * (1 - t * t)),
                )
            )
        for _ in range(n):  # bourgeons
            t = max(-0.8, min(0.8, alea.gauss(0, 0.36)))
            k = 1 - t * t
            liste.append(
                (
                    x + t * l,
                    y - alea.uniform(0.1, 0.9) * h * k**1.6,
                    0.35 + h * alea.uniform(0.26, 0.5) * k,
                )
            )
        liste.sort(key=lambda b: b[1] + b[2] * 0.4)
        bouffees(liste, vif, chaud, ombre)

    def vagues(y1, y2, couleurs, alea, n=420, x1=-3, x2=103):
        """Clapotis en perspective, de l'horizon y1 vers le premier plan y2."""
        lots = {}
        for _ in range(nombre(n)):
            p = alea.random() ** 1.3
            y = y1 + p * (y2 - y1)
            x, l = alea.uniform(x1, x2), 0.5 + p * 4.6 * alea.uniform(0.4, 1.2)
            lot = lots.setdefault((alea.choice(couleurs), int(p * 4)), QPainterPath())
            lot.moveTo(x - l / 2, y)
            lot.quadTo(x, y - 0.3 * p, x + l / 2, y)
        for (c, k), lot in lots.items():
            trait(lot, rgba(c, 105), 0.12 + 0.085 * k)

    def reflets(x, y1, y2, couleurs, alea, n=200, large=1.0):
        """Chemin de lumière sous le soleil."""
        lots = {}
        for _ in range(nombre(n)):
            p = alea.random()
            y = y1 + p * (y2 - y1)
            cx, l = x + alea.gauss(0, 1.3 + p * 4) * large, alea.uniform(
                0.3, 1 + p * 2.4
            )
            lot = lots.setdefault((alea.choice(couleurs), int(p * 3)), QPainterPath())
            lot.moveTo(cx - l, y)
            lot.lineTo(cx + l, y)
        for (c, k), lot in lots.items():
            trait(lot, rgba(c, 225 - 32 * k), 0.16 + 0.1 * k)

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, uy = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

    def branche(points, largeurs, sombre, moyen, clair, graine=1):
        """Branche ou tronc, éclairé d'un côté, avec quelques fibres."""
        axe = lisser(points, 9)
        remplir(ruban(axe, largeurs), sombre)
        remplir(ruban(axe, largeurs, 0.0, 1), moyen)
        remplir(ruban(axe, largeurs, 0.5, 0.95), clair)
        if not detail:
            return
        alea = random.Random(graine)
        fibres = QPainterPath()
        for _ in range(nombre(10 + 1.5 * len(axe))):
            i = alea.randint(0, len(axe) - 4)
            x, y = axe[i]
            xb, yb = axe[min(len(axe) - 1, i + alea.randint(3, 8))]
            d = alea.uniform(-0.7, 0.7) * min(largeurs[0], largeurs[-1])
            fibres.moveTo(x + d, y + d)
            fibres.lineTo(xb + d, yb + d)
        trait(fibres, rgba(sombre, 130), 0.14)

    def palmier(
        x,
        pied,
        hx,
        hy,
        e,
        graine,
        tons,
        tronc=("#5A3F3E", "#C98F6E"),
        jour="#E8C878",
        noix="#8A5A36",
    ):
        """Cocotier : stipe courbe annelé, palmes retombantes, noix."""
        axe = lisser([(x, pied), (x + (hx - x) * 0.25, (pied + hy) / 2), (hx, hy)], 9)
        remplir(ruban(axe, (0.75 * e, 0.42 * e)), tronc[0])
        remplir(ruban(axe, (0.75 * e, 0.42 * e), -1, -0.2), tronc[1])
        anneaux = QPainterPath()
        for px, py in axe[1::2]:
            anneaux.moveTo(px - 0.5 * e, py)
            anneaux.lineTo(px + 0.5 * e, py + 0.12)
        trait(anneaux, rgba(tronc[0], 170), 0.14)
        alea = random.Random(graine)
        for dx, dy in (
            (-7, 3.4),
            (-7.4, -1),
            (-4.4, -4.4),
            (0.4, -5.4),
            (4.8, -4.2),
            (7.6, -0.6),
            (6.6, 3.8),
            (-3, 5.2),
            (3.4, 5.6),
        ):
            nervure = trace(
                (hx, hy),
                (
                    hx + dx * e * 0.5,
                    hy + min(0, dy) * e - 2.8 * e,
                    hx + dx * e,
                    hy + dy * e,
                ),
                ferme=False,
            )
            couleur = alea.choice(tons)
            n = 15 if detail else 8
            folioles = (QPainterPath(), QPainterPath())
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (0, 1):
                    folioles[s].moveTo(p)
                    folioles[s].lineTo(
                        p.x() + (2 * s - 1) * 0.8 * e + dx * 0.08 * e,
                        p.y() + 2.1 * e * (1 - i / n * 0.45),
                    )
            trait(folioles[0], couleur, 0.36 * e)
            trait(folioles[1], mix(couleur, jour, 0.4), 0.36 * e)
            trait(nervure, mix(couleur, jour, 0.5), 0.26 * e)
        if noix:
            for ox, oy in ((-0.7, 0.6), (0.6, 0.8), (0, 1.3)):
                ovale(hx + ox * e, hy + oy * e, 0.62 * e, 0.68 * e, noix)

    def herbes(n, zone, hauteur, couleurs, alea, penche=0.0):
        """Brins d'herbe de plus en plus hauts vers le premier plan."""
        x1, y1, x2, y2 = zone
        lots = {}
        for _ in range(nombre(n)):
            p = alea.random() ** 0.8
            x, y = alea.uniform(x1, x2), y1 + p * (y2 - y1)
            h = hauteur * (0.25 + 0.75 * p) * alea.uniform(0.6, 1.3)
            lot = lots.setdefault((alea.choice(couleurs), int(p * 3)), QPainterPath())
            lot.moveTo(x, y)
            lot.quadTo(
                x + (penche + alea.uniform(-0.15, 0.15)) * h * 0.4,
                y - h * 0.6,
                x + (penche + alea.uniform(-0.45, 0.45)) * h,
                y - h,
            )
        for (c, k), lot in lots.items():
            trait(lot, c, 0.12 + 0.06 * k)

    def pelage(points, ecart, l, dx, dy, couleurs, epaisseur, graine, n):
        """Poils courts plantés autour d'une ligne, couchés dans une direction."""
        if not detail:
            return
        alea = random.Random(graine)
        axe = lisser(points, 10)
        lots = [QPainterPath() for _ in couleurs]
        for _ in range(nombre(n)):
            x, y = alea.choice(axe)
            x += alea.uniform(-ecart, ecart)
            y += alea.uniform(-ecart, ecart) * 0.7
            k = alea.uniform(0.6, 1.2) * l
            lot = alea.choice(lots)
            lot.moveTo(x, y)
            lot.quadTo(x + dx * k * 0.6 + 0.1, y + dy * k * 0.4, x + dx * k, y + dy * k)
        for lot, c in zip(lots, couleurs):
            trait(lot, c, epaisseur)

    def plume(x, y, angle, l, w, couleur, rachis=None):
        """Plume arrondie, pointée dans la direction de l'angle."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (0, 0),
                    (l * 0.25, -w, l * 0.8, -w, l, 0),
                    (l * 0.8, w, l * 0.25, w, 0, 0),
                ),
                couleur,
            )
            if rachis and detail:
                ligne(0, 0, l * 0.92, 0, rachis, 0.05 + 0.02 * l)

    def volee(liste, couleur):
        """Oiseaux au loin, en simple trait d'ailes."""
        for x, y, e in liste:
            remplir(
                trace(
                    (x - 1.7 * e, y - 0.5 * e),
                    (x - 0.8 * e, y - 1.1 * e, x, y + 0.1 * e),
                    (x + 0.8 * e, y - 1.1 * e, x + 1.7 * e, y - 0.5 * e),
                    (x + 0.7 * e, y - 0.65 * e, x, y + 0.5 * e),
                    (x - 0.7 * e, y - 0.65 * e, x - 1.7 * e, y - 0.5 * e),
                ),
                couleur,
            )

    @contextmanager
    def cadre_drapeau(l, h, x=3.0, y=3.0, lisere="#FFF1D6"):
        """Cartouche arrondi du drapeau, dans le repère du drapeau."""
        painter.save()
        painter.translate(x, y)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        trait(fond, lisere, 1.5)
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        try:
            yield
        finally:
            painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel et océan -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#1E5EB4", "#4EA6DE", "#B8E2DA", "#FFE6A4", "#FFBC6E"),
        )
        halo(*SOLEIL, 50, 34, "#FFF4B4", 235)
        rayons(*SOLEIL, 34, 120, "#FFFCDA", 46)
        ovale(*SOLEIL, 6.0, 6.0, "#FFFEEE")
        alea = random.Random(1847)
        for x, y, l, h in ((43, 10, 12, 3.0), (71, 21, 9, 2.0), (9, 28, 9, 2.1)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE9BE", "#8EB4D8", alea, 28)

    def ocean():
        alea = random.Random(26)
        remplir(
            rect(-1, 53.4, 80, 26),
            degrade(0, 53, 0, 76, "#FFE4A0", "#7ED2CC", "#2E9EBE", "#1E6EA6"),
        )
        reflets(SOLEIL[0], 53.8, 74, ("#FFFFFF", "#FFF2BC", "#FFDE94"), alea, 170, 1.6)
        vagues(54.6, 74, ("#FFFFFF", "#D2F6F0", "#1E7EA8"), alea, 170, -1, 78)
        remplir(
            trace((-2, 54), (4, 50.6, 12, 51.8), (18, 52.6, 23, 54)),
            degrade(0, 50, 0, 54, "#7EA8A0", "#5E8E94"),
        )

    def trois_mats(x, y, e):
        """Navire des colons figurant sur les armes du pays."""
        creme = ("#FFFFFF", "#FFEFCC", "#E2B08E")
        with repere(x, y, e):
            for mx, ht in ((-6.6, 17.0), (0.2, 19.6), (6.8, 16.0)):
                ligne(mx, -2, mx, -ht, "#6E4632", 0.42)
                y0 = -4.2
                for k, (w, h) in enumerate(((3.7, 4.6), (3.1, 4.2), (2.3, 3.2))):
                    h *= ht / 17.5
                    w2 = w * 0.84
                    remplir(
                        trace(
                            (mx - w, y0),
                            (mx - w - 0.6, y0 - h / 2, mx - w2, y0 - h),
                            (mx + w2, y0 - h),
                            (mx + w + 1.2, y0 - h / 2, mx + w, y0),
                            (mx + 0.5, y0 - 0.9, mx - w, y0),
                        ),
                        degrade(mx - w, 0, mx + w, 0, *creme),
                    )
                    ligne(mx - w2 - 0.3, y0 - h, mx + w2 + 0.3, y0 - h, "#6E4632", 0.24)
                    y0 -= h + 0.35
            for a, b in (((7.0, -13.6), (14.6, -4.6)), ((7.2, -9.4), (12.4, -3.8))):
                remplir(
                    trace(
                        a,
                        ((a[0] + b[0]) / 2 + 0.4, (a[1] + b[1]) / 2 + 0.2, *b),
                        ((a[0] + b[0]) / 2, b[1] - 0.4, a[0], a[1] + 7.4),
                    ),
                    degrade(7, 0, 14, 0, *creme),
                )
            coque = trace(
                (-11.6, -5.4),
                (-10.4, -2.6),
                (0, -1.6, 9.4, -2.9),
                (15.4, -5.0),
                (10.0, -0.6, 7.6, 1.2),
                (-8.0, 1.2),
                (-11.0, -1.0, -11.6, -5.4),
            )
            remplir(coque, degrade(0, -4, 0, 1.4, "#A8623E", "#6E3A30", "#3E2430"))
            courbe(-10.8, -3.0, 0, -0.8, 11.4, -3.0, "#FFE2A4", 0.42)
            for k in range(6):
                ovale(-7.4 + 2.9 * k, -0.5, 0.34, 0.34, "#FFD87E")
            for k in range(5):
                courbe(
                    -9 + 4.2 * k,
                    1.6,
                    -7 + 4.2 * k,
                    0.8,
                    -5 + 4.2 * k,
                    1.6,
                    "#FFFFFF",
                    0.28,
                )

    # 1.3 -- Forêt du Nimba ----------------------------------------------------

    def foret():
        alea = random.Random(1752)
        mont = trace(
            (43, 73),
            (47, 66.6),
            (56, 52, 66, 45.0),
            (74, 38.4, 82, 36.6),
            (90, 34.6, 102, 36),
            (102, 80),
            (43, 80),
        )
        remplir(mont, degrade(0, 35, 0, 70, "#7EC0A0", "#3E8E6E", "#1E5E50"))
        with decoupe(mont):
            for _ in range(nombre(560)):
                x, y = alea.uniform(45, 101), alea.uniform(36, 74)
                t = (y - 36) / 38
                r = 0.7 + 0.7 * t
                c = mix(
                    alea.choice(("#A8DCA8", "#6EB48A", "#4E9A74")),
                    alea.choice(("#8EC45E", "#2E7E4E", "#1E5E44")),
                    t,
                )
                courbe(
                    x - r, y + 0.5, x, y - 1.0 * r, x + r, y + 0.5, c, 0.4 + 0.36 * t
                )
        halo(76, 47, 30, 4.6, "#E9FBE6", 110)
        # Cascade
        chute = trace(
            (71.0, 49.4),
            (73.6, 49.2),
            (74.4, 58, 76.4, 69.4),
            (68.8, 69.4),
            (70.4, 58, 71.0, 49.4),
        )
        remplir(chute, degrade(0, 49, 0, 69, "#FFFFFF", "#E9FBFF", "#A8E6EC"))
        with decoupe(chute):
            for _ in range(nombre(36)):
                x, y = alea.uniform(69, 76), alea.uniform(49, 66)
                courbe(
                    x,
                    y,
                    x + 0.1,
                    y + 1.8,
                    x,
                    y + 4,
                    rgba(alea.choice(("#5EC4D8", "#FFFFFF", "#A8E6F0")), 210),
                    0.26,
                )
        halo(72.6, 69.4, 7, 2.2, "#FFFFFF", 235)
        for x, base, h, r in (
            (62, 73, 17, 5.0),
            (87, 72, 23, 6.6),
            (97.6, 73, 18, 5.8),
        ):  # grands arbres
            ligne(x, base, x, base - h, "#6E4E42", 0.95)
            for s in (-1, 1):
                remplir(
                    trace(
                        (x, base - 4),
                        (x + s * 0.6, base - 1, x + s * 1.9, base + 0.3),
                        (x, base + 0.3),
                    ),
                    "#5E4038",
                )
                courbe(
                    x,
                    base - h * 0.72,
                    x + s * r * 0.4,
                    base - h * 0.86,
                    x + s * r * 0.7,
                    base - h * 0.95,
                    "#6E4E42",
                    0.52,
                )
            frondaison(
                [
                    (x, base - h - 1.2, r * 0.62),
                    (x - r * 0.6, base - h + 0.3, r * 0.5),
                    (x + r * 0.6, base - h + 0.2, r * 0.5),
                ],
                ("#1E5644", "#2E7E4E", "#5EA84E", "#B4DC74"),
                alea,
                1.0,
            )

    def rives():
        alea = random.Random(9)
        remplir(
            trace(
                (-2, 71),
                (12, 67.6, 26, 69.6),
                (40, 72.4, 52, 70.0),
                (72, 66.8, 102, 69.6),
                (102, 96),
                (-2, 96),
            ),
            degrade(0, 68, 0, 94, "#FFECB8", "#E9CC82", "#9EB860", "#3E8A52"),
        )
        for _ in range(nombre(60)):
            x, y = alea.uniform(0, 46), alea.uniform(71, 80)
            ovale(x, y, 0.3, 0.14, rgba(alea.choice(("#FFFFFF", "#C49A5E")), 180))
        riviere = trace(
            (66, 69.6),
            (72, 68.2, 78, 69.6),
            (77, 73, 86, 74.8),
            (99, 77, 102, 80),
            (102, 96),
            (44, 96),
            (36, 90, 48, 84),
            (62, 79, 64, 75),
            (63, 72, 66, 69.6),
        )
        trait(riviere, "#C4A468", 1.2)
        remplir(
            riviere, degrade(0, 68, 0, 95, "#D9F8F0", "#4EB8AE", "#1E7E8E", "#1E5470")
        )
        with decoupe(riviere):
            vagues(71, 94, ("#FFFFFF", "#A8ECE0", "#1E6E82"), alea, 170, 38, 101)
        herbes(150, (-1, 80, 44, 94), 3.0, ("#D2E486", "#5EAA4E", "#2E7E4E"), alea, 0.3)

    # 1.4 -- Danseur masqué dan ------------------------------------------------

    def danseur(x, y, e):
        peau, raphia = "#6E3E2A", ("#FFE9A8", "#E2B45E", "#A87438")
        alea = random.Random(17)
        with repere(x, y, e):
            halo(0, 0.4, 9, 1.3, "#2E5A3A", 200)
            for pts in (
                [(-1.4, -9), (-3.6, -5.4), (-3.2, -0.6)],
                [(1.4, -9), (4.4, -7.0), (4.6, -2.4)],
            ):
                jambe = lisser(pts, 9)
                remplir(ruban(jambe, (2.9, 2.5, 1.9)), "#F2E6D2")
                with decoupe(ruban(jambe, (2.9, 2.5, 1.9))):
                    for px, py in jambe[1::2]:
                        ligne(px - 2.4, py + 0.4, px + 2.4, py - 0.4, "#1E4E9E", 0.5)
                px, py = pts[2]
                remplir(
                    trace(
                        (px - 0.7, py - 0.6),
                        (px + 0.6, py - 0.6),
                        (px + 2.2, py + 0.5),
                        (px + 2.0, py + 0.95),
                        (px - 0.8, py + 0.9),
                    ),
                    peau,
                )
                for k in range(6):
                    ligne(
                        px - 0.9 + 0.34 * k,
                        py - 1.6,
                        px - 1.1 + 0.42 * k,
                        py - 0.3,
                        raphia[k % 3],
                        0.32,
                    )
            for k in range(54):  # jupe de raphia
                t = k / 53
                a = -1 + 2 * t
                px = 3.0 * a
                courbe(
                    px,
                    -17.4,
                    px * 1.9 + alea.uniform(-0.4, 0.4),
                    -13.4,
                    px * 2.7 + 1.0 + alea.uniform(-0.4, 0.4),
                    -6.4 - 2.4 * abs(a) ** 2 + alea.uniform(-0.8, 0.8),
                    alea.choice(raphia),
                    0.52,
                )
            torse = trace(
                (-3.0, -26),
                (0, -27, 3.0, -26),
                (3.0, -21, 2.5, -16.8),
                (-2.5, -16.8),
                (-3.0, -21, -3.0, -26),
            )
            remplir(torse, degrade(-3, 0, 3, 0, "#1E4E9E", "#2E6EC8", "#1E3E7E"))
            with decoupe(torse):
                for k in range(6):
                    remplir(
                        rect(-3.2 + 1.2 * k, -28, 0.42, 12),
                        ("#FFFFFF", "#FFD23E")[k % 2],
                    )
            remplir(rect(-3.0, -18.2, 6.0, 1.4), "#C8263A")
            for k in range(8):
                ovale(-2.6 + 0.75 * k, -17.5, 0.26, 0.26, "#FFF6E2")
            for pts, bout in (
                ([(-2.8, -25.2), (-6.6, -24.0), (-8.6, -28.6)], -1),
                ([(2.8, -25.2), (7.0, -26.2), (9.4, -22.8)], 1),
            ):
                bras = lisser(pts, 9)
                manche = ruban(bras, (2.7, 2.6, 2.2))
                remplir(manche, "#F2E6D2")
                with decoupe(manche):  # toile de coton rayée
                    for i, (px, py) in enumerate(bras[::2]):
                        ligne(
                            px - 1.6,
                            py - 1.8,
                            px + 1.6,
                            py + 1.8,
                            ("#1E4E9E", "#C8263A")[i % 2],
                            0.52,
                        )
                px, py = pts[2]
                ovale(px, py, 0.85, 0.85, peau)
                for k in range(6):
                    ligne(
                        px - 0.9 * bout + 0.2 * k,
                        py + 1.0,
                        px - 1.0 * bout + 0.3 * k,
                        py + 2.8,
                        raphia[k % 3],
                        0.3,
                    )
            ligne(-9.6, -31.4, -7.6, -25.6, "#8E5A36", 0.5)  # chasse-mouches
            for k in range(9):
                courbe(
                    -9.6,
                    -31.4,
                    -11.4 + 0.2 * k,
                    -33.4,
                    -13.4 + 0.5 * k,
                    -31.0 - 0.3 * k,
                    "#FFF6E2",
                    0.3,
                )
            # Collerette et masque
            for k in range(40):
                t = -1 + 2 * k / 39
                courbe(
                    t * 2.4,
                    -28.6,
                    t * 4.4,
                    -27.0,
                    t * 4.6,
                    -23.6 - 1.4 * abs(t) + alea.uniform(-0.6, 0.6),
                    alea.choice(raphia),
                    0.46,
                )
            for k in range(21):  # coiffe de plumes
                a = -165 + 150 * k / 20
                plume(
                    0,
                    -34.2,
                    a,
                    5.8 + 0.7 * (k % 2),
                    0.62,
                    ("#FFFFFF", "#C8263A", "#1E1A2A")[k % 3],
                )
            masque = trace(
                (-3.0, -34.8),
                (-3.4, -38.2, 0, -38.4),
                (3.4, -38.2, 3.0, -34.8),
                (3.0, -31.0, 1.4, -28.4),
                (0, -26.8, -1.4, -28.4),
                (-3.0, -31.0, -3.0, -34.8),
            )
            remplir(masque, degrade(-3, -38, 3, -27, "#7E5A4E", "#3A2630", "#1A121E"))
            ligne(0, -38.0, 0, -34.2, "#A87E66", 0.36)
            for s in (-1, 1):
                remplir(
                    trace(
                        (s * 0.5, -33.8),
                        (s * 1.5, -34.8, s * 2.5, -33.8),
                        (s * 1.5, -33.1, s * 0.5, -33.8),
                    ),
                    "#FFF6E2",
                )
                ligne(s * 0.8, -33.8, s * 2.2, -33.8, "#1A121E", 0.3)
                courbe(s * 0.4, -35.0, s * 1.5, -35.8, s * 2.6, -34.9, "#A87E66", 0.27)
            remplir(
                trace(
                    (-0.42, -34.0),
                    (0.42, -34.0),
                    (0.9, -31.4),
                    (0, -31.0),
                    (-0.9, -31.4),
                ),
                degrade(-0.9, 0, 0.9, 0, "#A87E66", "#4E343A"),
            )
            remplir(
                trace(
                    (-0.95, -29.7), (0, -30.5, 0.95, -29.7), (0, -28.9, -0.95, -29.7)
                ),
                "#7E5A4E",
            )
            ligne(-0.75, -29.7, 0.75, -29.7, "#1A121E", 0.24)

    # 1.5 -- Hippopotames pygmées ----------------------------------------------

    def hippo(x, y, e, petit=False):
        clair, gris, nuit = "#A89AA8", "#5E5268", "#2E2640"
        with repere(x, y, e):
            for pts, l in (
                ([(-7.4, -8), (-7.0, -3.4), (-7.6, -0.2)], (5.0, 3.6, 3.6)),
                ([(8.6, -8), (9.0, -3.4), (8.4, -0.2)], (5.2, 3.8, 3.6)),
            ):
                remplir(ruban(lisser(pts, 6), l), nuit)
            corps = trace(
                (-13.6, -10.6),
                (-13.0, -17.4, -5.0, -18.6),
                (4.0, -20.6, 11.0, -17.8),
                (16.8, -15.0, 16.4, -9.4),
                (16.0, -4.4, 11.0, -3.4),
                (0, -1.6, -9.0, -3.4),
                (-13.6, -5.0, -13.6, -10.6),
            )
            remplir(corps, degrade(0, -20, 0, -2, clair, gris, "#4A3E58", "#8E6E7E"))
            with decoupe(corps):
                halo(3, -17.8, 9, 2.2, "#FFFFFF", 150)
                halo(12, -13, 2.6, 3.6, "#D2C8D6", 90)
                for k in range(4):
                    courbe(
                        -9.4 + 0.9 * k,
                        -16.6 + 0.5 * k,
                        -8.0 + 0.8 * k,
                        -11,
                        -9.0 + 0.9 * k,
                        -6,
                        rgba(nuit, 110),
                        0.27,
                    )
            courbe(16.0, -12.6, 18.0, -11.4, 17.6, -8.6, gris, 0.85)
            remplir(
                trace(
                    (7.6, -6),
                    (6.8, -13.6, 11.8, -14.4),
                    (17.4, -13.6, 16.4, -7.0),
                    (15.6, -3.6, 14.4, -2.6),
                    (9.6, -2.6),
                ),
                degrade(7, 0, 17, 0, "#7E7088", gris, "#4A3E58"),
            )
            for pts, l in (
                ([(-9.6, -9), (-10.4, -4), (-10.0, -0.2)], (6.2, 4.4, 4.2)),
                ([(12.2, -6), (12.4, -3.4), (12.0, -0.2)], (4.8, 4.5, 4.2)),
            ):
                axe = lisser(pts, 7)
                teinte = degrade(
                    pts[0][0] - 3, 0, pts[0][0] + 4, 0, "#7E7088", gris, "#4A3E58"
                )
                if pts[0][0] < 0:
                    ovale(pts[0][0], pts[0][1], l[0] / 2, l[0] / 2 + 0.4, teinte)
                remplir(ruban(axe, l), teinte)
                for k in range(3):
                    ovale(pts[2][0] - 1.4 + 1.4 * k, -0.4, 0.62, 0.52, "#D2BCC4")
            tete = trace(
                (-10.4, -17.0),
                (-13.4, -19.6, -17.0, -18.4),
                (-20.0, -17.0, -22.0, -13.6),
                (-24.6, -11.4, -24.4, -8.4),
                (-24.0, -5.2, -20.0, -5.0),
                (-15.4, -4.8, -12.4, -6.4),
                (-8.6, -9.4, -10.4, -17.0),
            )
            remplir(tete, degrade(-20, -18, -14, -4, clair, "#6E6078", gris))
            halo(-22.0, -8.2, 2.9, 3.0, "#E9B4BC", 150)
            halo(-18.4, -16.0, 3.0, 1.6, "#FFFFFF", 120)
            courbe(-24.0, -7.6, -20.4, -5.8, -16.2, -8.2, nuit, 0.36)
            for px in (-23.6, -21.8):
                ovale(px, -11.2 + (0.5 if px < -23 else 0), 0.5, 0.36, nuit)
            for px, py in ((-13.4, -18.8), (-10.6, -17.4)):
                ovale(px, py, 1.05, 1.25, gris)
                ovale(px, py + 0.1, 0.58, 0.74, "#D9A8AE")
            r = 1.35 if petit else 1.0
            ovale(-17.2, -14.4, 0.95 * r, 0.9 * r, "#8E7E94")
            ovale(-17.3, -14.4, 0.62 * r, 0.62 * r, "#140E1E")
            ovale(-17.5, -14.65, 0.22 * r, 0.22 * r, "#FFFFFF")
            for k in range(5):
                ovale(-20.6 + 0.8 * k, -7.8 - 0.3 * (k % 2), 0.13, 0.13, nuit)

    def remous(x, y, l):
        for k in range(3):
            for s in (-1, 1):
                courbe(
                    x,
                    y + 0.9 + 0.7 * k,
                    x + s * l * 0.7,
                    y + 0.9 + 0.7 * k,
                    x + s * (l + 1.6 * k),
                    y - 0.2 + 0.5 * k,
                    rgba("#FFFFFF", 220 - 60 * k),
                    0.42,
                )

    # 1.6 -- Bulbul et poivrier ------------------------------------------------

    def bulbul(x, y, e):
        brun, clair, nuit = "#8E6A54", "#E2CDB4", "#3A2A30"
        with repere(x, y, e):
            for k in range(4):
                plume(
                    6.4,
                    -4.4 + 0.3 * k,
                    26 + 3 * k,
                    10.0 - 0.4 * k,
                    0.85,
                    (nuit, "#5E4640")[k % 2],
                )
            corps = trace(
                (-5.6, -11.4),
                (-1.6, -12.6, 2.4, -10.4),
                (6.8, -7.8, 8.0, -3.8),
                (4.6, -0.8, 0, -0.8),
                (-4.8, -1.2, -6.4, -5.4),
                (-7.0, -8.8, -5.6, -11.4),
            )
            remplir(corps, degrade(-4, -2, 3, -12, "#FFF2DC", clair, brun))
            with decoupe(corps):
                pelage(
                    [(-4.6, -6), (-1, -3.6), (3, -2.6)],
                    1.8,
                    1.2,
                    0.9,
                    0.8,
                    ("#FFFFFF", "#C4A48E"),
                    0.13,
                    2,
                    90,
                )
            remplir(
                trace((3.4, -1.6), (6.6, -2.6, 7.6, -4.2), (7.8, -1.8, 5.0, -0.6)),
                "#FFE27E",
            )
            for k in range(7):
                plume(
                    -2.2 + 0.8 * k,
                    -8.8 + 0.62 * k,
                    30 + 1.6 * k,
                    7.2 - 0.5 * k,
                    0.85,
                    (brun, "#6E5042")[k % 2],
                    rgba("#FFE9CC", 130),
                )
            for k in range(6):
                plume(
                    -2.8 + 0.7 * k,
                    -9.8 + 0.34 * k,
                    34,
                    3.2,
                    0.85,
                    ("#A8846A", brun)[k % 2],
                    rgba("#FFE9CC", 120),
                )
            tete = trace(
                (-3.6, -10.4),
                (-1.6, -13.4, -3.0, -15.8),
                (-3.4, -18.2, -5.6, -17.6),
                (-8.6, -17.4, -9.0, -14.4),
                (-9.2, -11.4, -7.0, -9.8),
                (-5.0, -8.8, -3.6, -10.4),
            )
            remplir(tete, degrade(0, -18, 0, -9, nuit, "#5E4640", brun))
            for k in range(4):
                plume(-5.0 + 0.5 * k, -17.0 + 0.3 * k, -78 + 16 * k, 2.0, 0.36, nuit)
            remplir(trace((-8.8, -15.4), (-12.4, -17.0), (-9.0, -13.9)), "#1A1420")
            remplir(trace((-8.8, -13.9), (-12.0, -12.7), (-8.2, -13.0)), "#1A1420")
            remplir(
                trace((-9.0, -14.6), (-11.0, -15.2), (-11.0, -13.8), (-8.8, -13.8)),
                "#E2566E",
            )
            ovale(-6.8, -14.8, 0.68, 0.68, "#140E14")
            ovale(-7.0, -15.0, 0.22, 0.22, "#FFFFFF")
            for px in (-1.0, 1.4):
                ligne(px, -1.0, px - 0.2, 1.2, "#3A2A30", 0.42)
                for d in (-0.8, 0, 0.8):
                    courbe(px - 0.2, 1.0, px + d, 1.0, px + d, 1.9, "#3A2A30", 0.34)

    def poivrier():
        branche(
            [(103, 24), (92, 27.4), (80, 27.6), (73, 30.0)],
            (1.8, 1.2, 0.8, 0.4),
            "#4E5E3A",
            "#7E8E4E",
            "#C4CE7E",
            6,
        )
        for x, y, a, l in (
            (97, 25.6, -110, 6.0),
            (93, 27, 62, 6.6),
            (86.6, 27.6, 120, 6.4),
            (77.6, 28.2, -140, 5.4),
            (73.4, 30, 165, 5.4),
            (76, 29, 78, 5.6),
            (99, 25, 80, 6.4),
        ):
            with repere(x, y, 1, a):
                coeur = trace(
                    (0, 0),
                    (l * 0.1, -l * 0.42, l * 0.55, -l * 0.34),
                    (l * 0.85, -l * 0.2, l * 1.05, 0),
                    (l * 0.85, l * 0.2, l * 0.55, l * 0.34),
                    (l * 0.1, l * 0.42, 0, 0),
                )
                remplir(
                    coeur,
                    degrade(0, -l * 0.4, 0, l * 0.4, "#8ED25E", "#3E9A4E", "#1E6A44"),
                )
                for d in (-0.24, -0.1, 0.1, 0.24):
                    courbe(
                        0,
                        0,
                        l * 0.4,
                        l * d * 1.3,
                        l * 0.95,
                        l * d * 0.2,
                        rgba("#D2F2A4", 170),
                        0.17,
                    )
        alea = random.Random(4)
        for x, y, n in (
            (90, 28, 8),
            (83.4, 28, 7),
            (95.4, 27, 9),
            (74.6, 30.4, 6),
        ):  # grappes de poivre
            courbe(x, y, x + 0.3, y + n * 0.5, x + 0.1, y + n * 0.95, "#6E8E4E", 0.27)
            for k in range(n * 2):
                ovale(
                    x + (0.55 if k % 2 else -0.45) + 0.1,
                    y + 0.8 + 0.46 * k,
                    0.6,
                    0.6,
                    alea.choice(("#E23E2E", "#C8262E", "#FF7A3E", "#4E9A4E")),
                )
                ovale(
                    x + (0.4 if k % 2 else -0.6) + 0.1,
                    y + 0.6 + 0.46 * k,
                    0.18,
                    0.18,
                    rgba("#FFFFFF", 190),
                )

    def patchwork():
        """Courtepointe à étoiles, tradition des quilteuses libériennes."""
        remplir(rect(-1, 94.2, 102, 7), "#FFF6E6")
        for i in range(18):
            x = 5.8 * i - 0.6
            fond = ("#1E3E8E", "#C8263A", "#F2B43E", "#2E8A5E")[i % 4]
            remplir(rect(x + 0.2, 94.6, 5.4, 5.4), fond)
            cx, cy = x + 2.9, 97.3
            for k in range(8):
                a = math.radians(45 * k)
                b, c = math.radians(45 * k + 22.5), math.radians(45 * k - 22.5)
                p = (cx + 2.3 * math.cos(a), cy + 2.3 * math.sin(a))
                remplir(
                    trace(
                        (cx, cy), (cx + 1.15 * math.cos(b), cy + 1.15 * math.sin(b)), p
                    ),
                    "#FFF6E6",
                )
                remplir(
                    trace(
                        (cx, cy), (cx + 1.15 * math.cos(c), cy + 1.15 * math.sin(c)), p
                    ),
                    mix(fond, "#FFFFFF", 0.62),
                )
        trait(trace((-1, 94.4), (101, 94.4), ferme=False), "#1E3E8E", 0.42)

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 11.05
        with cadre_drapeau(l, h):
            for k in range(11):
                painter.fillRect(
                    QRectF(0, k * h / 11, l, h / 11 + 0.02),
                    QColor("#FFFFFF" if k % 2 else "#BF0A30"),
                )
            c = 5 * h / 11
            painter.fillRect(QRectF(0, 0, c, c), QColor("#002868"))
            remplir(etoile(c / 2, c / 2, c * 0.3), "#FFFFFF")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ocean()
        trois_mats(34.4, 62.4, 0.8)
        volee(((52, 27, 0.6), (55, 25, 0.45), (30, 22, 0.5)), "#3E6E8E")
        foret()
        rives()
        palmier(2.6, 75.0, 5.6, 44.6, 0.9, 3, ("#1E6E4E", "#3E9A52", "#6EBE5A"))
        danseur(17.4, 91.4, 1.0)
        hippo(74.4, 90.4, 0.92)
        remous(74, 90.0, 15)
        hippo(47.6, 91.6, 0.42, True)
        remous(47.6, 91.4, 7)
        poivrier()
        bulbul(83.0, 25.8, 0.92)
        patchwork()
        assombrir_bords("#0E2E4E", 85)
        drapeau()
    finally:
        painter.restore()
