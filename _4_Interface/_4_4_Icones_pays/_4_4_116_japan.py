################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.116 – Japon                                                              #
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


def draw_japan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    « Diamond Fuji » : quelques jours par an, le soleil se lève pile sur le sommet du
    mont Fuji et se reflète dans le lac, ici dans l'axe d'un torii. Sous les cerisiers en
    fleurs, une maiko au long obi l'admire, devant une pagode et un shinkansen ; à droite,
    des macaques prennent leur bain chaud ; la frise reprend les vagues seigaiha.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56.0, 20.4)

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

    def rocher(x, y, rx, ry, clair, moyen, sombre, alea):
        """Bloc de pierre : arêtes irrégulières, facettes, fissures et grain."""
        n = 11
        pts = []
        for i in range(n):
            a = i * 2 * math.pi / n + alea.uniform(-0.16, 0.16)
            k = alea.uniform(0.86, 1.08)
            pts.append(
                (
                    x + rx * k * math.cos(a),
                    y
                    + ry * k * (math.sin(a) if math.sin(a) < 0 else 0.8 * math.sin(a)),
                )
            )
        bloc = trace(*pts)
        ux = vers_soleil(x, y)[0]
        remplir(
            bloc,
            degrade(
                x + ux * rx,
                y - ry,
                x - ux * rx * 0.6,
                y + ry * 0.8,
                moyen,
                mix(moyen, sombre, 0.55),
                sombre,
            ),
        )
        with decoupe(bloc):
            cx, cy = x + rx * 0.12 * ux, y - ry * 0.12
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
                v = ((xa + xb) / 2 - x) / rx * ux - ((ya + yb) / 2 - y) / ry * 0.9
                if v > 0.35:
                    remplir(
                        trace(
                            (xa, ya),
                            (xb, yb),
                            (cx + (xb - cx) * 0.42, cy + (yb - cy) * 0.42),
                            (cx + (xa - cx) * 0.5, cy + (ya - cy) * 0.5),
                        ),
                        rgba(
                            clair, 130 + 90 * min(1, v - 0.35) + alea.uniform(-25, 25)
                        ),
                    )
                elif v < -0.4:
                    remplir(trace((xa, ya), (xb, yb), (cx, cy)), rgba(sombre, 80))
            for _ in range(nombre(rx * ry * 1.6)):
                ovale(
                    x + alea.uniform(-rx, rx),
                    y + alea.uniform(-ry, ry),
                    alea.uniform(0.06, 0.2),
                    alea.uniform(0.05, 0.13),
                    rgba(alea.choice((clair, sombre)), 120),
                )
            for _ in range(2):
                i = alea.randrange(n)
                trait(
                    trace(
                        *zigzag(
                            *pts[i],
                            x + alea.uniform(-0.4, 0.4) * rx,
                            y + alea.uniform(-0.2, 0.5) * ry,
                            5,
                            0.08 * rx,
                            alea
                        ),
                        ferme=False
                    ),
                    rgba(sombre, 190),
                    0.12,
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

    # 1.2 -- Aube et mont Fuji -------------------------------------------------

    def flanc(u, y):
        """Point du Fuji : u de -1 (pente gauche) à 1 (pente droite), à la hauteur y."""
        d = max(0.0, y - 21.6)
        return 56 + u * (4.4 + 0.86 * d + 0.026 * d * d), y

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 52),
            degrade(
                0,
                0,
                0,
                50,
                "#3452B2",
                "#7E72D2",
                "#D88ECC",
                "#FFB2B2",
                "#FFDCA8",
                "#FFF2CC",
            ),
        )
        halo(*SOLEIL, 50, 36, "#FFDFA2", 225)
        halo(*SOLEIL, 20, 16, "#FFF8D2", 255)
        rayons(*SOLEIL, 36, 125, "#FFF9DC", 78)
        alea = random.Random(36)
        for x, y, l, h in (
            (33, 11, 8, 1.0),
            (84, 31, 11, 1.4),
            (30, 39.4, 9, 1.0),
            (97, 21, 7, 0.9),
        ):
            nuage(x, y, l, h, "#FFE6D8", "#FFB8C2", "#C28AD2", alea, 26)

    def fuji():
        alea = random.Random(3776)
        ovale(*SOLEIL, 5.0, 5.0, "#FFFDEE")
        cretes = [(54.0, 21.0), (55.0, 21.9), (56.3, 21.3), (57.6, 22.0), (58.8, 21.2)]
        gauche = [
            flanc(-1, y) for y in (52, 48, 44, 40, 36, 33, 30, 27.5, 25, 23, 21.6)
        ]
        contour = trace(*gauche, *cretes, *[(112 - x, y) for x, y in gauche[::-1]])
        remplir(
            contour, degrade(0, 21, 0, 51, "#8E82D6", "#6E72CE", "#6A86D6", "#A8A6E2")
        )
        with decoupe(contour):
            for k in range(nombre(90)):  # ravines qui convergent vers le cratère
                u, y1 = alea.uniform(-1, 1), alea.uniform(28, 44)
                y2 = y1 + alea.uniform(3, 9)
                (xa, ya), (xb, yb) = flanc(u, y1), flanc(u * 1.02, y2)
                ligne(
                    xa,
                    ya,
                    xb,
                    yb,
                    rgba(alea.choice(("#4E52A8", "#A8A2EA", "#5A62BA")), 80),
                    alea.uniform(0.14, 0.4),
                )
            # Manteau de neige à longues langues
            bord, n = [], 34
            for k in range(n + 1):
                u = 1 - 2 * k / n
                y = (
                    35.0
                    + (3.6 if k % 2 else -2.6) * alea.uniform(0.55, 1.25)
                    + 1.6 * math.sin(5 * u)
                )
                bord.append(flanc(1.03 * u, y))
            neige = trace(
                (44, 18),
                (68, 18),
                *[flanc(1.06, y) for y in (24, 28, 32)],
                *bord,
                *[flanc(-1.06, y) for y in (32, 28, 24)]
            )
            remplir(neige, degrade(0, 21, 0, 39, "#FFFFFF", "#FFEAF2", "#DCD6FA"))
            with decoupe(neige):
                remplir(
                    trace((56.6, 18), (100, 18), (100, 44), (70, 44), (61, 32)),
                    rgba("#A8A8EA", 95),
                )
                for _ in range(nombre(44)):
                    u, y1 = alea.uniform(-1, 1), alea.uniform(22, 32)
                    (xa, ya), (xb, yb) = flanc(u, y1), flanc(u, y1 + alea.uniform(3, 8))
                    ligne(
                        xa,
                        ya,
                        xb,
                        yb,
                        rgba(alea.choice(("#9E9EE2", "#FFFFFF", "#C2BEF2")), 170),
                        alea.uniform(0.2, 0.6),
                    )
        for s in (-1, 1):  # liseré de lumière
            trait(
                trace(
                    *[flanc(s, y) for y in (21.6, 23, 25, 27.5, 30, 33, 36, 40)],
                    ferme=False
                ),
                rgba("#FFF6D2", 210),
                0.36,
            )
        halo(56, 21.2, 7.4, 3.6, "#FFFBE0", 240)
        for a, l in (
            (-90, 11),
            (-38, 7.5),
            (-142, 7.5),
            (0, 9),
            (180, 9),
            (-64, 6),
            (-116, 6),
        ):  # éclat du diamant
            with repere(56, 20.6, 1, a):
                remplir(trace((0, -0.62), (l, 0), (0, 0.62)), rgba("#FFFFFF", 225))
        brume(47, 6, "#FFE2E2", 190)

    def grue_en_vol(x, y, e, sens=1):
        """Grue du Japon, à la calotte rouge."""
        with repere(x, y, e, -8, sens):
            remplir(
                trace((-0.6, -0.6), (-3.0, -5.6, -7.4, -8.0), (-5.6, -3.4, -2.8, 0.5)),
                "#E2DCF2",
            )
            remplir(
                trace((-7.4, -8.0), (-6.0, -5.6, -4.4, -3.2), (-6.0, -4.0, -8.4, -7.2)),
                "#2A2440",
            )
            for d in (0, 0.4):
                ligne(-3.0, 0.4 + d, -8.4, 1.4 + d, "#2A2440", 0.28)
            remplir(
                trace(
                    (-4.0, 0.3),
                    (-1.6, -1.6, 1.6, -0.8),
                    (4.4, -0.2, 7.4, -1.6),
                    (7.7, -1.2),
                    (4.4, 0.7, 1.8, 0.7),
                    (-1.6, 1.6, -4.0, 0.3),
                ),
                "#FFFFFF",
            )
            courbe(3.0, 0.0, 5.2, 0.3, 7.0, -1.2, "#2A2440", 0.5)
            ovale(7.8, -1.6, 0.72, 0.56, "#FFFFFF")
            ovale(7.8, -1.95, 0.5, 0.3, "#E2142E")
            ligne(8.3, -1.6, 10.2, -1.7, "#6E6A5E", 0.3)
            remplir(
                trace((1.6, -0.4), (2.4, -6.4, -0.6, -10.4), (-3.0, -6.0, -2.4, -0.2)),
                "#FFFFFF",
            )
            remplir(
                trace((-0.6, -10.4), (0.8, -8.4, 1.3, -6.2), (-0.8, -6.6, -2.0, -7.2)),
                "#2A2440",
            )

    # 1.3 -- Lac, shinkansen et torii ------------------------------------------

    def lac():
        alea = random.Random(5)
        remplir(
            rect(-1, 50.4, 102, 46),
            degrade(
                0, 50, 0, 95, "#FFD2BC", "#E8A2CC", "#9E8EDA", "#4E8ED2", "#2E7EBE"
            ),
        )
        pentes = [
            (flanc(s, y)[0], 50.4 + 0.52 * (51 - y))
            for s, hauteurs in (
                (-1, (52, 46, 40, 34, 28, 21.6)),
                (1, (21.6, 28, 34, 40, 46, 52)),
            )
            for y in hauteurs
        ]
        remplir(
            trace(*pentes),
            degrade(
                0,
                50,
                0,
                66,
                rgba("#8E86DA", 170),
                rgba("#B2B2F2", 190),
                rgba("#FFFFFF", 210),
            ),
        )
        vagues(51, 94, ("#FFFFFF", "#FFD2DC", "#5E72C2"), alea, 210)
        halo(56, 66.0, 13, 6.4, "#FFF6C8", 250)
        ovale(56, 66.0, 3.5, 2.3, "#FFFEF2")
        reflets(56, 53, 88, ("#FFF9D2", "#FFFFFF", "#FFE2A2"), alea, 90, 1.3)
        for x in range(-2, 104, 5):  # rive opposée fleurie
            feuillu(
                x + alea.uniform(-1, 1),
                50.2,
                3.4,
                alea.uniform(0.9, 1.6),
                "#A85E9E",
                "#EE9EC6",
                "#FFD6E6",
                alea,
                0.6,
            )

    def shinkansen(x, y, e):
        remplir(rect(-1, y, 102, 0.9), degrade(0, y, 0, y + 0.9, "#E2DCEC", "#9E98BE"))
        for k in range(11):
            remplir(
                rect(3 + 9.6 * k, y + 0.8, 1.2, 3.0),
                degrade(3 + 9.6 * k, 0, 4.2 + 9.6 * k, 0, "#C8C2DC", "#8E88B2"),
            )
        with repere(x, y, e):
            caisse = trace(
                (0, -0.7),
                (1.0, -1.7, 4.0, -2.4),
                (6.6, -3.2, 8.4, -4.0),
                (9.6, -4.5, 12.0, -4.5),
                (70, -4.5),
                (70, -0.1),
                (2.0, -0.1),
                (0.2, -0.1, 0, -0.7),
            )
            remplir(caisse, degrade(0, -4.5, 0, 0, "#FFFFFF", "#F6F8FF", "#C2CAE2"))
            with decoupe(caisse):
                remplir(
                    trace(
                        (1.0, -1.5),
                        (6.0, -2.0, 10, -2.1),
                        (70, -2.1),
                        (70, -1.4),
                        (8, -1.4),
                        (3, -1.3, 1.0, -1.1),
                    ),
                    "#1E4EC2",
                )
                ligne(6, -1.0, 70, -1.0, "#1E4EC2", 0.18)
                remplir(rect(0, -0.45, 70, 0.5), "#6E7692")
            remplir(
                trace((6.6, -3.0), (7.6, -3.6, 8.8, -3.9), (10.4, -3.9), (10.0, -3.0)),
                "#1A2444",
            )
            ovale(3.4, -1.9, 0.75, 0.22, "#FFF6B2")
            for k in range(28):
                if k % 9 != 8:
                    remplir(rect(12.6 + 1.6 * k, -3.6, 0.9, 0.9), "#2E3A62")
                else:
                    ligne(13.0 + 1.6 * k, -4.4, 13.0 + 1.6 * k, -0.2, "#8E96B2", 0.2)
            courbe(1.4, -1.9, 5, -3.0, 9, -4.3, "#FFFFFF", 0.3)

    def torii(x, y, e):
        rouge, clair, sombre = "#E2341E", "#FF7A4E", "#9E1A22"
        with repere(x, y, e):
            for s in (-1, 1):  # reflet tremblant
                for k in range(7):
                    ligne(
                        6.6 * s - 0.9 + 0.2 * (k % 3),
                        0.7 + 0.95 * k,
                        6.6 * s + 1.0 - 0.2 * (k % 2),
                        0.7 + 0.95 * k,
                        rgba(sombre, 170 - 18 * k),
                        0.5,
                    )
            for s in (-1, 1):
                remplir(
                    trace((5.8 * s, -17), (7.0 * s, -17), (7.7 * s, 0), (6.2 * s, 0)),
                    degrade(
                        5.8 * s,
                        0,
                        7.6 * s,
                        0,
                        *((clair, rouge, sombre)[:: 1 if s > 0 else -1])
                    ),
                )
                for d in (4.6, 9.7):  # poteaux secondaires
                    remplir(
                        rect(d * s - 0.55, -7.6, 1.1, 7.8),
                        degrade(
                            d * s - 0.55,
                            0,
                            d * s + 0.55,
                            0,
                            *((clair, rouge, sombre)[:: 1 if s > 0 else -1])
                        ),
                    )
                    remplir(rect(d * s - 0.85, -8.1, 1.7, 0.7), "#2E2A44")
                for h in (-5.8, -2.2):
                    remplir(
                        rect(7.15 * s - 3.0, h, 6.0, 0.7),
                        degrade(0, h, 0, h + 0.7, rouge, sombre),
                    )
                remplir(
                    rect(6.95 * s - 1.1, -1.0, 2.2, 1.4),
                    degrade(0, -1.0, 0, 0.4, "#4E4660", "#2E2A44"),
                )
            remplir(
                rect(-9.2, -13.0, 18.4, 1.5),
                degrade(0, -13, 0, -11.4, clair, rouge, sombre),
            )  # nuki
            for s in (-1, 1):
                remplir(rect(6.3 * s - 0.9, -13.5, 1.8, 0.55), "#2E2A44")
            remplir(
                rect(-1.5, -16.8, 3.0, 4.0),
                degrade(0, -17, 0, -13, "#3A3454", "#241E3A"),
            )  # plaque
            remplir(rect(-1.1, -16.4, 2.2, 3.2), "#FFD25E")
            for k in range(3):
                ligne(-0.6, -15.7 + 0.95 * k, 0.6, -15.7 + 0.95 * k, "#3A2A3E", 0.26)
            remplir(
                trace(
                    (-10.6, -18.4),
                    (-5, -17.0, 0, -17.0),
                    (5, -17.0, 10.6, -18.4),
                    (10.2, -16.8),
                    (5, -15.7, 0, -15.7),
                    (-5, -15.7, -10.2, -16.8),
                ),
                degrade(0, -18, 0, -15.7, clair, rouge, sombre),
            )
            remplir(
                trace(
                    (-11.8, -20.6),
                    (-5, -18.5, 0, -18.5),
                    (5, -18.5, 11.8, -20.6),
                    (11.2, -18.3),
                    (5, -16.9, 0, -16.9),
                    (-5, -16.9, -11.2, -18.3),
                ),
                degrade(0, -20.6, 0, -17, "#5E5880", "#2A2440"),
            )
            courbe(-11.6, -20.4, 0, -16.4, 11.6, -20.4, rgba("#FFE2D2", 200), 0.24)

    # 1.4 -- Pagode et cerisiers -----------------------------------------------

    def pagode(x, y, e):
        rouge, tuile = "#D8301E", "#3A4676"
        with repere(x, y, e):
            remplir(
                rect(-9.4, -1.6, 18.8, 3.0),
                degrade(-9, 0, 9, 0, "#8E86A2", "#D8D0DC", "#9E94B2"),
            )
            for i in range(5):
                w, sol = 6.4 - 0.52 * i, -1.6 - 6.4 * i
                haut = sol - 4.0
                remplir(
                    rect(-w, haut, 2 * w, 4.0),
                    degrade(-w, 0, w, 0, "#D2BCC8", "#FFF8EE", "#FFE8D2"),
                )
                for k in range(4):
                    px = -w + 2 * w * k / 3
                    remplir(rect(px - 0.34, haut, 0.68, 4.0), rouge)
                remplir(rect(-w / 3 + 0.5, haut + 0.9, 2 * w / 3 - 1.0, 3.1), "#7E1E26")
                ligne(0, haut + 1.0, 0, sol, "#FFC25E", 0.16)
                for s in (-1, 1):
                    for k in range(4):
                        px = s * (w / 3 + 0.7 + (2 * w / 3 - 1.4) * k / 3)
                        ligne(px, haut + 1.3, px, haut + 2.7, "#2E7E6E", 0.26)
                remplir(
                    rect(-w - 0.9, sol - 1.25, 2 * w + 1.8, 0.34), rouge
                )  # balustrade
                remplir(rect(-w - 0.9, sol - 0.5, 2 * w + 1.8, 0.5), "#A81E22")
                for k in range(9):
                    px = -w - 0.7 + (2 * w + 1.4) * k / 8
                    ligne(px, sol - 1.2, px, sol - 0.4, rouge, 0.2)
                r = w + 4.4
                remplir(
                    trace(
                        (-w, haut + 0.5),
                        (w, haut + 0.5),
                        (w + 2.4, haut - 0.6),
                        (-w - 2.4, haut - 0.6),
                    ),
                    "#B2261E",
                )  # encorbellement
                for k in range(15):
                    px = -w - 1.6 + (2 * w + 3.2) * k / 14
                    ovale(px, haut - 0.1, 0.26, 0.26, "#FFC94E")
                toit = trace(
                    (-r, haut - 2.0),
                    (-0.72 * r, haut - 0.1, -0.3 * r, haut),
                    (0, haut),
                    (0.3 * r, haut),
                    (0.72 * r, haut - 0.1, r, haut - 2.0),
                    (0.7 * r, haut - 1.4, 0.94 * w, haut - 2.9),
                    (-0.94 * w, haut - 2.9),
                    (-0.7 * r, haut - 1.4, -r, haut - 2.0),
                )
                remplir(toit, degrade(-r, 0, r, 0, "#2A3260", tuile, "#6E7EB2"))
                with decoupe(toit):
                    for k in range(19):
                        px = -1 + 2 * k / 18
                        ligne(
                            0.9 * w * px,
                            haut - 2.9,
                            1.05 * r * px,
                            haut + 0.2,
                            rgba("#1A2048", 150),
                            0.22,
                        )
                courbe(
                    -r,
                    haut - 2.0,
                    -0.6 * r,
                    haut + 0.1,
                    0,
                    haut + 0.02,
                    "#FFD27E",
                    0.26,
                )
                courbe(
                    r, haut - 2.0, 0.6 * r, haut + 0.1, 0, haut + 0.02, "#FFD27E", 0.26
                )
            ligne(0, -33.2, 0, -42.4, "#C28A2E", 0.44)  # flèche
            for k in range(8):
                ovale(
                    0,
                    -34.6 - 0.82 * k,
                    1.35 - 0.09 * k,
                    0.28,
                    ("#FFD86E", "#D89E3E")[k % 2],
                )
            ovale(0, -42.2, 0.5, 0.66, "#FFE8A2")

    def fleur_de_cerisier(x, y, r, angle):
        corolle(x, y, r, 5, angle, "#FFD6E6", "#F27EB2", 0.62, 0, 0.92)
        for k in range(5):
            t = math.radians(angle + 36 + 72 * k)
            ligne(
                x,
                y,
                x + 0.42 * r * math.cos(t),
                y + 0.4 * r * math.sin(t),
                "#D83E7E",
                0.07 * r,
            )
            ovale(
                x + 0.46 * r * math.cos(t),
                y + 0.43 * r * math.sin(t),
                0.08 * r,
                0.08 * r,
                "#FFE27E",
            )

    def colline():
        alea = random.Random(64)
        rivage = trace(
            (-2, 100),
            (-2, 50),
            (8, 48.4, 20, 53.4),
            (30, 57.6, 33.4, 63.4),
            (35.4, 67.6, 33.0, 71.4),
            (29.0, 77.6, 34.0, 84.0),
            (39, 90, 42, 100),
        )
        remplir(rivage, degrade(0, 52, 0, 92, "#A8CE7E", "#7EBA6A", "#4E9A62"))
        with decoupe(rivage):
            remplir(
                trace(
                    (-2, 72.0),
                    (10, 70.4, 20, 73.4),
                    (27, 75.6, 34, 73.4),
                    (40, 100),
                    (-2, 100),
                ),
                degrade(0, 70, 0, 90, "#BEDE86", "#6EB464"),
            )
            for k in range(6):  # pas japonais
                ovale(
                    31.4 - 3.0 * k + 0.4 * k * k,
                    82.6 - 2.5 * k,
                    2.6 - 0.24 * k,
                    0.9 - 0.06 * k,
                    "#8E8AA6",
                )
                ovale(
                    31.4 - 3.0 * k + 0.4 * k * k,
                    82.3 - 2.5 * k,
                    2.5 - 0.24 * k,
                    0.8 - 0.06 * k,
                    "#D8D2E0",
                )
            for _ in range(nombre(60)):
                px, py = alea.uniform(-1, 36), alea.uniform(68, 90)
                ovale(px, py, 0.7, 0.24, alea.choice(("#FFC2DA", "#FFE2EE", "#F89EC2")))
        trait(
            trace(
                (33.4, 63.4),
                (35.4, 67.6, 33.0, 71.4),
                (29.0, 77.6, 34.0, 84.0),
                (36, 87, 38, 90),
                ferme=False,
            ),
            rgba("#FFFFFF", 190),
            0.4,
        )
        for px, py in ((34.0, 67.0), (31.6, 76.0), (33.0, 81.4)):
            rocher(px, py, 1.9, 1.3, "#D2C8DA", "#8E86A6", "#4E4868", alea)
        tons = ("#B24E8E", "#E886B2", "#FFB6D2", "#FFE6F0")
        branche(
            [(4.0, 72), (4.6, 65), (2.0, 58)],
            (1.3, 0.9, 0.7),
            "#4A2A3E",
            "#7E4E56",
            "#B2807A",
        )
        branche(
            [(27.4, 69), (26.6, 63), (28.4, 58)],
            (1.0, 0.8, 0.5),
            "#4A2A3E",
            "#7E4E56",
            "#B2807A",
            2,
        )
        frondaison(
            (
                (-1, 54.4, 5.4),
                (6.4, 57.8, 5.6),
                (24.6, 57.2, 5.4),
                (29.6, 61.0, 4.2),
                (15.6, 60.0, 5.0),
            ),
            tons,
            alea,
        )

    def lanterne(x, y, e):
        """Lanterne de pierre."""
        clair, moyen, sombre = "#DCD6E2", "#A29CB6", "#5E5878"
        teinte = degrade(-3, 0, 3, 0, clair, moyen, sombre)
        with repere(x, y, e):
            halo(0, 0.2, 5, 0.8, "#1E3A4E", 190)
            remplir(trace((-2.8, 0.2), (-2.4, -1.4), (2.4, -1.4), (2.8, 0.2)), teinte)
            remplir(trace((-1.0, -1.4), (-0.8, -7.4), (0.8, -7.4), (1.0, -1.4)), teinte)
            remplir(trace((-2.6, -8.6), (2.6, -8.6), (1.4, -7.2), (-1.4, -7.2)), teinte)
            remplir(rect(-1.9, -11.6, 3.8, 3.1), teinte)
            remplir(rect(-1.1, -11.1, 2.2, 2.1), "#FFD27E")
            halo(0, -10.0, 4.4, 3.4, "#FFD27E", 190)
            ligne(0, -11.1, 0, -9.0, sombre, 0.24)
            remplir(
                trace(
                    (-3.9, -11.0),
                    (-2.4, -12.4, -0.8, -13.8),
                    (0.8, -13.8),
                    (2.4, -12.4, 3.9, -11.0),
                    (0, -11.8, -3.9, -11.0),
                ),
                teinte,
            )
            ovale(0, -14.4, 0.8, 0.9, moyen)
            ovale(-0.8, -12.8, 1.2, 0.3, "#8EB86E")

    def rameau_fleuri():
        alea = random.Random(20)
        sombre, moyen, clair = "#4A2A3E", "#7E4E56", "#B2807A"
        branche(
            [(104, 1.6), (94, 6.4), (85, 5.0), (76, 9.4), (69.4, 8.8)],
            (1.5, 1.1, 0.8, 0.5, 0.2),
            sombre,
            moyen,
            clair,
        )
        branche(
            [(90, 6.0), (86.6, 11.4), (80.0, 14.4)],
            (0.7, 0.5, 0.18),
            sombre,
            moyen,
            clair,
            2,
        )
        branche(
            [(97, 5.2), (96.4, 12.4), (92.0, 18.4)],
            (0.8, 0.5, 0.18),
            sombre,
            moyen,
            clair,
            3,
        )
        points = (
            (69.0, 8.6),
            (72.0, 7.4),
            (74.8, 10.8),
            (77.8, 7.4),
            (80.6, 9.4),
            (83.4, 4.0),
            (86.4, 7.4),
            (89.6, 3.0),
            (92.6, 8.4),
            (95.4, 3.4),
            (98.6, 7.6),
            (100.6, 2.4),
            (79.4, 14.6),
            (82.8, 14.2),
            (85.0, 11.0),
            (88.4, 12.4),
            (91.2, 18.6),
            (94.8, 17.4),
            (93.0, 14.0),
            (97.6, 13.2),
            (99.6, 17.0),
            (75.0, 6.2),
            (87.2, 0.8),
            (78.6, 2.6),
        )
        for x, y in points[::2]:
            ovale(x + 1.4, y + 1.0, 1.0, 0.7, "#C8508E")
        for x, y in points:
            fleur_de_cerisier(
                x + alea.uniform(-0.4, 0.4),
                y,
                alea.uniform(1.7, 2.5),
                alea.uniform(0, 72),
            )
        for x, y in ((67.2, 9.4), (78.0, 16.2), (89.6, 20.4), (81.2, 16.6)):
            ligne(x, y - 1.6, x, y, "#8E4E56", 0.2)
            ovale(x, y + 0.3, 0.55, 0.75, "#E8568E")

    def petales():
        alea = random.Random(8)
        for _ in range(nombre(46)):
            x, y = alea.uniform(20, 99), alea.uniform(12, 92)
            with repere(x, y, alea.uniform(0.6, 1.15), alea.uniform(0, 360)):
                remplir(
                    trace(
                        (-0.9, 0),
                        (-0.2, -0.9, 0.8, -0.35),
                        (0.55, 0),
                        (0.8, 0.35),
                        (-0.2, 0.9, -0.9, 0),
                    ),
                    alea.choice(("#FFC2DA", "#FFE2EE", "#F89EC2")),
                )

    # 1.5 -- Maiko, vue de dos -------------------------------------------------

    def maiko(x, y, e):
        nuit, bleu, clair, or_, rouge = (
            "#14347E",
            "#1E7EC2",
            "#6ED2E2",
            "#FFCB4E",
            "#E2283E",
        )
        with repere(x, y, e):
            halo(-2, 0.6, 13, 1.7, "#1E3A4E", 220)
            # Traîne et jupe
            jupe = trace(
                (4.7, -17.0),
                (5.8, -9.0, 5.6, -1.4),
                (6.4, 0.2, 5.0, 0.9),
                (-2, 1.9, -10, 1.7),
                (-15.4, 1.5, -14.8, -0.4),
                (-8.6, -1.8, -6.4, -7.4),
                (-5.0, -12, -4.7, -17.0),
            )
            remplir(
                trace(
                    (5.4, -2.2),
                    (7.0, 0.8, 5.4, 1.7),
                    (-2, 2.7, -10.4, 2.4),
                    (-16.8, 2.2, -15.6, 0.2),
                    (-10, -1.4),
                    (5.4, -2.2),
                ),
                rouge,
            )
            remplir(jupe, degrade(0, -17, 0, 1.6, clair, bleu, nuit))
            with decoupe(jupe):
                for k in range(3):  # ruisseau d'or
                    courbe(
                        6,
                        -5.6 + 0.9 * k,
                        -2,
                        -1.6 + 0.9 * k,
                        -14,
                        -1.4 + 0.9 * k,
                        or_,
                        0.24,
                    )
                for px, py, r, c in (
                    (2.8, -5.4, 1.6, "#FFB2CE"),
                    (-1.8, -2.8, 1.9, "#FFFFFF"),
                    (-7.0, -1.2, 1.5, "#FFB2CE"),
                    (3.8, -1.2, 1.4, "#FFE27E"),
                    (-3.6, -7.0, 1.3, "#FFE27E"),
                    (-10.6, 0.2, 1.0, "#FFFFFF"),
                    (1.0, -9.4, 1.1, "#FFFFFF"),
                ):
                    corolle(px, py, r, 5, 20 * px, c, "#F2507E", 0.6)
                courbe(4.8, -15, 3.6, -8, 4.6, 0, rgba(nuit, 130), 0.4)
            # Manches longues
            gauche = trace(
                (-3.6, -24.6),
                (-7.4, -24.0, -8.8, -20.6),
                (-10.4, -14.6, -10.6, -6.4),
                (-8.6, -5.4, -6.4, -5.8),
                (-6.0, -12.4, -3.8, -17.4),
            )
            remplir(gauche, degrade(-10, 0, -3, 0, "#1E62AE", bleu, clair))
            remplir(
                trace(
                    (-10.6, -7.0),
                    (-8.6, -6.0, -6.4, -6.4),
                    (-6.4, -5.4),
                    (-8.6, -4.9, -10.7, -5.9),
                ),
                rouge,
            )
            droite = trace(
                (3.6, -24.6),
                (6.8, -23.6, 9.6, -27.4),
                (11.6, -26.4),
                (12.0, -18.0, 12.4, -10.0),
                (10.0, -9.0, 8.0, -9.6),
                (7.4, -14.4, 3.8, -17.4),
            )
            remplir(droite, degrade(3, 0, 12, 0, clair, bleu, "#1E62AE"))
            remplir(
                trace(
                    (12.4, -10.6),
                    (10.0, -9.6, 8.0, -10.2),
                    (8.0, -9.1),
                    (10.0, -8.4, 12.5, -9.5),
                ),
                rouge,
            )
            for px, py, r, c in (
                (-8.2, -10.4, 1.4, "#FFFFFF"),
                (-7.0, -17.4, 1.1, "#FFB2CE"),
                (10.2, -13.6, 1.4, "#FFB2CE"),
                (8.8, -20.2, 1.0, "#FFFFFF"),
            ):
                corolle(px, py, r, 5, 30 * px, c, "#F2507E", 0.6)
            ovale(10.6, -27.8, 0.95, 1.05, "#FFE8DC")
            # Dos et obi « darari » à longs pans
            remplir(
                trace(
                    (-4.7, -16.4),
                    (-5.0, -21, -4.0, -24.8),
                    (0, -22.6, 4.0, -24.8),
                    (5.0, -21, 4.7, -16.4),
                ),
                degrade(-5, 0, 5, 0, bleu, clair, bleu),
            )
            remplir(
                trace(
                    (-5.0, -21.6),
                    (0, -20.8, 5.0, -21.6),
                    (4.9, -15.0),
                    (0, -14.2, -4.9, -15.0),
                ),
                degrade(-5, 0, 5, 0, "#C2363E", "#F2605E", "#B2263A"),
            )
            for s, bas in ((1, -2.6), (-1, -3.8)):
                pan = trace(
                    (0.2 * s - 0.0, -19.6),
                    (3.9 * s, -19.6),
                    (4.3 * s, -11, 3.9 * s, bas),
                    (0.2 * s, bas),
                )
                remplir(pan, degrade(0, -20, 0, -3, "#FFE48E", or_, "#D88A2E"))
                with decoupe(pan):
                    for k in range(7):  # brocart
                        for i in range(2):
                            px, py = (1.1 + 1.9 * i) * s, -18.2 + 2.3 * k + 1.1 * i
                            remplir(
                                trace(
                                    (px, py - 0.8),
                                    (px + 0.7, py),
                                    (px, py + 0.8),
                                    (px - 0.7, py),
                                ),
                                ("#E2283E", "#1E7E8E")[(i + k) % 2],
                            )
                    remplir(rect(-5, bas - 2.6, 10, 0.4), rouge)
                    remplir(rect(-5, bas - 0.7, 10, 0.9), rouge)
                ligne(3.95 * s, -19, 3.95 * s, bas, rgba("#A85E1E", 150), 0.24)
            noeud = trace(
                (-4.1, -22.4),
                (0, -23.4, 4.1, -22.4),
                (4.5, -19.6, 4.0, -17.6),
                (0, -16.8, -4.0, -17.6),
                (-4.5, -19.6, -4.1, -22.4),
            )
            remplir(noeud, degrade(0, -23, 0, -17, "#FFF0B2", or_, "#D88A2E"))
            for px in (-2.4, 0, 2.4):  # chrysanthèmes
                corolle(px, -20.1, 1.05, 10, 0, "#E2283E", "#FFF0B2", 0.24)
            remplir(rect(-4.8, -17.7, 9.6, 0.62), "#2EA27E")
            # Nuque poudrée et col
            remplir(
                trace(
                    (-1.5, -28.6),
                    (1.5, -28.6),
                    (1.7, -25.8, 3.6, -24.9),
                    (0, -21.9, -3.6, -24.9),
                    (-1.7, -25.8, -1.5, -28.6),
                ),
                "#FFF4EC",
            )
            courbe(-4.0, -25.0, 0, -21.0, 4.0, -25.0, "#FFFFFF", 0.9)
            courbe(-4.2, -24.6, 0, -20.4, 4.2, -24.6, rouge, 0.5)
            # Visage tourné vers le Fuji, chignon et épingles
            remplir(
                trace(
                    (0.4, -33.2),
                    (2.9, -33.0, 3.2, -31.2),
                    (3.2, -30.6, 3.9, -29.9),
                    (3.7, -29.5, 3.3, -29.4),
                    (3.4, -28.6, 3.0, -28.3),
                    (2.9, -27.4, 1.7, -27.3),
                    (0, -27.4, -0.6, -28.4),
                ),
                "#FFF0E6",
            )
            ovale(3.35, -28.95, 0.3, 0.34, "#E2142E")
            courbe(2.3, -30.5, 2.8, -30.2, 3.1, -30.5, "#2A1A2E", 0.28)
            courbe(2.2, -31.5, 2.7, -31.8, 3.1, -31.6, "#6E3A3E", 0.2)
            ovale(2.2, -29.4, 0.6, 0.4, rgba("#FF8E9E", 130))
            cheveux = trace(
                (1.7, -28.8),
                (0.6, -27.4, -1.4, -27.8),
                (-4.6, -28.2, -4.4, -31.4),
                (-4.2, -34.8, -0.4, -35.0),
                (2.6, -35.0, 3.1, -32.6),
                (1.6, -32.4, 1.3, -30.8),
                (1.3, -29.6, 1.7, -28.8),
            )
            remplir(cheveux, degrade(-4, -34, 3, -28, "#4E4666", "#1E1628", "#120C1A"))
            ovale(-1.4, -35.4, 2.3, 1.5, "#1E1628")
            courbe(-3.2, -35.6, -1.6, -36.8, 0.2, -35.8, "#6E6488", 0.34)
            courbe(-3.6, -32.0, -2.6, -34.0, -0.6, -34.2, "#6E6488", 0.3)
            courbe(-3.4, -34.4, -1.4, -33.6, 0.8, -34.4, rouge, 0.6)
            for px, py, r in (
                (0.9, -33.6, 1.05),
                (-0.5, -33.4, 0.85),
                (2.0, -34.2, 0.8),
            ):
                corolle(px, py, r, 5, 40 * px, "#FFC2DA", "#E2407E", 0.6)
            for k in range(4):  # pendants
                ligne(
                    1.4 + 0.42 * k,
                    -33.0,
                    1.5 + 0.42 * k,
                    -31.7 + 0.2 * k,
                    "#FFE27E",
                    0.16,
                )
            ligne(-4.6, -36.2, 1.4, -34.0, or_, 0.24)
            # Ombrelle de papier huilé
            ligne(10.4, -25.4, 2.4, -46.2, "#8E4E3A", 0.62)
            ligne(10.2, -25.4, 2.2, -46.2, "#E2A26E", 0.22)
            ovale(10.5, -27.4, 0.9, 0.6, "#FFF0E6")
            toile = trace(
                (-13.0, -37.0),
                (-10.8, -45.4, -3.0, -48.6),
                (2.0, -50.2),
                (7.0, -49.6, 14.6, -45.6, 17.0, -39.4),
                (14.4, -40.6, 12.2, -39.4),
                (9.4, -41.0, 6.6, -39.0),
                (3.6, -40.6, 1.0, -38.6),
                (-2.0, -40.0, -4.4, -37.8),
                (-7.0, -39.0, -8.8, -37.2),
                (-11.0, -38.2, -13.0, -37.0),
            )
            remplir(
                toile,
                degrade(-13, 0, 17, 0, "#6E2EA2", "#A24ED2", "#D27EF2", "#8E3EBE"),
            )
            with decoupe(toile):
                anneau = QPainterPath()
                anneau.addEllipse(QPointF(2.0, -49.0), 12.0, 7.4)
                trait(anneau, "#FFF6EE", 1.9)
                for px, py in (
                    (-13.0, -37.0),
                    (-8.8, -37.2),
                    (-4.4, -37.8),
                    (1.0, -38.6),
                    (6.6, -39.0),
                    (12.2, -39.4),
                    (17.0, -39.4),
                ):
                    courbe(
                        2.0,
                        -50,
                        0.5 * (px + 2),
                        -46.8,
                        px,
                        py,
                        rgba("#4E1A7E", 190),
                        0.24,
                    )
            ovale(2.0, -50.0, 1.1, 0.6, "#3E1A5E")

    # 1.6 -- Macaques au bain --------------------------------------------------

    def touffe(cx, cy, rx, ry, n, l, couleur, alea, tombe=0.4):
        """Boule de fourrure au contour soyeux."""
        pas = math.tau / n
        segments = []
        for k in range(1, n + 1):
            t, q = pas * k, l * alea.uniform(0.6, 1.25)
            m, u = t - 0.35 * pas, t - 0.95 * pas
            segments.append(
                (
                    cx + (rx + 0.55 * q) * math.cos(u),
                    cy + (ry + 0.55 * q) * math.sin(u),
                    cx + (rx + q) * math.cos(m),
                    cy + (ry + q) * math.sin(m) + tombe * q,
                )
            )
            segments.append(
                (
                    cx + (rx + 0.1 * q) * math.cos(t),
                    cy + (ry + 0.1 * q) * math.sin(t),
                    cx + rx * math.cos(t),
                    cy + ry * math.sin(t),
                )
            )
        remplir(trace((cx + rx, cy), *segments), couleur)

    def meches(cx, cy, rx, ry, n, l, tons, alea, ep=0.2):
        for _ in range(nombre(n)):  # poils fins, ton sur ton
            t, q = alea.uniform(0, math.tau), math.sqrt(alea.random())
            px, py = cx + q * rx * math.cos(t), cy + q * ry * math.sin(t)
            dx, dy = l * q * math.cos(t), l * (0.5 + 0.7 * q * math.sin(t))
            courbe(
                px,
                py,
                px + 0.6 * dx,
                py + 0.4 * dy,
                px + dx,
                py + dy,
                rgba(alea.choice(tons), 170),
                ep,
            )

    def tete_de_macaque(x, y, e, alea, endormi):
        creme, beige, brun, peau, rouge = (
            "#F6E8D6",
            "#CDB49C",
            "#8E7468",
            "#F28E82",
            "#D85E5E",
        )
        with repere(x, y, e):
            for s in (-1, 1):
                ovale(6.6 * s, -0.6, 1.5, 1.8, brun)
                ovale(6.4 * s, -0.5, 1.0, 1.3, peau)
            touffe(0, 0, 6.8, 6.6, 34, 1.7, brun, alea)
            touffe(
                0,
                -0.3,
                6.5,
                6.3,
                34,
                1.6,
                degrade(0, -7, 0, 7, "#E2CCB4", beige, creme),
                alea,
            )
            meches(0, -1.0, 6.2, 5.8, 90, 1.5, (creme, brun, "#FFF8EC"), alea)
            for s in (-1, 1):
                touffe(4.6 * s, 2.6, 1.9, 2.2, 12, 1.2, creme, alea, 0.6)
            # Visage nu, en cœur
            visage = trace(
                (0, -2.9),
                (1.4, -4.4, 3.6, -3.9),
                (5.0, -2.8, 4.3, -0.4),
                (3.9, 1.4, 3.6, 3.0),
                (2.8, 5.4, 0, 5.5),
                (-2.8, 5.4, -3.6, 3.0),
                (-3.9, 1.4, -4.3, -0.4),
                (-5.0, -2.8, -3.6, -3.9),
                (-1.4, -4.4, 0, -2.9),
            )
            remplir(visage, degrade(0, -4, 0, 5.4, "#E8786E", peau, "#FFB2A2"))
            for s in (-1, 1):
                ovale(2.4 * s, 0.9, 1.4, 1.0, rgba(rouge, 90))
                if endormi:
                    courbe(1.0 * s, -1.2, 2.2 * s, 0.1, 3.5 * s, -1.1, "#5E2A30", 0.44)
                    courbe(
                        1.2 * s,
                        -0.5,
                        2.2 * s,
                        0.6,
                        3.3 * s,
                        -0.4,
                        rgba(rouge, 200),
                        0.24,
                    )
                else:
                    ovale(2.1 * s, -0.8, 1.5, 1.45, "#5E2A30")
                    ovale(2.1 * s, -0.8, 1.28, 1.24, "#A8622E")
                    ovale(2.1 * s, -0.8, 0.9, 0.94, "#1A0E14")
                    ovale(2.1 * s - 0.4, -1.3, 0.46, 0.46, "#FFFFFF")
                    ovale(2.1 * s + 0.4, -0.3, 0.2, 0.2, "#FFE2D2")
                courbe(
                    0.7 * s,
                    -2.4,
                    2.2 * s,
                    -3.5,
                    3.8 * s,
                    -2.4,
                    rgba("#B2484E", 220),
                    0.5,
                )
            museau = trace(
                (-1.5, 0.8),
                (0, 0.1, 1.5, 0.8),
                (2.9, 2.2, 2.5, 3.8),
                (1.6, 5.2, 0, 5.2),
                (-1.6, 5.2, -2.5, 3.8),
                (-2.9, 2.2, -1.5, 0.8),
            )
            remplir(museau, degrade(0, 0, 0, 5.2, "#F6A294", "#FFCABA"))
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.15 * s, 1.9),
                        (0.8 * s, 1.3, 1.0 * s, 2.1),
                        (0.6 * s, 2.4, 0.15 * s, 1.9),
                    ),
                    "#7E2E36",
                )
            courbe(-1.9, 3.5, 0, 4.7 if endormi else 4.3, 1.9, 3.5, "#8E3038", 0.36)

    def source_chaude():
        alea = random.Random(41)
        remplir(
            trace(
                (58, 98), (59, 86, 66, 82.4), (76, 77.6, 90, 78), (102, 77.4), (102, 98)
            ),
            degrade(0, 78, 0, 95, "#4E6E7E", "#3A4E62"),
        )
        for x, y, rx, ry in (
            (99, 77.4, 5.0, 3.6),
            (91.6, 77.8, 3.8, 2.6),
            (67.4, 81.6, 3.8, 2.6),
        ):
            rocher(x, y, rx, ry, "#D2C8DA", "#8E86A6", "#4E4868", alea)
        bain = trace(
            (63, 88.4),
            (64, 82.6, 76, 81.2),
            (90, 79.8, 102, 81),
            (102, 97),
            (72, 97),
            (63, 94, 63, 88.4),
        )
        remplir(bain, degrade(0, 80, 0, 95, "#B2EEE6", "#6ED2D6", "#3EA2BE"))
        # Mère assoupie, serviette sur la tête
        creme, beige, brun = "#F6E8D6", "#CDB49C", "#8E7468"
        touffe(84.6, 80.6, 11.0, 8.4, 40, 2.0, brun, alea)
        touffe(
            84.2,
            80.0,
            10.6,
            8.2,
            40,
            1.9,
            degrade(74, 0, 95, 0, "#E8D2BA", beige, "#A88C7C"),
            alea,
        )
        meches(84.4, 79.4, 9.6, 7.0, 170, 2.0, (creme, brun, "#FFF8EC"), alea)
        touffe(83.6, 79.0, 5.2, 5.6, 26, 1.8, creme, alea)
        meches(83.6, 79.0, 4.6, 5.0, 60, 1.8, (beige, "#FFFFFF"), alea)
        tete_de_macaque(83.4, 67.6, 1.28, alea, True)
        with repere(83.4, 60.4, 1.2, -5):
            # Carré de coton plié en trois
            remplir(
                trace(
                    (-4.4, -1.3),
                    (-3.3, -2.8),
                    (3.9, -2.8),
                    (4.6, -1.3),
                    (0, -0.7, -4.4, -1.3),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-4.5, 0.9),
                    (-4.7, -0.2, -4.4, -1.4),
                    (0, -0.8, 4.6, -1.4),
                    (4.9, -0.2, 4.6, 0.9),
                    (0, 1.5, -4.5, 0.9),
                ),
                degrade(-4, 0, 4, 0, "#F6F8FF", "#E2E8F8", "#B8C4E2"),
            )
            for h in (-0.6, 0.2):
                courbe(-4.6, h, 0, h + 0.6, 4.7, h, "#9EAAD2", 0.2)
            for x1, x2 in ((-3.0, -2.2), (2.8, 3.4)):
                ligne(
                    x2,
                    -2.7,
                    0.5 * (x1 + x2) + (0.3 if x1 > 0 else -0.5),
                    -1.2,
                    "#2E62C2",
                    0.44,
                )
                ligne(
                    0.5 * (x1 + x2) + (0.3 if x1 > 0 else -0.5),
                    -1.2,
                    0.5 * (x1 + x2) + (0.4 if x1 > 0 else -0.6),
                    1.1,
                    "#2E62C2",
                    0.44,
                )
        # Petit, tout ébouriffé
        touffe(70.4, 84.6, 5.6, 5.2, 28, 1.6, brun, alea)
        touffe(
            70.2,
            84.2,
            5.3,
            5.0,
            28,
            1.5,
            degrade(64, 0, 76, 0, "#EED8C0", beige, "#B29888"),
            alea,
        )
        meches(70.2, 84.0, 4.6, 4.4, 70, 1.4, (creme, brun), alea)
        tete_de_macaque(70.0, 77.0, 0.82, alea, False)
        for k in range(5):
            courbe(
                70 + 0.5 * (k - 2),
                71.8,
                70 + 0.7 * (k - 2),
                69.8,
                70 + 1.3 * (k - 2),
                69.2,
                "#CDB49C",
                0.4,
            )
        # Eau par-dessus les corps
        eau = trace(
            (62.6, 88.4),
            (68, 86.6, 76, 87.2),
            (90, 86.2, 102, 87.0),
            (102, 97),
            (72, 97),
            (63, 94, 62.6, 88.4),
        )
        remplir(
            eau,
            degrade(
                0, 86, 0, 95, rgba("#A2E6E2", 225), rgba("#5EC2CE", 245), "#3E9EBE"
            ),
        )
        for x, y, l in (
            (84.4, 87.4, 12.4),
            (84.4, 88.8, 15),
            (70.2, 88.0, 6.4),
            (70.2, 89.1, 8.2),
        ):
            courbe(x - l, y, x, y + 1.5, x + l, y, rgba("#FFFFFF", 200), 0.3)
        for x, y in ((77.6, 90.6), (90.8, 91.6), (96.8, 88.8), (81.8, 92.4)):  # yuzus
            ovale(x, y + 0.9, 2.3, 0.6, rgba("#1E6E8E", 110))
            ovale(
                x,
                y,
                1.9,
                1.75,
                degrade(
                    x - 1.6, y - 1.6, x + 1.6, y + 1.6, "#FFF28E", "#FFC92E", "#E8962E"
                ),
            )
            ovale(x + 0.2, y - 1.3, 0.34, 0.2, "#5E7E2E")
            ovale(x - 0.7, y - 0.6, 0.4, 0.3, rgba("#FFFFFF", 190))
        for x, y, rx, ry in ((61.6, 91.0, 4.0, 3.2), (68.0, 94.0, 4.2, 2.6)):
            rocher(x, y, rx, ry, "#D2C8DA", "#8E86A6", "#4E4868", alea)
        for x, y in ((60.4, 88.8), (67.0, 92.4)):
            feuillu(x, y, 2.4, 0.9, "#3E7E4E", "#6EAE4E", "#BEDE6E", alea, 0.6)

    def vapeur():
        alea = random.Random(12)
        for _ in range(nombre(24)):
            x, y = alea.uniform(64, 100), alea.uniform(66, 88)
            halo(x, y, alea.uniform(3, 7), alea.uniform(1.4, 3.0), "#FFFFFF", 90)
        for x, y in ((75.6, 82), (95.4, 76), (65.0, 80)):
            trait(
                trace(
                    (x, y),
                    (x - 2.4, y - 3, x + 2.4, y - 6, x, y - 10),
                    (x - 1.6, y - 12.4, x + 0.8, y - 14, x + 0.4, y - 16),
                    ferme=False,
                ),
                rgba("#FFFFFF", 95),
                0.5,
            )

    # 1.7 -- Rive, carpes et frise ---------------------------------------------

    def carpe(x, y, e, angle, fond, tache):
        with repere(x, y, e, angle):
            halo(0.6, 1.6, 6.4, 2.0, "#1E3E7E", 130)
            for s in (-1, 1):
                remplir(
                    trace(
                        (1.4, 0.9 * s),
                        (0.4, 3.4 * s, -1.4, 3.2 * s),
                        (-1.2, 1.6 * s, -0.4, 0.8 * s),
                    ),
                    rgba("#FFFFFF", 200),
                )
            remplir(
                trace(
                    (-4.4, 0),
                    (-7.0, -2.2, -8.6, -1.9),
                    (-7.4, -0.2, -8.2, 1.7),
                    (-6.4, 1.6, -4.4, 0),
                ),
                rgba("#FFF2E8", 220),
            )
            corps = trace(
                (5.6, 0),
                (5.2, -1.7, 2.4, -1.75),
                (-2.0, -1.6, -5.0, -0.3),
                (-5.0, 0.3),
                (-2.0, 1.6, 2.4, 1.75),
                (5.2, 1.7, 5.6, 0),
            )
            remplir(corps, degrade(0, -1.8, 0, 1.8, "#FFFFFF", fond))
            with decoupe(corps):
                for px, py, rx, ry in (
                    (3.2, 0.2, 1.4, 1.2),
                    (-0.4, -0.7, 1.7, 1.1),
                    (-3.2, 0.4, 1.1, 0.8),
                ):
                    ovale(px, py, rx, ry, tache)
            for s in (-1, 1):
                ovale(4.4, 1.0 * s, 0.24, 0.24, "#1A1018")
                courbe(5.4, 0.4 * s, 6.2, 0.7 * s, 6.4, 1.3 * s, "#FFF2E8", 0.14)

    def rive():
        alea = random.Random(77)
        remplir(
            trace((-2, 98), (-2, 85.4), (12, 83.8, 26, 87.0), (36, 89.4, 41, 98)),
            degrade(0, 84, 0, 96, "#9ECE6E", "#4E9A5A", "#2E6E50"),
        )
        for x, y, rx, ry in ((38.6, 93.4, 4.4, 2.6), (32.4, 90.2, 3.0, 1.8)):
            rocher(x, y, rx, ry, "#D2C8DA", "#8E86A6", "#4E4868", alea)
        herbes(60, (-2, 86, 32, 95), 2.6, ("#8ECE5E", "#3E8E4E", "#C8E88E"), alea, 0.2)
        for x, y in ((2.4, 90.4), (5.8, 93.0), (34.0, 94.4)):  # iris
            for k in range(4):
                courbe(
                    x,
                    y + 3,
                    x + 0.8 * (k - 1.5),
                    y - 1,
                    x + 1.7 * (k - 1.5),
                    y - 3.4,
                    ("#3E8E4E", "#6EB85E")[k % 2],
                    0.6,
                )
            ligne(x, y + 3, x + 0.2, y - 4.6, "#4E9A4E", 0.4)
            for a in (-90, 30, 150):
                with repere(x + 0.2, y - 5.2, 1, a):
                    remplir(
                        trace(
                            (0, 0),
                            (0.6, -1.3, 2.4, -0.9),
                            (2.9, 0, 2.4, 0.9),
                            (0.6, 1.3, 0, 0),
                        ),
                        degrade(0, 0, 2.6, 0, "#FFE27E", "#7E4ED2", "#5E32B2"),
                    )

    def frise():
        """Seigaiha, les vagues bleues porte-bonheur."""
        remplir(rect(-1, 93.8, 102, 8), "#142E6E")
        r = 2.7
        for j in range(5):
            for i in range(21):
                x, y = -2 + 2 * r * i + (r if j % 2 else 0), 96.4 + 1.35 * j
                dore = (i + 2 * j) % 7 == 0
                for k, c in (
                    (1.0, "#F2F6FF"),
                    (0.86, "#E2A22E" if dore else "#1E4E9E"),
                    (0.66, "#F2F6FF"),
                    (0.52, "#FFC94E" if dore else "#2E72C2"),
                    (0.32, "#F2F6FF"),
                    (0.18, "#E2A22E" if dore else "#1E4E9E"),
                ):
                    ovale(x, y, r * k, r * k, c)
        remplir(rect(-1, 93.2, 102, 0.8), "#FFC94E")
        ligne(-1, 94.1, 101, 94.1, "#142E6E", 0.3)

    def drapeau():
        l, h = 21.0, 14.0
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#FFFFFF")
            ovale(l / 2, h / 2, 0.3 * h, 0.3 * h, "#BC002D")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        fuji()
        grue_en_vol(39.0, 25.4, 0.86)
        grue_en_vol(31.6, 32.2, 0.64)
        lac()
        shinkansen(63.0, 48.2, 0.92)
        torii(56.0, 71.0, 0.98)
        pagode(13.6, 57.6, 0.84)
        colline()
        carpe(47.4, 83.4, 0.86, -28, "#FFE8E2", "#F2401E")
        carpe(53.6, 88.4, 0.74, 158, "#FFE2A2", "#FFA21E")
        lanterne(5.4, 86.2, 1.06)
        rive()
        source_chaude()
        vapeur()
        maiko(21.0, 91.0, 0.92)
        rameau_fleuri()
        petales()
        frise()
        assombrir_bords("#1E1A5E", 75)
        drapeau()
    finally:
        painter.restore()
