################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.063 – République tchèque                                                 #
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


def draw_czechia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le plat du réveillon tchèque est la carpe, achetée vivante quelques jours avant Noël et gardée
    dans la baignoire. Les enfants lui donnent un nom, s'y attachent… et ne veulent plus la manger.
    Ici, une petite fille emmène la sienne vers la Vltava, baignoire comprise, sous les yeux du
    chat qui avait déjà sorti l'assiette. Derrière : le château de Prague et la cathédrale
    Saint-Guy, le pont Charles, ses statues et sa tour ; la lune est le cadran de l'horloge
    astronomique (1410). Frise inspirée du modrotisk, le tissu indigo imprimé.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (62.0, 20.0)
    NETS = (
        (12.6, 78.4, 7),
        (50.0, 59.0, 9),
        (38.0, 78.4, 7),
        (80.4, 70.6, 7),
        (62.0, 20.0, 14),
    )  # sans flocons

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

    def etoiles(n, bas, alea):
        """Ciel étoilé, plus clairsemé vers l'horizon."""
        for _ in range(nombre(n)):
            x, y = alea.uniform(0, 100), bas * alea.random() ** 1.4
            r = alea.uniform(0.07, 0.2) if alea.random() < 0.9 else 0.3
            ovale(
                x,
                y,
                r,
                r,
                rgba(
                    alea.choice(("#FFFFFF", "#FFF1CE", "#CFE3FF")),
                    (1 - 0.75 * y / bas) * alea.uniform(120, 255),
                ),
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

    # 1.2 -- La nuit de Noël ---------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def rond(x, y, r):
        p = QPainterPath()
        p.addEllipse(QPointF(x, y), r, r)
        return p

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(0, 0, 0, 58, "#0A0E36", "#161E62", "#34368E", "#7A529E", "#EE9A86"),
        )
        etoiles(130, 44, random.Random(4))

    def polaire(r, a):
        a = math.radians(a)
        return r * math.cos(a), r * math.sin(a)

    def chiffres_romains():
        """Deux fois douze heures, en lettres d'or tournées vers le bord."""
        encre = QPainterPath()
        formes = {
            "I": (((0, -1), (0, 1)),),
            "V": (((-0.8, -1), (0, 1), (0.8, -1)),),
            "X": (((-0.8, -1), (0.8, 1)), ((0.8, -1), (-0.8, 1))),
        }
        for h in range(24):
            nom = (
                "XII",
                "I",
                "II",
                "III",
                "IV",
                "V",
                "VI",
                "VII",
                "VIII",
                "IX",
                "X",
                "XI",
            )[h % 12]
            largeurs = [0.42 if c == "I" else 0.86 for c in nom]
            x = -sum(largeurs) / 2
            for c, l in zip(nom, largeurs):
                for pts in formes[c]:
                    for i, (u, v) in enumerate(pts):
                        px, py = x + l / 2 + 0.36 * u, -11.0 + 0.62 * v
                        a = math.radians(15 * h)
                        q = QPointF(
                            px * math.cos(a) - py * math.sin(a),
                            px * math.sin(a) + py * math.cos(a),
                        )
                        encre.lineTo(q) if i else encre.moveTo(q)
                x += l
        trait(encre, "#FFE28E", 0.17)

    def zodiaque(cx, cy):
        """Signes tracés d'un trait de plume dans l'anneau excentré."""
        signes = (
            (((-9, -4), (-5, -9), (0, 9), (5, -9), (9, -4)),),
            (
                ((-8, -9), (-3, -3), (3, -3), (8, -9)),
                ((0, -3), (6, 3), (0, 9), (-6, 3), (0, -3)),
            ),
            (
                ((-7, -9), (7, -9)),
                ((-7, 9), (7, 9)),
                ((-3, -9), (-3, 9)),
                ((3, -9), (3, 9)),
            ),
            (((-8, -2), (0, -7), (8, -5)), ((8, 2), (0, 7), (-8, 5))),
            (((-5, 5), (-6, 0), (-2, -9), (4, -7), (2, 4), (7, 8)),),
            (
                ((-8, 8), (-8, -7), (-3, -7), (-3, 8)),
                ((-3, -7), (2, -7), (2, 8)),
                ((2, -2), (8, 0), (0, 9)),
            ),
            (
                ((-8, 8), (8, 8)),
                ((-8, 3), (-3, 3), (-4, -4), (0, -8), (4, -4), (3, 3), (8, 3)),
            ),
            (
                ((-8, 8), (-8, -7), (-3, -7), (-3, 8)),
                ((-3, -7), (2, -7), (2, 7), (8, 7)),
            ),
            (((-8, 8), (8, -8), (1, -8)), ((8, -8), (8, -1)), ((-5, 0), (1, 6))),
            (((-8, -7), (-4, 5), (0, -7), (1, 6), (7, 5), (5, 0), (1, 3)),),
            (
                ((-8, -2), (-4, -6), (0, -2), (4, -6), (8, -2)),
                ((-8, 5), (-4, 1), (0, 5), (4, 1), (8, 5)),
            ),
            (
                ((-7, -9), (-3, 0), (-7, 9)),
                ((7, -9), (3, 0), (7, 9)),
                ((-8, 0), (8, 0)),
            ),
        )
        encre = QPainterPath()
        for k, signe in enumerate(signes):
            x, y = polaire(6.45, 30 * k + 15)
            for pts in signe:
                encre.moveTo(cx + x + 0.078 * pts[0][0], cy + y + 0.078 * pts[0][1])
                for u, v in pts[1:]:
                    encre.lineTo(cx + x + 0.078 * u, cy + y + 0.078 * v)
        trait(encre, "#FFF2C2", 0.17)

    def horloge(x, y, e):
        """Cadran astronomique de Prague, brillant comme une pleine lune."""
        dore = "#FFD25E"
        halo(x, y, 38 * e, 34 * e, "#A28EF2", 170)
        halo(x, y, 23 * e, 23 * e, "#E2D2FF", 220)
        with repere(x, y, e):
            ovale(0, 0, 15.7, 15.7, radial(0, 0, 15.7, "#FFFFFF", "#FFF6D2", "#FFE6A2"))
            ovale(0, 0, 14.9, 14.9, "#16245E")
            for k in range(24):
                px, py = polaire(13.6, 15 * k)
                remplir(etoile(px, py, 0.62, 0.45, 4, 15 * k), dore)
                ovale(*polaire(13.6, 15 * k + 7.5), 0.2, 0.2, "#FFF2C2")
            disque = rond(0, 0, 12.3)
            remplir(disque, degrade(-8, -11, 6, 9, "#A2E2F2", "#4EA2D6", "#2A66B2"))
            with decoupe(disque):
                ovale(0, 6.6, 9.8, 9.8, degrade(0, -3, 0, 13, "#FFB25E", "#D2603E"))
                ovale(0, 8.4, 6.6, 6.6, "#12102E")
                arcs = QPainterPath()
                for k in range(13):
                    a = 172 + 16.4 * k
                    arcs.moveTo(*polaire(3.6, a - 16))
                    arcs.quadTo(*polaire(8.4, a - 12), *polaire(12.3, a))
                trait(arcs, rgba("#FFE28E", 220), 0.16)
            trait(disque, dore, 0.42)
            trait(rond(0, 0, 14.9), dore, 0.4)
            if detail:
                chiffres_romains()
            # Anneau du zodiaque, excentré
            cx, cy = 2.3, 1.5
            anneau = rond(cx, cy, 7.5)
            anneau.addEllipse(QPointF(cx, cy), 5.4, 5.4)
            remplir(anneau, "#22387E")
            for r in (7.5, 5.4):
                trait(rond(cx, cy, r), dore, 0.42)
            crans = QPainterPath()
            for k in range(12):
                (xa, ya), (xb, yb) = polaire(5.4, 30 * k), polaire(7.5, 30 * k)
                crans.moveTo(cx + xa, cy + ya)
                crans.lineTo(cx + xb, cy + yb)
            trait(crans, dore, 0.2)
            if detail:
                zodiaque(cx, cy)
            ovale(0, 0, 3.3, 3.3, degrade(-2, -3, 2, 3, "#8EDACE", "#2E8E9E"))
            trait(rond(0, 0, 3.3), dore, 0.3)
            # Aiguilles : la lune, puis le soleil et sa main d'or
            xa, ya = polaire(12.6, 196)
            ligne(-0.24 * xa, -0.24 * ya, xa, ya, "#E2EAF6", 0.44)
            xl, yl = polaire(7.4, 196)
            ovale(xl, yl, 1.3, 1.3, "#F6FAFF")
            remplir(
                trace(
                    (xl, yl - 1.3),
                    (xl + 1.9, yl, xl, yl + 1.3),
                    (xl + 0.5, yl, xl, yl - 1.3),
                ),
                "#2A2A4E",
            )
            xa, ya = polaire(13.2, -52)
            ligne(-0.24 * xa, -0.24 * ya, xa, ya, "#FFC23E", 0.6)
            remplir(etoile(*polaire(8.6, -52), 2.5, 0.52, 12, 0), "#FFB22E")
            ovale(*polaire(8.6, -52), 1.4, 1.4, "#FFEA8E")
            ovale(*polaire(13.4, -52), 0.66, 0.66, "#FFE28E")
            ovale(0, 0, 0.8, 0.8, dore)

    # 1.3 -- Prague ------------------------------------------------------------

    def fenetres(x1, x2, y, pas, l, h, couleur):
        p = QPainterPath()
        x = x1
        while x <= x2:
            p.addRect(QRectF(x - l / 2, y, l, h))
            x += pas
        remplir(p, couleur)

    def aiguille(x, y, l, h, sombre, clair):
        """Flèche gothique à crochets, éclairée par la droite."""
        remplir(
            trace(
                (x - l, y),
                (x - 0.34 * l, y - 0.55 * h),
                (x, y - h),
                (x + 0.34 * l, y - 0.55 * h),
                (x + l, y),
            ),
            sombre,
        )
        remplir(
            trace(
                (x + 0.1 * l, y), (x, y - h), (x + 0.34 * l, y - 0.55 * h), (x + l, y)
            ),
            clair,
        )
        for k in range(1, 6):
            t = k / 6.4
            w = l * (1 - t) * 0.86
            ovale(x - w, y - h * t, 0.16, 0.16, sombre)
            ovale(x + w, y - h * t, 0.16, 0.16, clair)
        ligne(x, y - h, x, y - h - 1.0, "#FFD25E", 0.2)

    def cathedrale():
        """Saint-Guy vue du sud. Origine au pied, hauteur 29."""
        ombre, pierre, lueur, cuivre = "#4E3A6E", "#B27A7E", "#FFC27E", "#5EBEA2"
        # Nef, toit enneigé, contreforts
        remplir(
            trace((0, -9.6), (2, -14.8), (14.4, -14.8), (17.0, -9.6)),
            degrade(0, -15, 0, -9, "#EAF6FF", "#8EAEE2"),
        )
        remplir(rect(-2, -9.8, 19, 10), degrade(0, -10, 0, 0, pierre, lueur))
        for x in (0.6, 9.0, 11.6, 14.2, 16.8):
            remplir(rect(x - 0.42, -9.8, 0.84, 9.8), ombre)
            aiguille(x, -9.6, 0.5, 2.8, ombre, lueur)
        vitraux = QPainterPath()
        for x in (10.3, 12.9, 15.5):
            vitraux.addPath(
                trace(
                    (x - 0.6, -1.6),
                    (x - 0.6, -6.6),
                    (x - 0.5, -7.8, x, -8.4),
                    (x + 0.5, -7.8, x + 0.6, -6.6),
                    (x + 0.6, -1.6),
                )
            )
        remplir(vitraux, "#FFF2A2")
        # Les deux flèches de la façade ouest
        for x in (-8.0, -3.4):
            remplir(
                rect(x - 1.8, -14.6, 3.6, 14.6),
                degrade(x - 1.8, 0, x + 1.8, 0, ombre, pierre, lueur),
            )
            for y in (-13.4, -8.6):
                remplir(
                    trace(
                        (x - 0.6, y + 3.6),
                        (x - 0.6, y + 0.8),
                        (x, y - 0.4, x + 0.6, y + 0.8),
                        (x + 0.6, y + 3.6),
                    ),
                    "#2E2A5E",
                )
            for d in (-1.6, 1.6):
                aiguille(x + d, -14.4, 0.4, 3.0, ombre, lueur)
            aiguille(x, -14.4, 1.7, 11.4, ombre, "#D29A8E")
        # La grande tour sud et son bulbe de cuivre
        remplir(
            rect(2.4, -18.0, 5.2, 18.0), degrade(2.4, 0, 7.6, 0, ombre, pierre, lueur)
        )
        remplir(
            trace((4.2, -10.4), (4.2, -14.4), (5.0, -16.0, 5.8, -14.4), (5.8, -10.4)),
            "#FFF2A2",
        )
        ovale(5.0, -7.4, 1.25, 1.25, "#FFD25E")
        ovale(5.0, -7.4, 0.86, 0.86, "#22387E")
        remplir(rect(1.9, -18.6, 6.2, 0.9), lueur)
        for d in (2.3, 7.7):
            remplir(
                trace(
                    (d - 0.6, -18.6),
                    (d - 0.9, -20.4, d, -21.6),
                    (d + 0.9, -20.4, d + 0.6, -18.6),
                ),
                cuivre,
            )
        remplir(
            trace(
                (2.6, -18.6),
                (2.2, -21.2, 4.0, -22.2),
                (4.0, -23.4),
                (3.6, -24.6, 4.6, -25.4),
                (5.0, -29.4),
                (5.4, -25.4),
                (6.4, -24.6, 6.0, -23.4),
                (6.0, -22.2),
                (7.8, -21.2, 7.4, -18.6),
            ),
            degrade(2.4, 0, 7.6, 0, "#2E7E8E", cuivre, "#C2F2D2"),
        )
        ovale(5.0, -29.6, 0.36, 0.36, "#FFE28E")

    def palais():
        """Longue façade du château, au bord de la colline."""
        for x, y, l, h in (
            (-2, -5.4, 13, 5.4),
            (11, -6.6, 12, 6.6),
            (23, -5.4, 29, 5.4),
        ):
            remplir(rect(x, y, l, h), degrade(0, y, 0, 0, "#D2968E", "#FFCE8E"))
            remplir(
                trace(
                    (x - 0.3, y),
                    (x + 0.6, y - 1.9),
                    (x + l - 0.6, y - 1.9),
                    (x + l + 0.3, y),
                ),
                degrade(0, y - 2, 0, y, "#FFFFFF", "#A2C2EE"),
            )
            for k in range(2):
                fenetres(
                    x + 1.0,
                    x + l - 0.6,
                    y + 1.0 + 2.2 * k,
                    1.3,
                    0.5,
                    0.95,
                    "#FFFAC2" if k else "#5E467E",
                )

    def pavillon(x, y):
        """Tour d'angle du château."""
        remplir(
            rect(x - 1.9, y - 9.4, 3.8, 11.4),
            degrade(x - 1.9, 0, x + 1.9, 0, "#A27A8E", "#FFCE8E", "#D2968E"),
        )
        remplir(trace((x - 2.4, y - 9.2), (x, y - 14.6), (x + 2.4, y - 9.2)), "#EAF4FF")
        remplir(trace((x, y - 14.6), (x + 0.4, y - 9.2), (x + 2.4, y - 9.2)), "#8EAEE2")
        fenetres(x - 0.8, x + 0.9, y - 7.6, 1.6, 0.6, 1.3, "#FFFAC2")

    def maison(x, y, l, h, mur, alea):
        toit = h * 0.62
        remplir(
            rect(x, y - h, l, h), degrade(0, y - h, 0, y, mix(mur, "#4E3A7E", 0.4), mur)
        )
        remplir(
            trace((x - 0.3, y - h), (x + l / 2, y - h - toit), (x + l + 0.3, y - h)),
            "#B2465E",
        )
        remplir(
            trace(
                (x - 0.3, y - h),
                (x + l / 2, y - h - toit),
                (x + 0.66 * l, y - h - 0.6 * toit),
                (x + 0.42 * l, y - h - 0.36 * toit),
                (x + 0.3 * l, y - h),
            ),
            "#EAF4FF",
        )
        for u in (0.26, 0.7):
            for v in (0.78, 0.4):
                if alea.random() < 0.8:
                    remplir(rect(x + u * l - 0.28, y - v * h, 0.56, 0.8), "#FFEE9E")

    def saint_nicolas(x, y):
        """Coupole verte de Malá Strana et son clocher."""
        cuivre = degrade(x - 3, 0, x + 3, 0, "#2E7E8E", "#5EBEA2", "#C2F2D2")
        remplir(
            rect(x - 2.6, y - 6.0, 5.2, 6.0),
            degrade(0, y - 6, 0, y, "#D2A29E", "#FFDCA2"),
        )
        fenetres(x - 1.7, x + 1.8, y - 4.8, 1.15, 0.55, 2.4, "#FFF6B2")
        remplir(
            trace(
                (x - 3.0, y - 6.0),
                (x - 3.0, y - 10.4, x, y - 10.6),
                (x + 3.0, y - 10.4, x + 3.0, y - 6.0),
            ),
            cuivre,
        )
        remplir(
            trace(
                (x - 0.7, y - 10.4),
                (x - 0.8, y - 11.8),
                (x, y - 14.2),
                (x + 0.8, y - 11.8),
                (x + 0.7, y - 10.4),
            ),
            "#8EDAC2",
        )
        remplir(
            rect(x + 4.0, y - 9.6, 2.2, 9.6),
            degrade(x + 4, 0, x + 6.2, 0, "#A27A8E", "#FFD29E"),
        )
        remplir(
            trace(
                (x + 3.7, y - 9.6),
                (x + 3.9, y - 11.8, x + 5.1, y - 14.6),
                (x + 6.3, y - 11.8, x + 6.5, y - 9.6),
            ),
            "#5EBEA2",
        )

    def ville():
        """Colline du château à gauche, Vieille Ville à droite."""
        halo(26, 44, 40, 14, "#FFB27E", 190)
        halo(84, 46, 30, 12, "#FFB27E", 170)
        for x, h in ((73.6, 17.0), (77.6, 17.0)):  # Notre-Dame de Týn, au loin
            remplir(rect(x - 1.5, 51 - 0.56 * h, 3.0, 0.56 * h), "#6E4E8E")
            aiguille(x, 51 - 0.54 * h, 1.5, 0.5 * h, "#3E367A", "#8E669E")
            for d in (-1.3, 1.3):
                aiguille(x + d, 51 - 0.54 * h, 0.4, 0.26 * h, "#3E367A", "#8E669E")
        with repere(33.0, 41.0, 0.86):
            cathedrale()
        with repere(-1.0, 43.0, 1.0):
            palais()
            pavillon(52.0, 0.0)
        colline = trace((-3, 43.0), (51, 42.6), (58, 45.4, 64, 52), (-3, 53))
        remplir(colline, degrade(0, 43, 0, 52, "#A2BEEE", "#4E5EA2"))
        alea = random.Random(6)
        for _ in range(nombre(46)):  # arbres givrés
            x = alea.uniform(-1, 56)
            y, r = 44.2 + max(0, x - 48) * 0.4 + alea.uniform(0, 3), alea.uniform(
                0.7, 1.3
            )
            remplir(trace((x - r, y + r), (x, y - 2.0 * r), (x + r, y + r)), "#3A4A86")
            remplir(
                trace(
                    (x - 0.5 * r, y - 0.5 * r),
                    (x, y - 2.1 * r),
                    (x + 0.6 * r, y - 0.2 * r),
                    (x, y - 0.8 * r, x - 0.5 * r, y - 0.5 * r),
                ),
                "#EAF4FF",
            )
        saint_nicolas(8.0, 50.4)
        alea = random.Random(12)
        for y, xs in (
            (50.0, (18, 23, 29, 35, 40, 46, 51)),
            (53.0, (-2, 3, 14.6, 20.4, 26, 32, 37.4, 43.4, 49, 55, 60.4)),
        ):
            for x in xs:
                maison(
                    x,
                    y,
                    alea.uniform(4.6, 5.8),
                    alea.uniform(2.8, 4.0),
                    alea.choice(("#FFD29E", "#FFB28E", "#FFE2B2", "#F2A28E")),
                    alea,
                )
        for x, h, mur in (
            (66, 4.6, "#FFC28E"),
            (71, 5.4, "#FFE2B2"),
            (77, 4.6, "#FFB28E"),
            (93.4, 7.4, "#FFD29E"),
            (98, 9.0, "#FFB28E"),
        ):
            maison(x, 53.0, 5.6, h, mur, alea)

    def statue(x, y, e, sens):
        """Saint de pierre coiffé de neige, sur son socle."""
        pierre = "#2E265E"
        with repere(x, y, e, 0, sens):
            remplir(rect(-1.2, -2.0, 2.4, 2.2), pierre)
            remplir(
                trace(
                    (-1.0, -2.0),
                    (-1.3, -4.6, -0.6, -6.2),
                    (0.6, -6.2),
                    (1.2, -4.6, 0.9, -2.0),
                ),
                pierre,
            )
            ovale(0, -6.9, 0.62, 0.72, pierre)
            ligne(0.5, -5.6, 1.9, -6.6, pierre, 0.5)
            ligne(1.9, -2.2, 1.9, -9.0, pierre, 0.24)
            ligne(1.2, -8.1, 2.6, -8.1, pierre, 0.24)
            remplir(trace((-0.66, -7.1), (0, -8.2, 0.66, -7.1)), "#FFFFFF")
            remplir(
                trace((-1.1, -5.6), (-0.7, -6.6, -0.4, -6.2), (-0.8, -5.6)), "#FFFFFF"
            )
            ligne(-1.2, -2.0, 1.2, -2.0, "#EAF4FF", 0.34)

    def lanterne(x, y, h, e):
        halo(x, y - h, 6 * e, 6 * e, "#FFD27E", 210)
        ligne(x, y, x, y - h, "#1E1A3E", 0.34 * e)
        remplir(
            trace(
                (x - 0.5 * e, y - h),
                (x + 0.5 * e, y - h),
                (x + 0.8 * e, y - h - 1.7 * e),
                (x - 0.8 * e, y - h - 1.7 * e),
            ),
            "#FFF6C2",
        )
        remplir(
            trace(
                (x - 1.0 * e, y - h - 1.6 * e),
                (x, y - h - 2.8 * e),
                (x + 1.0 * e, y - h - 1.6 * e),
            ),
            "#1E1A3E",
        )

    def pont():
        """Pont Charles : arches de grès, neige sur le parapet, statues."""
        corps = trace((-3, 52.4), (90, 50.6), (90, 63.4), (-3, 61.6))
        remplir(corps, degrade(0, 51, 0, 63, "#8E5E72", "#E29E72", "#FFC27E"))
        if detail:
            alea = random.Random(8)
            joints = QPainterPath()
            for _ in range(nombre(190)):
                x, y = alea.uniform(-2, 88), alea.uniform(53, 62)
                joints.addRect(QRectF(x, y, alea.uniform(0.8, 1.8), 0.62))
            remplir(joints, rgba("#5E3A5E", 70))
        piles = (-5.0, 11.0, 27.6, 44.8, 62.8, 81.4)
        for a, b in zip(piles, piles[1:]):
            m, r = (a + b) / 2, (b - a) / 2 - 2.1
            haut = 55.8 - 0.012 * m
            vide = trace(
                (m - r, 63.6),
                (m - r, 60.4),
                (m - 0.94 * r, haut, m, haut),
                (m + 0.94 * r, haut, m + r, 60.4),
                (m + r, 63.6),
            )
            remplir(vide, degrade(0, haut, 0, 63, "#4E3672", "#5E5EA2", "#3E4E9E"))
            with decoupe(vide):
                remplir(
                    trace(
                        (m - r, 64),
                        (m - r, 60.4),
                        (m - 0.94 * r, haut, m, haut),
                        (m - 0.62 * r, haut + 0.8, m - 0.7 * r, 60.6),
                        (m - 0.7 * r, 64),
                    ),
                    "#FFB26E",
                )
            arc = trace(
                (m - r, 60.4),
                (m - 0.94 * r, haut, m, haut),
                (m + 0.94 * r, haut, m + r, 60.4),
                ferme=False,
            )
            trait(arc, "#FFE2AE", 0.4)
        for x in piles[1:-1]:
            remplir(
                trace(
                    (x - 1.9, 57.0),
                    (x, 55.6),
                    (x + 1.9, 57.0),
                    (x + 1.9, 62.6),
                    (x, 64.2),
                    (x - 1.9, 62.6),
                ),
                degrade(x - 1.9, 0, x + 1.9, 0, "#8E5A6E", "#FFC68E", "#B27272"),
            )
            remplir(
                trace((x - 2.2, 57.2), (x, 55.0), (x + 2.2, 57.2), (x, 56.4)), "#FFFFFF"
            )
        for k, x in enumerate((-1.0, 11.0, 19.4, 27.6, 36.2, 44.8, 53.6, 62.8, 71.8)):
            y = 52.2 - 0.0194 * x
            if k % 2 == 0:
                lanterne(x, y, 4.0, 0.8)
            else:
                statue(x, y, 0.94, 1 if k % 4 == 1 else -1)
        trait(trace((-3, 52.3), (90, 50.5), ferme=False), "#FFFFFF", 0.9)
        trait(trace((-3, 53.2), (90, 51.4), ferme=False), "#5E3A62", 0.3)

    def tour():
        """Tour gothique du pont, côté Vieille Ville. Pied du passage en (0, 0)."""
        ombre, pierre, lueur = "#3E2E5E", "#A2707A", "#FFC27E"
        remplir(
            rect(-7.4, -1, 14.8, 13.6),
            degrade(-7.4, 0, 7.4, 0, "#6E4A6E", "#E2A27A", "#8E5E72"),
        )
        # Toit d'ardoise, pointes et boules d'or
        remplir(
            trace((-5.4, -25.6), (-2.6, -36.0), (2.6, -36.0), (5.4, -25.6)),
            degrade(-5, 0, 5, 0, "#2E2A5E", "#5E5E9E"),
        )
        remplir(
            trace(
                (-5.4, -25.6),
                (-2.6, -36.0),
                (-0.6, -36.0),
                (-1.4, -31.0),
                (-3.0, -27.6),
                (-3.2, -25.6),
            ),
            "#EAF4FF",
        )
        remplir(rect(-3.0, -36.5, 6.0, 0.8), "#FFFFFF")
        for x in (-2.2, 2.2):
            ligne(x, -36.2, x, -39.8, "#FFD25E", 0.34)
            ovale(x, -39.0, 0.66, 0.66, "#FFE28E")
        for x in (-6.3, 6.3):
            remplir(
                rect(x - 1.0, -28.4, 2.0, 5.2),
                degrade(x - 1, 0, x + 1, 0, ombre, lueur),
            )
            aiguille(x, -28.2, 1.2, 6.6, "#2E2A5E", "#6E6EAE")
        corps = rect(-6.6, -25.6, 13.2, 25.8)
        remplir(corps, degrade(-6.6, 0, 6.6, 0, ombre, pierre, lueur, pierre))
        if detail:
            with decoupe(corps):
                alea = random.Random(3)
                for _ in range(nombre(120)):
                    x, y = alea.uniform(-6.6, 6), alea.uniform(-25, 0)
                    remplir(
                        rect(x, y, alea.uniform(0.8, 1.6), 0.6),
                        rgba(alea.choice((ombre, "#FFDCAE")), 62),
                    )
        # Galerie crénelée, arcatures, armoiries
        remplir(rect(-7.2, -27.0, 14.4, 2.2), degrade(-7, 0, 7, 0, pierre, lueur))
        for k in range(6):
            remplir(rect(-7.2 + 2.56 * k, -28.2, 1.6, 1.6), lueur)
            remplir(rect(-7.2 + 2.56 * k, -28.6, 1.6, 0.6), "#FFFFFF")
        for k in range(5):
            x = -4.8 + 2.4 * k
            remplir(
                trace(
                    (x - 0.75, -18.6),
                    (x - 0.75, -22.2),
                    (x, -24.0, x + 0.75, -22.2),
                    (x + 0.75, -18.6),
                ),
                "#FFF2A2" if k % 2 else "#2E265E",
            )
        remplir(rect(-7.0, -18.2, 14.0, 0.8), "#FFE2B2")
        ligne(-7.0, -18.5, 7.0, -18.5, "#FFFFFF", 0.36)
        for x, c in ((-3.4, "#E2344E"), (0.0, "#2E66C2"), (3.4, "#E2344E")):
            remplir(
                trace(
                    (x - 1.1, -15.6),
                    (x + 1.1, -15.6),
                    (x + 1.1, -13.4),
                    (x + 0.8, -12.2, x, -11.8),
                    (x - 0.8, -12.2, x - 1.1, -13.4),
                ),
                "#FFE28E",
            )
            remplir(
                trace(
                    (x - 0.75, -15.2),
                    (x + 0.75, -15.2),
                    (x + 0.75, -13.4),
                    (x + 0.5, -12.6, x, -12.4),
                    (x - 0.5, -12.6, x - 0.75, -13.4),
                ),
                c,
            )
        # Passage en arc brisé
        for m, c in ((4.0, "#FFE2B2"), (3.3, "#5E3A5E"), (2.7, "#FFCE7E")):
            remplir(
                trace(
                    (-m, 0.4),
                    (-m, -4.6),
                    (-0.9 * m, -4.6 - 1.05 * m, 0, -5.4 - 1.3 * m),
                    (0.9 * m, -4.6 - 1.05 * m, m, -4.6),
                    (m, 0.4),
                ),
                c,
            )
        halo(0, -2.6, 2.7, 4.4, "#FFFFFF", 200)

    # 1.4 -- La Vltava et la berge ---------------------------------------------

    def cygne(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            ovale(0, 0.5, 3.9, 0.7, rgba("#0E1648", 120))
            remplir(
                trace(
                    (-4.6, -2.8),
                    (-2.6, -4.2, 0.4, -3.2),
                    (2.6, -2.8, 3.0, -1.2),
                    (2.4, 0.6, -0.6, 0.6),
                    (-3.6, 0.4, -4.6, -2.8),
                ),
                degrade(0, -4, 0, 0.6, "#FFFFFF", "#C2D2F6"),
            )
            remplir(
                ruban(
                    lisser(
                        [
                            (2.0, -1.2),
                            (3.7, -3.2),
                            (2.6, -5.4),
                            (3.4, -7.0),
                            (4.8, -6.6),
                        ],
                        7,
                    ),
                    (1.0, 0.66, 0.56, 0.6, 0.5),
                ),
                "#FFFFFF",
            )
            remplir(trace((4.6, -7.1), (6.6, -6.0), (4.6, -5.9)), "#FF8E3E")
            ovale(4.4, -6.7, 0.2, 0.2, "#1E1A3E")
            courbe(-3.4, -2.6, -1.2, -3.0, 0.4, -1.4, "#A2B6E6", 0.3)

    def riviere():
        painter.fillRect(
            QRectF(-1, 61, 102, 16),
            degrade(0, 61, 0, 76, "#5E62B2", "#34469E", "#1E2E7E"),
        )
        alea = random.Random(2)
        for x in (3.0, 19.4, 36.2, 53.6, 71.8, 87.0):
            reflets(x, 63, 76, ("#FFC27E", "#FFE2A2"), alea, 70, 0.5)
        reflets(62.0, 63, 76, ("#FFF2C2", "#C2E2FF"), alea, 90, 1.1)
        vagues(63, 76, ("#A2B2F2", "#1A2468"), alea, 150)
        painter.fillRect(
            QRectF(80.0, 53.0, 22, 10.4), degrade(0, 53, 0, 63, "#8E5E72", "#D2927A")
        )
        for y in (55.4, 57.8, 60.2):
            ligne(94, y, 101, y, rgba("#5E3A5E", 110), 0.24)
        ligne(80, 53.0, 101, 53.0, "#FFFFFF", 0.9)

    def berge():
        bord = lisser(
            [(-3, 73.0), (14, 71.4), (34, 73.6), (58, 72.6), (80, 74.6), (103, 72.0)], 8
        )
        remplir(
            trace(*bord, (103, 96), (-3, 96)),
            degrade(0, 72, 0, 93, "#EAF4FF", "#C2D8FA", "#8EAEE8"),
        )
        trait(trace(*bord, ferme=False), "#FFFFFF", 0.7)
        halo(12, 86, 30, 11, "#FFE2EE", 210)
        halo(92, 86, 22, 10, "#FFE2EE", 170)
        for d in (0.0, 2.6):  # traces des patins
            courbe(-2, 91.4 - d, 16, 91.8 - d, 34, 88.8 - 0.6 * d, "#7E9ADA", 0.7)
            courbe(-2, 91.8 - d, 16, 92.2 - d, 34, 89.2 - 0.6 * d, "#FFFFFF", 0.3)

    def sapin_de_noel(x, y, h):
        alea = random.Random(5)
        for k in range(5):
            b, l = y - 0.17 * h * k, 0.34 * h * (1 - 0.17 * k)
            remplir(
                trace(
                    (x - l, b),
                    (x - 0.4 * l, b - 0.08 * h, x, b - 0.34 * h),
                    (x + 0.4 * l, b - 0.08 * h, x + l, b),
                    (x, b + 0.06 * h, x - l, b),
                ),
                degrade(x - l, 0, x + l, 0, "#2E8E6E", "#14525E"),
            )
            courbe(
                x - 0.96 * l,
                b - 0.2,
                x,
                b + 0.05 * h,
                x + 0.96 * l,
                b - 0.2,
                "#FFFFFF",
                0.7,
            )
            for _ in range(3):
                u = alea.uniform(-0.6, 0.6)
                px, py = x + u * l, b - 0.07 * h
                c = alea.choice(("#FF5E5E", "#FFD25E", "#7EE2FF"))
                halo(px, py, 1.5, 1.5, c, 120)
                ovale(px, py, 0.56, 0.56, c)
        halo(x, y - 1.02 * h, 4, 4, "#FFF2A2", 220)
        remplir(etoile(x, y - 1.02 * h, 1.9), "#FFE25E")

    # 1.5 -- La carpe dans sa baignoire ----------------------------------------

    def tricot(contour, rayures):
        """Laine rouge à rayures blanches, limitée à un contour."""
        remplir(contour, "#F2344E")
        with decoupe(contour):
            for pts, ep in rayures:
                trait(trace(*pts, ferme=False), "#FFFFFF", ep)

    def luge():
        bois, sombre = "#D28E4E", "#7E4636"
        halo(0, 0.6, 26, 2.6, "#3E4E9E", 170)
        for d, c, e in ((-1.3, sombre, 1.0), (0.0, bois, 1.3)):
            trait(
                trace((-20, d), (14.0, d), (20.6, d + 0.2, 22.0, d - 5.4), ferme=False),
                c,
                e,
            )
        for x in (-16.0, -4.0, 9.0):
            ligne(x, -0.4, x + 0.6, -4.4, sombre, 1.1)
        remplir(
            rect(-20.4, -5.4, 38.0, 1.7), degrade(0, -5.4, 0, -3.6, "#FFC27E", bois)
        )
        ligne(-20.0, -4.3, 17.2, -4.3, sombre, 0.24)

    def corps_de_carpe():
        """Carpe commune de profil, museau vers +x, dans son repère incliné."""
        dos, flanc, ventre, brun = "#A2622E", "#F2A83E", "#FFEAB2", "#5E2E32"
        # Dorsale
        remplir(
            trace(
                (-15.0, -5.4), (-13.0, -10.4, -9.6, -12.4), (-7.4, -11.0, -4.6, -8.4)
            ),
            "#C2503A",
        )
        for k in range(5):
            ligne(
                -13.4 + 1.9 * k,
                -6.4 - 0.5 * k,
                -12.2 + 1.5 * k,
                -10.2 - 0.3 * k,
                "#8E3A32",
                0.26,
            )
        corps = trace(
            (-23.0, 3.0),
            (-18.0, -5.0, -9.0, -8.2),
            (-1.0, -10.2, 4.0, -7.0),
            (7.6, -4.6, 9.4, -1.8),
            (10.8, -1.6, 10.8, -0.2),
            (11.2, 1.2, 9.6, 1.8),
            (6.8, 5.6, 1.0, 7.4),
            (-8.0, 9.8, -23.0, 8.0),
        )
        remplir(corps, degrade(0, -9, 0, 8, dos, flanc, flanc, ventre))
        with decoupe(corps):
            if detail:
                ecailles = QPainterPath()
                for i in range(11):
                    for j in range(9):
                        x, y = -4.0 - 1.75 * i, -8.6 + 1.9 * j + (0.95 if i % 2 else 0)
                        ecailles.moveTo(x, y - 0.95)
                        ecailles.quadTo(x - 1.9, y, x, y + 0.95)
                trait(ecailles, rgba("#8E4A2E", 190), 0.3)
            # Tête lisse et opercule
            remplir(
                trace((-0.6, -10.0), (-3.6, -1.0, 0.0, 8.4), (13, 8), (13, -10)),
                degrade(0, -8, 0, 7, "#B26E32", "#FFBE5E", "#FFF2C2"),
            )
            halo(4.0, 2.6, 3.2, 2.6, "#FF7E6E", 200)
        courbe(0.2, -5.0, -2.6, -0.6, 0.0, 5.0, "#B2662E", 0.44)
        # Barbillons, lèvres, sourire
        for pts in (
            [(10.2, 2.0), (11.4, 4.2), (10.4, 6.0)],
            [(8.6, 2.4), (8.6, 4.8), (7.0, 6.0)],
        ):
            remplir(ruban(lisser(pts, 6), (0.45, 0.36, 0.1)), "#E2763E")
        with repere(10.2, -0.8, 1, 24):
            ovale(0, 0, 2.0, 1.3, "#FF9E6E")
            ovale(0.3, -0.5, 0.9, 0.36, rgba("#FFFFFF", 130))
        ovale(9.2, 1.7, 1.5, 0.95, "#F2825E")
        courbe(11.4, 0.8, 8.4, 1.6, 6.4, -0.6, brun, 0.46)
        # Œil unique, tourné vers sa sauveuse
        ovale(3.8, -3.2, 2.4, 2.5, brun)
        ovale(3.8, -3.2, 2.05, 2.15, "#FFFFFF")
        ovale(4.4, -2.6, 1.3, 1.4, "#22163E")
        ovale(4.9, -3.2, 0.5, 0.55, "#FFFFFF")
        # Écharpe et bonnet
        with decoupe(corps):
            tricot(
                trace(
                    (-6.6, -11), (-9.4, 0, -5.0, 10), (-1.4, 10), (-5.4, 0, -2.8, -11)
                ),
                [(((-9, -5.6 + 4.4 * k), (0, -5.0 + 4.4 * k)), 1.0) for k in range(4)],
            )
        bonnet = trace(
            (-4.8, -7.8),
            (-6.4, -13.0, -1.6, -14.8),
            (3.4, -14.6, 4.6, -6.4),
            (0.4, -8.6, -4.8, -7.8),
        )
        tricot(bonnet, [(((-6.4, -11.0), (0, -12.6, 5.0, -9.8)), 1.1)])
        membre([(-5.2, -7.4), (0.0, -8.6), (4.4, -6.4)], (1.1, 1.2, 1.1), "#FFFFFF")
        ovale(-2.2, -15.8, 2.1, 2.1, "#FFFFFF")

    def nageoire(x, y, angle, l, w, tons):
        """Nageoire en éventail, rayons sombres."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (0, -0.7),
                    (0.4 * l, -w, l, -0.86 * w),
                    (1.12 * l, -0.4 * w, l, -0.24 * w),
                    (1.16 * l, 0.1 * w, 0.98 * l, 0.36 * w),
                    (1.0 * l, 0.8 * w, 0.8 * l, 0.92 * w),
                    (0.3 * l, 0.8 * w, 0, 0.7),
                ),
                degrade(0, 0, l, 0, *tons),
            )
            for k in range(5):
                ligne(
                    0.16 * l,
                    (k - 2) * 0.14 * w,
                    0.84 * l,
                    (k - 2) * 0.36 * w,
                    "#B2422E",
                    0.24,
                )

    def prenom():
        """Plaque de cuivre : la carpe a un nom, elle ne sera jamais mangée."""
        with repere(-4.9, -12.2, 0.96, 3):
            plaque = QPainterPath()
            plaque.addRoundedRect(QRectF(-6.5, -2.9, 13.0, 5.6), 1.0, 1.0)
            remplir(plaque, degrade(0, -2.5, 0, 2.5, "#FFF2A2", "#FFC24E"))
            trait(plaque, "#B26A2E", 0.34)
            encre = QPainterPath()
            p = ((0, 3), (0, 0), (1.2, 0), (1.7, 0.4), (1.7, 1.3), (1.2, 1.7), (0, 1.7))
            for x, lettre in (
                (-5.4, (p,)),
                (-2.8, (((1.5, 0), (0, 0), (0, 3), (1.5, 3)), ((0, 1.5), (1.2, 1.5)))),
                (-0.3, (p,)),
                (2.3, (((0, 0), (0, 3)), ((0.1, -0.7), (0.7, -1.2)))),
                (3.6, (((0, 0), (0, 3)), ((1.6, 0), (0, 1.7)), ((0.6, 1.2), (1.8, 3)))),
            ):
                for pts in lettre:
                    encre.moveTo(x + pts[0][0], pts[0][1] - 1.2)
                    for u, v in pts[1:]:
                        encre.lineTo(x + u, v - 1.2)
            trait(encre, "#7E2E3E", 0.62)

    def baignoire():
        """Baignoire à pattes de lion, posée sur la luge ; la carpe y prend ses aises."""
        luge()
        ovale(0, -20.0, 19.0, 3.0, "#C2DCF2")
        # Queue à gauche, corps à droite, le reste sous la mousse
        remplir(
            trace(
                (-14.4, -18.0),
                (-16.6, -22.6, -15.8, -26.6),
                (-12.8, -26.4),
                (-11.4, -22.4, -6.4, -18.0),
            ),
            degrade(-16, 0, -7, 0, "#F2A83E", "#B26E32"),
        )
        remplir(
            trace(
                (-14.6, -25.0),
                (-17.0, -29.6, -23.6, -31.4),
                (-22.0, -34.6, -17.4, -34.8),
                (-15.4, -33.2, -14.4, -30.0),
                (-12.6, -34.0, -8.6, -35.6),
                (-5.6, -34.6, -5.2, -31.6),
                (-10.6, -30.0, -12.4, -25.4),
            ),
            degrade(0, -35, 0, -25, "#FF6E3E", "#FFA24E"),
        )
        for xb, yb in (
            (-21.4, -32.4),
            (-18.8, -33.6),
            (-16.6, -32.8),
            (-11.6, -33.6),
            (-9.0, -34.4),
            (-7.0, -32.6),
        ):
            courbe(-13.8, -26.4, (-13.8 + xb) / 2 + 0.6, -30.0, xb, yb, "#B2422E", 0.26)
        with repere(4.4, -28.0, 1.0, -33):
            corps_de_carpe()
        alea = random.Random(9)
        for x in range(-17, 18, 2):  # mousse
            r = 1.9 + 0.9 * alea.random() + (1.2 if -8 < x < 0 else 0)
            ovale(
                x + alea.uniform(-0.5, 0.5),
                -19.8 - 0.32 * r,
                r,
                0.86 * r,
                "#FFFFFF" if x % 4 else "#E2F0FF",
            )
        # Cuve d'émail et rebord roulé
        cuve = trace(
            (-19.4, -19.4),
            (-19.0, -10.0, -13.6, -6.6, 0, -6.6),
            (13.6, -6.6, 19.0, -10.0, 19.4, -19.4),
            (0, -16.4, -19.4, -19.4),
        )
        remplir(cuve, degrade(0, -20, 0, -5, "#2ECEC2", "#1296A2", "#0E5E82"))
        with decoupe(cuve):
            halo(9, -13, 10, 5, "#B2FFF2", 150)
            halo(-16, -10, 9, 9, "#0E3E6E", 150)
        for s in (-1, 1):  # pattes de lion
            remplir(
                trace(
                    (10.6 * s, -10.6),
                    (13.0 * s, -12.4, 15.4 * s, -10.6),
                    (16.0 * s, -8.4, 14.2 * s, -7.0),
                    (16.4 * s, -6.8, 16.2 * s, -5.3),
                    (11.4 * s, -5.3),
                    (11.4 * s, -7.4, 10.6 * s, -10.6),
                ),
                degrade(0, -12, 0, -5, "#FFF2A2", "#FFC23E", "#C2722E"),
            )
            for d in (12.8, 14.4):
                ligne(d * s, -6.4, d * s, -5.5, "#8E4A2E", 0.3)
        prenom()
        trait(
            trace((-19.6, -19.8), (0, -16.6, 19.6, -19.8), ferme=False), "#8EAED6", 2.1
        )
        trait(
            trace((-19.6, -20.1), (0, -16.9, 19.6, -20.1), ferme=False), "#FFFFFF", 1.6
        )
        for x, y, r in (
            (-10.0, -18.4, 1.5),
            (-7.6, -17.4, 1.1),
            (-8.4, -19.6, 1.7),
            (-8.8, -15.8, 0.8),
            (15.8, -19.4, 1.4),
            (14.0, -18.6, 1.0),
        ):
            ovale(x, y, r, r, "#FFFFFF")
        # Nageoire accoudée au rebord, bouts de l'écharpe
        for d, a in ((0.0, 14), (2.4, -8)):
            with repere(4.4 + d, -21.0, 1, a):
                tricot(
                    rect(-1.2, 0, 2.4, 6.6),
                    [
                        (((-2, 1.8 + 2.2 * k), (2, 1.8 + 2.2 * k)), 0.8)
                        for k in range(2)
                    ],
                )
                for k in range(4):
                    ligne(-0.9 + 0.6 * k, 6.4, -0.9 + 0.6 * k, 7.6, "#F2344E", 0.34)
        nageoire(10.6, -20.6, 58, 7.0, 3.4, ("#FFA24E", "#FF6E3E"))
        # Canard de bain
        with repere(-3.0, -21.6, 0.86):
            remplir(
                trace(
                    (-4.2, -2.0),
                    (-2.4, -2.0, -1.0, -1.8),
                    (1.4, -2.2, 2.6, -1.2),
                    (2.6, 1.6, -0.4, 1.8),
                    (-3.4, 1.6, -4.2, -2.0),
                ),
                degrade(0, -3, 0, 2, "#FFEE5E", "#FFB22E"),
            )
            ovale(1.2, -3.4, 1.9, 1.8, "#FFE24E")
            remplir(trace((2.8, -3.8), (4.6, -3.2), (2.8, -2.6)), "#FF6E2E")
            ovale(1.8, -3.9, 0.36, 0.4, "#22163E")

    def bulle(x, y, r):
        ovale(
            x,
            y,
            r,
            r,
            radial(
                x, y, r, rgba("#FFFFFF", 10), rgba("#A2F2FF", 60), rgba("#FFB2F2", 170)
            ),
        )
        trait(rond(x, y, r), rgba("#FFFFFF", 220), 0.2)
        ovale(x - 0.35 * r, y - 0.4 * r, 0.26 * r, 0.2 * r, "#FFFFFF")

    # 1.6 -- La fillette et le chat --------------------------------------------

    def fillette():
        """Elle tire la luge vers la droite en se retournant vers sa carpe."""
        peau, cheveux, marine = "#FFD2B2", "#B2623A", "#2E3A7E"
        halo(0, 0.4, 10, 1.8, "#3E4E9E", 170)
        # Bras du côté opposé, moufle levée vers la rivière
        membre([(3.0, -13.6), (6.8, -13.2), (9.4, -17.0)], (1.9, 1.6, 1.3), "#E2962E")
        ovale(9.8, -18.4, 1.7, 1.9, "#F2344E")
        ovale(8.4, -17.6, 0.7, 0.9, "#F2344E")
        # Jambes en marche
        membre([(-1.4, -6.6), (-3.4, -3.8), (-6.4, -2.0)], (1.8, 1.5, 1.2), "#22285E")
        remplir(
            trace(
                (-8.8, -3.6),
                (-6.6, -3.8),
                (-4.8, -2.2),
                (-6.0, 0.4),
                (-8.2, 0.2, -8.8, -3.6),
            ),
            "#B2243E",
        )
        membre([(1.6, -6.6), (3.6, -4.0), (4.0, -1.6)], (1.9, 1.6, 1.3), marine)
        remplir(
            trace((2.4, -2.4), (5.4, -2.4), (7.4, -1.8, 7.6, 0.3), (2.4, 0.3)),
            "#F2344E",
        )
        ligne(2.4, -2.4, 5.4, -2.4, "#FFFFFF", 0.7)
        # Manteau
        manteau = trace(
            (-3.8, -14.6),
            (0, -16.0, 3.8, -14.6),
            (5.0, -10.0, 6.2, -5.4),
            (0.4, -3.6, -5.6, -5.4),
            (-5.0, -10.0, -3.8, -14.6),
        )
        remplir(manteau, degrade(-6, 0, 6, 0, "#E2922E", "#FFC23E", "#FFE27E"))
        with decoupe(manteau):
            trait(
                trace((-6.4, -5.4), (0.4, -3.4, 7.0, -5.4), ferme=False), "#FFFFFF", 1.6
            )
        ligne(0.8, -14.6, 1.0, -4.6, "#B26A2E", 0.3)
        for y in (-12.0, -9.4, -6.8):
            ovale(1.9, y, 0.44, 0.44, "#8E3A2E")
        # Tresses et tête, tournée vers la gauche
        for pts in (
            [(-3.8, -18.6), (-6.4, -16.4), (-7.0, -12.6)],
            [(3.8, -18.6), (4.8, -16.0), (4.6, -12.6)],
        ):
            axe = lisser(pts, 4)
            for k, (x, y) in enumerate(axe):
                ovale(x, y, 1.25 - 0.05 * k, 1.0, cheveux if k % 2 else "#D27E4A")
            ovale(*pts[-1], 0.8, 0.8, "#F2344E")
        ovale(0, -19.6, 4.8, 4.6, peau)
        remplir(
            trace(
                (-4.7, -20.0),
                (-3.8, -23.6, 0.4, -23.8),
                (4.4, -23.4, 4.8, -19.6),
                (3.0, -22.0, 0.6, -22.2),
                (-2.6, -22.2, -4.7, -20.0),
            ),
            cheveux,
        )
        for x in (-2.7, 0.9):
            ovale(x, -19.4, 0.72, 0.9, "#2E1E3E")
            ovale(x - 0.24, -19.75, 0.26, 0.3, "#FFFFFF")
        for x in (-3.6, 2.4):
            ovale(x, -17.7, 0.95, 0.66, rgba("#FF6E6E", 170))
        ovale(-1.2, -18.4, 0.42, 0.32, "#F2A286")
        remplir(
            trace(
                (-2.8, -17.3),
                (-1.0, -16.7, 0.8, -17.3),
                (0.2, -15.5, -1.0, -15.5),
                (-2.4, -15.6, -2.8, -17.3),
            ),
            "#A22E3E",
        )
        # Écharpe, bonnet assorti à celui de la carpe
        tricot(
            ruban(
                lisser(
                    [(-3.0, -14.9), (-8.0, -14.6), (-12.0, -17.0), (-15.6, -16.0)], 6
                ),
                (1.0, 1.2, 1.3, 1.4),
            ),
            [(((x, -20), (x - 1, -12)), 0.9) for x in (-5.4, -8.8, -12.2, -15.2)],
        )
        tricot(
            ruban(
                lisser([(-3.8, -15.2), (0, -14.2), (3.9, -15.2)], 6), (1.1, 1.3, 1.1)
            ),
            [],
        )
        bonnet = trace(
            (-5.0, -21.2),
            (-5.0, -27.6, 0.2, -27.8),
            (5.4, -27.6, 5.0, -21.2),
            (0, -23.4, -5.0, -21.2),
        )
        tricot(bonnet, [(((-5.6, -24.2), (0, -26.2, 5.6, -24.2)), 1.1)])
        membre([(-4.8, -21.4), (0, -23.0), (4.8, -21.4)], (1.0, 1.15, 1.0), "#FFFFFF")
        ovale(0.4, -28.8, 2.0, 2.0, "#FFFFFF")
        # Bras qui tire la corde
        membre(
            [(-3.2, -13.4), (-6.0, -10.6), (-9.6, -10.2)], (1.9, 1.6, 1.4), "#FFB83A"
        )
        ovale(-11.0, -10.0, 1.8, 1.6, "#F2344E")
        ligne(-9.5, -11.4, -9.5, -8.8, "#FFFFFF", 0.8)

    def chat():
        """Serviette au cou, fourchette dressée, assiette vide."""
        noir, clair = "#2A2346", "#5A4E86"
        halo(0, 0.4, 10, 1.8, "#3E4E9E", 160)
        remplir(
            ruban(
                lisser([(-3.6, -1.4), (-8.0, -0.8), (-9.2, -4.4), (-7.4, -7.0)], 7),
                (1.2, 1.2, 1.0, 0.6),
            ),
            noir,
        )
        remplir(
            trace(
                (-5.2, 0.2),
                (-6.2, -6.0, -2.8, -10.0),
                (2.8, -10.0),
                (5.8, -6.0, 5.2, 0.2),
            ),
            degrade(-5, 0, 5, 0, noir, clair),
        )
        for x in (-2.2, 2.8):
            ovale(x, -0.2, 2.0, 1.1, "#FFFFFF")
        for x in (-2.8, 3.4):
            remplir(
                trace(
                    (x - 1.3, -15.0),
                    (x + (-1.0 if x < 0 else 1.2), -20.0),
                    (x + 1.3, -15.0),
                ),
                noir,
            )
            remplir(
                trace(
                    (x - 0.8, -15.8),
                    (x + (-0.6 if x < 0 else 0.8), -18.6),
                    (x + 0.9, -15.8),
                ),
                "#F2A2AE",
            )
        ovale(0.3, -13.4, 5.2, 4.3, degrade(-5, 0, 5, 0, noir, clair))
        ovale(1.2, -11.6, 3.0, 2.1, "#FFFFFF")
        # Regard en coin vers la baignoire, moue
        for x in (-1.6, 3.0):
            ovale(x, -14.4, 1.6, 1.7, "#FFEE7E")
            ovale(x + 0.6, -14.2, 0.85, 1.1, "#12102E")
            ovale(x + 0.9, -14.8, 0.3, 0.32, "#FFFFFF")
        remplir(trace((0.7, -12.6), (1.9, -12.6), (1.3, -11.9)), "#F27E8E")
        courbe(0.0, -10.2, 1.3, -11.8, 2.6, -10.2, "#2A1E3E", 0.4)
        for s in (-1, 1):
            for d in (-0.4, 0.4):
                ligne(
                    1.3 + 2.4 * s,
                    -11.6 + d,
                    1.3 + 5.2 * s,
                    -11.8 + 2.2 * d,
                    "#FFFFFF",
                    0.16,
                )
        # Serviette à carreaux
        nappe = trace(
            (-3.8, -10.0),
            (0.6, -8.4, 4.4, -10.0),
            (2.6, -5.4),
            (0.4, -3.2),
            (-2.0, -5.4),
        )
        remplir(nappe, "#FFFFFF")
        with decoupe(nappe):
            for k in range(5):
                ligne(-4 + 2.0 * k, -11, -4 + 2.0 * k, -2, rgba("#F2344E", 170), 0.8)
                ligne(-5, -9.6 + 1.8 * k, 5, -9.6 + 1.8 * k, rgba("#F2344E", 170), 0.8)
        # Assiette vide et fourchette
        ovale(-6.0, -6.0, 3.9, 3.9, "#8EA2D6")
        ovale(-6.2, -6.2, 3.8, 3.8, "#FFFFFF")
        trait(rond(-6.2, -6.2, 2.5), "#2E5EC2", 0.4)
        ovale(-3.6, -4.8, 1.4, 1.2, noir)
        membre([(3.6, -7.6), (6.2, -5.8), (8.0, -7.4)], (1.5, 1.3, 1.2), clair)
        ligne(8.4, -3.6, 8.4, -13.0, "#5E6EA6", 0.9)
        remplir(
            trace(
                (6.9, -17.0),
                (6.9, -14.0),
                (7.2, -12.6, 8.4, -12.6),
                (9.6, -12.6, 9.9, -14.0),
                (9.9, -17.0),
                (9.3, -17.0),
                (9.2, -14.6),
                (8.7, -14.6),
                (8.7, -17.0),
                (8.1, -17.0),
                (8.1, -14.6),
                (7.6, -14.6),
                (7.5, -17.0),
            ),
            "#5E6EA6",
        )
        ovale(8.4, -7.8, 1.4, 1.3, "#FFFFFF")

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Modrotisk : fleurettes et rinceaux blancs réservés sur l'indigo."""
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#24328E", "#141E5E")
        )
        onde = [
            (x, 96.6 + 1.25 * math.sin(2 * math.pi * x / 20)) for x in range(-2, 104)
        ]
        trait(trace(*onde, ferme=False), "#FFFFFF", 0.34)
        for k in range(-1, 11):
            x, s = 10 * k + 5, 1 if k % 2 else -1
            y = 96.6 - 0.9 * s
            for i in range(6):
                a = math.radians(60 * i)
                ovale(
                    x + 1.0 * math.cos(a), y + 1.0 * math.sin(a), 0.62, 0.62, "#FFFFFF"
                )
            ovale(x, y, 0.46, 0.46, "#FFD25E")
            for d in (-3.4, 3.4):
                plume(
                    x + d,
                    96.6 + 0.2 * s,
                    -70 * s if d < 0 else -110 * s,
                    2.2,
                    0.62,
                    "#C2DAFF",
                )
                plume(
                    x + d,
                    96.6 + 0.2 * s,
                    60 * s if d < 0 else 120 * s,
                    1.7,
                    0.5,
                    "#FFFFFF",
                )
        for k in range(51):
            ovale(2.0 * k, 94.0, 0.24, 0.24, "#FFFFFF")
            ovale(2.0 * k, 99.4, 0.24, 0.24, "#FFFFFF")
        ligne(-1, 92.9, 101, 92.9, "#FFFFFF", 0.6)

    def drapeau():
        """Blanc et rouge, triangle bleu du côté de la hampe."""
        with cadre_drapeau(18.9, 12.6):
            painter.fillRect(QRectF(0, 0, 18.9, 12.6), QColor("#FFFFFF"))
            remplir(rect(-1, 6.3, 21, 7), "#D7141A")
            remplir(trace((-0.1, -0.07), (9.45, 6.3), (-0.1, 12.67)), "#11457E")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        horloge(62.0, 20.0, 0.98)
        nuages = random.Random(3)
        nuage(76.0, 34.4, 9.0, 3.2, "#FFF2E2", "#C2A2DA", "#4E4A9E", nuages, 16)
        nuage(48.6, 14.0, 6.4, 2.4, "#FFF2E2", "#C2A2DA", "#3E3E92", nuages, 12)
        ville()
        riviere()
        pont()
        with repere(88.0, 51.0, 0.9):
            tour()
        cygne(95.0, 69.0, 0.76, -1)
        cygne(9.8, 68.2, 0.74, 1)
        cygne(18.4, 68.2, 0.74, -1)
        berge()
        sapin_de_noel(97.0, 91.6, 19.0)
        lanterne(3.4, 91.0, 26.0, 1.9)
        with repere(43.0, 90.0, 0.98):
            baignoire()
        corde = trace((64.4, 85.0), (67.0, 86.0, 70.0, 79.8), ferme=False)
        trait(corde, "#7E4636", 0.6)
        with repere(80.4, 90.4, 1.0):
            fillette()
        with repere(12.4, 91.6, 0.94):
            chat()
        for x, y, r in (
            (19.4, 61.0, 1.7),
            (24.6, 54.4, 1.2),
            (30.6, 49.4, 1.5),
            (15.6, 55.0, 0.9),
            (60.6, 63.0, 1.3),
            (25.6, 45.4, 0.8),
            (63.4, 70.2, 0.8),
        ):
            bulle(x, y, r)
        flocons = random.Random(15)
        for _ in range(nombre(90)):
            x, y, r = (
                flocons.uniform(0, 100),
                flocons.uniform(4, 91),
                flocons.uniform(0.16, 0.5),
            )
            if all(math.hypot(x - a, y - b) > d for a, b, d in NETS):
                ovale(x, y, r, r, rgba("#FFFFFF", 215))
        assombrir_bords("#0A0E36", 44)
        frise()
        drapeau()
    finally:
        painter.restore()
