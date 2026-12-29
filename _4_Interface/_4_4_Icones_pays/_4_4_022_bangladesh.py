################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.022 – Bangladesh                                                         #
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


def draw_bangladesh_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Près des Sundarbans, des familles de pêcheurs dressent depuis des générations des loutres qui
    rabattent le poisson vers le filet ; la tradition se fait rare. Ici, elles ont pris les choses
    en main : le patron ronfle, l'une l'évente, l'autre remonte le filet plein d'ilish, le poisson
    national, et la troisième se sert. La barque est peinte comme un rickshaw de Dacca. Dans la
    brume, la mosquée aux soixante dômes de Bagerhat ; un tigre du Bengale lorgne la pêche depuis
    la mangrove. Nénuphars blancs, fleur nationale, et frise d'alpana.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (40.0, 27.0)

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

    def radial(x, y, r, *couleurs):
        g = QRadialGradient(QPointF(x, y), r)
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

    def vers_soleil(x, y):
        """Direction unitaire du point vers le soleil."""
        dx, dy = SOLEIL[0] - x, SOLEIL[1] - y
        n = math.hypot(dx, dy) or 1
        return dx / n, dy / n

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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
            ux, _ = vers_soleil(x, y)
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

    def corolle(
        x, y, r, n, angle, bord, coeur, forme=0.5, pointe=0.0, aplati=1.0, ecart=0.0
    ):
        """
        Fleur à n pétales : forme = largeur relative, pointe = 0 (rond) à 1 (aigu),
        ecart = décalage hélicoïdal des pétales.
        """
        painter.save()
        painter.translate(x, y)
        painter.scale(1, aplati)
        painter.rotate(angle)
        g = radial(0, 0, r, coeur, mix(coeur, bord, 0.55), bord, bord)
        w = r * forme
        for i in range(n):
            painter.save()
            painter.rotate(i * 360 / n)
            petale = trace(
                (0, 0),
                (
                    r * 0.25,
                    -w * 0.9,
                    r * (0.72 - 0.1 * pointe),
                    -w,
                    r * (1 - 0.02 * pointe),
                    -w * 0.34 * (1 - pointe),
                ),
                (r * (1.04 + 0.05 * pointe), 0, r, w * (0.42 * (1 - pointe) + ecart)),
                (r * (0.7 - 0.1 * pointe), w * (1 + ecart), r * 0.25, w * 0.9, 0, 0),
            )
            remplir(petale, g)
            if detail and r > 1.2:
                trait(petale, rgba(mix(bord, "#30102A", 0.45), 90), 0.05 + 0.02 * r)
                courbe(
                    r * 0.2,
                    0,
                    r * 0.5,
                    w * 0.12,
                    r * 0.85,
                    0,
                    rgba(mix(bord, "#30102A", 0.3), 70),
                    0.03 + 0.02 * r,
                )
            painter.restore()
        painter.restore()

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

    # 1.2 -- La rivière et la mangrove -----------------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 52),
            degrade(0, 0, 0, 49, "#2E9E9A", "#8ED2A2", "#FFF0A2", "#FFDC82"),
        )
        halo(40, 27, 44, 32, "#FFFBD2", 220)
        ovale(40, 27, 8.6, 8.6, "#FFFFF2")
        alea = random.Random(4)
        for x, y, l in ((60, 9, 14), (36, 12, 10), (54, 17, 9)):
            for k in range(4):
                ovale(
                    x + alea.uniform(-0.4, 0.4) * l,
                    y + 0.9 * k,
                    l * alea.uniform(0.4, 0.8),
                    0.5,
                    rgba("#FFFFE6", 130),
                )
        volee(
            [(30, 21, 0.8), (33.4, 19.4, 0.7), (51, 22.6, 0.8), (54.2, 20.8, 0.6)],
            "#3E7E7A",
        )

    def mosquee():
        """Mosquée aux soixante dômes : longue façade de brique et rangées de petites coupoles."""
        brique, clair, ombre = "#E29A6A", "#FFD29A", "#B2726A"
        for rang, (y, n, d) in enumerate(((36.6, 10, 0.0), (38.0, 11, 0.5))):
            for k in range(n):
                x = 27.0 + 3.5 * (k + d * -1) + 1.8
                c = mix(brique, "#FFF0A2", 0.36 - 0.2 * rang)
                remplir(
                    trace(
                        (x - 1.6, y + 1.4),
                        (x - 1.6, y - 1.4, x, y - 1.6),
                        (x + 1.6, y - 1.4, x + 1.6, y + 1.4),
                    ),
                    degrade(x - 1.6, 0, x + 1.6, 0, clair, c, ombre),
                )
        remplir(rect(24.6, 38.6, 40.0, 10.4), degrade(0, 38, 0, 49, "#EEAE7A", brique))
        ligne(24.6, 39.2, 64.6, 39.2, clair, 0.5)
        for k in range(11):
            x, g = 26.9 + 3.54 * k, 1.35 if k == 5 else 1.0
            remplir(
                trace(
                    (x - 1.1 * g, 49),
                    (x - 1.1 * g, 49 - 4.4 * g),
                    (x - 1.0 * g, 49 - 6.2 * g, x, 49 - 6.9 * g),
                    (x + 1.0 * g, 49 - 6.2 * g, x + 1.1 * g, 49 - 4.4 * g),
                    (x + 1.1 * g, 49),
                ),
                "#8E5E66",
            )
        for x in (24.4, 64.8):
            remplir(
                rect(x - 1.9, 35.0, 3.8, 14.0),
                degrade(x - 1.9, 0, x + 1.9, 0, clair, brique, ombre),
            )
            for y in (38.0, 42.6):
                ligne(x - 1.9, y, x + 1.9, y, ombre, 0.4)
            remplir(
                trace(
                    (x - 2.2, 35.2),
                    (x - 2.0, 32.4, x, 31.6),
                    (x + 2.0, 32.4, x + 2.2, 35.2),
                ),
                degrade(x - 2, 0, x + 2, 0, clair, brique, ombre),
            )

    def riviere():
        painter.fillRect(
            QRectF(-1, 48.4, 102, 46),
            degrade(0, 48, 0, 93, "#FFE896", "#9ED6A2", "#3EA29A", "#1E7282"),
        )
        alea = random.Random(6)
        for x, y, r in ((2, 47.4, 4.0), (9, 47.0, 4.4), (16, 47.8, 3.2)):
            frondaison(
                [(x, y, r)], ("#4E8E6E", "#6EAE72", "#A2CE7E", "#E2EE9E"), alea, 0.9
            )
        brume(43, 7, "#FFF2B2", 150)
        reflets(40, 50, 92, ("#FFFFF2", "#FFF6BE"), alea, 150, 1.8)
        vagues(51, 93, ("#FFFFE2", "#BEEAC2", "#1E6E7E"), alea, 190)

    def mangrove():
        """Palétuviers aux racines échasses, sur la berge de droite."""
        alea = random.Random(12)
        for x, h, inc in ((79.0, 24, -2.0), (90.0, 28, 1.5), (98.0, 24, 2.0)):
            branche(
                [(x, 51.0), (x + 0.4 * inc, 40), (x + inc, 49.0 - h)],
                (1.0, 1.3, 0.7),
                "#4E3A42",
                "#7E5A4E",
                "#C2946A",
                int(x),
            )
            for k in (0, 6, 1, 5, 2, 4, 3):
                d = -7.2 + 2.4 * k
                courbe(
                    x + 0.12 * d,
                    44.6 + 0.5 * abs(k - 3),
                    x + 0.9 * d,
                    46.4,
                    x + d,
                    57.0 + 0.3 * abs(d),
                    "#5E4646" if k % 2 else "#7E5E4E",
                    1.0,
                )
        frondaison(
            [
                (74, 24, 5.0),
                (80, 17, 6.4),
                (88, 13, 7.0),
                (97, 14, 7.0),
                (102, 24, 6.0),
                (78, 30, 4.4),
                (101, 36, 5.0),
            ],
            ("#1E4E46", "#2E7E52", "#5EAE52", "#BEDE62"),
            alea,
            1.0,
        )

    def tigre():
        """Tête de tigre qui dépasse du feuillage, langue sortie. Origine au milieu du visage."""
        orange, clair, noir, blanc = "#FF962E", "#FFBE5E", "#3A2230", "#FFFBEC"
        for s in (-1, 1):
            ovale(5.4 * s, -5.6, 2.5, 2.5, noir)
            ovale(5.3 * s, -5.3, 1.5, 1.5, blanc)
        tete = trace(
            (-7.6, 0.6),
            (-7.8, -7.0, 0, -7.2),
            (7.8, -7.0, 7.6, 0.6),
            (8.2, 3.4, 5.4, 5.0),
            (3.6, 7.4, 0, 7.4),
            (-3.6, 7.4, -5.4, 5.0),
            (-8.2, 3.4, -7.6, 0.6),
        )
        remplir(tete, degrade(0, -7, 0, 7, orange, clair))
        with decoupe(tete):
            for s in (-1, 1):
                ovale(6.8 * s, 4.4, 3.0, 2.8, blanc)
                ovale(3.1 * s, -2.4, 2.1, 2.0, blanc)
                for y, l in ((-0.2, 3.0), (2.0, 3.2), (4.0, 2.6)):
                    remplir(
                        trace(
                            (8.4 * s, y - 0.8),
                            ((8.4 - 0.6 * l) * s, y - 0.4, (8.4 - l) * s, y + 0.5),
                            ((8.4 - 0.5 * l) * s, y + 0.6, 8.4 * s, y + 0.8),
                        ),
                        noir,
                    )
                remplir(trace((1.0 * s, -7.6), (3.0 * s, -7.2), (3.4 * s, -5.0)), noir)
            remplir(trace((-0.7, -7.6), (0.7, -7.6), (0, -3.6)), noir)
        for s in (-1, 1):
            ovale(1.5 * s, 3.2, 2.1, 1.7, blanc)
            ovale(3.0 * s, -1.2, 1.35, 1.5, "#FFF6A2")
            ovale(3.0 * s - 0.35, -0.9, 0.85, 1.05, noir)
            ovale(3.0 * s - 0.6, -1.3, 0.32, 0.36, "#FFFFFF")
            for k in range(3):
                ovale(1.5 * s + 0.6 * (k - 1), 3.1 + 0.4 * (k % 2), 0.16, 0.16, noir)
        remplir(
            trace(
                (-1.5, 0.9),
                (0, 0.5, 1.5, 0.9),
                (0.9, 2.2, 0, 2.4),
                (-0.9, 2.2, -1.5, 0.9),
            ),
            "#E2627A",
        )
        courbe(-2.8, 4.0, -1.4, 5.4, 0, 4.0, noir, 0.44)
        courbe(0, 4.0, 1.4, 5.4, 2.8, 4.0, noir, 0.44)
        ligne(0, 2.4, 0, 4.0, noir, 0.4)
        remplir(
            trace(
                (-1.6, 4.9),
                (-0.4, 4.7, 0.2, 4.4),
                (0.4, 7.2, -0.8, 7.4),
                (-2.0, 7.2, -1.6, 4.9),
            ),
            "#F2527A",
        )

    # 1.3 -- Le patron et ses loutres ------------------------------------------

    def tete_loutre(regard=0.0, humeur="ravie"):
        """Tête ronde et aplatie, grosses moustaches. Origine au milieu du visage."""
        brun, clair, creme, noir = "#8E5A42", "#B27A56", "#FFEACA", "#2E1E2A"
        d = 0.8 * regard
        for s in (-1, 1):
            ovale(4.4 * s, -2.5, 1.35, 1.25, "#6E4236")
            ovale(4.4 * s, -2.3, 0.7, 0.65, "#D2967A")
        remplir(
            trace(
                (-5.0, 0.2),
                (-5.0, -4.7, 0, -4.7),
                (5.0, -4.7, 5.0, 0.2),
                (4.9, 4.4, 0, 4.5),
                (-4.9, 4.4, -5.0, 0.2),
            ),
            degrade(0, -4.7, 0, 4.4, clair, brun),
        )
        ovale(d, 2.6, 3.6, 1.9, creme)
        for s in (-1, 1):
            ovale(1.45 * s + d, 1.5, 2.0, 1.55, creme)
            for k in range(3):  # moustaches
                courbe(
                    2.2 * s + d,
                    1.3 + 0.4 * k,
                    4.4 * s + d,
                    0.8 + 0.7 * k,
                    6.4 * s + d,
                    1.3 + 1.0 * k,
                    "#FFFFFF",
                    0.2,
                )
        for s in (-1, 1):
            x = 2.4 * s + 0.6 * d
            if humeur == "effort":
                courbe(
                    x - 0.9,
                    -1.8 + 0.4 * s,
                    x,
                    -1.1,
                    x + 0.9,
                    -1.8 - 0.4 * s,
                    noir,
                    0.44,
                )
                courbe(
                    x - 0.9,
                    -0.6 - 0.2 * s,
                    x,
                    -1.2,
                    x + 0.9,
                    -0.6 + 0.2 * s,
                    noir,
                    0.44,
                )
            elif humeur == "clin" and s > 0:
                courbe(x - 0.95, -1.0, x, -2.0, x + 0.95, -1.0, noir, 0.44)
            else:
                ovale(x, -1.3, 0.85, 1.05, noir)
                ovale(x + 0.3 * regard - 0.05, -1.7, 0.34, 0.38, "#FFFFFF")
        remplir(
            trace(
                (-1.2 + 1.3 * d, -0.1),
                (1.3 * d, -0.6, 1.2 + 1.3 * d, -0.1),
                (0.8 + 1.3 * d, 1.1, 1.3 * d, 1.2),
                (-0.8 + 1.3 * d, 1.1, -1.2 + 1.3 * d, -0.1),
            ),
            noir,
        )
        ovale(1.3 * d - 0.3, 0.0, 0.34, 0.18, "#FFFFFF")
        if humeur == "effort":
            remplir(rect(d - 1.2, 2.5, 2.4, 0.9), "#FFFFFF")
            ligne(d - 1.2, 2.95, d + 1.2, 2.95, noir, 0.2)
        else:
            remplir(
                trace(
                    (d - 1.3, 2.3),
                    (d, 2.7, d + 1.3, 2.3),
                    (d + 1.0, 4.0, d, 4.0),
                    (d - 1.0, 4.0, d - 1.3, 2.3),
                ),
                "#C22E4E",
            )

    def corps_loutre(penche=0.0):
        """Debout, ventre crème ; origine aux pieds, épaules à y = -12."""
        brun, clair, creme = "#8E5A42", "#A26E4E", "#FFEACA"
        membre([(-2.0, -1.8), (-6.0, -0.6), (-10.6, -2.4)], (1.9, 1.3, 0.4), "#7E4E3E")
        corps = trace(
            (-3.2, 0),
            (-5.4, -5.0, -3.0 + penche, -13.0),
            (3.0 + penche, -13.0),
            (5.4, -5.0, 3.2, 0),
        )
        remplir(corps, degrade(-4, 0, 4, 0, "#7E4E3E", brun, clair))
        with decoupe(corps):
            ovale(0.7 + 0.4 * penche, -6.4, 2.7, 7.6, creme)
        for x in (-2.0, 2.4):
            ovale(x, -0.2, 2.0, 0.9, "#7E4E3E")

    def ilish(x, y, e, angle=0.0, croque=False):
        """Alose argentée, ventre rebondi et queue fourchue."""
        with repere(x, y, e, angle):
            p = trace(
                (5.0, 0),
                (2.4, -2.5, -1.4, -1.8),
                (-3.4, -1.0, -4.0, -0.5),
                (-6.4, -2.6),
                (-5.6, 0),
                (-6.4, 2.6),
                (-4.0, 0.5),
                (-2.4, 2.4, 1.0, 2.4),
                (3.6, 2.0, 5.0, 0),
            )
            if croque:
                for u, v, q in ((-0.4, -2.6, 1.5), (1.7, -2.5, 1.3)):
                    rond = QPainterPath()
                    rond.addEllipse(QPointF(u, v), q, q)
                    p = p.subtracted(rond)
            remplir(p, degrade(0, -2.4, 0, 2.4, "#6E9ECE", "#D2EAF6", "#FFFFFF"))
            with decoupe(p):
                for k in range(3):
                    courbe(
                        2.0 - 1.6 * k,
                        -2.4,
                        1.2 - 1.6 * k,
                        0,
                        2.0 - 1.6 * k,
                        2.4,
                        rgba("#7E9EBE", 170),
                        0.26,
                    )
            ovale(3.4, -0.5, 0.5, 0.5, "#FFFFFF")
            ovale(3.5, -0.5, 0.3, 0.3, "#2E2E4E")

    def dormeur():
        """Allongé dans la barque, mains sous la nuque, chapeau de bambou sur le front."""
        peau, ombre, noir = "#A2683E", "#7E4A32", "#2E1E2A"
        # Traversin
        remplir(rect(9.4, 58.0, 12.0, 8.0), "#E2344E")
        for k in range(4):
            ligne(11 + 3 * k, 58.0, 11 + 3 * k, 66.0, "#FFFFFF", 0.5)
        for y in (60.0, 63.0):
            ligne(9.4, y, 21.4, y, "#FFFFFF", 0.4)
        # Mollet qui dépasse du pagne
        membre([(46.6, 53.0), (51.0, 60.0), (53.0, 67.0)], (1.8, 1.8, 1.4), peau)
        # Corps
        remplir(
            trace(
                (21.0, 58.6),
                (25.0, 54.4, 30.0, 55.0),
                (35.0, 53.8, 38.4, 57.4),
                (38.4, 68),
                (21.0, 68),
            ),
            degrade(0, 54, 0, 66, "#FFFFFF", "#D2DEEA"),
        )
        pagne = trace(
            (35.6, 56.4),
            (40.0, 51.6, 44.6, 47.6),
            (48.0, 47.0, 48.6, 50.6),
            (49.4, 54.0, 50.4, 57.6),
            (47.6, 60.4),
            (47.6, 68),
            (35.0, 68),
        )
        remplir(pagne, "#2E8ECE")
        with decoupe(pagne):
            for k in range(9):
                ligne(
                    33 + 2.6 * k,
                    46,
                    31 + 2.6 * k,
                    69,
                    "#FFFFFF" if k % 2 else "#1E5E9E",
                    0.5,
                )
                ligne(
                    33,
                    48 + 2.4 * k,
                    54,
                    46.6 + 2.4 * k,
                    "#FFFFFF" if k % 2 else "#1E5E9E",
                    0.5,
                )
        membre([(26.6, 58.6), (20.0, 64.0), (15.6, 60.6)], (1.9, 1.6, 1.4), peau)
        # Tête renversée
        with repere(20.0, 55.4, 1.0, -26):
            ovale(-4.6, 0.8, 1.2, 1.5, ombre)
            remplir(
                trace(
                    (-4.8, -0.6),
                    (-4.8, -5.2, 0, -5.2),
                    (4.8, -5.2, 4.8, -0.6),
                    (4.6, 4.8, 0, 5.0),
                    (-4.6, 4.8, -4.8, -0.6),
                ),
                degrade(-5, 0, 5, 0, peau, "#C28A5A"),
            )
            for s in (-1, 1):
                courbe(
                    2.0 * s - 1.2, -0.6, 2.0 * s, 0.5, 2.0 * s + 1.2, -0.6, noir, 0.44
                )
            ovale(0.2, 1.0, 0.95, 0.72, ombre)
            remplir(
                trace(
                    (-2.9, 2.6),
                    (-1.4, 1.2, 0.1, 1.7),
                    (1.6, 1.2, 3.1, 2.6),
                    (1.4, 2.7, 0.1, 2.3),
                    (-1.2, 2.7, -2.9, 2.6),
                ),
                noir,
            )
            ovale(0.4, 3.5, 0.75, 0.66, "#6E2A32")
            # Mathal, chapeau conique en bambou
            remplir(
                trace(
                    (-8.4, -1.6),
                    (-3.4, -6.0, -0.6, -9.6),
                    (3.0, -6.4, 7.2, -2.6),
                    (0.4, -3.6, -8.4, -1.6),
                ),
                degrade(-8, 0, 8, 0, "#C28A46", "#FFDC8E", "#E2B25E"),
            )
            for u, v in ((-5.6, -2.6), (-2.0, -3.2), (1.8, -3.2), (5.4, -2.8)):
                ligne(-0.6, -9.2, u, v, "#A2723E", 0.26)
            courbe(-5.2, -4.2, 0, -5.8, 5.0, -4.6, "#A2723E", 0.26)
        # Ronflements
        for x, y, e in ((13.6, 47.4, 1.0), (10.0, 42.4, 1.4), (5.0, 36.6, 1.9)):
            z = trace(
                (x - 1.1 * e, y - 1.2 * e),
                (x + 1.1 * e, y - 1.2 * e),
                (x - 1.1 * e, y + 1.2 * e),
                (x + 1.1 * e, y + 1.2 * e),
                ferme=False,
            )
            trait(z, "#1E7272", 0.62 * e)

    def eventail(x, y, angle):
        """Éventail rond en feuille de palmier, brodé."""
        with repere(x, y, 1, angle):
            ligne(0, 0, 0, -6.0, "#A2623A", 0.9)
            ovale(0, -9.0, 5.0, 4.6, "#E2344E")
            for k in range(18):
                a = math.radians(20 * k)
                ovale(
                    4.9 * math.cos(a), -9.0 + 4.5 * math.sin(a), 0.62, 0.62, "#FFC23E"
                )
            ovale(0, -9.0, 3.7, 3.4, "#FFF2CE")
            corolle(0, -9.0, 2.9, 8, 0, "#1E8E7E", "#8EDEB2", 0.5, 0.6)
            ovale(0, -9.0, 0.8, 0.8, "#FFC23E")

    def barque():
        """Coque relevée aux deux bouts, peinte comme un rickshaw."""
        bord = lisser(
            [
                (2.0, 51.0),
                (9.0, 59.4),
                (22.0, 64.0),
                (42.0, 65.4),
                (62.0, 64.0),
                (75.0, 59.4),
                (83.0, 50.4),
            ],
            9,
        )
        fond = lisser(
            [
                (83.0, 50.4),
                (79.0, 63.0),
                (69.0, 72.6),
                (56.0, 76.6),
                (42.0, 77.4),
                (28.0, 76.6),
                (15.0, 72.6),
                (6.4, 63.0),
                (2.0, 51.0),
            ],
            9,
        )
        coque = trace(*bord, *fond[1:])
        halo(43, 77.4, 42, 3.4, "#0E4A5E", 200)
        remplir(coque, degrade(0, 56, 0, 77, "#1E72C2", "#1E4E9E", "#2E2E6E"))
        with decoupe(coque):
            # Bande du bas, rouge à pois
            for q, c in ((6.6, "#FFC23E"), (5.8, "#E2304A")):
                bas = [(x, y - q) for x, y in fond]
                remplir(trace(*bas, (0, 90), (90, 90)), c)
            for x, y in fond[4:-4:3]:
                ovale(x, y - 2.8, 0.85, 0.85, "#FFFFFF")
            # Lotus et feuilles
            for k in range(8):
                x = 13.0 + 8.5 * k
                y = 70.6 - 0.0074 * (x - 42.6) ** 2 - 1.2
                for a in (-158, -22):
                    plume(x, y + 1.2, a, 4.2, 1.0, "#4ED28E")
                for a, l in (
                    (-150, 3.3),
                    (-30, 3.3),
                    (-122, 3.7),
                    (-58, 3.7),
                    (-90, 4.0),
                ):
                    plume(x, y + 1.7, a, l, 1.0, "#FF7EB2" if l < 3.9 else "#FFD2E6")
                ovale(x, y + 1.5, 0.8, 0.6, "#FFC23E")
        # Plat-bord jaune à triangles rouges
        remplir(ruban(bord, (0.6, 1.3, 1.4, 1.4, 1.4, 1.3, 0.6)), "#FFC23E")
        for k in range(3, len(bord) - 4, 2):
            (xa, ya), (xb, yb) = bord[k], bord[k + 1]
            remplir(
                trace(
                    (xa, ya + 1.0), (xb, yb + 1.0), ((xa + xb) / 2, (ya + yb) / 2 - 1.0)
                ),
                "#E2304A",
            )
        for x, y in ((2.4, 50.6), (82.6, 50.0)):
            ovale(x, y, 1.5, 1.5, "#E2304A")
            ovale(x, y, 0.7, 0.7, "#FFFFFF")

    def merle(x, y, e):
        """Shama dayal, l'oiseau national, noir et blanc, queue dressée."""
        with repere(x, y, e):
            for u in (-0.4, 0.6):
                ligne(u, -1.0, u + 0.1, 0.2, "#4E3A3A", 0.3)
            plume(-1.6, -2.6, -146, 4.4, 0.8, "#1E2A46")
            ovale(0, -2.4, 2.4, 1.7, "#FFFFFF")
            remplir(
                trace(
                    (-2.4, -2.4),
                    (-1.6, -4.4, 0.6, -5.0),
                    (0.8, -7.0, 2.4, -6.8),
                    (3.8, -6.4, 3.4, -4.4),
                    (2.8, -2.8, 1.6, -2.6),
                    (0, -3.2, -2.4, -2.4),
                ),
                "#1E2A46",
            )
            ligne(-1.7, -3.2, 0.6, -3.4, "#FFFFFF", 0.5)
            ligne(3.4, -5.4, 4.6, -5.2, "#1E2A46", 0.5)
            ovale(2.5, -5.6, 0.36, 0.36, "#FFFFFF")

    def filet():
        """Filet pendu à sa perche, plein d'ilish."""
        sac = trace(
            (-7.4, 0),
            (-10.0, 10.0, -4.6, 16.0),
            (0, 19.0, 4.6, 16.0),
            (10.0, 10.0, 7.4, 0),
            (0, 2.6, -7.4, 0),
        )
        for x in (-7.0, 0.0, 7.0):
            ligne(0, -11.6, x, 0.6 if x == 0 else 0, "#FFF2CE", 0.4)
        remplir(sac, rgba("#1E6E7E", 110))
        with decoupe(sac):
            alea = random.Random(5)
            for k, (x, y, a) in enumerate(
                (
                    (-4.0, 13.6, -14),
                    (3.6, 13.2, 192),
                    (-0.4, 15.4, 8),
                    (4.0, 9.2, 160),
                    (-3.8, 9.0, 24),
                    (0.2, 11.6, -30),
                    (-3.4, 4.8, -20),
                    (3.4, 5.2, 200),
                )
            ):
                ilish(x, y, 0.94, a + alea.uniform(-5, 5))
        ilish(0.8, 0.4, 0.94, -66)
        with decoupe(sac):
            mailles = QPainterPath()
            for k in range(-9, 10):
                mailles.moveTo(2.2 * k - 9, 0)
                mailles.lineTo(2.2 * k + 9, 18)
                mailles.moveTo(2.2 * k + 9, 0)
                mailles.lineTo(2.2 * k - 9, 18)
            trait(mailles, rgba("#FFF6DA", 210), 0.26)
        trait(sac, "#FFF2CE", 0.5)
        for x, y in ((-3.0, 19.6), (1.2, 21.2), (3.4, 19.0), (-1.0, 23.0)):
            remplir(
                trace(
                    (x, y - 1.2),
                    (x + 0.8, y + 0.4, x, y + 0.6),
                    (x - 0.8, y + 0.4, x, y - 1.2),
                ),
                "#FFFFFF",
            )

    def nenuphar(x, y, e):
        """Shapla blanc et ses feuilles."""
        with repere(x, y, e):
            for u, v, a in ((-5.0, 1.4, 20), (5.2, 1.8, 170)):
                feuille_ = trace(
                    (u, v),
                    (u + 4.4, v - 0.8),
                    (u + 3.0, v + 1.9, u, v + 1.8),
                    (u - 4.6, v + 1.7, u - 4.6, v),
                    (u - 4.4, v - 1.7, u, v - 1.7),
                    (u + 2.8, v - 1.7, u + 4.0, v - 1.4),
                )
                remplir(feuille_, degrade(0, v - 2, 0, v + 2, "#6ECE7A", "#2E8E62"))
                ligne(u, v, u - 3.4, v + 0.5 * math.cos(a), rgba("#D2F2A2", 170), 0.24)
            for a, l, c in (
                (-172, 4.0, "#F2DEEA"),
                (-8, 4.0, "#F2DEEA"),
                (-150, 4.6, "#FFF2F8"),
                (-30, 4.6, "#FFF2F8"),
                (-126, 5.0, "#FFFFFF"),
                (-54, 5.0, "#FFFFFF"),
                (-104, 5.2, "#FFFFFF"),
                (-76, 5.2, "#FFF2F8"),
                (-90, 4.4, "#FFFFFF"),
            ):
                plume(0, 0.4, a, l, 0.95, c, "#F2C2DA")
            ovale(0, -0.6, 1.1, 0.8, "#FFC23E")

    def gourmande():
        """Sur le dos dans l'eau, elle croque un poisson en douce. Origine au milieu du ventre."""
        brun, clair, creme = "#8E5A42", "#B27A56", "#FFEACA"
        halo(0, 2.6, 18, 3.0, "#0E4A5E", 170)
        membre([(11.0, 0.4), (16.0, 1.2), (20.0, -1.6)], (2.0, 1.4, 0.5), "#7E4E3E")
        corps = trace(
            (-9.0, 1.6),
            (-9.4, -4.4, 0, -4.6),
            (9.0, -4.4, 12.6, 0.8),
            (10.0, 3.6, 0, 3.6),
            (-8.0, 3.6, -9.0, 1.6),
        )
        remplir(corps, degrade(0, -4.6, 0, 3.6, clair, brun))
        with decoupe(corps):
            ovale(0.4, -3.8, 9.4, 3.8, creme)
        for x, a in ((9.4, 14), (12.4, 30)):  # pieds palmés en éventail
            with repere(x, -0.6, 1, a):
                remplir(
                    trace(
                        (-0.8, 0),
                        (-2.4, -3.6),
                        (-1.1, -3.2),
                        (0, -4.2),
                        (1.1, -3.2),
                        (2.4, -3.6),
                        (0.8, 0),
                    ),
                    "#7E4E3E",
                )
        with repere(-9.4, -3.0, 1.12, -10):
            tete_loutre(0.7, "clin")
        ilish(0.2, -7.6, 0.92, 188, True)
        for x, y in ((-3.2, -9.6), (-2.6, -8.0), (-3.8, -7.4)):
            remplir(trace((x, y), (x + 0.9, y + 0.2), (x + 0.3, y + 0.8)), "#D2EAF6")
        for xa, xb in ((-2.6, -1.0), (3.4, 2.4)):
            membre([(xa, -3.0), (xa + 1.0, -5.0), (xb, -6.6)], (1.3, 1.1, 0.9), brun)
        # Ligne d'eau
        for x, y, l in (
            (-13.0, 3.0, 6.0),
            (-3.0, 4.0, 9.0),
            (8.0, 3.6, 7.0),
            (15.0, 2.4, 5.0),
        ):
            courbe(x - l / 2, y, x, y + 0.9, x + l / 2, y, "#FFFFE2", 0.5)

    # 1.4 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Alpana : volutes et lotus blancs peints à la pâte de riz sur terre rouge."""
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#D23E3A", "#A2243A")
        )
        for k in range(-1, 11):
            x = 10 * k + 5
            for a, l in (
                (-180, 2.6),
                (0, 2.6),
                (-148, 3.0),
                (-32, 3.0),
                (-116, 3.3),
                (-64, 3.3),
                (-90, 3.5),
            ):
                plume(x, 98.6, a, l, 0.66, "#FFFFFF" if l > 2.9 else "#FFD2C2")
            ovale(x, 98.5, 0.8, 0.6, "#FFC23E")
            volutes = QPainterPath()
            for s in (-1, 1):
                volutes.moveTo(x + 5 + 1.9 * s, 99.2)
                volutes.cubicTo(
                    x + 5 + 2.4 * s, 95.2, x + 5 + 0.2 * s, 94.8, x + 5 + 0.3 * s, 96.6
                )
                volutes.quadTo(x + 5 + 0.6 * s, 97.6, x + 5 + 1.2 * s, 96.8)
            trait(volutes, "#FFFFFF", 0.44)
            for d in (-1.5, 0, 1.5):
                ovale(x + 5 + d, 94.5 - 0.2 * (d == 0), 0.34, 0.34, "#FFD27A")
            ovale(x + 5, 98.9, 0.5, 0.5, "#FFFFFF")
        ligne(-1, 92.9, 101, 92.9, "#FFC23E", 0.7)

    def drapeau():
        """Disque rouge décalé vers la hampe, sur fond vert."""
        h = 12.6
        with cadre_drapeau(21.0, h):
            painter.fillRect(QRectF(0, 0, 21.0, h), QColor("#006A4E"))
            ovale(9.45, h / 2, h / 3, h / 3, "#F42A41")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mosquee()
        riviere()
        mangrove()
        frondaison(
            [
                (86.0, 27.0, 5.0),
                (92.0, 23.0, 5.4),
                (98.0, 28.0, 5.4),
                (86.0, 34.0, 4.6),
                (97.6, 35.0, 4.6),
            ],
            ("#164242", "#1E5E4A", "#2E7E4E", "#5E9E4E"),
            random.Random(8),
            1.0,
        )
        with repere(92.0, 30.6, 0.86):
            tigre()
        frondaison(
            [(83.4, 34.0, 3.4), (89.0, 38.6, 3.6), (96.4, 38.6, 3.6)],
            ("#1E4E46", "#2E7E52", "#5EAE52", "#BEDE62"),
            random.Random(3),
            1.0,
        )
        ligne(71.0, 68.0, 88.6, 41.0, "#8E6A3E", 1.7)
        ligne(70.8, 67.6, 88.2, 40.8, "#FFDC8E", 0.8)
        with repere(88.4, 52.6, 0.94):
            filet()
        with repere(35.0, 63.4, 1.0, 0, -1):
            corps_loutre()
            membre(
                [(-2.4, -11.4), (-5.0, -8.0), (-2.8, -6.0)], (1.4, 1.3, 1.1), "#7E4E3E"
            )
        eventail(28.0, 50.2, -32)
        with repere(35.0, 63.4, 1.0, 0, -1):
            membre(
                [(2.4, -11.6), (5.6, -10.4), (7.8, -13.0)], (1.4, 1.3, 1.1), "#A26E4E"
            )
        with repere(34.6, 46.8, 1.04, 4):
            tete_loutre(-0.6)
        dormeur()
        with repere(64.6, 64.6, 1.0, -9):
            corps_loutre(0.4)
            membre(
                [(-2.0, -11.8), (3.0, -10.8), (9.6, -14.8)], (1.4, 1.3, 1.1), "#7E4E3E"
            )
            membre(
                [(2.6, -11.6), (7.2, -12.6), (11.2, -17.0)], (1.4, 1.3, 1.1), "#A26E4E"
            )
        trait(
            trace(
                (88.4, 41.0),
                (73.8, 45.8),
                (72.2, 48.4),
                (71.0, 54.0, 73.4, 62.0),
                ferme=False,
            ),
            "#FFF6DA",
            0.6,
        )
        for x, y in ((73.4, 46.2), (72.0, 48.8)):
            for d in (-0.6, 0.2):
                ligne(x + d - 0.3, y - 0.9, x + d + 0.5, y + 0.5, "#6E4236", 0.5)
        with repere(62.2, 47.6, 1.04, -8):
            tete_loutre(0.7, "effort")
        for x, y in ((55.4, 44.6), (57.0, 41.6), (68.4, 41.4)):
            plume(x, y, math.degrees(math.atan2(y - 48, x - 62)), 2.0, 0.5, "#FFFFFF")
        barque()
        merle(6.0, 53.6, 0.9)
        with repere(26.0, 85.0, 1.0):
            gourmande()
        nenuphar(62.0, 87.4, 1.0)
        nenuphar(90.0, 85.6, 1.16)
        nenuphar(76.6, 81.6, 0.7)
        assombrir_bords("#0E4A4E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
