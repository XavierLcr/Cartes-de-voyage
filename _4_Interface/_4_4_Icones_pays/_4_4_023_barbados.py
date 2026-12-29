################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.023 – Barbade                                                            #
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


def draw_barbados_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La Barbade se surnomme le pays du poisson volant, et le Concorde y atterrissait en vol régulier
    depuis Londres : l'un des derniers avions construits y est resté. Voici donc la course du
    siècle ! Le poisson volant, casque de cuir et écharpe au vent, coiffe l'avion supersonique sur
    le poteau, devant les rochers champignons de Bathsheba. Un singe vert agite le drapeau à
    damier, un autre tient le chronomètre et une tortue, essoufflée, arrive encore loin derrière.
    Sur la côte : maisonnettes de bois colorées et cocotiers. Frise de « fierté de la Barbade », la
    fleur nationale.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (84.0, 6.0)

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

    def zigzag(x0, y0, x1, y1, n, ecart, alea):
        """Ligne brisée irrégulière d'un point à un autre."""
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        pts = [(x0, y0)]
        for i in range(1, n):
            t, k = i / n + alea.uniform(-0.3, 0.3) / n, alea.uniform(-ecart, ecart)
            pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
        return pts + [(x1, y1)]

    def vers_soleil(x, y):
        """Direction unitaire du point vers le soleil."""
        dx, dy = SOLEIL[0] - x, SOLEIL[1] - y
        n = math.hypot(dx, dy) or 1
        return dx / n, dy / n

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

    def feuillu(x, y, rx, ry, fond, moyen, clair, alea, finesse=1.0):
        """Masse de feuillage en petites touches, éclairée du côté du soleil."""
        ux = vers_soleil(x, y)[0]
        ovale(x, y, rx, ry, fond)
        lots = [[], [], []]
        for _ in range(int(rx * ry * 3.2 * densite) + 6):
            a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.07
            dx, dy = d * math.cos(a), d * math.sin(a)
            v = dx * ux * 0.8 - dy * 0.75 + alea.uniform(-0.4, 0.4)
            t = finesse * alea.uniform(0.75, 1.3)
            lots[2 if v > 0.62 else 1 if v > -0.15 else 0].append(
                (QPointF(x + dx * rx, y + dy * ry), 0.62 * t, 0.42 * t)
            )
        for touches, couleur in zip(lots, (fond, moyen, clair)):
            painter.setBrush(QColor(couleur))
            for touche in touches:
                painter.drawEllipse(*touche)

    def fronde(x, y, angle, l, couleur, reflet, courbure=0.12, ampleur=0.34, n=13):
        """Feuille plumeuse : fougère, flamboyant, palme."""
        with repere(x, y, 1, angle):
            axe = trace((0, 0), (l * 0.5, -l * courbure, l, l * courbure), ferme=False)
            n = n if detail else max(5, n // 2)
            pennes = QPainterPath()
            for i in range(1, n + 1):
                p = axe.pointAtPercent(i / (n + 0.6))
                w = l * ampleur * math.sin(math.pi * (0.16 + 0.76 * i / n))
                e = l * 0.32 / n
                for s in (-1, 1):
                    bx, by = p.x() + w * 0.5, p.y() + s * w
                    mx, my = p.x() + w * 0.2, p.y() + s * w * 0.55
                    pennes.moveTo(p)
                    pennes.quadTo(mx - e, my, bx, by)
                    pennes.quadTo(mx + e * 2, my, p.x() + e, p.y())
            remplir(pennes, couleur)
            trait(axe, reflet, 0.012 * l + 0.04)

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

    # 1.2 -- Le ciel et la côte ------------------------------------------------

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
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 52, "#0E5EC2", "#2E9EE6", "#8EDEF2", "#FFF2C2"),
        )
        halo(84, 6, 40, 30, "#F6FEFF", 210)
        ovale(84, 6, 5.0, 5.0, "#FFFFE6")
        alea = random.Random(5)
        for x, y, l, h in (
            (36.0, 9.6, 9.0, 2.6),
            (7.0, 28.4, 10.0, 3.2),
            (94.0, 30.0, 10.0, 3.0),
            (64.0, 45.0, 13.0, 3.4),
            (90.0, 47.0, 12.0, 3.0),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF6DE", "#9ECAEE", alea, 18)

    def cote():
        """Pointe verte, plage et maisonnettes."""
        alea = random.Random(8)
        pente = lisser(
            [(-3, 37.0), (6, 38.4), (15, 41.0), (24, 45.4), (32, 49.6), (37, 52.4)], 8
        )
        remplir(
            trace(*pente, (37, 56), (-3, 58)),
            degrade(0, 37, 0, 55, "#8ECE5E", "#3E9E5E", "#2E7E5E"),
        )
        for x, y, q in (
            (0.0, 38.4, 3.2),
            (5.4, 39.6, 2.6),
            (11.0, 40.8, 2.4),
            (17.4, 43.6, 2.4),
            (23.0, 46.4, 2.2),
            (28.4, 49.2, 1.8),
        ):
            feuillu(x, y, q, 0.8 * q, "#1E6E52", "#4EAE5E", "#C2E66E", alea, 0.9)
        remplir(
            trace(
                (-3, 55.6),
                (14, 53.4),
                (30, 52.8),
                (40, 53.2),
                (34, 56.6),
                (14, 60.0),
                (-3, 63),
            ),
            degrade(0, 53, 0, 62, "#FFF2CE", "#FFDCA2"),
        )
        for x, h, hx, g in (
            (3.4, 58.0, 0.6, 1),
            (13.0, 56.0, 16.4, 2),
            (27.0, 54.0, 30.0, 4),
        ):
            palmier(
                x,
                h,
                hx,
                h - (17.0 if g == 1 else 13.0 if g == 2 else 8.6),
                0.92 if g < 4 else 0.6,
                g,
                ("#1E7E5E", "#3EA65E", "#2E8E5E"),
            )
        maisonnette(6.0, 56.4, 1.0, "#FF8AA2", "#FFFFFF", "#2E9EC6")
        maisonnette(18.4, 55.0, 0.82, "#FFD24E", "#FFFFFF", "#E2506E")
        maisonnette(25.8, 53.8, 0.56, "#6EDEC2", "#FFFFFF", "#F28E3E")

    def maisonnette(x, y, e, mur, blanc, volet):
        """Petite maison de bois : pignon raide, galerie et volets."""
        with repere(x, y, e):
            halo(4.0, 0.2, 7, 0.9, "#8E6E4E", 150)
            remplir(
                rect(0, -5.4, 8.2, 5.2),
                degrade(0, 0, 8.2, 0, mix(mur, "#FFFFFF", 0.25), mur),
            )
            for k in range(6):
                ligne(0, -4.8 + 0.8 * k, 8.2, -4.8 + 0.8 * k, rgba("#8E4E6E", 60), 0.14)
            remplir(
                trace((-0.7, -5.2), (4.1, -9.8), (8.9, -5.2)),
                degrade(0, -9.8, 0, -5.2, "#F2F6FA", "#B2C2D6"),
            )
            remplir(trace((0.7, -5.4), (4.1, -8.6), (7.5, -5.4)), mur)
            for k in range(9):  # dentelle de bois
                ovale(-0.3 + 1.08 * k, -5.1, 0.42, 0.42, blanc)
            for a in (1.0, 5.4):
                remplir(rect(a, -4.2, 1.8, 2.2), "#4E5E8E")
                for d in (-0.75, 1.85):
                    remplir(rect(a + d, -4.3, 0.7, 2.4), volet)
            remplir(rect(3.3, -4.4, 1.7, 4.2), blanc)
            remplir(rect(3.55, -4.1, 1.2, 3.9), volet)

    def mer():
        painter.fillRect(
            QRectF(-1, 50.6, 102, 44),
            degrade(0, 50.6, 0, 93, "#4ED2DE", "#1EA6CE", "#1276B6", "#0E4E92"),
        )
        alea = random.Random(6)
        vagues(52, 92, ("#FFFFFF", "#8EF2EE", "#0E4E8E"), alea, 260)

    def deferlante(y, h, graine, x1=-4.0, x2=104.0):
        """Rouleau d'écume qui court vers la plage."""
        alea = random.Random(graine)
        n = 26
        crete = [
            (
                x1 + (x2 - x1) * k / n,
                y
                - h
                * (0.5 + 0.5 * math.sin(0.62 * k + graine))
                * alea.uniform(0.8, 1.1),
            )
            for k in range(n + 1)
        ]
        crete = lisser(crete, 4)
        remplir(
            trace(*crete, (x2, y + 2.4 * h), (x1, y + 2.4 * h)),
            degrade(
                0,
                y - h,
                0,
                y + 2.4 * h,
                rgba("#8EF6E6", 240),
                rgba("#2EBED2", 190),
                rgba("#1E8EC2", 0),
            ),
        )
        trait(trace(*crete, ferme=False), "#FFFFFF", 0.9)
        for x, yy in crete:
            k = alea.random() ** 2
            ovale(
                x + alea.uniform(-0.8, 0.8),
                yy + alea.uniform(-0.1, 0.9),
                0.5 + 1.6 * k,
                0.3 + 0.7 * k,
                "#FFFFFF",
            )
        for _ in range(nombre(60)):
            x, yy = alea.choice(crete)
            courbe(
                x,
                yy + 0.6,
                x - 0.8,
                yy + 1.2 * h,
                x - 1.8,
                yy + alea.uniform(1.0, 2.0) * h,
                rgba("#FFFFFF", 120),
                0.18,
            )

    def rocher_champignon(x, y, e, graine):
        """Bloc de corail rongé à sa base par les vagues ; origine au ras de l'eau."""
        with repere(x, y, e):
            alea = random.Random(graine)
            halo(0, 0.4, 13, 1.8, "#0E4E82", 170)
            roc = trace(
                *lisser(
                    [
                        (-5.0, 1.0),
                        (-4.4, -3.0),
                        (-6.0, -6.0),
                        (-9.6, -8.6),
                        (-10.0, -13.0),
                        (-7.4, -17.0),
                        (-2.0, -18.6),
                        (4.0, -18.2),
                        (8.6, -15.6),
                        (10.4, -11.6),
                        (8.8, -8.0),
                        (5.6, -5.4),
                        (4.6, -2.4),
                        (5.4, 1.0),
                    ],
                    8,
                )
            )
            remplir(roc, degrade(-10, 0, 10, 0, "#8E7282", "#D2AE92", "#FFE6BE"))
            with decoupe(roc):
                remplir(
                    trace((-12, -6.0), (0, -9.2, 12, -6.0), (12, 2), (-12, 2)),
                    rgba("#5E4668", 110),
                )
                for k in range(7):
                    w = -15.6 + 2.1 * k
                    pts = [
                        (
                            -11 + 2.2 * i,
                            w + 0.5 * math.sin(1.3 * i + k) + alea.uniform(-0.2, 0.2),
                        )
                        for i in range(11)
                    ]
                    trait(
                        trace(*lisser(pts, 4), ferme=False), rgba("#6E5268", 100), 0.34
                    )
                    trait(
                        trace(*[(a, b + 0.36) for a, b in lisser(pts, 4)], ferme=False),
                        rgba("#FFF2D2", 130),
                        0.26,
                    )
                for _ in range(nombre(60)):
                    u, w = alea.uniform(-9, 9), alea.uniform(-17, 0)
                    ovale(
                        u,
                        w,
                        alea.uniform(0.14, 0.42),
                        alea.uniform(0.1, 0.24),
                        rgba(alea.choice(("#5E4668", "#FFF2D2")), 130),
                    )
                for _ in range(9):
                    u, w = alea.uniform(-9, 8), alea.uniform(-16, -6)
                    trait(
                        trace(
                            *zigzag(
                                u,
                                w,
                                u + alea.uniform(-2, 2),
                                w + alea.uniform(2, 5),
                                4,
                                0.4,
                                alea,
                            ),
                            ferme=False
                        ),
                        rgba("#5E4668", 170),
                        0.24,
                    )
            for u, w, q in (
                (-7.0, -16.4, 2.4),
                (-3.4, -18.2, 2.6),
                (1.0, -18.8, 2.6),
                (5.0, -17.6, 2.4),
                (8.0, -15.0, 2.0),
                (-9.2, -13.8, 1.6),
            ):
                feuillu(u, w, q, 0.66 * q, "#2E7E52", "#5EB24E", "#D2EA6E", alea, 0.9)
            for k in range(9):
                ovale(
                    -6.4 + 1.6 * k,
                    0.9 + 0.3 * math.sin(k),
                    alea.uniform(0.9, 1.6),
                    alea.uniform(0.4, 0.7),
                    "#FFFFFF",
                )

    # 1.3 -- Les deux concurrents ----------------------------------------------

    def concorde():
        """L'oiseau blanc, nez à droite, long de 60 ; origine au milieu du fuselage."""
        blanc, ombre, bleu = "#FFFFFF", "#B2C2DE", "#00267F"
        # Traînées
        for w, l in ((1.0, 24), (3.8, 18), (5.6, 20)):
            remplir(
                trace((-25, w - 0.9), (-25 - l, w), (-25, w + 0.9)),
                degrade(-25 - l, 0, -25, 0, rgba("#FFFFFF", 0), rgba("#FFFFFF", 200)),
            )
        # Aile du fond, fuselage
        remplir(
            trace((6, -1.8), (-6, -3.8, -19.4, -7.0), (-22.4, -6.6), (-22, -1.6)),
            degrade(0, -7, 0, -1, "#8EA2CA", "#C2D0E8"),
        )
        fuselage = trace(
            (31.0, 1.2),
            (27.4, -0.8, 23.6, -1.8),
            (18, -2.8, 10, -2.8),
            (-16, -2.8),
            (-25, -2.6, -31.0, -1.8),
            (-24, 1.2, -14, 2.0),
            (12, 2.2),
            (22, 2.0, 27.0, 1.6),
        )
        remplir(fuselage, degrade(0, -2.8, 0, 2.2, blanc, "#F2F6FC", ombre))
        remplir(
            trace((25.8, -1.0), (22.6, -2.0), (22.2, -0.9), (25.0, -0.2)), "#2E3E6E"
        )
        for k in range(24):
            ovale(18.4 - 1.36 * k, -0.6, 0.3, 0.36, "#3E5E9E")
        ligne(24, 0.7, -24, 0.7, bleu, 0.4)
        ligne(24, 1.2, -22, 1.2, "#FFC726", 0.4)
        # Dérive aux couleurs du drapeau
        derive = trace(
            (-13.0, -2.6), (-19.6, -5.4, -23.6, -12.0), (-27.4, -12.4), (-28.2, -2.2)
        )
        remplir(derive, bleu)
        with decoupe(derive):
            remplir(
                trace((-18.0, -2), (-24.6, -14), (-27.0, -14), (-23.0, -2)), "#FFC726"
            )
        # Aile gothique du dessus et réacteurs
        remplir(
            trace(
                (13.0, 1.4),
                (2, 2.6, -8, 6.8),
                (-15, 10.0, -20.6, 11.4),
                (-24.0, 11.0),
                (-22.6, 1.0),
            ),
            degrade(0, 1, -4, 11, "#FFFFFF", "#D6E0F2", "#8EA2CA"),
        )
        for u, w in ((-13.6, 5.0), (-14.4, 7.6)):
            remplir(
                trace(
                    (u + 3.4, w - 0.9),
                    (u - 8.6, w - 0.9),
                    (u - 9.2, w + 1.2),
                    (u + 2.6, w + 1.2),
                ),
                degrade(0, w - 1, 0, w + 1.2, "#9EB0D2", "#4E628E"),
            )
            remplir(
                trace(
                    (u - 8.8, w - 0.8),
                    (u - 13.0, w - 0.4, u - 17.0, w + 0.3),
                    (u - 13.0, w + 0.9, u - 9.2, w + 1.1),
                ),
                degrade(u - 17, 0, u - 9, 0, rgba("#FF8A2E", 0), "#FFB23E", "#FFF6C2"),
            )

    def nageoire(l, angle, tons, sens):
        """Longue nageoire en aile, rayons apparents ; origine à l'attache."""
        with repere(0, 0, 1, angle, 1):
            p = trace(
                (1.6, 0),
                (0.34 * l, -0.30 * l * sens, l, -0.24 * l * sens),
                (0.86 * l, 0.02 * l * sens, 0.70 * l, 0.10 * l * sens),
                (0.62 * l, 0.10 * l * sens, 0.52 * l, 0.17 * l * sens),
                (0.42 * l, 0.15 * l * sens, 0.34 * l, 0.19 * l * sens),
                (0.16 * l, 0.17 * l * sens, -1.2, 1.4 * sens),
            )
            remplir(p, degrade(0, 0, l, 0, *tons))
            with decoupe(p):
                for k in range(9):
                    ligne(
                        0,
                        0,
                        l,
                        (-0.26 + 0.075 * k) * l * sens,
                        rgba("#FFFFFF", 150),
                        0.3,
                    )
            trait(p, rgba("#FFFFFF", 170), 0.3)

    def poisson_volant():
        """Le champion, long de 40, nez à droite ; casque d'aviateur et écharpe."""
        with repere(4.6, -2.0):
            nageoire(24, -152, ("#2E6EC2", "#7ED2F2", "#C2F6FA"), -1)
        # Queue fourchue, lobe du bas plus long
        remplir(
            trace(
                (-15.6, -0.8),
                (-21, -4.0, -24.6, -9.0),
                (-22.6, -2.0, -20.6, 0.4),
                (-23, 5.0, -28.4, 11.4),
                (-20.6, 7.0, -15.0, 1.6),
            ),
            degrade(0, -9, 0, 11, "#1E4EA2", "#3E9EDE", "#8EE2F6"),
        )
        corps = trace(
            *lisser(
                [
                    (20.4, 0.6),
                    (17.4, -3.6),
                    (11.4, -6.2),
                    (3.0, -6.2),
                    (-6.0, -4.2),
                    (-13.0, -1.9),
                    (-17.0, -0.8),
                    (-17.0, 1.2),
                    (-12.0, 2.8),
                    (-4.0, 5.2),
                    (5.0, 6.6),
                    (13.0, 5.8),
                    (18.4, 3.6),
                    (20.4, 0.6),
                ],
                8,
            )
        )
        remplir(
            corps, degrade(0, -6, 0, 6.6, "#123E92", "#2E7ED2", "#A2DEF6", "#FFFFFF")
        )
        with decoupe(corps):
            for i in range(12):  # écailles
                for j in range(5):
                    courbe(
                        -12 + 1.9 * i,
                        -3.6 + 1.5 * j,
                        -13.2 + 1.9 * i,
                        -2.8 + 1.5 * j,
                        -12 + 1.9 * i,
                        -2.0 + 1.5 * j,
                        rgba("#FFFFFF", 90),
                        0.2,
                    )
            halo(-2, -4.6, 12, 1.1, "#FFFFFF", 130)
        remplir(
            trace((-5.0, 4.8), (-8.4, 9.4, -12.6, 10.8), (-10.4, 7.0, -9.4, 3.6)),
            degrade(0, 4, 0, 10, "#3E9EDE", "#C2F6FA"),
        )
        remplir(
            trace((-6.0, -4.0), (-9.0, -7.4, -12.6, -7.0), (-11.0, -4.6, -11.0, -2.4)),
            "#2E6EC2",
        )
        # Dossard
        # Écharpe rouge
        for d, a in ((0.0, 0), (1.4, 14)):
            with repere(4.6, -4.8 + d, 1, a):
                remplir(
                    trace(
                        (0, 0),
                        (-5, -3.4, -9, -1.8),
                        (-13, -0.2, -17, -2.8),
                        (-16.4, 0.4),
                        (-12, 2.6, -8.4, 0.8),
                        (-4, -0.8, 0, 2.4),
                    ),
                    degrade(-17, 0, 0, 0, "#FF6E5E", "#E2203A"),
                )
        remplir(
            trace((5.4, -6.6), (3.6, 0, 5.4, 6.8), (8.0, 6.8), (6.4, 0, 8.0, -6.6)),
            degrade(0, -6, 0, 6, "#FF5E52", "#B2142E"),
        )
        # Grande nageoire du dessus
        with repere(3.0, 2.4):
            nageoire(26, 138, ("#1E5EB2", "#5EBEEA", "#D2FAFC"), 1)
        ovale(-8.6, 0.0, 2.7, 2.7, "#FFFFFF")
        trait(
            trace((-9.5, -0.9), (-8.3, -1.7), (-8.3, 1.8), ferme=False), "#E2203A", 0.85
        )
        # Casque de cuir, lunettes, sourire
        casque = trace(
            *lisser(
                [
                    (8.6, -6.4),
                    (12.0, -6.8),
                    (15.8, -5.2),
                    (17.4, -3.4),
                    (15.4, -3.0),
                    (13.6, 0.4),
                    (12.4, 4.6),
                    (9.4, 5.0),
                    (8.0, 0.0),
                    (8.6, -6.4),
                ],
                8,
            )
        )
        remplir(casque, degrade(8, -6, 14, 4, "#C2824E", "#8E5232", "#5E3226"))
        courbe(12.2, -6.7, 10.0, -1.0, 11.0, 4.6, "#E2AE7A", 0.3)
        ligne(8.4, -2.8, 13.0, -2.0, "#3E2A32", 0.9)
        ovale(15.0, -1.6, 3.0, 2.9, "#3E2A32")
        ovale(15.0, -1.6, 2.6, 2.5, "#FFD24E")
        ovale(15.0, -1.6, 2.05, 1.95, "#FFFFFF")
        ovale(15.6, -1.5, 1.0, 1.15, "#1E1A2E")
        ovale(15.9, -2.0, 0.38, 0.4, "#FFFFFF")
        courbe(13.4, -2.6, 14.6, -3.6, 16.0, -3.2, rgba("#FFFFFF", 220), 0.36)
        remplir(
            trace(
                (19.6, 1.8),
                (17.4, 3.4, 14.4, 2.6),
                (15.6, 5.0, 18.2, 4.2),
                (19.4, 3.4, 19.6, 1.8),
            ),
            "#8E1A36",
        )
        remplir(
            trace(
                (19.2, 2.2), (17.2, 3.5, 14.8, 2.8), (15.2, 3.4), (17.4, 4.0, 19.0, 2.9)
            ),
            "#FFFFFF",
        )

    def petit_volant(x, y, e, a):
        """Supporter ailé, au loin."""
        with repere(x, y, e, a):
            remplir(trace((-5.0, 0), (-7.6, -2.4), (-6.8, 0), (-8.6, 3.0)), "#3E9EDE")
            remplir(
                trace((1.6, -0.8), (-2.0, -6.4, -5.6, -6.8), (-3.6, -3.0, -1.6, -0.6)),
                "#8EDEF2",
            )
            remplir(
                trace(
                    (6.4, 0.2),
                    (3.0, -2.6, -5.4, -0.4),
                    (-5.4, 0.6),
                    (2.0, 2.6, 6.4, 0.2),
                ),
                degrade(0, -2, 0, 2, "#1E5EB2", "#8EDEF6", "#FFFFFF"),
            )
            remplir(
                trace((1.6, 0.8), (-2.4, 4.6, -6.0, 4.4), (-3.6, 2.4, -1.4, 0.6)),
                "#C2F6FA",
            )
            ovale(4.2, -0.4, 0.62, 0.62, "#FFFFFF")
            ovale(4.4, -0.4, 0.36, 0.36, "#1E1A2E")

    def embruns(liste):
        for x, y, q in liste:
            remplir(
                trace(
                    (x, y - 1.2 * q),
                    (x + 0.8 * q, y + 0.2 * q, x, y + 0.6 * q),
                    (x - 0.8 * q, y + 0.2 * q, x, y - 1.2 * q),
                ),
                "#FFFFFF",
            )

    # 1.4 -- L'arrivée ---------------------------------------------------------

    def damier():
        """Grand drapeau à damier qui claque ; origine au bas de la hampe."""
        ligne(0, 0, -3.6, -21.0, "#8E5A3A", 0.9)
        ligne(-0.2, 0, -3.8, -21.0, "#E2B27E", 0.3)

        def point(u, v):
            return (
                -3.6 + 0.17 * 11 * v - 16 * u,
                -21.0 + 10.4 * v + 1.5 * math.sin(5.4 * u + 0.6) + 1.2 * u,
            )

        toile = trace(
            *[point(k / 16, 0) for k in range(17)],
            *[point(1 - k / 16, 1) for k in range(17)]
        )
        remplir(toile, "#FFFFFF")
        for i in range(8):
            for j in range(5):
                if (i + j) % 2 == 0:
                    coins = [
                        point((i + a) / 8, (j + b) / 5)
                        for a, b in ((0, 0), (0.5, 0), (1, 0), (1, 1), (0.5, 1), (0, 1))
                    ]
                    remplir(trace(*coins), "#1E1E2E")
        for u in (0.18, 0.76):
            remplir(
                trace(point(u, 0), point(u + 0.12, 0), point(u + 0.12, 1), point(u, 1)),
                rgba("#5E6EA2", 60),
            )

    def singe(humeur, bras):
        """Singe vert assis de face, bouille noire cernée de favoris dorés. Origine à l'assise."""
        poil, vif, sombre, creme, noir = (
            "#A2924E",
            "#D2C26E",
            "#6E623E",
            "#FFF2CE",
            "#3A2E3A",
        )
        membre(
            [(3.0, -1.0), (7.0, 0.6), (8.4, 5.0), (6.4, 9.0)],
            (0.95, 0.85, 0.7, 0.5),
            poil,
        )
        corps = trace(
            (-4.0, 0.6), (-5.2, -5.6, -2.8, -9.6), (2.8, -9.6), (5.2, -5.6, 4.0, 0.6)
        )
        remplir(corps, degrade(-5, 0, 5, 0, sombre, poil, vif))
        ovale(0, -3.8, 2.7, 4.0, creme)
        for s in (-1, 1):
            membre(
                [(2.6 * s, -1.2), (5.4 * s, -2.8), (4.8 * s, 1.0)],
                (1.7, 1.4, 1.0),
                poil,
            )
            ovale(5.0 * s, 1.4, 1.7, 0.8, noir)
        for pts in bras:
            membre(pts, (1.45, 1.15, 0.95), sombre)
            membre([(a, b - 0.2) for a, b in pts], (1.15, 0.85, 0.75), vif)
            ovale(*pts[-1], 1.15, 1.05, noir)
        with repere(0, -13.0, 1.0):
            for s in (-1, 1):
                ovale(4.1 * s, -0.6, 1.2, 1.5, noir)
            ovale(0, -0.6, 4.4, 4.6, radial(-1.2, -2.4, 6.4, vif, poil, sombre))
            for s in (-1, 1):
                for k in range(6):
                    a = 0.36 * k - 0.9
                    plume(
                        2.4 * s + 0.4 * s * math.cos(a),
                        0.6 + 1.6 * math.sin(a),
                        math.degrees(math.atan2(math.sin(a) * 1.3, s * math.cos(a))),
                        2.3,
                        0.66,
                        creme if k % 2 else "#FFFBE6",
                    )
            remplir(
                trace(
                    (-3.0, -1.4),
                    (-2.4, -3.6, 0, -2.6),
                    (2.4, -3.6, 3.0, -1.4),
                    (2.6, 3.6, 0, 3.8),
                    (-2.6, 3.6, -3.0, -1.4),
                ),
                noir,
            )
            courbe(-2.8, -2.7, -1.4, -4.0, 0, -3.0, creme, 0.7)
            courbe(2.8, -2.7, 1.4, -4.0, 0, -3.0, creme, 0.7)
            for s in (-1, 1):
                ovale(1.2 * s, -1.2, 0.98, 1.05, "#FFFFFF")
                ovale(1.2 * s - 0.4, -1.1, 0.56, 0.66, "#8E4A1E")
                ovale(1.2 * s - 0.45, -1.1, 0.34, 0.42, "#1E1420")
                ovale(1.2 * s - 0.3, -1.4, 0.16, 0.18, "#FFFFFF")
            for s in (-1, 1):
                ovale(0.4 * s, 0.7, 0.2, 0.16, "#8E7A86")
            if humeur == "cri":
                remplir(
                    trace(
                        (-1.6, 1.5),
                        (0, 2.0, 1.6, 1.5),
                        (1.4, 3.6, 0, 3.6),
                        (-1.4, 3.6, -1.6, 1.5),
                    ),
                    "#E2506E",
                )
                remplir(rect(-1.1, 1.72, 2.2, 0.5), "#FFFFFF")
            else:
                ovale(0, 2.3, 0.7, 0.8, "#E2506E")

    def chronometre():
        ovale(0, 0, 2.5, 2.5, "#8E9ABE")
        ovale(0, 0, 2.05, 2.05, "#FFFFFF")
        remplir(rect(-0.6, -3.4, 1.2, 1.0), "#FFC726")
        for k in range(12):
            a = math.radians(30 * k)
            ligne(
                1.6 * math.cos(a),
                1.6 * math.sin(a),
                1.9 * math.cos(a),
                1.9 * math.sin(a),
                "#3E4E7E",
                0.2,
            )
        ligne(0, 0, 0.9, -1.1, "#E2203A", 0.36)

    def tortue():
        """Tortue de mer, dossard 3, langue pendante."""
        membre([(3.6, 1.4), (7.0, 3.4), (10.6, 2.0)], (1.5, 1.2, 0.5), "#6EB26E")
        membre([(-3.6, 1.4), (-6.4, 3.0), (-8.6, 2.6)], (1.1, 0.9, 0.4), "#5E9E62")
        dos = trace(
            (-7.0, 1.4),
            (-6.0, -5.0, 0.4, -5.2),
            (6.0, -5.0, 6.8, 1.0),
            (0, 3.0, -7.0, 1.4),
        )
        remplir(dos, degrade(0, -5, 0, 2, "#C2A24E", "#7E7A3E", "#4E5E3E"))
        with decoupe(dos):
            for u in (-4.0, 0.0, 4.0):
                trait(
                    trace(
                        (u - 1.8, -0.6),
                        (u - 0.9, -2.8),
                        (u + 0.9, -2.8),
                        (u + 1.8, -0.6),
                        (u + 0.9, 1.4),
                        (u - 0.9, 1.4),
                    ),
                    "#FFE6A2",
                    0.3,
                )
        membre([(6.0, -0.4), (8.6, -2.6)], (1.5, 1.6), "#7EC27E")
        ovale(9.6, -3.6, 2.4, 2.1, "#8ECE8A")
        for x in (9.4, 11.0):
            ovale(x, -4.4, 0.72, 0.84, "#FFFFFF")
            ovale(x + 0.2, -4.2, 0.36, 0.42, "#1E2E2E")
            ligne(x - 0.8, -5.0, x + 0.7, -4.9, "#4E8E5E", 0.36)
        ovale(10.4, -2.4, 0.9, 0.6, "#8E1A36")
        remplir(
            trace(
                (10.0, -2.4),
                (11.0, -2.3),
                (11.4, -0.6, 10.8, -0.4),
                (10.0, -0.6, 10.0, -2.4),
            ),
            "#FF7E96",
        )

    # 1.5 -- Fleurs, frise et drapeau ------------------------------------------

    def fleur(x, y, r, angle=0.0):
        """Fierté de la Barbade : pétales rouges liserés d'or, longues étamines."""
        with repere(x, y, r / 3.0, angle):
            for k in range(5):
                a = math.radians(-90 + 72 * k)
                for s in (-1, 1):
                    courbe(
                        0,
                        0,
                        2.4 * math.cos(a + 0.5),
                        2.4 * math.sin(a + 0.5),
                        4.4 * math.cos(a + 0.36 * s + 0.62),
                        4.4 * math.sin(a + 0.36 * s + 0.62),
                        "#FF6E4E",
                        0.18,
                    )
            for q, c in ((3.0, "#FFD23E"), (2.45, "#F2402E")):
                for k in range(5):
                    with repere(0, 0, 1, -90 + 72 * k):
                        remplir(
                            trace(
                                (0.2, 0),
                                (0.9, -0.5, 1.3, -0.44 * q),
                                (0.9 * q, -0.5 * q, q, 0),
                                (0.9 * q, 0.5 * q, 1.3, 0.44 * q),
                                (0.9, 0.5, 0.2, 0),
                            ),
                            c,
                        )
            ovale(0, 0, 0.6, 0.6, "#FFE68E")

    def bosquet():
        """Buisson en fleurs, au coin du rocher."""
        for x, y, a, l in (
            (101, 88, 196, 12),
            (102, 84, 212, 13),
            (101, 92, 180, 11),
            (98, 94, 206, 12),
            (103, 80, 226, 11),
        ):
            fronde(x, y, a, l, "#2E8E52", "#8ED26E", 0.12, 0.34, 11)
        for x, y, q, a in (
            (94.0, 86.6, 2.6, 10),
            (98.4, 81.0, 2.4, 40),
            (90.0, 90.6, 2.3, 24),
            (98.6, 89.4, 2.8, 0),
        ):
            fleur(x, y, q, a)

    def frise():
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#00267F", "#001E62")
        )
        for k in range(-1, 10):
            x = 11.4 * k + 5.0
            for s in (-1, 1):
                for d in (-26, 0, 26):
                    plume(
                        x + 2.8 * s,
                        96.6,
                        (0 if s > 0 else 180) + d,
                        3.0,
                        0.6,
                        "#4EB26E",
                    )
            fleur(x, 96.6, 2.5, 12 * k)
            ovale(x + 5.7, 96.6, 0.72, 0.72, "#FFC726")
        ligne(-1, 92.9, 101, 92.9, "#FFC726", 0.7)

    def drapeau():
        """Bleu outremer, or et trident brisé."""
        h = 12.4
        l = 1.5 * h
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#00267F", "#FFC726", "#00267F")):
                remplir(rect(k * l / 3 - 0.01, 0, l / 3 + 0.02, h), c)
            with repere(l / 2, h / 2, h / 100):
                demi = [
                    (0, -25.0),
                    (5.8, -12.4),
                    (2.6, -13.6),
                    (2.6, 11.0),
                    (9.0, 12.2),
                    (9.6, -4.0, 16.4, -13.0),
                    (12.4, -14.6),
                    (17.0, -17.0, 22.0, -17.6),
                    (13.0, -2.0, 11.8, 16.4),
                    (2.6, 15.0),
                    (2.6, 24.0),
                    (0, 24.0),
                ]
                for s in (-1, 1):
                    remplir(
                        trace(
                            *[
                                tuple(
                                    v * (s if i % 2 == 0 else 1)
                                    for i, v in enumerate(q)
                                )
                                for q in demi
                            ]
                        ),
                        "#101010",
                    )
                remplir(rect(-0.6, -20, 1.2, 44), "#101010")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        with repere(36.0, 28.2, 0.98, -14):
            concorde()
        mer()
        cote()
        deferlante(61.0, 1.6, 3)
        deferlante(68.6, 2.0, 5)
        with repere(12.0, 73.6, 0.86, -5):
            tortue()
        deferlante(75.0, 2.4, 8)
        deferlante(84.0, 2.6, 12)
        rocher_champignon(85.6, 89.0, 1.46, 23)
        with repere(48.6, 60.6, 1.0, -15):
            poisson_volant()
        petit_volant(58.0, 81.4, 0.92, -20)
        petit_volant(12.6, 84.6, 1.0, -26)
        petit_volant(45.0, 88.0, 0.8, -12)
        embruns(
            (
                (26.6, 73.0, 1.1),
                (30.4, 76.4, 0.9),
                (34.8, 73.2, 1.2),
                (39.0, 76.6, 0.8),
                (22.6, 69.6, 0.8),
                (43.4, 74.4, 0.9),
            )
        )
        with repere(78.8, 62.6, 0.96):
            singe(
                "o",
                (
                    [(3.0, -7.6), (4.6, -4.4), (2.0, -2.6)],
                    [(-3.0, -7.6), (-5.4, -5.0), (-1.4, -3.4)],
                ),
            )
            with repere(0.4, -2.8, 0.94):
                chronometre()
        with repere(92.0, 62.8, 1.1):
            with repere(-4.8, -14.6, 1.0, 4):
                damier()
            singe(
                "cri",
                (
                    [(3.0, -7.6), (6.4, -10.4), (5.6, -14.8)],
                    [(-3.0, -7.6), (-5.6, -10.0), (-4.8, -14.6)],
                ),
            )
        bosquet()
        assombrir_bords("#0E1E5E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
