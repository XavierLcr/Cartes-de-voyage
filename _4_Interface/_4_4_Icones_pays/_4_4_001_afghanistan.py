################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.001 – Afghanistan                                                        #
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


def draw_afghanistan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dimanche à Band-e Amir, premier parc national du pays : des lacs d'un bleu profond, étagés
    derrière des barrages naturels de calcaire, sur lesquels on se promène vraiment en pédalos en
    forme de cygne. À bord, deux lévriers afghans, la race aux longs poils soyeux venue de ces
    montagnes, laissent flotter leur chevelure au vent ; l'un porte le pakol, le béret de laine, et
    un cerf-volant, passion nationale, est noué au cou du cygne. Sur la rive, la Mosquée bleue de
    Mazar-e Charif et ses colombes blanches ; devant, des grenades bien mûres. Frise de tapis
    afghan.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (100.0, 4.0)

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
        pen = QPen(QBrush(couleur), epaisseur) if isinstance(couleur, QGradient) else QPen(QColor(couleur), epaisseur)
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
                    0, zone.top(), 0, zone.bottom(), rgba(ombre, 0), rgba(ombre, 30), rgba(ombre, 160)
                ),
            )

    def nuage(x, y, l, h, vif, chaud, ombre, alea, n=26):
        """Cumulus à base plate, de demi-largeur l et de hauteur h."""
        n = n if detail else n // 2
        m = max(7, int(5 * l / h) + 2)
        liste = []
        for i in range(m):  # socle continu
            t = -0.88 + 1.76 * i / (m - 1)
            liste.append((x + t * l, y - (0.05 + 0.08 * alea.random()) * h, 0.22 + h * (0.07 + 0.36 * (1 - t * t))))
        for _ in range(n):  # bourgeons
            t = max(-0.8, min(0.8, alea.gauss(0, 0.36)))
            k = 1 - t * t
            liste.append((x + t * l, y - alea.uniform(0.1, 0.9) * h * k**1.6, 0.35 + h * alea.uniform(0.26, 0.5) * k))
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

    def feuille(x, y, angle, l, large, couleur, nervure):
        """Grande feuille à nervures pennées."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (0, 0),
                    (l * 0.2, -large, l * 0.7, -large * 0.85, l, 0),
                    (l * 0.7, large * 0.75, l * 0.2, large * 0.9, 0, 0),
                ),
                couleur,
            )
            remplir(
                trace(
                    (0, 0),
                    (l * 0.2, -large, l * 0.7, -large * 0.85, l, 0),
                    (l * 0.5, -large * 0.1, 0, 0),
                ),
                rgba("#FFFFFF", 30),
            )
            courbe(0, 0, l * 0.5, -large * 0.08, l * 0.95, 0, rgba(nervure, 200), 0.045 * l**0.5 + 0.08)
            if detail:
                nervures = QPainterPath()
                for i in range(1, 8):
                    k = i / 8.4
                    w = large * 0.8 * math.sin(math.pi * (0.16 + 0.8 * k))
                    for s in (-1, 1):
                        nervures.moveTo(l * k, 0)
                        nervures.quadTo(l * (k + 0.05), s * w * 0.5, l * (k + 0.13), s * w * 0.92)
                trait(nervures, rgba(nervure, 105), 0.03 * l**0.5 + 0.04)

    def plume(x, y, angle, l, w, couleur, rachis=None):
        """Plume arrondie, pointée dans la direction de l'angle."""
        with repere(x, y, 1, angle):
            remplir(
                trace((0, 0), (l * 0.25, -w, l * 0.8, -w, l, 0), (l * 0.8, w, l * 0.25, w, 0, 0)),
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

    # 1.2 -- Les falaises et les lacs ------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(QRectF(0, 0, 100, 52), degrade(0, 0, 0, 44, "#3E9EE2", "#8ED2F6", "#E2F2F6", "#FFEED2"))
        halo(98, 6, 44, 30, "#FFFBE2", 210)
        alea = random.Random(7)
        for x, y, l, h in ((36.0, 8.0, 8.0, 2.2), (60.0, 25.0, 9.0, 2.4), (6.0, 24.6, 7.0, 2.2)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF6E6", "#B2D6EE", alea, 16)

    def falaises():
        """Murailles ocre et rose, strates et ravines."""
        alea = random.Random(12)
        for crete, base, jour, ombre in (
            ([(-3, 33.0), (8, 31.0), (18, 33.6), (30, 30.0), (42, 33.0), (54, 28.6), (68, 31.0), (82, 27.4), (94, 29.0), (104, 27.0)], 46, "#F2C6A6", "#C28E8E"),
            ([(34, 45.0), (40, 40.4), (47, 38.0), (56, 38.8), (61, 34.6), (72, 33.4), (79, 35.4), (86, 31.6), (96, 31.0), (104, 32.4)], 48, "#EEA672", "#A2625A"),
        ):
            pts = zigzag_crete(crete, alea)
            bloc = trace(*pts, (pts[-1][0], base + 3), (pts[0][0], base + 3))
            remplir(bloc, degrade(0, 28, 0, base, mix(jour, "#FFFFFF", 0.25), jour, ombre))
            with decoupe(bloc):
                for k in range(5):  # strates
                    y = 30.0 + 3.4 * k
                    trait(trace(*[(x, y + 0.9 * math.sin(0.14 * x + k) + alea.uniform(-0.2, 0.2)) for x in range(-3, 106, 4)], ferme=False), rgba(ombre, 110), 0.5)
                for _ in range(nombre(150)):  # ravines
                    x, y, d = alea.uniform(-2, 102), alea.uniform(29, 42), alea.uniform(1.6, 5.0)
                    ligne(x, y, x + alea.uniform(-0.7, 0.7), y + d, rgba(alea.choice((ombre, ombre, "#FFF2DE")), 110), alea.uniform(0.2, 0.5))

    def zigzag_crete(crete, alea):
        """Crête découpée entre les sommets donnés."""
        pts = []
        for (xa, ya), (xb, yb) in zip(crete, crete[1:]):
            for k in range(4):
                pts.append((xa + (xb - xa) * k / 4, ya + (yb - ya) * k / 4 + alea.uniform(-0.5, 0.5)))
        return pts + [crete[-1]]

    def lacs():
        """Lac du haut, barrage de calcaire ruisselant, lac du bas."""
        alea = random.Random(5)
        remplir(trace((-3, 47.2), (104, 46.4), (104, 56), (-3, 56)), degrade(0, 46, 0, 53, "#4EA6E2", "#1E5EC2", "#163E9E"))
        vagues(48, 52, ("#FFFFFF", "#8ED6FF"), alea, 40, 34, 103)
        painter.fillRect(QRectF(-1, 56, 102, 38), degrade(0, 56, 0, 92, "#2E8EE2", "#1656C2", "#123E9E", "#0E2A72"))
        levre = [(32, 53.4), (42, 52.0), (52, 52.8), (64, 51.6), (76, 52.6), (88, 51.4), (104, 52.0)]
        haut = lisser(levre, 6)
        barrage = trace(*haut, (104, 58.6), (92, 60.4, 80, 58.6), (66, 60.8, 54, 58.8), (42, 60.0, 30, 57.6))
        remplir(barrage, degrade(0, 51, 0, 60, "#FFFBEA", "#F2D6AE", "#B28E7E"))
        with decoupe(barrage):
            for _ in range(nombre(90)):
                x = alea.uniform(32, 102)
                ligne(x, 52 + alea.uniform(0, 1.4), x + alea.uniform(-0.3, 0.3), 60, rgba(alea.choice(("#FFFFFF", "#C2EEFF", "#8EDAF6")), 220), alea.uniform(0.2, 0.6))
        for _ in range(nombre(40)):
            ovale(alea.uniform(33, 102), alea.uniform(58.8, 60.2), alea.uniform(0.5, 1.3), 0.4, rgba("#FFFFFF", 200))
        trait(trace(*haut, ferme=False), "#FFFFFF", 0.5)
        vagues(62, 92, ("#FFFFFF", "#6EC2FF", "#0E2E7E"), alea, 260)

    # 1.3 -- La Mosquée bleue --------------------------------------------------

    def dome(x, y, r_, h):
        p = trace((x - 0.86 * r_, y), (x - 1.3 * r_, y - 0.5 * h, x - 0.4 * r_, y - 0.8 * h), (x - 0.1 * r_, y - 0.9 * h, x, y - 1.1 * h), (x + 0.1 * r_, y - 0.9 * h, x + 0.4 * r_, y - 0.8 * h), (x + 1.3 * r_, y - 0.5 * h, x + 0.86 * r_, y))
        remplir(p, degrade(x - r_, 0, x + r_, 0, "#1E6EA2", "#3EC6DE", "#A6F2F6"))
        with decoupe(p):
            for k in range(-3, 4):
                courbe(x + 0.3 * k * r_, y, x + 0.42 * k * r_, y - 0.5 * h, x, y - 1.05 * h, rgba("#FFFFFF", 120), 0.2)
        ligne(x, y - 1.05 * h, x, y - 1.05 * h - 1.8, "#FFD23E", 0.34)
        remplir(rect(x - 0.92 * r_, y - 0.3, 1.84 * r_, 2.4), "#1E3E9E")
        for k in range(6):
            ovale(x - 0.75 * r_ + 0.3 * r_ * k, y + 0.9, 0.36, 0.5, "#FFD27E")

    def mosquee():
        """Grand portail émaillé, deux coupoles et minarets."""
        halo(17, 57.6, 20, 2.0, "#0E2A6E", 140)
        remplir(trace((-3, 57.4), (10, 55.4, 26, 55.8), (36, 56.4, 40, 58.4), (30, 61.4, 12, 61.0), (-3, 62.6)), degrade(0, 55, 0, 62, "#F2DEBE", "#C29E86"))
        dome(8.4, 40.0, 4.6, 8.4)
        dome(25.8, 40.0, 4.6, 8.4)
        remplir(rect(1.6, 42.0, 31.2, 15.4), degrade(0, 42, 0, 57, "#3EB2D6", "#1E72B2"))
        for k in range(6):  # arcades
            x = 4.4 + 2.9 * k + (8.3 if k > 2 else 0)
            remplir(trace((x - 1.1, 56.8), (x - 1.1, 49.0), (x - 1.0, 46.8, x, 45.6), (x + 1.0, 46.8, x + 1.1, 49.0), (x + 1.1, 56.8)), "#FFF2D6")
            remplir(trace((x - 0.8, 56.8), (x - 0.8, 49.2), (x - 0.7, 47.4, x, 46.4), (x + 0.7, 47.4, x + 0.8, 49.2), (x + 0.8, 56.8)), "#1E3A8E")
        for k in range(17):
            remplir(etoile(2.4 + 1.86 * k, 43.4, 0.62, 0.5, 4), "#FFD27E" if k % 2 else "#FFFFFF")
        remplir(rect(11.8, 35.6, 10.6, 21.8), degrade(12, 0, 22, 0, "#1E5EB2", "#3E9EDE"))
        trait(rect(12.4, 36.2, 9.4, 21.2), "#FFE2A2", 0.44)
        for k in range(7):
            for y in (37.4, 39.0):
                ovale(13.6 + 1.17 * k, y, 0.36, 0.36, "#FFFFFF" if (k + int(y)) % 2 else "#FFC62E")
        for q, c in ((1.0, "#FFF2D6"), (0.82, "#8EE2EE"), (0.64, "#163A8E")):
            remplir(trace((17.1 - 3.6 * q, 57.2), (17.1 - 3.6 * q, 48.0), (17.1 - 3.4 * q, 48.0 - 5.0 * q, 17.1, 48.0 - 7.6 * q), (17.1 + 3.4 * q, 48.0 - 5.0 * q, 17.1 + 3.6 * q, 48.0), (17.1 + 3.6 * q, 57.2)), c)
        for x in (1.8, 32.4):  # minarets
            remplir(rect(x - 1.1, 33.0, 2.2, 24.4), degrade(x - 1.1, 0, x + 1.1, 0, "#1E62AE", "#6ED2EA"))
            for k in range(8):
                ligne(x - 1.1, 36 + 2.6 * k, x + 1.1, 34.8 + 2.6 * k, "#FFE6B2", 0.36)
            remplir(rect(x - 1.7, 32.0, 3.4, 1.2), "#FFF2D6")
            remplir(rect(x - 0.8, 29.6, 1.6, 2.4), "#1E3E9E")
            dome(x, 29.9, 1.4, 2.8)

    def colombe(x, y, e, sens=1, c="#FFFFFF"):
        with repere(x, y, e, 0, sens):
            plume(-0.6, -0.4, -128, 5.0, 1.3, "#D2E2F2")
            remplir(trace((-4.6, 0.8), (-2.0, -0.8, 0.4, -1.2), (2.0, -2.0, 3.2, -1.0), (2.6, 1.2, 0, 1.2), (-2.0, 1.2, -4.6, 0.8)), c)
            plume(0.6, -0.5, -64, 5.4, 1.4, c)
            remplir(trace((3.0, -1.2), (4.1, -0.7), (3.0, -0.4)), "#F2A23E")
            ovale(2.3, -1.1, 0.22, 0.24, "#1E1E3E")

    def cerf_volant(x, y, e, angle, c1, c2):
        """Losange de papier, armature et queue."""
        with repere(x, y, e, angle):
            remplir(trace((0, -4.0), (4.0, 0), (0, 4.0), (-4.0, 0)), c1)
            remplir(trace((0, -4.0), (4.0, 0), (0, 0)), c2)
            remplir(trace((0, 4.0), (-4.0, 0), (0, 0)), c2)
            ligne(0, -4.0, 0, 4.0, "#7E5A3E", 0.26)
            courbe(-4.0, 0, 0, -3.4, 4.0, 0, "#7E5A3E", 0.26)
            for k in range(3):
                remplir(trace((-0.4, 4.0 + 1.6 * k), (-1.5, 5.6 + 1.6 * k), (0, 5.0 + 1.6 * k), (1.5, 5.6 + 1.6 * k), (0.4, 4.0 + 1.6 * k)), (c2, c1)[k % 2])

    def envol():
        cerf_volant(76.0, 13.0, 1.5, 24, "#E2304A", "#FFC62E")
        cerf_volant(48.0, 17.6, 0.9, -16, "#2E9E6A", "#FFF2D6")
        cerf_volant(91.0, 21.6, 0.8, 12, "#8E4EB2", "#FF8EB2")
        cerf_volant(33.6, 21.0, 0.6, 8, "#FF8E2E", "#2E6ED2")
        colombe(24.0, 27.4, 0.86)
        colombe(12.4, 28.4, 0.7)
        colombe(39.4, 33.0, 0.76, -1)
        colombe(41.6, 43.8, 0.62, -1)

    # 1.4 -- Le pédalo ---------------------------------------------------------

    def cygne():
        """Coque du pédalo, proue en cou de cygne ; origine à la flottaison."""
        halo(0, 2.6, 34, 3.4, "#061A52", 170)
        coque = trace((-29.6, -19.0), (-26.6, -10.6, -18.0, -9.8), (-6.0, -9.0, 8.0, -9.4), (14.0, -9.8, 17.0, -13.0), (27.6, -15.0, 28.0, -4.0), (26.6, 3.2, 10.0, 3.8), (-14.0, 4.6, -23.6, 1.6), (-32.6, -3.0, -29.6, -19.0))
        remplir(ruban(lisser([(21.6, -7.0), (25.6, -15.0), (21.4, -23.0), (18.0, -30.0), (21.0, -36.6), (25.6, -37.0)], 10), (5.6, 4.6, 3.5, 3.0, 2.8, 2.8)), degrade(16, 0, 28, 0, "#C2D6EE", "#FFFFFF", "#FFFFFF"))
        remplir(coque, degrade(0, -19, 0, 4, "#FFFFFF", "#F6FAFF", "#B2CAEA"))
        for k in range(4):  # aile moulée
            courbe(-24.0 + 1.6 * k, -13.4 + 2.6 * k, -12.0, -5.4 + 2.0 * k, 5.0 - 2.4 * k, -6.4 + 1.8 * k, "#8EB2DE", 0.5)
        courbe(-25.4, 0.0, 0, 2.6, 26.0, -1.4, "#E2304A", 0.9)
        ovale(25.0, -37.0, 3.8, 3.3, radial(24, -38.4, 5.4, "#FFFFFF", "#FFFFFF", "#D2E2F2"))
        remplir(trace((27.6, -38.6), (31.0, -37.8, 35.0, -34.6), (31.0, -34.0, 27.4, -35.0)), degrade(27, -38, 34, -34, "#FFB23E", "#F2702E"))
        courbe(28.4, -36.0, 31.0, -35.8, 34.0, -34.8, "#A2461E", 0.26)
        remplir(trace((26.4, -39.6), (29.6, -39.0, 28.8, -36.6), (27.4, -36.4, 26.2, -37.4)), "#2E2A3E")
        ovale(25.2, -37.6, 0.95, 1.1, "#1E1E32")
        ovale(25.5, -38.0, 0.32, 0.36, "#FFFFFF")
        for k in range(3):
            courbe(24.6 - 0.2 * k, -38.4 + 0.3 * k, 23.6 - 0.2 * k, -39.2 + 0.4 * k, 23.0 - 0.1 * k, -39.0 + 0.7 * k, "#1E1E32", 0.26)

    def lisse(points, l, dx, dy, couleurs, w, graine, n):
        """Longs poils soyeux partant d'une ligne, emportés vers (dx, dy)."""
        alea = random.Random(graine)
        axe = lisser(points, 8)
        lots = {}
        for _ in range(nombre(n)):
            x, y = alea.choice(axe)
            x, y = x + alea.uniform(-0.5, 0.5), y + alea.uniform(-0.5, 0.5)
            k = l * alea.uniform(0.7, 1.15)
            u, v = dx + alea.uniform(-0.16, 0.16), dy + alea.uniform(-0.16, 0.16)
            xb, yb = x + k * u, y + k * v
            xc, yc = x + 0.45 * k * u - 0.16 * k * v, y + 0.45 * k * v + 0.22 * k * abs(u)
            c = alea.choice(couleurs)
            lot = lots.setdefault(c, QPainterPath())
            lot.setFillRule(Qt.FillRule.WindingFill)
            q = w if detail else 1.7 * w
            lot.addPath(trace((x - 0.5 * q, y - 0.3 * q), (xc - 0.7 * q, yc - 0.6 * q, xb, yb), (xc + 0.7 * q, yc + 0.6 * q, x + 0.5 * q, y + 0.3 * q)))
        for c, lot in lots.items():
            remplir(lot, c)

    def levrier(x, y, tons, museau, graine):
        """Lévrier afghan : profil fin, chevelure au vent."""
        sombre, moyen, clair, vif = tons
        with repere(x, y):
            lisse([(-1.0, -10.6), (-2.6, -6.0), (-3.4, 0.0)], 15.0, -0.93, 0.2, (sombre, moyen), 0.9, graine, 60)
            remplir(trace((-5.6, 8.0), (-6.0, -2.0, -2.4, -7.0), (3.4, -7.4), (6.4, -1.0, 6.6, 8.0)), degrade(-5, 0, 6, 0, sombre, moyen, clair))
            lisse([(-3.0, -3.0), (0.0, 0.0), (4.0, 0.0), (5.4, 3.0)], 7.6, -0.2, 0.95, (moyen, clair, vif), 0.8, graine + 1, 60)
            # Tête
            remplir(trace((-3.8, -9.0), (-3.4, -14.6, 1.2, -14.4), (4.0, -14.0, 5.4, -11.6), (9.0, -10.4, 12.4, -8.4), (13.6, -7.2, 12.6, -6.2), (9.0, -5.6, 5.0, -5.8), (0.0, -3.4, -3.8, -9.0)), degrade(-3, 0, 13, 0, moyen, clair, museau))
            ovale(12.8, -7.8, 1.2, 1.0, "#1E1620")
            ovale(12.5, -8.1, 0.4, 0.26, "#8E8E9E")
            courbe(12.2, -6.3, 9.0, -4.9, 6.0, -7.0, "#3E2226", 0.42)
            remplir(trace((8.6, -5.7), (9.8, -3.0, 11.0, -5.9)), "#FF7E8E")
            ovale(4.4, -10.7, 1.5, 1.55, "#FFFFFF")
            ovale(4.9, -10.6, 0.85, 1.0, "#2E1A16")
            ovale(5.2, -11.0, 0.28, 0.3, "#FFFFFF")
            courbe(2.8, -12.0, 4.4, -13.0, 6.0, -11.8, sombre, 0.5)
            # Chevelure : raie au milieu, longues oreilles soyeuses
            lisse([(1.8, -14.2), (-1.0, -14.2), (-3.0, -11.6), (-3.6, -8.0)], 17.0, -0.95, 0.24, (sombre, moyen, clair, vif), 0.95, graine + 2, 90)
            lisse([(0.4, -13.6), (-0.8, -11.0), (-1.4, -8.6)], 12.0, -0.8, 0.6, (moyen, clair, vif), 0.95, graine + 3, 46)

    def equipage():
        levrier(0.8, -17.0, ("#C28E4E", "#E6BC7A", "#FFE2AE", "#FFF6DE"), "#8E6A5A", 31)
        # Pakol, le béret de laine roulée
        with repere(1.6, -31.4, 1.0, -10):
            remplir(trace((-5.6, 0.0), (-6.4, -2.6, -4.0, -3.0), (0, -3.6, 4.0, -3.0), (6.4, -2.6, 5.6, 0.0)), degrade(0, -3.4, 0, 0, "#E2C29E", "#B28E6A"))
            for k, c in enumerate(("#7E5A42", "#A2785A", "#C29A76")):
                trait(trace((-6.0, 0.9 - 0.9 * k), (0, 2.6 - 0.9 * k, 6.0, 0.9 - 0.9 * k), ferme=False), c, 1.5)
        membre([(4.4, -13.6), (7.0, -10.8), (11.6, -13.8)], (1.7, 1.4, 1.2), "#FFE2AE")
        levrier(-16.6, -16.0, ("#5E3626", "#8E5636", "#C2824E", "#E2AE72"), "#3E2A2A", 11)

    def pattes():
        """Pattes et volant, rebord de la coque, ruban du cerf-volant."""
        ligne(13.0, -10.0, 13.4, -14.0, "#5E6E8E", 0.8)
        trait(trace((10.4, -14.4), (13.6, -16.2, 16.4, -14.0), (13.6, -12.8, 10.4, -14.4)), "#E2304A", 0.8)
        remplir(rect(-22.0, -10.0, 40.0, 1.6), degrade(0, -10, 0, -8.4, "#FFFFFF", "#B2CAEA"))
        for x in (-16.4, -11.8):
            membre([(x, -12.6), (x + 0.6, -10.0), (x + 0.8, -7.4)], (1.8, 1.5, 1.3), "#B27A4A")
            for k in (-1, 1):
                ligne(x + 0.8 + 0.45 * k, -7.4, x + 0.8 + 0.45 * k, -6.4, "#6E4230", 0.24)
        trait(trace((17.0, -26.4), (19.4, -25.2, 21.6, -26.4), ferme=False), "#E2304A", 1.0)
        for a in (24, 76):
            plume(21.4, -26.4, a, 4.2, 1.2, "#E2304A")

    def remous():
        for l in (30, 36):
            trait(trace((-l, 2.0), (-0.6 * l, 6.4, 0.6 * l, 6.0, l, 1.0), ferme=False), rgba("#FFFFFF", 190), 0.5)
        alea = random.Random(6)
        for _ in range(nombre(34)):
            a = alea.uniform(0, 1)
            ovale(-26 - 9 * a, 2.4 - alea.uniform(0, 9) * (1 - a), alea.uniform(0.3, 0.8), alea.uniform(0.3, 0.7), alea.choice(("#FFFFFF", "#8EDAFF")))

    def grenades():
        """Grenades entières et ouverte, sur la rive."""
        remplir(trace((-3, 86.0), (8, 83.6, 20, 87.4), (28, 89.4, 34, 94), (-3, 94)), degrade(0, 84, 0, 93, "#FFF2D6", "#D2A67E"))
        courbe(-3, 85.6, 12, 82.8, 34, 93, rgba("#FFFFFF", 200), 0.6)
        for x, y, q in ((5.0, 87.6, 4.4), (12.6, 89.6, 3.6)):
            ovale(x, y, q, 0.94 * q, radial(x + 0.3 * q, y - 0.5 * q, 1.7 * q, "#FF9E7E", "#E2404E", "#A21E3E"))
            remplir(trace((x - 0.3 * q, y - 0.8 * q), (x - 0.5 * q, y - 1.4 * q), (x - 0.12 * q, y - 1.14 * q), (x, y - 1.5 * q), (x + 0.16 * q, y - 1.14 * q), (x + 0.5 * q, y - 1.36 * q), (x + 0.3 * q, y - 0.8 * q)), "#C22E46")
            ovale(x + 0.4 * q, y - 0.4 * q, 0.16 * q, 0.26 * q, rgba("#FFFFFF", 170))
        with repere(20.4, 89.4, 1.0, 12):
            ovale(0, 0, 3.4, 3.2, "#C22E46")
            ovale(0, 0, 2.9, 2.7, "#FFF2CE")
            alea = random.Random(9)
            for k in range(26):
                a, d = 2.4 * k, 0.5 * k**0.5
                ovale(0.96 * d * math.cos(a), 0.88 * d * math.sin(a), 0.42, 0.36, alea.choice(("#E21E46", "#FF5E72", "#B21236")))
        for x, y, a in ((9.0, 84.0, -30), (1.6, 83.6, -140), (15.6, 87.0, -60)):
            feuille(x, y, a, 5.0, 0.9, "#3E9E4E", "#C2F29E")

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#8E1E2E"))
        for k in range(9):
            x = 12.6 * k
            for q, c in ((3.0, "#1E1E4E"), (2.5, "#FFF0D2"), (2.1, "#C2323E"), (1.2, "#1E2E6E"), (0.6, "#FFD27E")):
                remplir(trace((x - 1.5 * q, 96.7 - 0.5 * q), (x - 0.8 * q, 96.7 - q), (x + 0.8 * q, 96.7 - q), (x + 1.5 * q, 96.7 - 0.5 * q), (x + 1.5 * q, 96.7 + 0.5 * q), (x + 0.8 * q, 96.7 + q), (x - 0.8 * q, 96.7 + q), (x - 1.5 * q, 96.7 + 0.5 * q)), c)
            for s in (-1, 1):
                remplir(trace((x + 2.9 * s, 96.7), (x + 2.2 * s, 95.9), (x + 1.7 * s, 96.7), (x + 2.2 * s, 97.5)), "#FFF0D2")
            u = x + 6.3
            for q, c in ((2.4, "#FFF0D2"), (1.8, "#1E2E6E"), (0.9, "#E2524E")):
                remplir(trace((u, 96.7 - q), (u + 0.62 * q, 96.7), (u, 96.7 + q), (u - 0.62 * q, 96.7)), c)
        for y in (92.9, 99.9):
            ligne(-1, y, 101, y, "#FFD27E", 0.7)

    def drapeau():
        h = 12.4
        l = 1.5 * h
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#000000", "#D32011", "#007A36")):
                remplir(rect(k * l / 3, 0, l / 3 + 0.02, h), c)
            with repere(l / 2, h / 2 + 0.2):
                for s in (-1, 1):  # gerbes
                    trait(trace((1.0 * s, 3.9), (4.4 * s, 2.6, 4.0 * s, -1.4), (3.7 * s, -2.8, 2.6 * s, -3.6), ferme=False), "#FFFFFF", 0.62)
                    for k in range(6):
                        a = math.radians(66 - 24 * k)
                        ovale(3.9 * s * math.cos(a), 0.3 + 3.9 * math.sin(a), 0.5, 0.34, "#FFFFFF")
                    ligne(1.75 * s, 1.9, 1.75 * s, -1.6, "#FFFFFF", 0.4)
                    ovale(1.75 * s, -1.9, 0.32, 0.42, "#FFFFFF")
                remplir(trace((-1.4, 1.9), (-1.4, -0.6), (-1.3, -2.4, 0, -3.0), (1.3, -2.4, 1.4, -0.6), (1.4, 1.9)), "#FFFFFF")
                remplir(trace((-0.7, 1.9), (-0.7, 0.2), (0, -1.0, 0.7, 0.2), (0.7, 1.9)), "#D32011")
                ligne(-2.0, 2.3, 2.0, 2.3, "#FFFFFF", 0.4)
                courbe(-2.4, 3.9, 0, 5.0, 2.4, 3.9, "#FFFFFF", 0.6)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        falaises()
        lacs()
        mosquee()
        envol()
        courbe(74.0, 55.0, 70.0, 36.0, 76.4, 14.0, "#FFFFFF", 0.26)
        with repere(57.0, 82.8, 1.04):
            equipage()
            cygne()
            pattes()
            remous()
        grenades()
        assombrir_bords("#0E1E4E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
