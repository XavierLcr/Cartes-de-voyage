################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.239 – Trinité-et-Tobago                                                  #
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


def draw_trinidad_and_tobago_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Carnaval sous le soleil des Caraïbes : une reine déploie ses plumes, deux
    musiciens frappent leurs steelpans et l'ibis rouge quitte les palétuviers du
    Caroni. Au fond, les trois sommets de Trinité et la jetée de Pigeon Point,
    à Tobago ; un colibri butine la chaconia, au-dessus d'une frise de pans et
    de masques.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (40.0, 25.0)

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
            courbe(
                0,
                0,
                l * 0.5,
                -large * 0.08,
                l * 0.95,
                0,
                rgba(nervure, 200),
                0.045 * l**0.5 + 0.08,
            )
            if detail:
                nervures = QPainterPath()
                for i in range(1, 8):
                    k = i / 8.4
                    w = large * 0.8 * math.sin(math.pi * (0.16 + 0.8 * k))
                    for s in (-1, 1):
                        nervures.moveTo(l * k, 0)
                        nervures.quadTo(
                            l * (k + 0.05), s * w * 0.5, l * (k + 0.13), s * w * 0.92
                        )
                trait(nervures, rgba(nervure, 105), 0.03 * l**0.5 + 0.04)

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel et trois sommets ---------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 52, "#0E5EB4", "#2FA0DE", "#9EDEEA", "#FFF2CC", "#FFD49E"),
        )
        halo(*SOLEIL, 52, 38, "#FFFBDC", 240)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 38)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFFF2")
        alea = random.Random(1962)
        for x, y, l, h in (
            (35, 9, 9, 2.8),
            (62, 13, 9, 2.8),
            (62, 38, 12, 3.2),
            (8, 32, 9, 2.6),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF2E2", "#9EC4E4", alea, 30)

    def sommets():
        """Les trois collines qui donnèrent son nom à la Trinité."""
        alea = random.Random(1498)
        for pts, c1, c2 in (
            (
                [
                    (-4, 45),
                    (6, 42),
                    (14, 38.6),
                    (22, 43),
                    (31, 36.4),
                    (40, 43),
                    (48, 39.8),
                    (56, 46),
                    (66, 50),
                    (72, 52),
                ],
                "#7EB8CC",
                "#A4D2BE",
            ),
            (
                [
                    (-4, 47),
                    (8, 46),
                    (18, 44.6),
                    (28, 48),
                    (38, 46.6),
                    (48, 50),
                    (58, 52.4),
                ],
                "#3E9A72",
                "#8ECB72",
            ),
        ):
            crete = lisser(pts, 8)
            remplir(
                trace(*crete, (pts[-1][0], 56), (-4, 56)), degrade(0, 37, 0, 54, c1, c2)
            )
            for x, y in crete[::2]:
                ovale(
                    x,
                    y + 0.5,
                    alea.uniform(0.9, 1.9),
                    alea.uniform(0.6, 1.1),
                    mix(c1, "#FFFFFF", alea.uniform(0, 0.18)),
                )

    # 1.3 -- Mer et Pigeon Point -----------------------------------------------

    def mer():
        remplir(
            rect(-1, 52, 102, 28),
            degrade(0, 52, 0, 76, "#1F8EC4", "#22BCC8", "#6EE6D2", "#C9F7DC"),
        )
        alea = random.Random(33)
        reflets(40, 53, 70, ("#FFFFFF", "#FFF2C4"), alea, 34, 4.0)
        vagues(53, 74, ("#FFFFFF", "#D9FFF4", "#1C8EB4"), alea, 190, -1, 101)
        plage = lisser(
            [(-3, 77), (18, 74.4), (40, 76), (62, 73.6), (82, 75), (103, 72)], 8
        )
        trait(
            trace(*[(x, y - 0.5) for x, y in plage], ferme=False),
            rgba("#FFFFFF", 220),
            1.1,
        )
        remplir(
            trace(*plage, (103, 102), (-3, 102)),
            degrade(0, 74, 0, 96, "#FFF0C9", "#F7D59A", "#E2AC72"),
        )
        for _ in range(nombre(120)):
            ovale(
                alea.uniform(0, 100),
                alea.uniform(77, 94),
                0.26,
                0.15,
                rgba(alea.choice(("#B9804E", "#FFFFFF")), 130),
            )

    def jetee(x, y, e):
        """Ponton et paillote de Pigeon Point."""
        with repere(x, y, e):
            for k in range(15):  # pilotis
                px = -4 + k * 2.6
                ligne(px, 0.2, px, 3.6 + 0.12 * k, "#6E4E44", 0.42)
                ligne(
                    px - 0.7,
                    3.6 + 0.12 * k,
                    px + 0.9,
                    3.7 + 0.12 * k,
                    rgba("#0E6E8E", 150),
                    0.26,
                )
            remplir(
                trace((-6, -0.8), (34, -0.4), (34, 1.0), (-6, 0.2)),
                degrade(0, -1, 0, 1, "#FFE4B4", "#B9805A"),
            )
            for k in range(38):
                ligne(
                    -5.8 + k * 1.05,
                    -0.8,
                    -5.8 + k * 1.05,
                    0.5,
                    rgba("#7E523E", 150),
                    0.12,
                )
            for px in range(6, 34, 4):
                ligne(px, -0.6, px, -3.0, "#8E6450", 0.3)
            ligne(5, -2.9, 34, -2.6, "#D9AE82", 0.32)
            for px in (-4.6, -1.6, 1.6, 4.6):
                ligne(px, -0.6, px, -6.4, "#8E6450", 0.5)
            remplir(rect(-4.6, -3.2, 9.2, 0.42), "#D9AE82")
            toit = trace(
                (-7.4, -5.6),
                (-3.2, -8.8, -1.0, -13.0),
                (1.0, -13.0),
                (3.2, -8.8, 7.4, -5.6),
                (0, -4.4, -7.4, -5.6),
            )
            remplir(toit, degrade(-7, 0, 7, 0, "#FFE0A0", "#D9A866", "#8E6244"))
            brins = QPainterPath()
            for k in range(24):
                t = -1 + 2 * k / 23
                brins.moveTo(t, -13)
                brins.quadTo(t * 3.4, -8.6, t * 7.4, -5.4 + 0.7 * (1 - t * t))
            trait(brins, rgba("#7E5438", 150), 0.17)
            ovale(0, -13.2, 1.3, 0.6, "#8E6244")

    # 1.4 -- Mangrove du Caroni ------------------------------------------------

    def ibis_en_vol(x, y, e, sens):
        rouge, sombre = "#F2263A", "#B40E2E"
        with repere(x, y, e, -8, sens):
            for k in range(6):
                plume(
                    0.6 - 0.36 * k,
                    -0.6,
                    -104 - 9 * k,
                    7.0 - 0.3 * k,
                    1.5,
                    (sombre, "#C8142E")[k % 2],
                )
            remplir(
                trace(
                    (3.4, 0.2),
                    (0, -1.6, -3.4, 0.0),
                    (-5.6, 0.6),
                    (-3, 1.4, 0, 1.2),
                    (2.4, 1.2, 3.4, 0.2),
                ),
                rouge,
            )
            trait(trace((3.0, 0.1), (4.4, 0.4, 5.6, -0.2), ferme=False), rouge, 0.72)
            ovale(5.9, -0.3, 0.62, 0.52, rouge)
            courbe(6.3, -0.3, 8.0, 0, 8.8, 1.2, "#3A2430", 0.27)
            ligne(-5, 0.6, -7.6, 1.1, "#E2808E", 0.24)
            for k in range(7):
                plume(
                    1.2 - 0.42 * k,
                    -0.4,
                    -62 - 11 * k,
                    7.8 - 0.42 * k,
                    1.6,
                    (rouge, "#FF5A5E")[k % 2],
                    rgba("#FFD2C4", 110),
                )

    def mangrove():
        alea = random.Random(18)
        for x, y, rx, ry in (
            (-1, 51, 9, 6),
            (8, 49, 7, 5),
            (16, 52, 6, 4.4),
            (3, 56, 8, 5),
            (12, 57, 7, 4),
            (22, 56, 4.4, 3),
        ):
            feuillu(x, y, rx, ry, "#1E5E4A", "#3E9E56", "#C4E27E", alea, 0.8)
        for x in (0, 4, 8, 12, 16, 20, 23):  # racines-échasses
            for d in (-2.6, -1, 1, 2.6):
                courbe(
                    x,
                    58.4,
                    x + d,
                    59,
                    x + d * 1.3,
                    66 + 0.6 * math.sin(x),
                    ("#5E3E3A", "#8E6450")[d > 0],
                    0.42,
                )
        for x, y in (
            (3, 47.4),
            (8.4, 45.2),
            (13, 48.6),
            (18, 50.2),
            (1, 53),
            (10, 54),
            (16.4, 55),
            (6, 51),
        ):
            with repere(x, y, 0.62):  # ibis au dortoir
                remplir(
                    trace(
                        (-1.6, 0.6),
                        (-1.6, -1.6, 0.2, -1.8),
                        (1.4, -1.6, 2.4, 1.6),
                        (0, 1.4, -1.6, 0.6),
                    ),
                    "#F2263A",
                )
                courbe(-1.0, -1.0, -1.8, -2.4, -1.2, -3.0, "#F2263A", 0.7)
                courbe(-1.4, -3.2, -2.6, -2.8, -2.8, -1.6, "#3A2430", 0.27)

    # 1.5 -- Ibis rouge --------------------------------------------------------

    def racine():
        for pts, l in (
            (
                [(-3, 84), (7, 83.6), (16, 85.6), (26, 84.4), (32, 89), (34, 96)],
                (3.4, 2.8, 2.5, 2.0, 1.5, 1.4),
            ),
            ([(8, 84), (4, 89), (3, 97)], (1.8, 1.5, 1.6)),
            ([(18, 85.4), (21, 90), (20, 97)], (1.7, 1.4, 1.5)),
            ([(13, 85), (12, 91), (14, 97)], (1.4, 1.2, 1.3)),
        ):
            branche(pts, l, "#4A2E34", "#8E6050", "#E9B98E")

    def ibis(x, y, e, sens):
        vif, rouge, sombre = "#FF5A4E", "#EE1C36", "#A80E30"
        with repere(x, y, e, 0, sens):
            for px, dx in ((-1.4, -0.6), (1.8, 0.4)):  # pattes roses
                trait(
                    trace((px, -11), (px + 0.5, -6.4), (px + dx, 0), ferme=False),
                    "#D9707E",
                    0.62,
                )
                ovale(px + 0.5, -6.4, 0.52, 0.6, "#B94E66")
                for k in (-1.7, -0.3, 1.2):
                    courbe(
                        px + dx,
                        -0.2,
                        px + dx + k * 0.6,
                        -0.4,
                        px + dx + k,
                        0.6,
                        "#D9707E",
                        0.42,
                    )
            for i in range(4):
                plume(
                    7.2, -13.2 + 0.6 * i, 34 + 6 * i, 6.4, 1.9, (sombre, rouge)[i % 2]
                )
            corps = trace(
                (-7.4, -20.0),
                (-8.4, -14.6, -4.0, -11.4),
                (1, -8.8, 6.4, -10.8),
                (9.6, -12.4, 9.4, -14.6),
                (6.6, -21.0, 0.0, -23.4),
                (-5.4, -24.6, -7.4, -20.0),
            )
            remplir(corps, degrade(-7, -23, 7, -9, vif, rouge, sombre))
            with decoupe(corps):
                pelage(
                    [(-7, -19), (-5, -14), (0, -11.4)],
                    3.4,
                    1.4,
                    0.4,
                    1,
                    ("#FF8A72", rouge, "#D2142E"),
                    0.19,
                    4,
                    110,
                )
            aile = trace(
                (-3.6, -22.4),
                (4.0, -22.6, 8.4, -16.0),
                (10.4, -13, 11.6, -10.0),
                (6.0, -9.0, 0.6, -12.2),
                (-4.6, -15.4, -3.6, -22.4),
            )
            remplir(aile, degrade(-3, -22, 10, -9, vif, rouge, "#8E0A2A"))
            with decoupe(aile):
                for j in range(4):
                    for i in range(6):
                        plume(
                            -3.6 + j * 2.4 + i * 0.5,
                            -21.4 + i * 1.7 + 0.5 * j,
                            38,
                            4.6 + 0.6 * j,
                            1.7,
                            (rouge, "#F73A44", "#D2142E")[(i + j) % 3],
                            rgba("#FFC4B4", 140),
                        )
                for i in range(3):
                    plume(8.2 + 0.5 * i, -13.6 + 0.7 * i, 44, 5, 1.3, "#2E1430")
            # Cou en S, face nue et long bec courbe
            cou = trace(
                (-4.9, -32.4),
                (-5.4, -27.8, -4.8, -25.4),
                (-3.4, -22.6, 0.6, -22.6),
                (-0.4, -17, -3.2, -14.6),
                (-6.4, -14.6, -7.7, -18.2),
                (-10.2, -21.4, -9.2, -25.2),
                (-8.3, -28, -8.5, -31.4),
            )
            remplir(cou, degrade(-9.4, 0, -1.6, 0, vif, rouge, "#D2142E", rouge))
            pelage(
                [(-5.2, -19), (-7.4, -23), (-6.6, -27)],
                1.8,
                1.1,
                0.1,
                1,
                ("#FF8A72", rouge, "#D2142E"),
                0.17,
                6,
                70,
            )
            remplir(
                trace(
                    (-9.0, -32.6),
                    (-8.4, -35.4, -6.2, -35.2),
                    (-3.8, -34.8, -4.4, -31.8),
                    (-5.0, -29.8, -7.4, -30.2),
                    (-8.8, -30.8, -9.0, -32.6),
                ),
                degrade(-9, 0, -4, 0, vif, rouge),
            )
            remplir(
                trace(
                    (-8.9, -33.4),
                    (-7.0, -33.8, -6.6, -32.4),
                    (-7.0, -31.2, -8.7, -31.2),
                ),
                "#FFA49A",
            )
            bec = trace(
                (-8.6, -33.4), (-14.4, -32.4, -16.6, -22.6), (-13.4, -29.6, -8.6, -31.0)
            )
            remplir(bec, degrade(-16, 0, -8, 0, "#2A1A2A", "#6E4A54", "#D98A8E"))
            courbe(-8.6, -32.2, -13.6, -30.8, -16.2, -23.6, rgba("#1E1420", 170), 0.17)
            oeil(-7.0, -32.8, 0.55, "#3A1E1E", "#8E0A2A")

    # 1.6 -- Steelpans ---------------------------------------------------------

    def steelpan(x, y, r, haut):
        """Pan chromé : jupe, cuvette et notes martelées."""
        jupe = trace(
            (x - r, y),
            (x - r * 0.98, y + haut),
            (x, y + haut + r * 0.42, x + r * 0.98, y + haut),
            (x + r, y),
        )
        remplir(
            jupe,
            degrade(
                x - r,
                0,
                x + r,
                0,
                "#5E6E8E",
                "#FFFFFF",
                "#A4B4CC",
                "#E9F2FA",
                "#4A587A",
            ),
        )
        ovale(x, y, r, r * 0.4, "#E9F2FA")
        ovale(
            x,
            y + r * 0.03,
            r * 0.9,
            r * 0.33,
            degrade(x - r, y, x + r, y, "#6E7E9E", "#C4D2E2", "#FFFFFF"),
        )
        for k in range(8):
            a = k * math.tau / 8
            ovale(
                x + r * 0.62 * math.cos(a),
                y + r * 0.03 + r * 0.22 * math.sin(a),
                r * 0.2,
                r * 0.075,
                rgba("#4A5A7E", 170),
            )
            ovale(
                x + r * 0.62 * math.cos(a),
                y + r * 0.02 + r * 0.22 * math.sin(a),
                r * 0.16,
                r * 0.055,
                "#E9F2FA",
            )
        for k in range(4):
            a = k * math.tau / 4 + 0.6
            ovale(
                x + r * 0.26 * math.cos(a),
                y + r * 0.05 + r * 0.1 * math.sin(a),
                r * 0.12,
                r * 0.05,
                rgba("#4A5A7E", 150),
            )

    def musicien(x, y, e, sens, chemise, peau, ombre):
        with repere(x, y, e, 0, sens):
            halo(0, 0.4, 7.0, 1.0, "#6E4A3A", 190)
            for pts in (
                [(-1.1, -12), (-1.6, -6), (-2.0, -0.4)],
                [(1.2, -12), (1.8, -6), (2.2, -0.4)],
            ):
                remplir(ruban(lisser(pts, 5), (2.7, 2.3, 1.9)), "#FFFFFF")
                ovale(pts[2][0] - 0.4, 0, 1.2, 0.46, "#2A1A24")
            buste = trace(
                (-2.9, -21.4),
                (0, -22.6, 2.9, -21.4),
                (3.4, -16, 2.8, -11.4),
                (0, -10.6, -2.8, -11.4),
                (-3.4, -16, -2.9, -21.4),
            )
            remplir(buste, chemise)
            with decoupe(buste):
                alea = random.Random(int(x))
                for _ in range(16):
                    corolle(
                        alea.uniform(-3, 3),
                        alea.uniform(-22, -11),
                        0.85,
                        5,
                        alea.uniform(0, 72),
                        alea.choice(("#FFFFFF", "#F2264A", "#1E8E9E")),
                        "#FFF08E",
                        0.6,
                    )
                remplir(
                    buste,
                    degrade(-3, 0, 3, 0, rgba("#FFFFFF", 50), rgba("#5E1E3E", 90)),
                )
            remplir(trace((-1.0, -22), (0, -19), (1.0, -22)), peau)
            remplir(rect(-0.8, -23.8, 1.6, 2.2), ombre)
            ovale(0, -25.7, 1.95, 2.35, peau)
            halo(-0.7, -25.4, 1.1, 1.3, "#E2A07A", 110)
            for s in (-0.8, 0.7):
                ovale(s, -25.9, 0.26, 0.22, "#140C10")
                courbe(s - 0.42, -26.6, s, -26.9, s + 0.42, -26.6, "#140C10", 0.17)
            remplir(
                trace((-1.0, -24.7), (0, -24.4, 0.9, -24.7), (0, -23.2, -1.0, -24.7)),
                "#FFFFFF",
            )
            remplir(
                trace((-1.9, -27.2), (-1.7, -30.0, 0, -29.8), (1.7, -30.0, 1.9, -27.2)),
                degrade(-2, 0, 2, 0, "#FFF6D9", "#E9C07E"),
            )
            remplir(
                trace((-3.6, -27.0), (0, -28.4, 3.6, -27.0), (0, -26.2, -3.6, -27.0)),
                degrade(-3, 0, 3, 0, "#FFF6D9", "#D9A866"),
            )
            courbe(-1.9, -27.5, 0, -28.1, 1.9, -27.5, "#DA1A35", 0.6)
            # Pan sur son pied
            for px in (-4.6, 4.6):
                ligne(px, -11.4, px * 1.1, 0.2, "#3A4A6E", 0.42)
            ligne(-4.9, -3.4, 4.9, -3.4, "#3A4A6E", 0.3)
            steelpan(0, -13.2, 5.2, 3.4)
            for s, hy in ((-1, -15.8), (1, -17.4)):
                axe = lisser([(s * 2.6, -20.6), (s * 4.9, -17.6), (s * 2.6, hy)], 6)
                remplir(ruban(axe, (2.0, 1.4, 0.95)), peau)
                manche = trace(
                    (s * 1.3, -22.0),
                    (s * 4.0, -22.2, s * 5.7, -18.0),
                    (s * 4.6, -16.6, s * 3.2, -17.4),
                    (s * 2.7, -18.8, s * 1.3, -18.8),
                )
                remplir(
                    manche,
                    degrade(
                        s * 1.3,
                        -22,
                        s * 5,
                        -17,
                        mix(chemise, "#FFFFFF", 0.35),
                        chemise,
                        mix(chemise, "#8E4A1E", 0.3),
                    ),
                )
                trait(
                    trace(
                        (s * 5.7, -18.0), (s * 4.6, -16.6, s * 3.2, -17.4), ferme=False
                    ),
                    "#FFFFFF",
                    0.3,
                )
                ovale(s * 2.5, hy, 0.66, 0.6, peau)
                ligne(s * 2.5, hy, s * 0.9, hy + 2.3, "#E9C48E", 0.32)
                ovale(s * 0.9, hy + 2.3, 0.42, 0.36, "#DA1A35")

    def note(x, y, r, c):
        ovale(x, y, r, r * 0.74, c)
        ligne(x + r * 0.86, y, x + r * 0.86, y - r * 4, c, r * 0.32)
        courbe(
            x + r * 0.86,
            y - r * 4,
            x + r * 1.6,
            y - r * 3,
            x + r * 2.3,
            y - r * 2.6,
            c,
            r * 0.42,
        )

    # 1.7 -- Reine du carnaval -------------------------------------------------

    def reine(x, y, e):
        peau, ombre = "#9A5E42", "#6E3E32"
        or_ = "#FFC93E"
        with repere(x, y, e):
            halo(0, 0.5, 13, 1.5, "#6E4A3A", 200)
            # Roue de plumes, du plus grand rang au plus petit
            for r, w, n, tons in (
                (24.5, 3.0, 19, ("#DA1A35", "#F2443E")),
                (20.4, 2.8, 17, ("#FF9A1E", "#FFC02E")),
                (16.2, 2.6, 15, ("#1E9EA4", "#2FC8B4")),
                (12.2, 2.3, 13, ("#C8207E", "#F25AA4")),
            ):
                for k in range(n):
                    t = -1 + 2 * k / (n - 1)
                    a = -90 + 112 * t
                    px, py = 2.0 * math.cos(math.radians(a)), -18 + 2.0 * math.sin(
                        math.radians(a)
                    )
                    plume(
                        px,
                        py,
                        a,
                        r * (1 - 0.13 * abs(t)),
                        w,
                        tons[k % 2],
                        rgba("#FFF2C4", 190),
                    )
                    if r > 24:
                        q = r * (1 - 0.13 * abs(t)) - 1.2
                        ovale(
                            px + q * math.cos(math.radians(a)),
                            py + q * math.sin(math.radians(a)),
                            0.95,
                            0.95,
                            or_,
                        )
                        ovale(
                            px + q * math.cos(math.radians(a)),
                            py + q * math.sin(math.radians(a)),
                            0.5,
                            0.5,
                            "#1E4EA4",
                        )
            # Longue robe pailletée
            jupe = trace(
                (-2.0, -13.6),
                (-5.4, -7, -9.4, -0.6),
                (0, 1.6, 9.4, -0.6),
                (5.4, -7, 2.0, -13.6),
            )
            remplir(jupe, degrade(0, -14, 0, 0, "#DA1A35", "#F2443E", "#FF9A1E", or_))
            with decoupe(jupe):
                for k in range(7):
                    t = -1 + k / 3
                    courbe(
                        t * 1.8, -14, t * 5, -7, t * 9.6, 1, rgba("#7E0A2E", 120), 0.32
                    )
                for j in range(6):
                    for i in range(9):
                        t = -1 + i / 4
                        ovale(
                            t * (1.8 + j * 1.45),
                            -12 + j * 2.1 + 0.6 * (1 - t * t),
                            0.34,
                            0.34,
                            ("#FFF6D9", "#2FC8B4", or_)[(i + j) % 3],
                        )
            for k in range(15):
                t = -1 + k / 7
                plume(
                    t * 9.0,
                    -0.8 + 1.0 * (1 - t * t),
                    90 - 40 * t,
                    1.9,
                    1.0,
                    ("#1E9EA4", "#DA1A35", "#FFFFFF")[k % 3],
                )
            # Bras ouverts, bracelets de plumes
            for s in (-1, 1):
                axe = lisser([(s * 2.3, -20.4), (s * 6.4, -20.4), (s * 9.4, -24.4)], 7)
                remplir(ruban(axe, (1.6, 1.25, 0.85)), peau)
                ovale(s * 9.6, -24.9, 0.72, 0.8, peau)
                for k in (-0.5, 0, 0.5):
                    courbe(
                        s * 9.6,
                        -25.4,
                        s * 9.6 + k,
                        -26.2,
                        s * 9.6 + k * 1.7,
                        -26.8,
                        peau,
                        0.32,
                    )
                for k in range(5):
                    plume(
                        s * 8.9,
                        -23.4,
                        -90 + s * 60 + (k - 2) * 34 + 90,
                        2.4,
                        0.95,
                        (or_, "#F25AA4")[k % 2],
                    )
                ligne(s * 8.5, -24.0, s * 9.4, -23.2, or_, 0.72)
            corsage = trace(
                (-2.6, -21.4),
                (-1.2, -20.4, 0, -20.6),
                (1.2, -20.4, 2.6, -21.4),
                (2.9, -17, 2.1, -13.2),
                (0, -12.4, -2.1, -13.2),
                (-2.9, -17, -2.6, -21.4),
            )
            remplir(corsage, degrade(-2.6, 0, 2.6, 0, "#FFE08E", or_, "#D9822E"))
            with decoupe(corsage):
                for j in range(6):
                    for i in range(6):
                        ovale(
                            -2.4 + i * 0.96 + 0.48 * (j % 2),
                            -20.6 + j * 1.3,
                            0.3,
                            0.3,
                            ("#DA1A35", "#FFFFFF", "#1E9EA4")[(i + j) % 3],
                        )
            for s in (-1, 1):
                for k in range(4):
                    plume(
                        s * 2.3,
                        -20.8,
                        -90 + s * (20 + 26 * k),
                        3.0,
                        1.1,
                        ("#DA1A35", or_)[k % 2],
                    )
            remplir(rect(-0.75, -23.4, 1.5, 2.4), ombre)
            for r, c in ((1.6, or_), (1.15, "#2FC8B4")):
                courbe(-r, -21.4, 0, -20.0 + 0.3 * r, r, -21.4, c, 0.42)
            # Visage et coiffe solaire
            for k in range(11):
                a = -90 + 15 * (k - 5)
                plume(
                    0,
                    -25.6,
                    a,
                    7.6 - 0.2 * abs(k - 5),
                    1.6,
                    ("#FFFFFF", "#DA1A35", or_)[k % 3],
                    rgba("#FFFFFF", 150),
                )
            for px in (-1.9, 1.9):
                remplir(
                    trace(
                        (px * 0.6, -26.6),
                        (px * 1.5, -25, px * 1.2, -22.2),
                        (px * 0.7, -22.6),
                        (px * 0.7, -25),
                    ),
                    "#1E1218",
                )
            ovale(0, -25.2, 1.9, 2.35, peau)
            halo(-0.7, -24.9, 1.1, 1.3, "#E2A07A", 120)
            diademe = trace(
                (-2.2, -25.8),
                (-2.4, -28.0, 0, -29.6),
                (2.4, -28.0, 2.2, -25.8),
                (0, -27.2, -2.2, -25.8),
            )
            remplir(diademe, degrade(-2, 0, 2, 0, "#FFE9A4", or_, "#D9822E"))
            for px, py, c in (
                (0, -28.0, "#DA1A35"),
                (-1.2, -27.2, "#2FC8B4"),
                (1.2, -27.2, "#2FC8B4"),
            ):
                ovale(px, py, 0.42, 0.42, c)
            for s in (-1, 1):
                ovale(s * 0.78, -25.3, 0.3, 0.22, "#140C10")
                courbe(s * 0.3, -25.7, s * 0.8, -26.2, s * 1.5, -25.9, "#1E9EA4", 0.34)
                ovale(s * 2.0, -23.9, 0.32, 0.55, or_)
            remplir(
                trace((-0.8, -24.0), (0, -23.8, 0.8, -24.0), (0, -22.9, -0.8, -24.0)),
                "#FFFFFF",
            )
            trait(
                trace((-0.8, -24.0), (0, -22.7, 0.8, -24.0), ferme=False),
                "#C8143E",
                0.24,
            )

    # 1.8 -- Chaconia et colibri -----------------------------------------------

    def chaconia():
        """Grappe écarlate, fleur nationale."""
        branche(
            [(103, 5), (95, 7.4), (88, 6.6), (82, 8.4)],
            (1.5, 1.2, 0.9, 0.4),
            "#3A2A2E",
            "#6E5A44",
            "#C9B482",
        )
        for x, y, a, l in (
            (99, 6, 60, 12),
            (95, 7, 118, 11),
            (90, 7, 76, 10.5),
            (93, 7, -128, 7),
            (99, 5.4, -70, 7),
            (86, 7.4, -96, 6.5),
            (84, 8, 138, 8),
        ):
            feuille(x, y, a, l, l * 0.42, ("#2A8E4A", "#4EA84E")[int(x) % 2], "#CBEE8E")
        alea = random.Random(62)
        for x0, y0, dx, dy, n in ((82, 8.4, -14, 7.4, 9), (97, 9, -5.6, 14, 8)):
            axe = lisser(
                [(x0, y0), (x0 + dx * 0.5, y0 + dy * 0.36), (x0 + dx, y0 + dy)], 12
            )
            trait(trace(*axe, ferme=False), "#A8283E", 0.42)
            for k in range(n):
                t = (k + 1) / n
                px, py = axe[min(len(axe) - 1, int(t * (len(axe) - 1)))]
                r = 3.5 - 1.5 * t
                a0 = math.degrees(math.atan2(dy, dx))
                for s in (-1, 1):
                    plume(
                        px,
                        py,
                        a0 + s * alea.uniform(58, 84),
                        r,
                        r * 0.5,
                        ("#E2142E", "#FF3A3E")[(k + (s > 0)) % 2],
                        "#FFA48E",
                    )
                for s in (-1, 1):
                    ovale(px + 0.5 * s, py + 0.4 * s, 0.34, 0.34, "#FFD23E")

    def colibri(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            for k in range(6):
                plume(
                    1.8,
                    -1.6,
                    -28 - 15 * k,
                    8.4 - 0.4 * k,
                    1.7,
                    rgba(("#2F7EC8", "#7EC4E9")[k % 2], 215),
                    rgba("#FFFFFF", 160),
                )
            for k in range(4):
                plume(5.0, 2.4, 40 + 9 * k, 6.0, 1.3, ("#8E2A5E", "#5E1E54")[k % 2])
            corps = trace(
                (-3.8, -3.2),
                (-3.4, 0.6, 0.4, 2.4),
                (3.6, 4.0, 6.0, 3.4),
                (5.4, -0.4, 1.8, -2.4),
                (-1.4, -5.2, -3.8, -3.2),
            )
            remplir(corps, degrade(-3, -4, 4, 3, "#7EF2A4", "#1EB46E", "#0E7A6E"))
            with decoupe(corps):
                pelage(
                    [(-3, -2), (0, 1), (5, 3)],
                    2.4,
                    0.8,
                    0.8,
                    0.6,
                    ("#C9FFD2", "#1E9E6E", "#0E7A5E"),
                    0.14,
                    2,
                    90,
                )
            ovale(-4.0, -4.2, 2.0, 1.8, degrade(-6, 0, -2, 0, "#F2264A", "#1EB46E"))
            remplir(
                trace((-5.6, -3.4), (-4.2, -1.0, -2.2, -2.0), (-2.6, -3.6, -4.4, -4.0)),
                "#FF7A2E",
            )
            ligne(-5.8, -4.5, -11.4, -5.4, "#241A24", 0.3)
            ovale(-4.5, -4.7, 0.42, 0.42, "#140C10")
            ovale(-4.65, -4.85, 0.14, 0.14, "#FFFFFF")
            for k in range(6):
                plume(
                    0.6,
                    -2.0,
                    -70 - 13 * k,
                    9.6 - 0.5 * k,
                    1.8,
                    rgba(("#3E9ED9", "#A4DEF7")[k % 2], 235),
                    rgba("#FFFFFF", 180),
                )

    def frise():
        """Pans, masques et rubans aux couleurs du drapeau."""
        remplir(rect(-1, 94, 102, 7), "#1A1418")
        for i in range(27):
            x = -3 + i * 4
            remplir(
                trace((x, 94.6), (x + 1.4, 94.6), (x - 3.0, 101), (x - 4.4, 101)),
                rgba("#DA1A35", 210),
            )
            remplir(
                trace(
                    (x + 1.4, 94.6), (x + 1.75, 94.6), (x - 2.65, 101), (x - 3.0, 101)
                ),
                rgba("#FFFFFF", 200),
            )
        for i in range(11):
            x = 5 + i * 9.4
            if i % 2 == 0:
                ovale(x, 97.3, 2.7, 2.7, "#FFC93E")
                ovale(
                    x,
                    97.3,
                    2.35,
                    2.35,
                    degrade(x - 2, 95, x + 2, 99, "#FFFFFF", "#A4B4CC", "#5E6E8E"),
                )
                for k in range(7):
                    ovale(
                        x + 1.55 * math.cos(k * 0.898),
                        97.3 + 1.55 * math.sin(k * 0.898),
                        0.5,
                        0.42,
                        "#4A5A7E",
                    )
                ovale(x, 97.3, 0.62, 0.55, "#4A5A7E")
            else:
                for k in range(5):
                    plume(
                        x,
                        96.9,
                        -90 + 24 * (k - 2),
                        2.9,
                        1.0,
                        ("#2FC8B4", "#F25AA4", "#FF9A1E")[k % 3],
                        "#FFF2C4",
                    )
                masque = trace(
                    (x - 3.0, 96.4),
                    (x - 1.4, 95.8, x, 96.8),
                    (x + 1.4, 95.8, x + 3.0, 96.4),
                    (x + 2.9, 98.8, x + 1.2, 98.9),
                    (x + 0.4, 98.8, x, 98.0),
                    (x - 0.4, 98.8, x - 1.2, 98.9),
                    (x - 2.9, 98.8, x - 3.0, 96.4),
                )
                remplir(masque, "#FFC93E")
                trait(masque, "#FFFFFF", 0.2)
                for s in (-1, 1):
                    ovale(x + s * 1.35, 97.4, 0.78, 0.5, "#1A1418")
        remplir(rect(-1, 94, 102, 0.6), "#FFC93E")

    # 1.9 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 12.0
        with cadre_drapeau(l, h):
            painter.scale(l / 30, h / 18)
            painter.fillRect(QRectF(0, 0, 30, 18), QColor("#DA1A35"))
            remplir(trace((0, 0), (20.82, 18), (30, 18), (9.18, 0)), "#FFFFFF")
            remplir(trace((1.53, 0), (22.35, 18), (28.47, 18), (7.65, 0)), "#000000")

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        sommets()
        mer()
        jetee(66, 58, 0.92)
        for x, h, hx in ((97, 34, 92), (101, 40, 99)):
            palmier(
                x,
                74,
                hx,
                h,
                0.9,
                int(x),
                ("#1E6E4A", "#3E9E52", "#8ECB5E", "#E2F29A"),
                ("#5E4038", "#A87E5E"),
                "#F2D2A0",
                False,
            )
        mangrove()
        for x, y, e, s in (
            (30, 30, 0.72, 1),
            (24, 36.6, 0.6, 1),
            (42.6, 37.6, 0.6, 1),
            (50, 32.6, 0.78, 1),
            (11, 24, 0.62, 1),
        ):
            ibis_en_vol(x, y, e, s)
        racine()
        ibis(17.4, 85.4, 0.92, 1)
        reine(80, 92.6, 0.9)
        musicien(38, 90.4, 0.94, 1, "#FFC02E", "#6E4030", "#4A2A24")
        musicien(53.4, 92.4, 1.0, -1, "#FFC02E", "#8E583E", "#6E4030")
        for x, y, r, c in (
            (45.6, 62, 0.7, "#DA1A35"),
            (49, 57.4, 0.56, "#FFFFFF"),
            (43, 56.6, 0.5, "#FFC02E"),
        ):
            note(x, y, r, c)
        chaconia()
        colibri(60.4, 20.6, 0.72, -1)
        frise()
        assombrir_bords("#1E1244", 90)
        drapeau()
    finally:
        painter.restore()
