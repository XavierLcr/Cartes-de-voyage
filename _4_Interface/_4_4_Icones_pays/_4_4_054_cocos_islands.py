################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.054 – Îles Cocos (Keeling)                                               #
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


def draw_cocos_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aux îles Cocos, le parcours de golf traverse la piste de l'aéroport international : c'est,
    d'après le club, sans doute le seul au monde. La golfeuse prend donc tout son temps, pendant
    que l'avion attend son tour et que le commandant regarde sa montre ; un second appareil tourne
    en rond dans le ciel. Au bord du trou, un râle tiklin, oiseau de l'atoll, surveille la balle.
    Autour, les cocotiers, le lagon et un jukong, le voilier des Malais des Cocos. Frise en « pucuk
    rebung », les pousses de bambou des tissus malais ; drapeau des îles Cocos et drapeau de
    l'Australie.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (90.0, 8.0)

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

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            painter.strokePath(
                trace((x1, y1), (x2, y2), ferme=False),
                QPen(
                    QColor(couleur),
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.FlatCap,
                ),
            )

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.addPath(trace((l / 2, h / 2), a, b))
        with decoupe(triangles):
            for y1, y2 in ((0, h), (h, 0)):
                barre(0, y1, l, y2, rouge, h * 0.133)
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- L'atoll -----------------------------------------------------------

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
            QRectF(0, 0, 100, 44),
            degrade(0, 0, 0, 42, "#0E8EC2", "#4EC6DE", "#C2F2E2", "#F2FAD2"),
        )
        halo(*SOLEIL, 60, 44, "#FFFBD2", 170)
        alea = random.Random(8)
        nuage(14.0, 34.0, 15.0, 6.0, "#FFFFFF", "#FFFAEA", "#A2DAE2", alea, 22)
        nuage(86.0, 36.0, 13.0, 5.4, "#FFFFFF", "#FFFAEA", "#A2DAE2", alea, 20)

    def avion_en_attente():
        """Il tourne en rond en attendant que la partie finisse."""
        for k in range(26):
            a = 2 * math.pi * k / 26
            if not 5.4 < a < 6.28:
                ovale(
                    83.0 + 9.4 * math.cos(a),
                    17.0 + 4.6 * math.sin(a),
                    0.36,
                    0.36,
                    rgba("#FFFFFF", 230),
                )
        with repere(89.4, 13.6, 0.7, -158):
            remplir(
                trace((-5.6, 0), (-8.0, -3.4), (-6.4, -3.4), (-3.4, -0.4)), "#F28A2E"
            )
            remplir(trace((0.6, 0), (-2.6, 6.4), (-0.6, 6.4), (3.6, 0.2)), "#D2E2EE")
            remplir(trace((0.6, 0), (-2.6, -6.4), (-0.6, -6.4), (3.6, -0.2)), "#B2CADE")
            remplir(
                trace(
                    (-6.6, -0.6),
                    (0, -1.9, 6.0, -1.2),
                    (8.0, -0.6, 8.0, 0.2),
                    (6.0, 1.6, 0, 1.4),
                    (-6.6, 0.6, -6.6, -0.6),
                ),
                "#FFFFFF",
            )

    def jukong(x, y, e):
        """Petit voilier malais à proue relevée."""
        ovale(x, y + 0.6 * e, 6.0 * e, 0.6 * e, rgba("#0E7E92", 120))
        with repere(x, y, e, -5):
            ligne(0, -0.6, 0.6, -11.4, "#6E4A3A", 0.4)
            remplir(trace((0.4, -11.0), (4.4, -6.0, 6.6, -1.6), (0.4, -1.4)), "#FFFFFF")
            remplir(trace((0.4, -11.0), (2.0, -9.0, 3.4, -7.0), (0.4, -7.4)), "#F2466E")
            remplir(
                trace((-0.2, -9.4), (-0.4, -4.0, -4.4, -1.4), (-0.2, -1.4)), "#FFE27E"
            )
            remplir(
                trace(
                    (-6.6, -1.8),
                    (-3.0, -0.8, 5.6, -1.4),
                    (4.4, 1.0, 2.0, 1.0),
                    (-3.4, 1.0),
                    (-5.4, 0.8, -6.6, -1.8),
                ),
                degrade(0, -1.6, 0, 1, "#F2A23E", "#C25E2E"),
            )

    def ile():
        painter.fillRect(
            QRectF(0, 40, 100, 20),
            degrade(0, 40, 0, 54, "#1E8EB2", "#2ECACA", "#A2F2DA"),
        )
        vagues(41, 52, ("#FFFFFF", "#8EF2E2", "#0E8EAE"), random.Random(2), 220)
        ligne(-1, 42.4, 30, 42.0, rgba("#FFFFFF", 230), 0.6)
        ligne(76, 42.0, 101, 42.4, rgba("#FFFFFF", 230), 0.6)
        jukong(9.6, 47.6, 0.86)
        # Plages et pelouse de chaque côté de la piste
        remplir(
            trace(
                (-2, 53.6),
                (18, 51.0, 36, 45.0),
                (50, 41.2),
                (72, 41.2),
                (84, 45.0, 102, 50.6),
                (102, 95),
                (-2, 95),
            ),
            "#FFF2CE",
        )
        remplir(
            trace(
                (-2, 56.4),
                (18, 53.0, 38, 46.0),
                (51, 41.6),
                (71, 41.6),
                (82, 46.0, 102, 53.0),
                (102, 95),
                (-2, 95),
            ),
            degrade(0, 42, 0, 93, "#7ECA62", "#4EB25A", "#2E8E52"),
        )
        alea = random.Random(5)
        for x, y, hx, hy, e in (
            (26.0, 52.6, 28.6, 33.0, 1.2),
            (18.0, 56.0, 15.0, 31.6, 1.5),
            (34.4, 48.8, 33.0, 36.4, 0.9),
            (91.0, 53.0, 94.0, 32.0, 1.4),
            (84.0, 49.0, 82.4, 35.0, 1.0),
        ):
            palmier(
                x,
                y,
                hx,
                hy,
                e,
                int(x),
                ("#0E6E4E", "#2E9E52", "#8ED25E"),
                ("#7E5A4A", "#D2A27E"),
                "#D2F28E",
                "#9E6A3E",
            )
            feuillu(x + 1.0, y, 2.6, 1.1, "#1E7E4E", "#4EB25A", "#A2DE6E", alea, 0.7)

    def piste():
        """Vue de face, dans l'axe."""
        remplir(
            trace((57.6, 41.4), (64.4, 41.4), (116, 95), (4, 95)),
            degrade(0, 41, 0, 93, "#A2A6B6", "#767A92", "#565A76"),
        )
        for s in (-1, 1):
            remplir(
                trace(
                    (61 + 3.0 * s, 41.4),
                    (61 + 3.3 * s, 41.4),
                    (61 + 53.6 * s, 95),
                    (61 + 51.0 * s, 95),
                ),
                "#FFFFFF",
            )
        alea = random.Random(9)
        for _ in range(nombre(90)):
            y = alea.uniform(60, 92)
            x = 61 + alea.uniform(-0.94, 0.94) * (y - 38)
            ovale(
                x,
                y,
                0.03 * (y - 40),
                0.2,
                rgba(alea.choice(("#FFFFFF", "#2E3252")), 60),
            )
        # Ligne centrale et peigne de seuil
        for y1, y2 in ((78.6, 83.6), (87.0, 95.0)):
            a, b = 0.034 * (y1 - 38), 0.034 * (y2 - 38)
            remplir(
                trace((61 - a, y1), (61 + a, y1), (61 + b, y2), (61 - b, y2)), "#FFFFFF"
            )

    # 1.3 -- L'avion -----------------------------------------------------------

    def pilote(x, y, grogne):
        """Buste derrière le pare-brise."""
        ovale(x, y + 0.8, 1.9, 2.1, "#E2A67E")
        remplir(
            trace(
                (x - 2.4, y + 4.4),
                (x - 1.8, y + 2.4),
                (x + 1.8, y + 2.4),
                (x + 2.4, y + 4.4),
            ),
            "#FFFFFF",
        )
        remplir(
            trace(
                (x - 2.3, y - 0.4),
                (x - 2.4, y - 2.4, x, y - 2.5),
                (x + 2.4, y - 2.4, x + 2.3, y - 0.4),
            ),
            "#1E2A5E",
        )
        ligne(x - 2.0, y - 0.3, x + 2.0, y - 0.3, "#FFC23E", 0.44)
        for s in (-1, 1):
            ovale(x + 0.75 * s, y + 0.7, 0.42, 0.46, "#1E1A2E")
            if grogne:
                ligne(x + 0.2 * s, y + 0.3, x + 1.4 * s, y - 0.1, "#3E2622", 0.36)
        if grogne:
            courbe(x - 0.8, y + 2.2, x, y + 1.6, x + 0.8, y + 2.2, "#7E2E2E", 0.36)
        else:
            ovale(x, y + 2.0, 0.6, 0.6, "#7E2E2E")

    def avion():
        """Avion de ligne de face, coincé derrière la golfeuse."""
        ovale(61.0, 77.0, 34, 2.6, rgba("#1E2246", 120))
        # Dérive et plans arrière
        for s in (-1, 1):
            remplir(
                trace(
                    (61, 41.0), (61 + 15.0 * s, 37.4), (61 + 15.0 * s, 38.4), (61, 45.0)
                ),
                degrade(61, 0, 61 + 15 * s, 0, "#8EA2BE", "#D2DEEE"),
            )
        remplir(
            trace((60.0, 42.0), (60.5, 19.0), (61.6, 19.0), (62.0, 42.0)),
            degrade(59.6, 0, 62.4, 0, "#FFC23E", "#F28A2E"),
        )
        # Ailes et réacteurs
        for s in (-1, 1):
            remplir(
                trace(
                    (61 + 9 * s, 56.0),
                    (61 + 45.0 * s, 48.6),
                    (61 + 45.6 * s, 49.6),
                    (61 + 9 * s, 62.4),
                ),
                degrade(0, 48, 0, 62, "#FFFFFF", "#C2D2E6", "#7E92B6"),
            )
            x = 61 + 23.4 * s
            remplir(rect(x - 0.7, 54.0, 1.4, 4.0), "#A2B2CE")
            ovale(
                x,
                61.0,
                5.6,
                5.6,
                degrade(0, 55, 0, 67, "#FFC23E", "#F28A2E", "#C25E1E"),
            )
            ovale(x, 61.0, 4.5, 4.5, "#2E3258")
            for k in range(12):
                a = math.radians(30 * k)
                ligne(
                    x + math.cos(a),
                    61 + math.sin(a),
                    x + 4.0 * math.cos(a + 0.2),
                    61 + 4.0 * math.sin(a + 0.2),
                    "#7E8EB2",
                    0.5,
                )
            ovale(x, 61.0, 1.3, 1.3, "#E2EAF6")
        # Trains d'atterrissage
        for x, w in ((51.0, 2.2), (71.0, 2.2), (61.0, 1.5)):
            ligne(x, 62.0, x, 74.0, "#8E9ABA", 1.4)
            for s in (-1, 1):
                remplir(
                    rect(x + 0.9 * w * s - 0.44 * w, 72.6, 0.88 * w, 4.6), "#262A46"
                )
        # Fuselage
        ovale(
            61.0,
            54.4,
            14.0,
            14.4,
            radial(56.6, 47.0, 26, "#FFFFFF", "#EEF4FC", "#A2B6D2"),
        )
        rond = QPainterPath()
        rond.addEllipse(QPointF(61.0, 54.4), 14.0, 14.4)
        with decoupe(rond):
            remplir(
                trace((45, 61.4), (61, 66.6, 77, 61.4), (77, 72), (45, 72)), "#F28A2E"
            )
            remplir(
                trace(
                    (45, 60.0), (61, 65.2, 77, 60.0), (77, 61.0), (61, 66.2, 45, 61.0)
                ),
                "#FFC23E",
            )
        ovale(
            61.0, 58.0, 5.6, 5.2, radial(59.4, 55.6, 9, "#FFFFFF", "#E2EAF4", "#B2C2DA")
        )
        # Pare-brise et pilotes
        for s in (-1, 1):
            vitre = trace(
                (61 + 0.7 * s, 45.0),
                (61 + 8.6 * s, 45.8),
                (61 + 9.6 * s, 51.0),
                (61 + 0.7 * s, 51.8),
            )
            remplir(vitre, degrade(0, 45, 0, 52, "#5EAECE", "#A2E2EE"))
            with decoupe(vitre):
                pilote(61 + 4.6 * s, 47.6, s < 0)
            remplir(
                trace(
                    (61 + 9.4 * s, 46.0),
                    (61 + 12.0 * s, 47.4),
                    (61 + 12.6 * s, 51.0),
                    (61 + 10.4 * s, 51.0),
                ),
                "#5EAECE",
            )
            trait(vitre, "#3E4A72", 0.5)
        # Le commandant sort le bras et montre sa montre
        membre([(50.4, 49.4), (45.0, 51.6), (43.4, 46.0)], (1.7, 1.6, 1.3), "#FFFFFF")
        for d in (0.0, 1.1):
            ligne(43.0, 48.6 + d, 45.4, 48.2 + d, "#1E2A5E", 0.5)
        ovale(43.2, 44.0, 1.9, 1.8, "#E2A67E")
        for d in range(4):
            membre(
                [(42.0 + 0.8 * d, 43.4), (41.0 + 1.35 * d, 40.6 - 0.5 * (d in (1, 2)))],
                (0.55, 0.5),
                "#E2A67E",
            )
        membre([(44.4, 44.4), (46.2, 43.2)], (0.6, 0.5), "#E2A67E")
        ovale(43.6, 46.6, 1.9, 1.9, "#FFC23E")
        ovale(43.6, 46.6, 1.35, 1.35, "#FFFFFF")
        ligne(43.6, 46.6, 43.6, 45.6, "#1E2A5E", 0.36)
        ligne(43.6, 46.6, 44.4, 46.9, "#1E2A5E", 0.36)

    # 1.4 -- La partie de golf -------------------------------------------------

    def golfeuse():
        """De face, langue tirée, tout à son coup."""
        peau, ombre = "#D28E62", "#A8643E"
        ovale(33.0, 90.6, 14, 1.8, rgba("#1E2246", 150))
        # Jambes et chaussures
        for s in (-1, 1):
            membre(
                [(32 + 3.4 * s, 72.0), (32 + 5.4 * s, 80.6), (32 + 6.4 * s, 87.6)],
                (2.8, 2.3, 1.6),
                degrade(24, 0, 41, 0, peau, "#E2A67E", ombre),
            )
            remplir(rect(32 + 6.4 * s - 1.9, 85.0, 3.8, 2.6), "#FFFFFF")
            remplir(
                trace(
                    (32 + 4.6 * s, 88.0),
                    (32 + 6.0 * s, 86.4, 32 + 8.0 * s, 87.4),
                    (32 + 11.4 * s, 88.8, 32 + 10.8 * s, 90.8),
                    (32 + 4.6 * s, 90.8),
                ),
                "#F2466E",
            )
            remplir(rect(min(32 + 4.6 * s, 32 + 10.8 * s), 90.2, 6.2, 0.8), "#FFFFFF")
        # Bermuda
        remplir(
            trace(
                (25.4, 66.0),
                (38.6, 66.0),
                (40.8, 77.0),
                (33.6, 78.0),
                (32.0, 71.4),
                (30.4, 78.0),
                (23.2, 77.0),
            ),
            degrade(23, 0, 41, 0, "#FFF6E2", "#FFFFFF", "#D2C6BE"),
        )
        # Queue de cheval
        membre([(37.0, 43.4), (42.6, 44.6), (42.0, 52.0)], (1.8, 2.3, 0.7), "#4E2E2A")
        # Chemise à fleurs
        chemise = trace(
            (25.0, 55.6),
            (28.0, 53.0, 32.0, 53.0),
            (36.0, 53.0, 39.0, 55.6),
            (39.6, 62.0, 39.0, 68.6),
            (32.0, 70.4, 25.0, 68.6),
            (24.4, 62.0, 25.0, 55.6),
        )
        remplir(chemise, degrade(24, 0, 40, 0, "#2EB2C2", "#4ED2D2", "#1E8EA6"))
        with decoupe(chemise):
            for x, y, c in (
                (27.6, 58.0, "#FFE25E"),
                (36.4, 57.6, "#FF7EA2"),
                (37.6, 65.0, "#FFE25E"),
                (26.6, 65.6, "#FF7EA2"),
            ):
                corolle(x, y, 2.1, 5, 12, c, "#FFFFFF", 0.6)
        # Cou et tête penchée vers la balle
        membre([(32.0, 53.6), (32.6, 50.0)], (2.1, 2.0), ombre)
        remplir(trace((29.4, 53.4), (32.0, 56.6), (34.8, 53.4)), peau)
        with repere(33.2, 45.6, 1.12, 9):
            remplir(
                trace(
                    (-6.4, 0.6),
                    (-7.0, -6.8, 0, -7.2),
                    (7.0, -6.8, 6.4, 0.6),
                    (5.0, 3.4, 4.6, 3.6),
                    (-4.6, 3.6),
                ),
                "#4E2E2A",
            )
            for s in (-1, 1):
                ovale(5.6 * s, 0.8, 1.1, 1.4, ombre)
            remplir(
                trace(
                    (-5.4, -1.6),
                    (-5.6, -5.4, 0, -5.4),
                    (5.6, -5.4, 5.4, -1.6),
                    (5.6, 5.6, 0, 6.4),
                    (-5.6, 5.6, -5.4, -1.6),
                ),
                radial(-1, 0, 9, "#EEB28A", peau),
            )
            for s in (-1, 1):
                ovale(2.3 * s + 0.2, 0.6, 1.6, 1.5, "#FFFFFF")
                ovale(2.3 * s + 0.6, 1.2, 0.85, 0.9, "#2E1A1E")
                courbe(
                    2.3 * s - 1.4,
                    0.0,
                    2.3 * s + 0.2,
                    -1.6,
                    2.3 * s + 1.8,
                    0.0,
                    "#4E2E2A",
                    0.5,
                )
                trait(
                    trace((1.0 * s, -2.4), (2.6 * s, -3.0, 4.2 * s, -1.8), ferme=False),
                    "#4E2E2A",
                    0.6,
                )
                ovale(3.8 * s, 2.8, 1.0, 0.7, rgba("#F25E5E", 120))
            courbe(0.1, 1.4, 0.8, 2.4, 0, 2.6, ombre, 0.44)
            courbe(-1.8, 3.8, 0, 4.8, 2.0, 3.6, "#8E2E3E", 0.5)
            remplir(
                trace(
                    (0.6, 4.2), (2.0, 3.6), (2.6, 5.4, 1.8, 5.7), (0.9, 5.7, 0.6, 4.2)
                ),
                "#F2627E",
            )
            # Visière
            remplir(
                trace(
                    (-6.0, -2.4),
                    (0, -4.0, 6.0, -2.4),
                    (6.2, -5.2),
                    (0, -7.0, -6.2, -5.2),
                ),
                "#FFFFFF",
            )
            remplir(
                trace((-6.6, -2.0), (0, -6.0, 6.8, -2.0), (0, -3.2, -6.6, -2.0)),
                degrade(0, -5, 0, -2, "#FFC23E", "#F28A2E"),
            )
        # Bras en V, mains sur le club
        ligne(33.6, 66.0, 41.6, 89.0, "#5E6282", 1.1)
        ligne(33.4, 66.0, 41.4, 89.0, "#FFFFFF", 0.5)
        ligne(33.0, 64.4, 34.6, 69.0, "#2A2A42", 1.5)
        remplir(
            trace((40.4, 87.6), (42.6, 87.6), (43.2, 90.4), (39.0, 90.4), (38.6, 89.0)),
            degrade(39, 0, 43, 0, "#FFFFFF", "#A2AECA", "#6E7A9E"),
        )
        for s in (-1, 1):
            membre(
                [(32 + 5.6 * s, 57.0), (32.4 + 5.2 * s, 62.4), (33.6 + 0.9 * s, 66.2)],
                (2.1, 1.6, 1.2),
                degrade(25, 0, 40, 0, peau, "#E2A67E", ombre),
            )
            membre(
                [(32 + 5.0 * s, 56.0), (32 + 6.2 * s, 60.0)],
                (2.3, 2.2),
                "#46CCCE" if s < 0 else "#2298AE",
            )
        ovale(33.6, 66.4, 1.9, 1.6, "#FFFFFF")
        ovale(34.0, 68.0, 1.8, 1.5, "#F2F2FA")
        # Balle sur son tee
        ovale(46.6, 90.6, 1.7, 0.4, rgba("#1E2246", 150))
        ovale(
            46.6,
            88.8,
            1.75,
            1.75,
            radial(46.0, 88.2, 2.6, "#FFFFFF", "#FFFFFF", "#C2CADA"),
        )
        for x, y in ((46.2, 88.4), (47.2, 88.6), (46.6, 89.4)):
            ovale(x, y, 0.24, 0.24, "#A2AECA")

    def trou():
        """Le trou, son drapeau et le râle qui surveille."""
        remplir(
            trace(
                (71.0, 95), (73.0, 85.6, 86.0, 84.6), (98.0, 84.0, 103, 86.0), (103, 95)
            ),
            degrade(0, 84, 0, 93, "#A2E26E", "#5EC25E"),
        )
        ovale(80.0, 88.6, 3.6, 1.1, "#1E3E3E")
        ovale(80.0, 88.9, 3.0, 0.7, "#0E1E22")
        ligne(80.0, 88.8, 80.0, 66.0, "#5E4A4E", 1.0)
        ligne(79.8, 88.8, 79.8, 66.0, "#FFFFFF", 0.5)
        remplir(
            trace((80.3, 66.0), (85.0, 65.0, 90.4, 68.4), (85.6, 69.6, 80.3, 72.0)),
            degrade(80, 0, 91, 0, "#F2465E", "#D21E42"),
        )

    def rale():
        """Râle tiklin : sourcil blanc, bande rousse, ventre rayé."""
        with repere(90.4, 91.6, 1.0):
            ovale(0, 0, 6.0, 0.9, rgba("#1E4E3E", 140))
            for x, k in ((-1.4, -0.6), (1.8, 1.0)):
                membre(
                    [(x, -6.0), (x + k, -3.0), (x - 0.2, -0.4)],
                    (0.7, 0.55, 0.5),
                    "#C28E72",
                )
                for d in (-2.4, -1.2, 0.8):
                    ligne(x - 0.2, -0.4, x + d, 0.2, "#C28E72", 0.5)
            for a in (-24, -10, 4):
                plume(4.4, -9.4, a, 5.0, 1.0, "#7E5E3E", "#D2AE7E")
            corps = trace(
                (-6.0, -10.0),
                (-5.0, -14.0, 1.0, -13.0),
                (6.6, -11.4, 6.6, -8.6),
                (4.0, -4.4, -0.6, -4.6),
                (-6.0, -5.4, -6.0, -10.0),
            )
            remplir(corps, degrade(0, -14, 0, -4, "#A27E4E", "#7E5E3E"))
            with decoupe(corps):
                remplir(
                    trace((-7, -9.0), (-2, -6.6, 6.6, -7.6), (6, -3), (-7, -3)),
                    "#FFFFFF",
                )
                for k in range(7):
                    courbe(
                        -6.4 + 1.8 * k,
                        -9.4,
                        -5.8 + 1.8 * k,
                        -6.4,
                        -6.6 + 1.8 * k,
                        -3.6,
                        "#2A2636",
                        0.6,
                    )
                for k in range(6):
                    ovale(-1.0 + 1.3 * k, -11.0 + 0.5 * (k % 2), 0.34, 0.24, "#FFF2D2")
            membre(
                [(-4.0, -10.4), (-6.0, -13.6), (-6.6, -16.4)],
                (2.3, 1.7, 1.7),
                "#A2A6B2",
            )
            ovale(-6.8, -17.4, 2.6, 2.4, "#B25E32")
            remplir(
                trace(
                    (-9.2, -18.2),
                    (-7.0, -20.4, -4.4, -18.6),
                    (-6.4, -19.0, -9.2, -18.2),
                ),
                "#7E5E3E",
            )
            trait(
                trace((-9.0, -18.4), (-7.0, -19.8, -4.6, -18.2), ferme=False),
                "#FFFFFF",
                0.7,
            )
            ovale(-7.6, -17.4, 1.15, 1.15, "#FFFFFF")
            ovale(-7.8, -17.0, 0.65, 0.7, "#1E1218")
            remplir(
                trace((-9.0, -17.4), (-13.0, -15.0), (-8.8, -15.8)),
                degrade(-13, 0, -9, 0, "#5E3A32", "#E27E6E"),
            )

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """« Pucuk rebung » : pousses de bambou des tissus malais, fil d'or."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#6E1236"))
        or_ = "#FFD25E"
        pas = 100 / 14
        for k in range(-1, 15):
            x = pas * (k + 0.5)
            for l, c in ((1.0, or_), (0.76, "#6E1236"), (0.54, or_), (0.26, "#6E1236")):
                remplir(
                    trace(
                        (x - 0.5 * pas * l, 99.4),
                        (x - 0.24 * pas * l, 99.4 - 3.0 * l, x, 99.4 - 5.6 * l),
                        (x + 0.24 * pas * l, 99.4 - 3.0 * l, x + 0.5 * pas * l, 99.4),
                    ),
                    c,
                )
            xc = pas * k
            remplir(
                trace((xc - 0.9, 95.0), (xc, 94.0), (xc + 0.9, 95.0), (xc, 96.6)), or_
            )
        ligne(-1, 99.8, 101, 99.8, or_, 0.6)
        ligne(-1, 92.9, 101, 92.9, or_, 0.8)

    def cocos(l, h):
        """Vert ; palmier sur disque d'or, croissant et Croix du Sud."""
        jaune = "#FFE000"
        remplir(rect(0, 0, l, h), "#008000")
        ovale(0.17 * l, 0.29 * h, 0.216 * h, 0.216 * h, jaune)
        with repere(0.17 * l, 0.29 * h, h):
            ligne(0.01, 0.17, 0.0, -0.04, "#802000", 0.035)
            for a in (-170, -140, -100, -60, -20, 15, 160):
                plume(0, -0.04, a, 0.14, 0.03, "#006000")
        ovale(0.435 * l, 0.5 * h, 0.205 * h, 0.205 * h, jaune)
        ovale(0.468 * l, 0.5 * h, 0.166 * h, 0.166 * h, "#008000")
        for x, y in ((0.748, 0.16), (0.861, 0.368), (0.626, 0.439), (0.748, 0.832)):
            remplir(etoile(x * l, y * h, h / 14, 4 / 9, 7), jaune)
        remplir(etoile(0.8 * l, 0.535 * h, h / 24), jaune)

    def australie(l, h):
        """Drapeau australien."""
        remplir(rect(0, 0, l, h), "#012169")
        union_jack(l / 2, h / 2, "#012169", "#E4002B")
        remplir(etoile(l / 4, 0.75 * h, 0.15 * h, 4 / 9, 7), "#FFFFFF")
        for x, y in (
            (3 / 4, 5 / 6),
            (5 / 8, 7 / 16),
            (3 / 4, 1 / 6),
            (31 / 36, 89 / 240),
        ):
            remplir(etoile(x * l, y * h, h / 14, 4 / 9, 7), "#FFFFFF")
        remplir(etoile(0.8 * l, 13 / 24 * h, h / 24), "#FFFFFF")

    def drapeaux():
        """Drapeau des îles Cocos, puis drapeau australien."""
        with cadre_drapeau(20.8, 10.4):
            cocos(20.8, 10.4)
        with cadre_drapeau(20.8, 10.4, 26.4):
            australie(20.8, 10.4)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        avion_en_attente()
        ile()
        piste()
        avion()
        trou()
        rale()
        with repere(-7.4, 0):
            golfeuse()
        assombrir_bords("#0E3E4E", 46)
        frise()
        drapeaux()
    finally:
        painter.restore()
