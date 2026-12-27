################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.043 – Cambodge                                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_cambodia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Lever de soleil sur Angkor Vat : les cinq tours en bouton de lotus et leur
    reflet dans le bassin, des palmiers à sucre, des moines sous une ombrelle,
    des lotus, et un visage souriant du Bayon pris dans les racines d'un
    fromager, comme à Ta Prohm.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    EAU = 65.0  # ligne d'eau du bassin, axe du reflet
    SOLEIL = (50.0, 33.0)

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
        pen = QPen(QColor(couleur), epaisseur)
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

    # 1.2 -- Ciel et soleil levant ---------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, EAU + 1),
            degrade(
                0,
                0,
                0,
                60,
                "#1A1444",
                "#40266E",
                "#83367F",
                "#CF4F70",
                "#F98457",
                "#FFC067",
                "#FFE6A8",
            ),
        )
        alea = random.Random(43)
        for _ in range(nombre(70)):
            x, y = alea.uniform(0, 100), alea.uniform(0, 17)
            r = 0.05 + 0.15 * alea.random() ** 3
            ovale(x, y, r, r, rgba("#FFF3DC", 230 * (1 - y / 19)))

        sx, sy = SOLEIL
        halo(sx, sy + 4, 58, 40, "#FFB155", 190)
        # Faisceaux qui partent du soleil.
        for i in range(30):
            a = math.radians(i * 12 + 3)
            d = 0.022 + 0.022 * (i % 3)
            remplir(
                trace(
                    (sx, sy),
                    (sx + 78 * math.cos(a - d), sy + 78 * math.sin(a - d)),
                    (sx + 78 * math.cos(a + d), sy + 78 * math.sin(a + d)),
                ),
                rgba("#FFE3A0", 20),
            )

        # Nuages effilés dont le dessous s'embrase.
        for x, y, l, e, dessus, dessous in (
            (23, 7.5, 25, 1.4, "#54307F", "#B44C7E"),
            (58, 10, 36, 1.9, "#54307F", "#B8507F"),
            (-8, 24, 40, 2.0, "#8C3B80", "#FF8A66"),
            (66, 19, 40, 1.8, "#86397F", "#FF7F66"),
            (4, 36, 26, 1.5, "#D8586E", "#FFB866"),
            (70, 31, 34, 1.7, "#CF5470", "#FFAD62"),
            (76, 41, 26, 1.1, "#F58A60", "#FFD98C"),
            (-4, 45, 24, 1.1, "#F58E60", "#FFDB90"),
        ):
            forme = trace(
                (x, y),
                (x + l * 0.18, y - e * 1.6, x + l * 0.35, y - e * 0.7),
                (x + l * 0.52, y - e * 2.1, x + l * 0.7, y - e * 0.8),
                (x + l * 0.86, y - e * 1.1, x + l, y),
                (x + l * 0.75, y + e * 0.55, x + l * 0.5, y + e * 0.25),
                (x + l * 0.25, y + e * 0.6, x, y),
            )
            remplir(forme, degrade(0, y - e * 1.7, 0, y + e * 0.6, dessus, dessous))
            courbe(
                x + l * 0.06,
                y + 0.05,
                x + l * 0.5,
                y + e * 0.6,
                x + l * 0.94,
                y + 0.05,
                rgba("#FFE2A0", 170),
                0.22,
            )

        halo(sx, sy, 21, 21, "#FFF0B0", 235)
        ovale(sx, sy, 12.3, 12.3, degrade(0, sy - 12, 0, sy + 12, "#FFFDEB", "#FFD25F"))

    # 1.3 -- Architecture khmère -----------------------------------------------

    def ogive(x, y, l, h):
        """Petite flamme de pierre : antéfixe, épi de crête, fausse porte."""
        return trace(
            (x - l, y),
            (x - l * 1.05, y - h * 0.55, x, y - h),
            (x + l * 1.05, y - h * 0.55, x + l, y),
        )

    def fronton(x, y, l, h, fond, relief):
        """Fronton flammé dont les extrémités se relèvent en tête de naga."""
        contour = trace(
            (x - l * 1.18, y - h * 0.16),
            (x - l * 0.98, y - h * 0.02, x - l * 0.9, y - h * 0.3),
            (x - l * 0.7, y - h * 0.72, x - l * 0.28, y - h * 0.72),
            (x - l * 0.08, y - h * 0.78, x, y - h * 1.08),
            (x + l * 0.08, y - h * 0.78, x + l * 0.28, y - h * 0.72),
            (x + l * 0.7, y - h * 0.72, x + l * 0.9, y - h * 0.3),
            (x + l * 0.98, y - h * 0.02, x + l * 1.18, y - h * 0.16),
            (x + l, y),
            (x - l, y),
        )
        remplir(contour, fond)
        remplir(ogive(x, y, l * 0.62, h * 0.66), relief)
        trait(contour, rgba("#F2A377", 200), 0.16)

    def prasat(x, base, l, h, n, clair, moyen, sombre, lisere, fin):
        """Tour en bouton de lotus : corps à redents et étages d'antéfixes."""
        corps = h * 0.25
        pied = base - corps
        sommet = h - corps

        def demi(s):
            return l * max(0.0, 1 - min(1.0, s) ** 2.1) ** 0.78

        def hauteur(s):
            return pied - sommet * s

        # Étages de plus en plus bas vers le sommet.
        pas = [0.86**i for i in range(n)]
        cumul, etages = 0.0, []
        for p in pas:
            suivant = cumul + p / sum(pas) * 0.92
            etages.append((cumul, suivant))
            cumul = suivant

        faces = ((-1, -0.68, 0), (0.68, 1, 0), (-0.68, -0.34, 1), (0.34, 0.68, 1))
        lots = [QPainterPath(), QPainterPath(), QPainterPath()]
        antefixes, niches = QPainterPath(), QPainterPath()
        ombres, aretes = QPainterPath(), QPainterPath()
        for a, b, k in faces + ((-0.34, 0.34, 2),):
            lots[k].addRect(QRectF(x + a * l * 0.92, pied, (b - a) * l * 0.92, corps))
        for i, (s0, s1) in enumerate(etages):
            y0, y1 = hauteur(s0), hauteur(s1)
            w0, w1 = demi(s0), demi(s0) * 0.9
            for a, b, k in faces + ((-0.34, 0.34, 2),):
                lots[k].addPath(
                    trace(
                        (x + a * w0, y0),
                        (x + b * w0, y0),
                        (x + b * w1, y1),
                        (x + a * w1, y1),
                    )
                )
            e = y0 - y1
            ombres.addRect(QRectF(x - w0 * 0.92, y1, w0 * 1.84, e * 0.22))
            aretes.addRect(QRectF(x - w0 * 1.05, y0 - e * 0.1, w0 * 2.1, e * 0.13))
            if fin or i < 4:
                for a in (-0.94, -0.64, -0.36, 0.36, 0.64, 0.94):
                    antefixes.addPath(ogive(x + a * w0, y0, w0 * 0.11, e * 0.74))
                antefixes.addPath(ogive(x, y0, w0 * 0.24, e * 0.98))
                niches.addPath(ogive(x, y0 - e * 0.08, w0 * 0.12, e * 0.6))

        for path, c in zip(lots, (sombre, moyen, clair)):
            remplir(path, c)
        remplir(ombres, rgba("#1C0F2C", 120))
        # Contre-jour : le soleil ourle les flancs tournés vers lui.
        for s in lisere:
            bord = []
            for s0, s1 in etages:
                w = demi(s0)
                bord += [(x + s * w, hauteur(s0)), (x + s * w * 0.9, hauteur(s1))]
            trait(trace(bord[0], *bord[1:], ferme=False), rgba("#FFD08A", 235), 0.3)
            ligne(x + s * l * 0.92, pied, x + s * l * 0.92, base, "#FFC07A", 0.26)
        remplir(antefixes, mix(clair, "#FFB27C", 0.28))
        remplir(niches, rgba("#1C0F2C", 200))
        remplir(aretes, mix(clair, "#FFC48C", 0.5))

        # Couronnement : anneaux de pétales et pointe.
        y = hauteur(0.92)
        r = demi(0.9)
        ovale(x, y, r * 1.15, r * 0.4, mix(clair, "#FFC48C", 0.4))
        remplir(ogive(x, y, r * 0.85, sommet * 0.085), clair)
        ligne(x, y - sommet * 0.06, x, hauteur(1.03), mix(clair, "#FFD9A0", 0.6), 0.3)

        # Porche à double fronton.
        for w, ph, dy in ((0.62, 0.92, 0.0), (0.44, 0.66, corps * 0.22)):
            remplir(
                rect(x - l * w * 0.8, pied + dy + corps * 0.3, l * w * 1.6, corps),
                mix(moyen, clair, 0.6),
            )
            fronton(x, pied + dy + corps * 0.36, l * w, corps * ph, moyen, sombre)
        remplir(
            rect(x - l * 0.17, base - corps * 0.5, l * 0.34, corps * 0.5), "#1C0F2C"
        )

    def galerie(x1, x2, haut, bas, clair, moyen, sombre, pas, fin):
        """Galerie voûtée : crête d'épis, tuiles de pierre et colonnade."""
        h = bas - haut
        toit, appui = haut + h * 0.4, haut + h * 0.56
        remplir(
            rect(x1, haut, x2 - x1, h * 0.4), degrade(0, haut, 0, toit, clair, sombre)
        )
        remplir(
            rect(x1 - 0.5, toit, x2 - x1 + 1, h * 0.16),
            degrade(0, toit, 0, appui, clair, moyen),
        )
        remplir(rect(x1, appui, x2 - x1, bas - appui), "#24142F")
        piliers, lumiere, tuiles, epis = (QPainterPath() for _ in range(4))
        n = max(2, round((x2 - x1) / pas))
        e = (x2 - x1) / n
        for i in range(n + 1):
            x = x1 + i * e
            piliers.addRect(QRectF(x - e * 0.2, appui, e * 0.4, bas - appui))
            lumiere.addRect(QRectF(x - e * 0.2, appui, e * 0.12, bas - appui))
        if fin:
            x = x1 + 0.3
            while x < x2:
                tuiles.addRect(QRectF(x, haut + 0.1, 0.16, h * 0.54))
                epis.addPath(ogive(x, haut + 0.05, 0.22, 0.72))
                x += 0.62
            remplir(tuiles, rgba("#2A1533", 90))
            remplir(epis, moyen)
        remplir(piliers, moyen)
        remplir(lumiere, mix(clair, "#FFC48C", 0.35))
        ligne(x1, haut, x2, haut, mix(clair, "#FFC48C", 0.55), 0.22)
        ligne(x1 - 0.5, toit, x2 + 0.5, toit, mix(clair, "#FFC48C", 0.35), 0.18)

    def gopura(x, base, l, h, clair, moyen, sombre):
        """Pavillon d'entrée : toits en croix étagés et trois frontons emboîtés."""
        for k, (w, dh) in enumerate(((1.0, 0.0), (0.74, 0.2), (0.5, 0.42))):
            y = base - h * (0.4 + dh)
            remplir(
                rect(x - l * w, y, l * w * 2, h * 0.22),
                degrade(0, y, 0, y + h * 0.22, clair, sombre),
            )
            ligne(x - l * w, y, x + l * w, y, mix(clair, "#FFC48C", 0.55), 0.2)
            for s in (-1, 1):
                remplir(ogive(x + s * l * w, y + 0.1, 0.3, 1.0), moyen)
        remplir(rect(x - l, base - h * 0.22, l * 2, h * 0.22), moyen)
        for w, y, hh in ((0.42, 0.66, 0.44), (0.5, 0.42, 0.42), (0.58, 0.24, 0.36)):
            fronton(x, base - h * y, l * w, h * hh, mix(moyen, clair, 0.5), sombre)
        remplir(rect(x - l * 0.5, base - h * 0.25, l, h * 0.25), mix(moyen, clair, 0.5))
        remplir(rect(x - l * 0.2, base - h * 0.24, l * 0.4, h * 0.24), "#1C0F2C")
        halo(x, base - h * 0.04, l * 0.24, h * 0.18, "#FF9F55", 190)
        for s in (-1, 1):
            for dx in (0.3, 0.44):
                ligne(
                    x + s * l * dx,
                    base - h * 0.24,
                    x + s * l * dx,
                    base,
                    mix(clair, "#FFC48C", 0.4),
                    0.3,
                )

    def temple(fin):
        # Forêt qui cerne le temple.
        alea = random.Random(7)
        remplir(rect(-1, 56, 102, 6), "#43264F")
        for x0, x1 in ((-2, 26), (74, 102)):
            for rang, (c1, c2) in enumerate(
                (("#A8506A", "#D9746A"), ("#6B3760", "#98506A"), ("#43264F", "#6E3C5C"))
            ):
                x = x0
                while x < x1:
                    y = 50.5 + rang * 3.0 + alea.uniform(-1.8, 1.2)
                    r = alea.uniform(2.0, 3.4)
                    ovale(x, y, r, r * 0.9, c1)
                    for _ in range(nombre(16) if fin else 4):
                        a, d = alea.uniform(0, 6.28), r * math.sqrt(alea.random())
                        ovale(
                            x + d * math.cos(a),
                            y + d * math.sin(a) * 0.9 - 0.3,
                            alea.uniform(0.3, 0.7),
                            alea.uniform(0.2, 0.45),
                            c2 if math.sin(a) < 0.3 else c1,
                        )
                    x += r * 1.1

        # Tours arrière, estompées par la brume.
        for s in (-1, 1):
            prasat(
                50 + s * 12.3,
                43,
                3.5,
                21,
                7,
                "#A75E68",
                "#8C4B62",
                "#74405E",
                (-s,),
                fin,
            )
        halo(50, 42, 30, 6, "#FFC27A", 120)
        prasat(50, 42.5, 5.7, 31.5, 9, "#96505F", "#79405A", "#5F3253", (-1, 1), fin)
        galerie(26, 74, 38.6, 43.4, "#A05A65", "#7F465D", "#5C3150", 1.5, fin)
        for s in (-1, 1):
            prasat(
                50 + s * 23,
                45.4,
                4.6,
                24.4,
                8,
                "#8C4A5E",
                "#6E3A57",
                "#532C4E",
                (-s,),
                fin,
            )

        # Pyramide du Bakan et ses escaliers vertigineux.
        for k, (l, y, h) in enumerate(
            ((25.5, 43.2, 1.5), (27, 44.7, 1.6), (28.5, 46.3, 2))
        ):
            remplir(
                trace(
                    (50 - l, y),
                    (50 + l, y),
                    (50 + l + 0.6, y + h),
                    (50 - l - 0.6, y + h),
                ),
                degrade(0, y, 0, y + h, "#A35C64", "#5E3352"),
            )
            ligne(50 - l, y, 50 + l, y, "#E08E72", 0.22)
        for x, l in ((50, 3), (27, 2.1), (73, 2.1)):
            remplir(
                trace(
                    (x - l * 0.7, 43.2),
                    (x + l * 0.7, 43.2),
                    (x + l, 48.4),
                    (x - l, 48.4),
                ),
                "#74405A",
            )
            for i in range(9 if fin else 4):
                y = 43.5 + i * (0.56 if fin else 1.25)
                w = l * (0.7 + 0.3 * (y - 43.2) / 5.2)
                ligne(x - w, y, x + w, y, "#D98A70", 0.16)

        halo(50, 47.5, 40, 3.4, "#FFB27A", 95)
        galerie(17, 83, 46.6, 52, "#8F4D60", "#6C3B57", "#4C2A4B", 1.7, fin)
        for s in (-1, 1):  # pavillons d'angle de la deuxième enceinte
            gopura(50 + s * 31, 52, 3.4, 8.2, "#8F4D60", "#6C3B57", "#4C2A4B")
        gopura(50, 52, 5, 9.5, "#96505F", "#70405A", "#4C2A4B")

        remplir(rect(12, 51.6, 76, 4), "#5A3150")
        halo(50, 52.4, 42, 2.6, "#FFA873", 110)
        galerie(5, 95, 53, 60.4, "#84475E", "#623653", "#432645", 1.75, fin)
        for s in (-1, 1):
            gopura(50 + s * 19.5, 60.4, 4.2, 9.6, "#8A4A5E", "#673955", "#462848")
            gopura(50 + s * 41, 60.4, 4.4, 10.5, "#8A4A5E", "#673955", "#462848")
        gopura(50, 60.4, 7.2, 14, "#95505F", "#6E3E58", "#4A2A4A")

        # Terrasse, perron et balustrade de nagas.
        remplir(rect(-1, 60.3, 102, 3), degrade(0, 60.3, 0, 63.3, "#7C4359", "#3E2342"))
        ligne(-1, 60.4, 101, 60.4, "#E08E72", 0.26)
        ligne(-1, 61.8, 101, 61.8, rgba("#24142F", 170), 0.24)
        if fin:
            balustres = QPainterPath()
            for i in range(120):
                balustres.addRect(QRectF(i * 0.85, 61.9, 0.3, 1.2))
            remplir(balustres, rgba("#B5676A", 120))
        remplir(trace((45.5, 60.3), (54.5, 60.3), (57, 65), (43, 65)), "#6B3B56")
        for i in range(7):
            y = 60.7 + i * 0.66
            w = 4.5 + i * 0.36
            ligne(50 - w, y, 50 + w, y, "#DE8F73", 0.18)
        # Berge herbue
        remplir(
            rect(-1, 63.2, 45, 2.2), degrade(0, 63.2, 0, 65.4, "#5A3A52", "#2B1C36")
        )
        remplir(
            rect(56, 63.2, 46, 2.2), degrade(0, 63.2, 0, 65.4, "#5A3A52", "#2B1C36")
        )

    def paysage(fin=True):
        ciel()
        temple(fin)

    # 1.4 -- Palmiers à sucre, arbre national ----------------------------------

    def palmier_a_sucre(x, pied, cime, r, graine):
        """Long fût et boule de feuilles en éventail."""
        alea = random.Random(graine)
        axe = lisser([(x, pied), (x + r * 0.16, (pied + cime) / 2), (x, cime)], 8)
        remplir(ruban(axe, (r * 0.115, r * 0.085)), "#341C3C")
        remplir(ruban(axe, (r * 0.115, r * 0.085), -0.95, -0.35), "#C96F64")
        eventails = [
            (math.radians(a + alea.uniform(-9, 9)), alea.uniform(0.86, 1.1))
            for a in range(-205, 40, 21)
        ]
        alea.shuffle(eventails)
        for a, k in eventails:
            px, py = x + math.cos(a) * r * 0.42 * k, cime + math.sin(a) * r * 0.42 * k
            ligne(x, cime, px, py, "#2B1737", r * 0.05)
            bas = math.sin(a) > 0.15
            couleur = mix(
                "#2B1737", "#7E4058", 0.15 if bas else alea.uniform(0.15, 0.8)
            )
            folioles = QPainterPath()
            for i in range(-6, 7):
                b = a + i * 0.2
                l = r * 0.62 * k * (1 - abs(i) * 0.035)
                folioles.addPath(
                    trace(
                        (px, py),
                        (
                            px + l * 0.7 * math.cos(b - 0.09),
                            py + l * 0.7 * math.sin(b - 0.09),
                        ),
                        (px + l * math.cos(b), py + l * math.sin(b)),
                        (
                            px + l * 0.7 * math.cos(b + 0.09),
                            py + l * 0.7 * math.sin(b + 0.09),
                        ),
                    )
                )
            folioles.setFillRule(Qt.FillRule.WindingFill)
            remplir(folioles, couleur)
            if detail and not bas:
                for i in (-3, 0, 3):
                    b = a + i * 0.2
                    ligne(
                        px,
                        py,
                        px + r * 0.5 * k * math.cos(b),
                        py + r * 0.5 * k * math.sin(b),
                        rgba("#F09070", 130),
                        0.13,
                    )
        for dx, dy in ((-0.13, 0.12), (0.02, 0.18), (0.15, 0.1)):
            ovale(x + dx * r, cime + dy * r, r * 0.09, r * 0.1, "#1F1029")

    # 1.5 -- Bassin et reflet --------------------------------------------------

    def bassin():
        eau = rect(-1, EAU, 102, 36)
        remplir(eau, "#3A1D4E")
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        painter.translate(0, EAU)
        painter.scale(1, -0.5)
        painter.translate(0, -EAU)
        paysage(False)
        painter.restore()
        remplir(
            eau,
            degrade(
                0,
                EAU,
                0,
                100,
                rgba("#3B1E52", 120),
                rgba("#4A2462", 85),
                rgba("#1C1240", 175),
            ),
        )
        # Rides qui étirent et brisent le reflet, plus larges vers nous.
        alea = random.Random(65)
        for _ in range(nombre(620)):
            p = alea.random() ** 1.25
            y = EAU + 0.5 + p * 35
            x = alea.uniform(-4, 104)
            l = 0.8 + p * 6 * alea.uniform(0.35, 1.2)
            proche = abs(x - 50) < 16 + p * 10
            couleur = alea.choice(
                ("#FFC27A", "#FF9A66", "#5A2C66", "#2B1748")
                if proche
                else ("#D9607A", "#F08A6C", "#2B1748", "#55306E", "#241440")
            )
            courbe(
                x - l / 2,
                y,
                x,
                y - 0.22 * p,
                x + l / 2,
                y,
                rgba(couleur, alea.randint(45, 130)),
                0.1 + p * 0.34,
            )
        # Colonne de lumière du soleil.
        for _ in range(nombre(240)):
            p = alea.random()
            y = EAU + 0.8 + p * 34
            x = 50 + alea.gauss(0, 2.6 + p * 4.5)
            l = alea.uniform(0.4, 1.3 + p * 2.6)
            ligne(
                x - l,
                y,
                x + l,
                y,
                rgba(alea.choice(("#FFF3C4", "#FFD98A", "#FFB765")), 200 - 95 * p),
                0.14 + p * 0.3,
            )
        ligne(-1, EAU + 0.1, 101, EAU + 0.1, rgba("#FFCB92", 190), 0.24)

    # 1.6 -- Berge et procession de moines -------------------------------------

    def berge():
        bord = [(-2, 77), (8, 77.4), (18, 79.6), (26, 84), (32, 91), (36, 102)]
        contour = lisser(bord, 8)
        remplir(
            trace(contour[0], *contour[1:], (-2, 102)),
            degrade(0, 77, 20, 101, "#7E4456", "#47284A", "#241637"),
        )
        # Chemin de grès où passent les moines
        painter.save()
        painter.setClipPath(
            trace(contour[0], *contour[1:], (-2, 102)), Qt.ClipOperation.IntersectClip
        )
        chemin = lisser([(-3, 90), (8, 91), (18, 93.6), (27, 98), (31, 104)], 8)
        remplir(ruban(chemin, (2.0, 3.2)), degrade(0, 88, 0, 102, "#A3606A", "#5E3556"))
        trait(ruban(chemin, (2.0, 3.2)), rgba("#F0A07E", 150), 0.24)
        for i in range(1, len(chemin), 4):
            x, y = chemin[i]
            k = 2.0 + 1.2 * i / len(chemin)
            ligne(x + 0.5 * k, y - 0.95 * k, x - 0.5 * k, y + 0.95 * k, "#4A2745", 0.24)
        trait(trace(chemin[0], *chemin[1:], ferme=False), "#4A2745", 0.2)
        painter.restore()
        # Margelle de latérite
        remplir(
            ruban(contour, (0.9, 1.9), 0, 1),
            degrade(0, 77, 0, 101, "#D98068", "#8A4657"),
        )
        remplir(ruban(contour, (0.9, 1.9), -0.55, 0), "#3A1F40")
        trait(trace(contour[0], *contour[1:], ferme=False), "#FFBE88", 0.3)
        for i in range(2, len(contour), 3):
            x, y = contour[i]
            k = i / len(contour)
            ligne(x, y, x - 0.9 - k, y + 0.9 + k * 0.8, rgba("#4A2745", 200), 0.22)
        # Herbes en touffes, dorées par le contre-jour
        alea = random.Random(21)
        touffes = []
        for _ in range(nombre(95)):
            x, y = alea.uniform(-1, 33), alea.uniform(79.5, 101)
            if (
                y < 80 + max(0.0, x - 7) ** 2 / 24
                or 88 < y - max(0, x - 6) * 0.26 < 93.5
            ):
                continue
            touffes.append((y, x))
        for y, x in sorted(touffes):
            for _ in range(5):
                h = alea.uniform(1.1, 2.4) * (y - 62) / 26
                dx = alea.uniform(-0.9, 0.9)
                courbe(
                    x + dx * 0.5,
                    y,
                    x + dx * 0.7,
                    y - h * 0.6,
                    x + dx * 1.7,
                    y - h,
                    alea.choice(
                        ("#5C3355", "#7E4559", "#B8656A", "#E8946C", "#38203F")
                    ),
                    0.24,
                )

    def moine(x, y, e, tenue):
        """Moine marchant vers le temple, éclairé par la droite."""
        painter.save()
        painter.translate(x, y)
        halo(-2.6, 0.1, 5.4 * e, 0.8 * e, "#160B24", 190)
        painter.scale(e, e)
        peau, peau_claire = "#8B4E35", "#D98F62"
        orange, ombre, clair = "#F28A1C", "#B8450F", "#FFC04A"

        # Jambes et sandales sous la robe
        for dx, dy in ((-1.1, -0.25), (1.2, 0.0)):
            ligne(dx, -1.7, dx + 0.1, dy - 0.3, peau, 0.75)
            ovale(dx + 0.45, dy - 0.05, 0.85, 0.3, "#4A2420")
        robe = trace(
            (-1.7, -11.6),
            (-2.9, -9.2, -3.1, -5, -2.9, -1.5),
            (-1.6, -0.9, 0.2, -1.5),
            (1.4, -0.7, 2.7, -1.3),
            (3.0, -4.5, 2.9, -8.6, 1.9, -11.5),
            (0, -12.5, -1.7, -11.6),
        )
        remplir(robe, degrade(-3, 0, 3, 0, ombre, "#DE6A12", orange, clair))
        painter.save()
        painter.setClipPath(robe, Qt.ClipOperation.IntersectClip)
        for x1, cx, x2, c, l in (
            (-1.3, -2.2, -2.1, "#9A360C", 0.3),
            (-0.4, -1.0, -0.9, "#A83E0E", 0.34),
            (0.6, 0.5, 0.5, "#B8480F", 0.3),
            (1.3, 1.7, 1.7, "#D06014", 0.26),
            (0.1, -0.3, -0.2, "#FFB23E", 0.2),
            (1.0, 1.2, 1.2, "#FFD070", 0.2),
        ):
            courbe(x1, -9.6, cx, -5, x2, -0.6, c, l)
        # Pan d'étoffe drapé en écharpe
        remplir(
            trace(
                (-1.9, -11.8),
                (0.2, -10.6, 2.9, -8.2),
                (2.9, -6.4),
                (0.2, -8.2, -2.7, -9.6),
            ),
            "#D45E10",
        )
        courbe(-1.9, -11.5, 0.3, -10.2, 2.9, -7.9, "#FFC75A", 0.24)
        courbe(-2.5, -9.7, 0.2, -8.4, 2.9, -6.5, "#9A360C", 0.26)
        painter.restore()

        # Tête rasée, nuque et oreille
        ligne(0.1, -12.6, 0.0, -11.7, peau, 1.05)
        ovale(
            0.25, -13.7, 1.25, 1.5, degrade(-1, 0, 1.6, 0, "#5E3028", peau, peau_claire)
        )
        ovale(-0.1, -13.4, 0.26, 0.42, "#6E3A2C")
        courbe(0.7, -15.0, 1.75, -14.4, 1.4, -12.9, "#FFD9A8", 0.2)

        if tenue == "ombrelle":
            ligne(3.0, -7.4, 1.0, -20.0, "#5A2C2C", 0.32)
            dome = trace(
                (-5.2, -16.4),
                (-3.8, -20.0, 0.9, -20.9),
                (5.6, -20.0, 7.0, -16.4),
                (5.9, -17.0, 4.6, -16.2),
                (3.7, -16.9, 2.2, -16.1),
                (0.9, -16.8, -0.5, -16.1),
                (-1.9, -16.9, -2.9, -16.2),
                (-4.2, -17.0, -5.2, -16.4),
            )
            remplir(
                dome, degrade(-5, 0, 7, 0, "#C9600F", "#F59A1E", "#FFD257", "#FFE99A")
            )
            for dx, l in ((-2.9, -2.4), (-0.5, -0.8), (2.2, 1.0), (4.6, 2.8)):
                courbe(0.9, -20.8, l, -19.3, dx, -16.2, rgba("#8F3C0C", 190), 0.18)
            ovale(0.9, -21.0, 0.3, 0.42, "#FFE29A")
            ligne(1.6, -10.4, 2.9, -8.4, peau, 0.95)
            ligne(2.9, -8.4, 2.7, -9.6, peau_claire, 0.75)
        elif tenue == "bol":
            ligne(1.5, -10.3, 2.4, -7.6, peau, 0.95)
            ligne(2.4, -7.6, 3.6, -7.2, peau_claire, 0.75)
            ovale(3.9, -7.6, 1.35, 1.2, degrade(2.5, 0, 5.2, 0, "#2A1A2C", "#7A5560"))
            ligne(2.7, -8.4, 5.1, -8.4, "#FFC98A", 0.28)
        else:
            ligne(1.4, -10.2, 2.3, -7.4, peau, 0.95)
            ligne(2.3, -7.4, 1.2, -5.9, peau_claire, 0.7)
        painter.restore()

    # 1.7 -- Lotus -------------------------------------------------------------

    def feuille_de_lotus(x, y, r, angle):
        halo(x + 0.4, y + 0.8, r * 1.15, r * 0.5, "#120A2A", 190)
        contour = QPainterPath()
        contour.addEllipse(QPointF(x, y), r, r * 0.4)
        remplir(
            contour,
            degrade(x, y - r * 0.4, x, y + r * 0.4, "#8E8A5A", "#2F5B52", "#173A44"),
        )
        trait(contour, "#F3A97C", 0.22)
        for i in range(12 if detail else 5):
            a = angle + i * math.pi * 2 / (12 if detail else 5)
            courbe(
                x,
                y,
                x + math.cos(a) * r * 0.5,
                y + math.sin(a) * r * 0.2 - 0.12,
                x + math.cos(a) * r * 0.93,
                y + math.sin(a) * r * 0.37,
                rgba("#C9B57A", 130),
                0.17,
            )
        ovale(x, y, r * 0.09, r * 0.05, "#D9C284")
        if detail:
            for dx, dy in ((-0.4, 0.12), (0.3, -0.14), (0.5, 0.13)):
                ovale(x + dx * r, y + dy * r, 0.26, 0.17, rgba("#FFE9CC", 220))

    def petale(l, h, pointe, base):
        """Pétale dressé depuis l'origine, dans le repère courant."""
        forme = trace(
            (0, 0),
            (-l * 1.15, -h * 0.28, -l * 0.95, -h * 0.72, 0, -h),
            (l * 0.95, -h * 0.72, l * 1.15, -h * 0.28, 0, 0),
        )
        remplir(forme, degrade(0, 0, 0, -h, base, mix(base, pointe, 0.45), pointe))
        trait(forme, rgba("#A32560", 120), 0.09)
        if detail:
            for s in (-0.4, 0, 0.4):
                courbe(
                    0,
                    -h * 0.1,
                    s * l * 1.2,
                    -h * 0.5,
                    s * l * 0.3,
                    -h * 0.9,
                    rgba("#C93A78", 80),
                    0.08,
                )

    def lotus(x, y, e):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        halo(0, -1.6, 6, 4, "#FF9FB0", 90)
        for angles, l, h, pointe, base, dy in (
            ((-84, -62, 62, 84), 0.95, 5.0, "#D93A7C", "#FFC2D2", 0.3),
            ((-50, -30, -10, 10, 30, 50), 1.1, 5.6, "#E2447F", "#FFD3DC", 0.0),
            ((-66, -38, -13, 13, 38, 66), 1.1, 4.7, "#F0689A", "#FFE6E8", 0.35),
        ):
            for a in sorted(angles, key=abs, reverse=True):
                painter.save()
                painter.translate(0, dy)
                painter.rotate(a)
                petale(l, h, pointe, base)
                painter.restore()
        # Cœur jaune et pétales de devant, ouverts
        ovale(0, -1.5, 1.2, 0.8, "#F2B233")
        for i in range(7):
            ovale(-1 + i * 0.33, -1.9 - 0.3 * math.sin(i * 0.52), 0.16, 0.22, "#FFE38A")
        for a in (-104, 104, -76, 76, -48, 48, -22, 22):
            painter.save()
            painter.translate(0, 0.5)
            painter.rotate(a)
            painter.scale(1, 0.62 if abs(a) < 60 else 0.85)
            petale(1.1, 4.0, "#F47FA8", "#FFF0EE")
            painter.restore()
        painter.restore()

    def bouton(x, y, e, tige):
        ovale(x + tige, y + 5.4, 1.5, 0.42, rgba("#FFC79A", 90))
        courbe(x, y, x + tige * 0.2, y + 3, x + tige, y + 5.4, "#3F6A4A", 0.42)
        painter.save()
        painter.translate(x, y + 0.4)
        painter.scale(e, e)
        for a in (-24, 24, 0):
            painter.save()
            painter.rotate(a)
            petale(0.95, 3.9, "#D93A7C", "#FFC9D4")
            painter.restore()
        painter.restore()

    def plan_de_lotus():
        for x, y, r, a in (
            (41, 90.5, 4.2, 0.3),
            (63.5, 89.6, 3.8, 0.8),
            (52, 86.4, 2.7, 0.1),
            (45.5, 97.6, 6.0, 0.6),
            (59.5, 96.6, 5.6, 0.2),
            (37.6, 82.6, 2.0, 0.9),
            (62.4, 80.6, 1.8, 0.4),
        ):
            feuille_de_lotus(x, y, r, a)
        bouton(34.8, 81.6, 0.9, 0.7)
        bouton(47.4, 83.6, 0.8, -0.5)
        bouton(66.6, 80.2, 0.95, -0.7)
        lotus(63.4, 88.4, 0.62)
        lotus(41.2, 89.3, 0.72)
        lotus(53.2, 95.6, 1.18)

    # 1.8 -- Visage du Bayon pris dans les racines -----------------------------

    def pierres(zone, x1, y1, x2, y2, l, h, graine, alpha=1.0):
        """Assises de grès disjointes, plus claires ou plus sombres."""
        alea = random.Random(graine)
        painter.save()
        painter.setClipPath(zone, Qt.ClipOperation.IntersectClip)
        y, rang = y1, 0
        while y < y2:
            hh = h * alea.uniform(0.85, 1.15)
            x = x1 - (rang % 2) * l * 0.5
            while x < x2:
                ll = l * alea.uniform(0.75, 1.25)
                v = alea.random()
                remplir(
                    rect(x, y, ll, hh),
                    rgba(
                        "#FFC79C" if v > 0.5 else "#2A1536", abs(v - 0.5) * 110 * alpha
                    ),
                )
                ligne(x, y, x, y + hh, rgba("#25122F", 170 * alpha), 0.2)
                ligne(
                    x + 0.2, y + 0.2, x + 0.2, y + hh, rgba("#FFC79C", 60 * alpha), 0.1
                )
                x += ll
            ligne(
                x1,
                y,
                x2,
                y + alea.uniform(-0.2, 0.2),
                rgba("#25122F", 180 * alpha),
                0.24,
            )
            ligne(x1, y + 0.26, x2, y + 0.26, rgba("#FFC79C", 75 * alpha), 0.1)
            y += hh
            rang += 1
        painter.restore()

    def ruine():
        """Pan de mur sur lequel le visage est sculpté."""
        mur = trace(
            (68, 102),
            (69, 86),
            (70.5, 85.6),
            (71, 74),
            (72.6, 73.6),
            (73, 65),
            (77, 64.6),
            (78, 58),
            (88, 57),
            (102, 55),
            (102, 102),
        )
        remplir(mur, degrade(68, 0, 100, 0, "#A85E66", "#6C3B58", "#38204A"))
        pierres(mur, 67, 55, 102, 102, 4.6, 2.9, 5)
        trait(mur, rgba("#FFBE8A", 150), 0.25)

    def visage():
        painter.save()
        painter.translate(83.4, 80.6)
        lumiere, moyen, ombre = "#F2A583", "#B26A6B", "#5A3355"
        chair = degrade(-10, 0, 10.5, 0, lumiere, "#D08674", moyen, "#7C4760", ombre)

        # Oreilles à longs lobes et pendants
        for s in (-1, 1):
            oreille = trace(
                (s * 8.8, -5.8),
                (s * 12.4, -7.8, s * 13.0, -1.8, s * 11.5, 1.2),
                (s * 12.6, 5.2, s * 12.2, 9.2, s * 10.8, 10.2),
                (s * 9.2, 9.4, s * 9.3, 4.5, s * 8.8, 1.5),
            )
            remplir(oreille, "#D98E78" if s < 0 else "#55304F")
            trait(oreille, "#3A1E3C", 0.26)
            courbe(s * 10.0, -4.4, s * 11.9, -3.0, s * 10.4, -0.2, "#5A2F48", 0.3)
            remplir(
                trace(
                    (s * 10.6, 2.8),
                    (s * 11.6, 5.2, s * 10.8, 7.6),
                    (s * 9.8, 5.2, s * 10.6, 2.8),
                ),
                "#331A38",
            )
            ovale(s * 10.8, 10.6, 0.9, 0.9, "#C57868" if s < 0 else "#4A2A4A")

        # Coiffe : chignon conique et rangs de pétales
        coiffe = trace(
            (-8.6, -11.5),
            (-8.2, -17.5, -3.4, -20.4),
            (3.4, -20.4),
            (8.2, -17.5, 8.6, -11.5),
        )
        remplir(coiffe, chair)
        for yb, l, n, h in ((-16.4, 5.8, 6, 3.4), (-12.6, 8.4, 9, 4.0)):
            for i in range(n):
                t = (i + 0.5) / n * 2 - 1
                x, y = t * l, yb + abs(t) * 1.0
                p = ogive(x, y, l / n * 1.05, h)
                remplir(p, mix(lumiere, ombre, 0.12 + 0.8 * (t + 1) / 2))
                trait(p, rgba("#3A1E3C", 200), 0.2)
                remplir(ogive(x, y, l / n * 0.45, h * 0.6), rgba("#3A1E3C", 70))

        tete = trace(
            (-9.3, -9.4),
            (-10.7, -4.5, -11.0, 1.0, -9.6, 6.2),
            (-8.2, 10.8, -4.6, 14.2, 0, 14.4),
            (4.6, 14.2, 8.2, 10.8, 9.6, 6.2),
            (11.0, 1.0, 10.7, -4.5, 9.3, -9.4),
            (0, -11.6, -9.3, -9.4),
        )
        halo(1.2, 11, 11, 7, "#1A0C26", 200)
        remplir(tete, chair)

        painter.save()
        painter.setClipPath(tete, Qt.ClipOperation.IntersectClip)
        # Modelé : joues, tempes, dessous des arcades et menton
        halo(-5.8, 3.6, 4.6, 4.2, "#FFCDA2", 170)
        halo(5.4, 3.4, 3.6, 3.6, "#C98078", 120)
        halo(0, -7.4, 7, 2.0, "#FFCDA2", 90)
        halo(0, 12.4, 3.4, 1.7, "#F0AE8C", 150)
        halo(9.8, 4, 4, 12, "#2C1636", 170)
        for s in (-1, 1):
            halo(s * 4.7, -3.6, 4.0, 1.5, "#4A2446", 170)
            halo(s * 7.4, 7.2, 2.4, 3.0, "#5A2E4C", 110)
        painter.restore()
        pierres(tete, -12, -9.4, 12, 15, 7.4, 4.7, 11, 0.62)

        # Yeux mi-clos
        for s in (-1, 1):
            paupiere = trace(
                (s * 1.7, -1.5),
                (s * 3.0, -4.0, s * 6.4, -4.2, s * 7.9, -1.9),
                (s * 6.2, 0.4, s * 3.2, 0.6, s * 1.7, -1.5),
            )
            remplir(
                paupiere,
                degrade(
                    0,
                    -4,
                    0,
                    0.6,
                    "#C27A70" if s < 0 else "#7E4A60",
                    "#FFC79E" if s < 0 else "#B87470",
                ),
            )
            trait(
                trace(
                    (s * 1.6, -1.5),
                    (s * 3.2, 0.7, s * 6.2, 0.6, s * 8.2, -2.1),
                    ferme=False,
                ),
                "#33182F",
                0.46,
            )
            trait(
                trace(
                    (s * 1.8, -1.9),
                    (s * 3.0, -4.3, s * 6.4, -4.5, s * 8.0, -2.3),
                    ferme=False,
                ),
                "#4A2442",
                0.28,
            )
            trait(
                trace(
                    (s * 2.6, 0.7),
                    (s * 4.0, 1.7, s * 6.0, 1.5, s * 7.2, 0.4),
                    ferme=False,
                ),
                rgba("#4A2442", 150),
                0.24,
            )
            # Arcade sourcilière en relief
            sourcil = trace(
                (s * 0.9, -3.0),
                (s * 1.8, -6.6, s * 6.2, -7.4, s * 9.2, -4.4),
                ferme=False,
            )
            painter.save()
            painter.translate(0, 0.45)
            trait(sourcil, rgba("#33182F", 210), 0.6)
            painter.restore()
            trait(sourcil, "#F5B08E" if s < 0 else "#A5666A", 0.55)

        # Nez large
        remplir(
            trace(
                (0, -5.0),
                (-1.2, -3.6, -0.7, 0.8, -2.9, 3.0),
                (-3.7, 4.3, -2.6, 5.2, -1.5, 4.7),
                (0, 5.9, 1.5, 4.7),
                (2.6, 5.2, 3.7, 4.3, 2.9, 3.0),
                (0.7, 0.8, 1.2, -3.6, 0, -5.0),
            ),
            degrade(-3, 0, 3, 0, "#F7B692", "#DB937C", "#935664"),
        )
        remplir(
            trace((0.5, -4), (0.9, 0.6, 1.5, 1.7, 3.0, 3.0), (2.4, 4.9), (0.7, 3.2)),
            rgba("#4A2442", 95),
        )
        ligne(-0.3, -2.4, -0.45, 2.7, rgba("#FFE0BE", 190), 0.36)
        for s in (-1, 1):
            courbe(s * 1.0, 4.6, s * 2.0, 3.9, s * 2.5, 4.8, "#33182F", 0.36)
            trait(
                trace(
                    (s * 2.9, 3.0),
                    (s * 3.8, 4.2, s * 2.9, 5.2, s * 1.6, 4.8),
                    ferme=False,
                ),
                rgba("#4A2442", 190),
                0.24,
            )
        courbe(-1.5, 5.0, 0, 6.0, 1.5, 5.0, "#4A2442", 0.3)

        # Lèvres épaisses et sourire énigmatique
        halo(0, 8.6, 7.4, 3.6, "#6A3550", 120)
        remplir(
            trace(
                (-6.0, 7.2),
                (-3.9, 6.9, -1.9, 5.7, -0.8, 6.1),
                (0, 6.7, 0.8, 6.1),
                (1.9, 5.7, 3.9, 6.9, 6.0, 7.2),
                (3.0, 8.9, -3.0, 8.9, -6.0, 7.2),
            ),
            degrade(-6, 0, 6, 0, "#C0706A", "#8E4C60", "#552C4C"),
        )
        remplir(
            trace(
                (-5.6, 7.6),
                (-2.8, 8.8, 2.8, 8.8, 5.6, 7.6),
                (4.2, 12.2, -4.2, 12.2, -5.6, 7.6),
            ),
            degrade(0, 8.2, 0, 11.4, "#F2AE8C", "#C57C72", "#7E4860"),
        )
        halo(-1.6, 9.5, 2.6, 0.7, "#FFDDB8", 190)
        trait(
            trace((-6.5, 6.4), (-3.0, 9.1, 3.0, 9.1, 6.5, 6.4), ferme=False),
            "#2C142B",
            0.46,
        )
        trait(
            trace(
                (-6.0, 7.2),
                (-3.9, 6.9, -1.9, 5.7, -0.8, 6.1),
                (0, 6.7, 0.8, 6.1),
                (1.9, 5.7, 3.9, 6.9, 6.0, 7.2),
                ferme=False,
            ),
            rgba("#FFD3AC", 120),
            0.16,
        )
        courbe(-3.0, 11.9, 0, 12.8, 3.0, 11.9, rgba("#33182F", 190), 0.32)

        # Diadème : perles et rosettes
        bandeau = trace(
            (-9.8, -8.7), (0, -11.0, 9.8, -8.7), (9.7, -11.9), (0, -14.3, -9.7, -11.9)
        )
        remplir(bandeau, chair)
        trait(bandeau, "#3A1E3C", 0.26)
        for i in range(11):
            t = i / 5 - 1
            x, y = t * 8.8, -11.4 + 1.15 * t * t
            ovale(x, y, 0.78, 0.86, mix("#FFC7A0", ombre, (t + 1) / 2 * 0.85))
            ovale(x, y, 0.32, 0.36, "#4A2442")
        for i in range(24):
            t = i / 11.5 - 1
            ovale(
                t * 9.4,
                -9.55 + 1.15 * t * t,
                0.2,
                0.2,
                rgba("#FFD3AC", 230 - 130 * (t + 1) / 2),
            )

        # Lichens et coulures
        alea = random.Random(17)
        for _ in range(nombre(70)):
            x, y = alea.uniform(-9, 9), alea.choice(
                (alea.uniform(-19, -9), alea.uniform(-9, 13))
            )
            r = alea.uniform(0.12, 0.5)
            ovale(
                x,
                y,
                r * 1.3,
                r,
                rgba(alea.choice(("#8E9A62", "#D9C9A0", "#3E2A44", "#6C7E54")), 105),
            )
        for x, y, l in ((-6.6, -9, 7), (3.4, -9, 5), (7.4, -8, 13), (-2.6, -9, 4)):
            remplir(
                trace((x - 0.5, y), (x + 0.5, y), (x + 0.1, y + l)), rgba("#2A1536", 70)
            )
        trait(
            trace(
                (-9.3, -9.4),
                (-10.7, -4.5, -11.0, 1.0, -9.6, 6.2),
                (-8.2, 10.8, -4.6, 14.2, -1, 14.4),
                ferme=False,
            ),
            rgba("#FFD9AC", 200),
            0.24,
        )
        painter.restore()

    def racine(points, largeurs, graine, ombre=True):
        """Bois de fromager coulant sur la pierre, éclairé par la gauche."""
        axe = lisser(points, 9)
        if ombre:
            painter.save()
            painter.translate(0.6, 0.5)
            remplir(ruban(axe, largeurs), rgba("#190C24", 120))
            painter.restore()
        remplir(ruban(axe, largeurs), "#7D4C5E")
        remplir(ruban(axe, largeurs, 0.05, 1), "#CB8A7A")
        remplir(ruban(axe, largeurs, 0.42, 0.88), "#F5BC97")
        remplir(ruban(axe, largeurs, -1, -0.5), "#472848")
        if detail:
            alea = random.Random(graine)
            large = max(largeurs)
            for _ in range(int(9 * large * densite)):
                d = alea.uniform(-0.85, 0.85)
                i = alea.randint(0, max(1, len(axe) - 12))
                k = alea.randint(8, 22)
                part = [w * 0.96 for w in largeurs]
                fil = ruban(axe, part, d, d + 0.05)
                points_fil = [
                    fil.elementAt(j) for j in range(i, min(i + k, len(axe) - 1))
                ]
                if len(points_fil) > 4:
                    trait(
                        trace(*[(p.x, p.y) for p in points_fil], ferme=False),
                        rgba("#3A1E3C" if d < 0.5 else "#A5606A", 120),
                        0.13,
                    )

    def tronc():
        """Branches et fût du fromager, dressé derrière le visage."""
        for points, largeurs in (
            ([(95, 24), (89.5, 13.5), (82, 8.6), (73, 6.4)], (1.5, 1.0, 0.7, 0.2)),
            ([(94.5, 34), (99, 24), (104, 18)], (1.7, 1.3, 1.0)),
            ([(94.6, 16), (90, 5), (86, -3)], (1.3, 0.9, 0.7)),
        ):
            racine(points, largeurs, 9, False)
        racine(
            [(95.6, 84), (94.6, 58), (93.6, 44), (94.7, 30), (93.9, 14), (95.4, -3)][
                ::-1
            ],
            (2.7, 2.9, 3.1, 3.3, 4.0, 7.5),
            3,
            False,
        )

    def racines():
        """Racines nées en côtes sur le tronc, qui enserrent la pierre."""
        for points, largeurs in (
            (
                [(96.6, 40), (98.4, 54), (100.2, 68), (99.4, 84), (101, 103)],
                (0.1, 1.9, 2.4, 2.0, 1.8),
            ),
            (
                [
                    (95.2, 42),
                    (95.4, 55),
                    (96.6, 66),
                    (95.4, 78),
                    (96.8, 90),
                    (95.2, 103),
                ],
                (0.1, 1.5, 1.9, 1.5, 1.3, 1.2),
            ),
            (
                [
                    (92.4, 42),
                    (90.6, 51),
                    (84.2, 57),
                    (76.2, 59.8),
                    (72.2, 67),
                    (70.4, 78),
                    (71.4, 90),
                    (68.6, 103),
                ],
                (0.1, 1.5, 1.9, 1.7, 1.6, 1.3, 1.2, 1.1),
            ),
            (
                [
                    (93.6, 47),
                    (92, 55.5),
                    (86.6, 60.6),
                    (79.6, 63),
                    (74.8, 69.5),
                    (73.2, 80),
                    (74.2, 91),
                    (72.6, 103),
                ],
                (0.1, 1.1, 1.25, 1.1, 1.0, 0.85, 0.8, 0.7),
            ),
            (
                [
                    (94.4, 50),
                    (94, 59),
                    (92.6, 65),
                    (91.0, 70),
                    (92.2, 78),
                    (90.4, 86),
                    (91.4, 94),
                    (89.6, 103),
                ],
                (0.1, 0.9, 1.0, 0.85, 0.75, 0.65, 0.6, 0.5),
            ),
            (
                [(74.4, 71.6), (77.4, 68.9), (82, 68.4), (87, 66.6), (92.4, 66.8)],
                (0.15, 0.34, 0.42, 0.38, 0.2),
            ),
        ):
            racine(points, largeurs, int(points[0][0] * 10), points[0][0] < 96)

    def rameau(points, n, l, graine, clair):
        """Rameau aux feuilles alternes ; quelques-unes prennent la lumière."""
        alea = random.Random(graine)
        axe = lisser(points, 8)
        trait(trace(axe[0], *axe[1:], ferme=False), "#2B1737", 0.3)
        for i in range(n):
            j = min(len(axe) - 2, int((i + 0.6) / n * len(axe)))
            (x, y), (xb, yb) = axe[j], axe[j + 1]
            a = math.degrees(math.atan2(yb - y, xb - x))
            a += (52 if i % 2 else -52) + alea.uniform(-16, 16)
            k = l * alea.uniform(0.8, 1.2) * (1 - 0.25 * i / n)
            v = alea.random() * clair
            painter.save()
            painter.translate(x, y)
            painter.rotate(a)
            remplir(
                trace(
                    (0, 0),
                    (k * 0.3, -k * 0.34, k * 0.72, -k * 0.24, k, 0),
                    (k * 0.72, k * 0.24, k * 0.3, k * 0.34, 0, 0),
                ),
                (
                    "#25173A"
                    if v < 0.3
                    else "#3F2550" if v < 0.55 else "#74405C" if v < 0.85 else "#EE8A62"
                ),
            )
            if v >= 0.3 and detail:
                ligne(k * 0.08, 0, k * 0.86, 0, rgba("#FFB98A", 120), 0.1)
            painter.restore()

    def feuillage():
        """Ramure en contre-jour qui encadre la scène."""
        for k, (points, n, l, clair) in enumerate(
            (
                ([(103, 2), (94, 0.5), (85, 1), (77, 3.5)], 26, 3.1, 0.35),
                ([(103, 9), (97, 6), (90, 5.5), (83, 8)], 22, 3.1, 0.35),
                ([(90, -2), (83, 0.5), (76, 1.4), (70, 4.6)], 20, 2.8, 0.75),
                ([(82, 8.6), (78, 8.4), (74, 10.2), (71.5, 13.6)], 14, 2.6, 0.95),
                ([(88, 12), (84.6, 12.4), (82, 15), (81, 19)], 13, 2.5, 1.0),
                ([(96, -2), (91, 2.6), (87.5, 7), (86.6, 13)], 16, 2.8, 0.9),
                ([(103, 12), (99, 13), (96.5, 17), (96, 22.5)], 14, 2.7, 0.9),
                ([(104, 20), (100.5, 23), (99.4, 28), (100, 33)], 12, 2.6, 1.0),
                ([(74, 6.4), (70.5, 6.4), (67.5, 8.6), (66, 11.5)], 12, 2.3, 1.0),
                ([(103, -1), (98, 4), (92, 6), (89, 11)], 16, 2.9, 0.95),
            )
        ):
            rameau(points, n if detail else n // 2, l, 88 + k, clair)

    # 1.9 -- Oiseaux -----------------------------------------------------------

    def oiseau(x, y, e):
        for s in (-1, 1):
            remplir(
                trace(
                    (x, y),
                    (x + s * 1.2 * e, y - 1.5 * e, x + s * 3.0 * e, y - 0.7 * e),
                    (x + s * 1.3 * e, y - 0.7 * e, x, y + 0.45 * e),
                ),
                "#2A1640",
            )

    # 1.10 -- Drapeau ----------------------------------------------------------

    def drapeau():
        l, h = 20.3, 13.0
        painter.save()
        painter.translate(3, 3)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        trait(fond, "#FFF1D6", 1.5)
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor("#032EA1"))
        painter.fillRect(QRectF(0, h / 4, l, h / 2), QColor("#E00025"))

        # Angkor Vat à trois tours, blanc cerné de noir
        blanc, noir, cx = "#FFFFFF", "#1A1A1A", l / 2

        def piece(path):
            remplir(path, blanc)
            trait(path, noir, 0.13)

        for x, y, w, hh in (
            (-3.0, 8.15, 0.62, 2.0),
            (3.0, 8.15, 0.62, 2.0),
            (0, 7.9, 0.85, 3.1),
        ):
            piece(rect(cx + x - w, y - 0.9, w * 2, 1.3))
            piece(
                trace(
                    (cx + x - w * 1.12, y - 0.9),
                    (cx + x - w * 0.95, y - 0.9 - hh * 0.55, cx + x, y - 0.9 - hh),
                    (
                        cx + x + w * 0.95,
                        y - 0.9 - hh * 0.55,
                        cx + x + w * 1.12,
                        y - 0.9,
                    ),
                )
            )
            for k in (0.25, 0.48, 0.7):
                ww = w * (1.0 - k * 0.85)
                ligne(
                    cx + x - ww,
                    y - 0.9 - hh * k,
                    cx + x + ww,
                    y - 0.9 - hh * k,
                    noir,
                    0.1,
                )
        for x in (-1.6, 1.6):
            piece(rect(cx + x - 0.75, 7.35, 1.5, 0.95))
        for w, y, hh in ((3.9, 8.2, 0.5), (4.3, 8.7, 0.5), (4.75, 9.2, 0.45)):
            piece(rect(cx - w, y, w * 2, hh))
        for i in range(9):
            ligne(cx - 3.6 + i * 0.9, 8.2, cx - 3.6 + i * 0.9, 9.6, noir, 0.09)
        piece(rect(cx - 0.42, 7.5, 0.84, 2.1))
        painter.restore()

    # 1.11 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        paysage(detail)
        for x, pied, cime, r, g in (
            (16.5, 64, 43, 5.0, 4),
            (3.5, 64, 28, 6.6, 1),
            (10.5, 64, 36, 5.8, 2),
        ):
            palmier_a_sucre(x, pied, cime, r, g)
        for x, y, e in (
            (33, 17, 0.62),
            (29.5, 19.6, 0.45),
            (37, 20.4, 0.42),
            (66, 16, 0.5),
            (69.5, 18, 0.38),
        ):
            oiseau(x, y, e)
        bassin()
        berge()
        moine(5.6, 90.6, 0.66, "novice")
        moine(13.4, 92.2, 0.92, "bol")
        moine(22.6, 94.6, 1.0, "ombrelle")
        ruine()
        tronc()
        visage()
        racines()
        plan_de_lotus()
        feuillage()

        # Bords légèrement assombris.
        bords = QRadialGradient(QPointF(50, 46), 78)
        bords.setColorAt(0.6, rgba("#000000", 0))
        bords.setColorAt(1.0, rgba("#0D0620", 115))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))
        drapeau()
    finally:
        painter.restore()
