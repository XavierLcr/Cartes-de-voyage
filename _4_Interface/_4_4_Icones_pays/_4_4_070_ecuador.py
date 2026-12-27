################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.070 – Équateur                                                           #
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


def draw_ecuador_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Des Andes au Pacifique : le Cotopaxi enneigé domine la basilique du Vœu
    national de Quito et un cavalier chagra dans le páramo. Sur les laves des
    Galápagos avancent une tortue géante, un iguane marin et un fou à pieds
    bleus en pleine parade, près d'un colibri butinant la chuquiraga, la fleur
    des Andes.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (27.0, 24.0)
    RIVAGE = 61.0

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

    def voilier(
        x, y, e, grand="#FFF6E2", foc="#F7B79C", coque="#B53A3E", eau="#0A4668"
    ):
        ovale(x, y + 0.3 * e, 2.6 * e, 0.34 * e, rgba(eau, 130))
        for h in (0.6, 1.6, 2.6):
            ligne(
                x - 0.9 * e,
                y + h * e,
                x + 1.1 * e,
                y + h * e,
                rgba(grand, 120),
                0.2 * e,
            )
        ligne(x, y - 0.4 * e, x, y - 6.6 * e, "#6B4A44", 0.18 * e)
        remplir(
            trace(
                (x + 0.25 * e, y - 6.4 * e),
                (x + 2.0 * e, y - 3.4 * e, x + 2.5 * e, y - 1.1 * e),
                (x + 0.25 * e, y - 1.0 * e),
            ),
            grand,
        )
        remplir(
            trace(
                (x - 0.25 * e, y - 5.7 * e),
                (x - 1.6 * e, y - 3.0 * e, x - 1.9 * e, y - 1.1 * e),
                (x - 0.25 * e, y - 1.0 * e),
            ),
            foc,
        )
        remplir(
            trace(
                (x - 2.3 * e, y - 0.7 * e),
                (x + 2.6 * e, y - 0.8 * e),
                (x + 1.7 * e, y + 0.35 * e),
                (x - 1.6 * e, y + 0.35 * e),
            ),
            coque,
        )
        ligne(x - 2.3 * e, y - 0.7 * e, x + 2.6 * e, y - 0.8 * e, "#FFF3DC", 0.24 * e)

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

    # 1.2 -- Ciel et Cotopaxi --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 56, "#0F4AA0", "#3E94D9", "#A4D9EA", "#FFEFC4", "#FFD9A0"),
        )
        halo(*SOLEIL, 48, 34, "#FFF8D6", 235)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 32)
        ovale(*SOLEIL, 4.6, 4.6, "#FFFFF2")
        alea = random.Random(5897)
        for x, y, l, h in ((38, 9, 9, 2.8), (92, 13, 11, 3.8), (7, 33, 9, 3.0)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0D0", "#9CBCE0", alea, 28)

    def cotopaxi():
        alea = random.Random(17)
        for y, c, g in ((46, "#8EA4C9", 1), (49, "#6E94A8", 2)):
            a = random.Random(g)
            crete = lisser([(-4 + i * 8, y + a.uniform(-3, 2)) for i in range(15)], 6)
            remplir(
                trace(*crete, (108, 64), (-4, 64)),
                degrade(0, y - 3, 0, y + 10, c, mix(c, "#FFF0D0", 0.5)),
            )
        cone = trace(
            (14, 58),
            (44, 48, 61.6, 17.4),
            (63.4, 16.0, 65.6, 16.8),
            (67.6, 15.8, 69.6, 17.6),
            (85, 47, 114, 56),
            (114, 62),
            (14, 62),
        )
        remplir(cone, degrade(36, 0, 96, 0, "#D9AE94", "#B98A84", "#7E6288", "#54497A"))

        def pan(x, y, l, h, c):
            """Facette rayonnant depuis le cratère."""
            k = (x - 65.6) / 26
            remplir(
                trace(
                    (x, y),
                    (x + k * h * 0.5 - l * 0.4, y + h * 0.6),
                    (x + k * h * 1.1 - l, y + h),
                    (x + k * h * 1.2 + l * 0.5, y + h * 0.94),
                    (x + k * h * 0.6 + l * 0.5, y + h * 0.5),
                ),
                c,
            )

        with decoupe(cone):
            for _ in range(60 if detail else 34):  # coulées de lave et ravines
                t = alea.uniform(-1, 1)
                y = alea.uniform(27, 46)
                pan(
                    65.6 + t * (y - 14) * 1.05,
                    y,
                    alea.uniform(1.0, 2.6),
                    alea.uniform(6, 15),
                    rgba(
                        alea.choice(("#5E4A72", "#8E6A7E", "#F2CBA8", "#4A3E66")), 100
                    ),
                )
            # Calotte glaciaire : langues irrégulières, facettes bleutées
            bas = [(40, 40)]
            for i, dy in enumerate(
                (
                    0.6,
                    5.0,
                    1.0,
                    3.4,
                    -1.2,
                    7.0,
                    2.2,
                    4.0,
                    -0.6,
                    5.6,
                    1.6,
                    8.4,
                    2.4,
                    4.4,
                    -0.4,
                    6.2,
                    1.4,
                    3.0,
                    -1.0,
                    5.0,
                )
            ):
                t = i / 19
                bas.append((46.6 + 39.4 * t, 32.4 - 3.4 * math.sin(math.pi * t) + dy))
            glace = trace((56, 12), (76, 12), (92, 38), *reversed(bas))
            remplir(
                glace, degrade(50, 0, 82, 0, "#FFFFFF", "#FFFFFF", "#C9D8F7", "#8EA6DC")
            )
            with decoupe(glace):
                for _ in range(34 if detail else 20):
                    t = alea.uniform(-1, 1)
                    y = alea.uniform(18, 33)
                    pan(
                        65.6 + t * (y - 14) * 0.95,
                        y,
                        alea.uniform(0.7, 1.7),
                        alea.uniform(4, 10),
                        rgba(
                            alea.choice(
                                ("#8EA6DC", "#B4C6F0", "#6E88C9")
                                if t > -0.2
                                else ("#C9D8F7", "#DCE6FB")
                            ),
                            150,
                        ),
                    )
            remplir(
                trace(
                    (61.6, 17.4),
                    (65.6, 19.2, 69.6, 17.6),
                    (67.6, 15.8, 65.6, 16.8),
                    (63.4, 16.0),
                ),
                "#8E8EB9",
            )
        brume(50, 12, "#FFF3D9", 170)
        nuage(86, 41, 11, 2.4, "#FFFFFF", "#FFF6E4", "#C2D0E6", random.Random(3), 28)

    def paramo():
        alea = random.Random(28)
        for y, c1, c2, g in (
            (52.6, "#8EBE6E", "#6E9E5E", 4),
            (56, "#A9C462", "#5E9450", 5),
        ):
            a = random.Random(g)
            pts = lisser([(-4 + i * 9, y + a.uniform(-1.6, 1.2)) for i in range(13)], 7)
            remplir(
                trace(*pts, (106, 66), (-4, 66)), degrade(0, y - 2, 0, y + 8, c1, c2)
            )
        herbes(190, (0, 54, 100, 60), 1.3, ("#E9DC8A", "#C9C266", "#5E8E4A"), alea)
        for x, y, e in (
            (52, 57.6, 0.5),
            (56, 58.4, 0.62),
            (60.6, 57.4, 0.46),
        ):  # chevaux du páramo
            with repere(x, y, e):
                for px in (-1.6, -1.1, 1.1, 1.6):
                    ligne(px, -1.4, px, 0.2, "#4A2E2A", 0.32)
                ovale(0, -2.0, 2.2, 0.95, "#7E4A34")
                remplir(
                    trace(
                        (1.6, -2.4), (2.6, -4.2), (3.7, -3.6), (3.2, -3.1), (2.2, -1.6)
                    ),
                    "#7E4A34",
                )
                courbe(-2.1, -2.2, -3.0, -1.6, -2.7, -0.3, "#2E1A1E", 0.4)

    def chagra(x, y, e):
        """Cavalier andin en poncho rouge."""
        with repere(x, y, e):
            halo(0, 0.2, 6, 0.7, "#2E4A34", 170)
            for pts in (
                [(-3.0, -4.4), (-3.6, -2.2), (-3.2, 0)],
                [(-2.4, -4.4), (-1.8, -2.2), (-2.6, 0)],
                [(2.6, -4.4), (3.6, -2.4), (3.0, -0.4)],
                [(3.2, -4.4), (2.6, -2.2), (3.0, 0)],
            ):
                remplir(ruban(lisser(pts, 5), (1.2, 0.6, 0.5)), "#E2D9D2")
            corps = trace(
                (-3.8, -4.4),
                (-3.8, -7.2, -1.6, -6.8),
                (1.0, -6.4, 3.2, -7.0),
                (4.6, -6.4, 4.0, -4.0),
                (0.4, -3.2, -3.8, -4.4),
            )
            remplir(corps, degrade(0, -7, 0, -3, "#FFFFFF", "#CFC4C4"))
            remplir(
                trace(
                    (2.6, -6.8),
                    (4.2, -9.6, 5.0, -10.4),
                    (7.2, -9.0),
                    (7.4, -8.0),
                    (6.0, -8.0),
                    (4.8, -5.4),
                ),
                "#F7F2EE",
            )
            remplir(
                trace((2.4, -6.6), (3.6, -9.8, 5.0, -10.6), (4.4, -8.4, 3.4, -6.2)),
                "#8E7E7E",
            )
            courbe(-3.7, -6.4, -5.6, -5.4, -5.0, -2.2, "#8E7E7E", 0.7)
            remplir(
                trace(
                    (-1.9, -5.4), (-1.6, -10.4), (0.8, -10.4), (2.2, -5.2), (0, -4.4)
                ),
                degrade(-2, 0, 2, 0, "#E2303A", "#A81E32"),
            )
            for k in range(3):
                ligne(-1.6 + k * 1.3, -10, -1.4 + k * 1.4, -5, "#FFD23E", 0.22)
            ovale(-0.3, -11.2, 0.9, 1.0, "#C98458")
            ovale(-0.3, -11.8, 2.0, 0.42, "#F7E9C8")
            remplir(
                trace((-1.3, -11.8), (-1.1, -13.2), (0.5, -13.2), (0.7, -11.8)),
                "#FFF6DC",
            )

    # 1.3 -- Basilique du Vœu national -----------------------------------------

    def basilique(x, base, e):
        pierre = ("#8E8496", "#D9CCC4", "#FFF3DC")
        with repere(x, base, e):
            halo(0, 0.4, 14, 1.4, "#3E4A5E", 160)
            # Nef, arcs-boutants et flèche de croisée
            remplir(
                trace(
                    (3, 0), (3, -14), (5.4, -17.4), (15.6, -17.4), (17, -14), (17, 0)
                ),
                degrade(3, 0, 17, 0, "#B9A9B0", "#E9DCCB"),
            )
            remplir(
                trace((2.6, -13.6), (5.4, -18.4), (15.6, -18.4), (17.6, -13.6)),
                degrade(0, -18, 0, -13, "#7E8EAE", "#4A5678"),
            )
            for k in range(5):
                px = 5.4 + k * 2.7
                remplir(
                    trace(
                        (px - 0.6, -3),
                        (px - 0.6, -9),
                        (px, -11),
                        (px + 0.6, -9),
                        (px + 0.6, -3),
                    ),
                    "#4A4668",
                )
                ligne(px + 1.35, 0, px + 1.35, -14.6, "#FFF3DC", 0.4)
                remplir(
                    trace((px + 1.0, -14.4), (px + 1.35, -16.2), (px + 1.7, -14.4)),
                    "#FFF3DC",
                )
            remplir(trace((9.4, -18.2), (10.4, -28), (11.4, -18.2)), "#6E7A9C")
            # Façade et rosace
            remplir(
                trace((-4.6, 0), (-4.6, -17), (0, -23), (4.6, -17), (4.6, 0)),
                degrade(-5, 0, 5, 0, *pierre),
            )
            ovale(0, -14, 2.5, 2.5, "#FFF6E0")
            ovale(0, -14, 2.1, 2.1, "#3E4678")
            for k in range(10):
                a = k * math.pi / 5
                ligne(
                    0, -14, 2.1 * math.cos(a), -14 + 2.1 * math.sin(a), "#FFF6E0", 0.18
                )
                ovale(
                    1.35 * math.cos(a),
                    -14 + 1.35 * math.sin(a),
                    0.3,
                    0.3,
                    ("#E2603E", "#FFD23E", "#4FB0D9")[k % 3],
                )
            for d, l, h in ((0, 1.7, 7.4), (-3.1, 0.9, 5), (3.1, 0.9, 5)):
                remplir(
                    trace(
                        (d - l, 0),
                        (d - l, -h + 1.6),
                        (d, -h - 0.8),
                        (d + l, -h + 1.6),
                        (d + l, 0),
                    ),
                    "#FFF6E0",
                )
                remplir(
                    trace(
                        (d - l * 0.68, 0),
                        (d - l * 0.68, -h + 1.7),
                        (d, -h + 0.2),
                        (d + l * 0.68, -h + 1.7),
                        (d + l * 0.68, 0),
                    ),
                    "#4A3444",
                )
            # Tours jumelles à horloge
            for s in (-1, 1):
                tx = s * 7.0
                remplir(
                    trace(
                        (tx - 2.6, 0), (tx - 2.5, -31), (tx + 2.5, -31), (tx + 2.6, 0)
                    ),
                    degrade(tx - 2.6, 0, tx + 2.6, 0, *pierre),
                )
                for y, h in ((-2.4, 5.4), (-10.4, 5.4), (-23.6, 5.6)):
                    for d in (-1.0, 1.0):
                        remplir(
                            trace(
                                (tx + d - 0.58, y),
                                (tx + d - 0.58, y - h + 1.2),
                                (tx + d, y - h),
                                (tx + d + 0.58, y - h + 1.2),
                                (tx + d + 0.58, y),
                            ),
                            "#4A4264",
                        )
                ovale(tx, -20.2, 1.35, 1.35, "#FFFFFF")
                ovale(tx, -20.2, 1.05, 1.05, "#F7F0E0")
                ligne(tx, -20.2, tx, -21.0, "#2A2440", 0.17)
                ligne(tx, -20.2, tx + 0.55, -20.0, "#2A2440", 0.17)
                for y in (-9.4, -17.6, -22.6, -31):
                    ligne(tx - 2.8, y, tx + 2.8, y, "#FFF6E0", 0.42)
                remplir(
                    trace((tx - 2.3, -31), (tx, -44), (tx + 2.3, -31)),
                    degrade(tx - 2.2, 0, tx + 2.2, 0, "#8E8496", "#FFF0D9"),
                )
                for k in range(5):
                    ligne(
                        tx - 1.7 + k * 0.33,
                        -33.6 - k * 1.9,
                        tx + 1.7 - k * 0.33,
                        -33.6 - k * 1.9,
                        rgba("#6E627E", 160),
                        0.18,
                    )
                for d in (-2.3, 2.3):
                    remplir(
                        trace(
                            (tx + d - 0.5, -30.6),
                            (tx + d, -35.4),
                            (tx + d + 0.5, -30.6),
                        ),
                        "#E9DCCB",
                    )
                ligne(tx, -44, tx, -46.4, "#FFE9B0", 0.24)
                ligne(tx - 0.7, -45.6, tx + 0.7, -45.6, "#FFE9B0", 0.24)

    def quito():
        alea = random.Random(2)
        for i in range(27):
            x = -2 + i * 1.6 + alea.uniform(-0.3, 0.3)
            y, l, h = (
                57.4 + alea.uniform(0, 3.4),
                alea.uniform(1.8, 2.8),
                alea.uniform(1.6, 3.0),
            )
            c = alea.choice(("#FFFFFF", "#FFF0D0", "#F2D9B0", "#E9E4F0", "#FFD9B9"))
            remplir(
                rect(x, y - h, l, h),
                degrade(x, 0, x + l, 0, mix(c, "#7E6A8E", 0.24), c),
            )
            remplir(
                trace(
                    (x - 0.2, y - h),
                    (x + 0.4, y - h - 0.9),
                    (x + l - 0.4, y - h - 0.9),
                    (x + l + 0.2, y - h),
                ),
                alea.choice(("#C8603E", "#D9744A", "#A84E3A")),
            )
            remplir(rect(x + l * 0.36, y - h * 0.6, 0.5, 0.7), "#4A4668")

    # 1.4 -- Rivage des Galápagos ----------------------------------------------

    def rivage():
        alea = random.Random(1835)
        remplir(
            rect(-1, RIVAGE, 102, 41),
            degrade(0, RIVAGE, 0, 80, "#9CE4E0", "#2FB4C9", "#1280B0"),
        )
        vagues(RIVAGE, 78, ("#FFFFFF", "#C9F6F0", "#0F6EA0"), alea, 200)
        reflets(SOLEIL[0], RIVAGE + 0.4, 74, ("#FFFFF0", "#FFF4C4"), alea, 60, 8)
        voilier(41, 64.6, 0.62, "#FFFFFF", "#FFE9C4", "#7E3A2E", "#0F6EA0")
        # Lave noire frangée d'écume, puis sable coquillier
        pts = lisser(
            [
                (-2, 73),
                (10, 71),
                (24, 74.6),
                (40, 73),
                (56, 75.6),
                (72, 72.6),
                (86, 74.6),
                (102, 71.6),
            ],
            8,
        )
        for k, (x, y) in enumerate(pts):
            halo(x, y + 0.2, 3.0, 1.1, "#FFFFFF", 215)
        lave = trace(*pts, (102, 102), (-2, 102))
        remplir(lave, degrade(0, 72, 0, 101, "#6E6474", "#4A4256", "#2A2438"))
        with decoupe(lave):
            for _ in range(70 if detail else 30):
                rx = alea.uniform(1.6, 5)
                x, y = alea.uniform(-2, 102), alea.uniform(74, 101)
                ovale(
                    x,
                    y,
                    rx,
                    rx * 0.34,
                    rgba(
                        alea.choice(("#8E8296", "#3A3248", "#5E5468", "#231C30")), 150
                    ),
                )
            fissures = QPainterPath()
            for _ in range(nombre(60)):
                x, y = alea.uniform(-2, 100), alea.uniform(75, 101)
                fissures.moveTo(x, y)
                fissures.quadTo(x + 2, y - 0.8, x + 4.4, y + 0.2)
            trait(fissures, rgba("#C9BCCB", 110), 0.2)
            halo(47, 91, 36, 8, "#E9CFA4", 200)
        herbes(90, (22, 86, 78, 98), 1.6, ("#E9DC9A", "#A9B46A", "#D9C27E"), alea)

    def opuntia(x, y, e):
        """Figuier de Barbarie géant des Galápagos."""
        alea = random.Random(6)
        with repere(x, y, e):
            halo(0.6, 0.4, 6, 0.9, "#1E1830", 170)
            tronc = trace((-1.3, 0), (-1.0, -12), (1.0, -12), (1.4, 0))
            remplir(tronc, degrade(-1.3, 0, 1.4, 0, "#E9A06A", "#B9643E", "#6E3A34"))
            for k in range(9):
                courbe(
                    -1.2,
                    -0.8 - k * 1.3,
                    0,
                    -0.3 - k * 1.3,
                    1.2,
                    -1.0 - k * 1.3,
                    rgba("#5E2E2E", 150),
                    0.17,
                )
            for px, py, a, l in (
                (-1, -12, -140, 4.6),
                (1, -12, -40, 4.6),
                (0, -12.4, -95, 5.0),
                (-4.4, -14.8, -170, 4.2),
                (-4.2, -15.2, -100, 4.4),
                (4.4, -14.8, -10, 4.2),
                (4.2, -15.2, -78, 4.4),
                (0, -17, -120, 4.2),
                (0.2, -17, -58, 4.2),
                (-5.0, -19, -140, 3.6),
                (5.2, -19, -46, 3.6),
            ):
                with repere(px, py, 1, a):
                    raquette = trace(
                        (0, 0),
                        (l * 0.3, -l * 0.52, l * 0.96, -l * 0.44, l, 0),
                        (l * 0.96, l * 0.44, l * 0.3, l * 0.52, 0, 0),
                    )
                    remplir(
                        raquette, degrade(0, -2, l, 2, "#A9D46A", "#5E9E54", "#2E6A4A")
                    )
                    for _ in range(9 if detail else 4):
                        ovale(
                            l * alea.uniform(0.25, 0.88),
                            l * alea.uniform(-0.28, 0.28),
                            0.14,
                            0.14,
                            "#FFF6C0",
                        )
                    if alea.random() < 0.6:
                        ovale(l + 0.2, 0, 0.6, 0.6, alea.choice(("#FFD23E", "#F2603E")))

    # 1.5 -- Tortue géante -----------------------------------------------------

    def tortue(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            halo(0, 0.6, 20, 2.6, "#140E22", 210)
            peau, clair, sombre = "#7E7466", "#B9AC94", "#4E4650"

            def patte(pts, l, c1, c2):
                axe = lisser(pts, 7)
                membre = ruban(axe, l)
                remplir(membre, degrade(pts[0][0] - 3, 0, pts[0][0] + 4, 0, c1, c2))
                with decoupe(membre):
                    alea = random.Random(int(pts[0][0] * 9))
                    for _ in range(46 if detail else 18):
                        px, py = axe[alea.randrange(len(axe))]
                        ovale(
                            px + alea.uniform(-2.4, 2.4),
                            py + alea.uniform(-0.6, 0.6),
                            0.5,
                            0.36,
                            rgba(alea.choice((clair, sombre)), 190),
                        )
                px, py = pts[-1]
                for k in range(4):
                    remplir(
                        trace(
                            (px - 2.4 + k * 1.2, py - 0.5),
                            (px - 2.0 + k * 1.2, py + 0.9),
                            (px - 1.4 + k * 1.2, py - 0.5),
                        ),
                        "#E9DCC4",
                    )

            patte(
                [(-6.0, -7), (-7.4, -3.6), (-7.6, -0.4)],
                (4.6, 4.4, 4.6),
                sombre,
                "#5E5660",
            )
            patte(
                [(8.6, -7), (9.4, -3.6), (9.0, -0.4)],
                (4.6, 4.2, 4.6),
                sombre,
                "#5E5660",
            )
            # Long cou tendu, tête paisible
            cou = lisser(
                [(-10, -10), (-14.6, -12.4), (-17.4, -17.6), (-19.4, -21.0)], 9
            )
            remplir(
                ruban(cou, (6.4, 4.2, 3.3, 3.2)),
                degrade(-20, -18, -11, -8, clair, peau, sombre),
            )
            for k in range(9 if detail else 5):
                px, py = cou[4 + k * 2] if 4 + k * 2 < len(cou) else cou[-1]
                courbe(
                    px - 1.7,
                    py - 0.6,
                    px,
                    py + 0.7,
                    px + 1.7,
                    py + 0.2,
                    rgba("#3A323E", 130),
                    0.2,
                )
            tete = trace(
                (-17.4, -23.6),
                (-19.4, -25.6, -22.4, -24.6),
                (-25.4, -23.4, -25.6, -21.0),
                (-25.4, -19.0, -22.6, -18.6),
                (-19.4, -18.2, -17.8, -19.4),
                (-16.6, -21.4, -17.4, -23.6),
            )
            remplir(tete, degrade(-24, -25, -18, -18, "#D2C4A9", clair, peau))
            with decoupe(tete):
                for px, py in (
                    (-19, -23.6),
                    (-20.4, -24.2),
                    (-18.6, -21.6),
                    (-20.2, -19.6),
                    (-22, -19.4),
                    (-18.4, -20.2),
                ):
                    ovale(px, py, 0.7, 0.5, rgba(sombre, 130))
            ovale(-22.2, -22.4, 0.95, 0.9, "#4E4650")
            ovale(-22.3, -22.4, 0.72, 0.7, "#120C14")
            ovale(-22.5, -22.7, 0.23, 0.23, "#FFFFFF")
            courbe(-25.4, -20.6, -23.4, -19.8, -20.6, -20.4, "#3A323E", 0.24)
            ovale(-24.8, -22.0, 0.2, 0.17, "#3A323E")
            # Dossière en dôme, écailles sillonnées
            dome = trace(
                (-12.6, -7.4),
                (-13.4, -13.4, -9.4, -18.6),
                (-4.4, -24.2, 3.4, -23.4),
                (11.4, -22.2, 14.0, -13.4),
                (15.0, -9.4, 14.4, -6.6),
                (2, -4.2, -12.6, -7.4),
            )
            remplir(
                dome, radial(-3, -19, 21, "#C9B08A", "#8E7A66", "#54485A", "#2E2640")
            )
            with decoupe(dome):
                for cx, cy, r in (
                    (-7.4, -14.4, 4.4),
                    (0.4, -17.0, 4.8),
                    (8.4, -14.6, 4.4),
                    (-3.6, -21.6, 3.8),
                    (5.0, -21.6, 3.8),
                    (-11.6, -8.6, 3.6),
                    (-4.6, -7.6, 3.8),
                    (3.4, -7.0, 3.9),
                    (11.0, -7.4, 3.6),
                ):
                    for k, c in (
                        (1.0, "#2A2236"),
                        (0.86, "#A8927A"),
                        (0.72, "#5E5260"),
                        (0.56, "#C4AC8A"),
                        (0.4, "#6E6066"),
                        (0.24, "#D9C4A0"),
                    ):
                        r2 = r * k
                        trait(
                            trace(
                                *[
                                    (
                                        cx + r2 * math.cos(math.radians(60 * i + 30)),
                                        cy
                                        + r2
                                        * 0.86
                                        * math.sin(math.radians(60 * i + 30)),
                                    )
                                    for i in range(6)
                                ]
                            ),
                            rgba(c, 220),
                            0.32 if k < 1 else 0.7,
                        )
                halo(-5, -20, 7, 3.4, "#FFF0CE", 130)
            trait(
                trace((-12.8, -7.2), (2, -3.8, 14.5, -6.4), ferme=False), "#C9B08A", 1.0
            )
            patte([(-9.0, -7), (-11.0, -3.4), (-11.6, 0)], (5.4, 5.0, 5.4), peau, clair)
            patte(
                [(11.4, -6.6), (13.0, -3.4), (12.6, 0)], (5.0, 4.6, 5.0), peau, sombre
            )

    # 1.6 -- Fou à pieds bleus -------------------------------------------------

    def fou_bleu(x, y, e, sens):
        """Parade nuptiale : une patte turquoise levée, bec au ciel."""
        bleu = "#1FB4DC"
        with repere(x, y, e, 0, sens):

            def palme(px, py, a):
                with repere(px, py, 1, a):
                    remplir(
                        trace(
                            (0.6, -0.5),
                            (-4.6, 0.4),
                            (-4.4, 1.2, -3.2, 1.1),
                            (-2.6, 2.0, -1.4, 1.5),
                            (0.2, 2.0, 0.9, 0.8),
                        ),
                        bleu,
                    )
                    for q in (0.5, 1.1, 1.6):
                        courbe(
                            0.4,
                            0,
                            -1.6,
                            0.4 * q,
                            -4.2 + 1.2 * q,
                            0.5 + 0.55 * q,
                            "#0F7EAE",
                            0.2,
                        )

            ligne(1.6, -5.4, 1.8, -0.4, bleu, 1.0)
            palme(1.8, -0.8, 0)
            ligne(-1.2, -5.8, -4.2, -4.4, bleu, 1.0)
            palme(-4.2, -4.8, 28)
            for i in range(4):
                plume(
                    5.4,
                    -7.4 + 0.3 * i,
                    34 + 8 * i,
                    7.6 - 0.5 * i,
                    1.4,
                    ("#5E4436", "#8E6E54")[i % 2],
                    "#C9AE8E",
                )
            # Ailes brunes ouvertes et relevées
            for s, axe in (
                (0, [(3.4, -15), (8.6, -19.4), (11.6, -26)]),
                (1, [(-1.4, -16), (-6.0, -21.6), (-10.4, -23.4)]),
            ):
                pts = lisser(axe, 8)
                for i in range(12):
                    t = i / 11
                    px, py = pts[int(t * (len(pts) - 1))]
                    a = (72 - 96 * t) if s == 0 else (98 + 82 * t)
                    plume(
                        px,
                        py,
                        a,
                        5.6 + 1.6 * t,
                        1.5,
                        ("#5E4436", "#7E5E48", "#4A342E")[i % 3],
                        rgba("#D9BE9A", 160),
                    )
                remplir(ruban(pts, (2.4, 1.7, 0.4)), "#6E5040")
            corps = trace(
                (-5.2, -13.4),
                (-5.6, -8.6, -2.6, -5.4),
                (1.4, -3.6, 5.6, -6.4),
                (6.4, -10.4, 3.8, -15.6),
                (0.6, -19.4, -3.4, -17.6),
                (-5.0, -16.0, -5.2, -13.4),
            )
            remplir(corps, degrade(-5, 0, 6, 0, "#FFFFFF", "#FFFBF0", "#C9C2D2"))
            with decoupe(corps):
                pelage(
                    [(3.6, -15), (5.6, -11), (5.6, -7)],
                    1.3,
                    0.9,
                    0.1,
                    1,
                    ("#6E5040", "#8E6E54"),
                    0.2,
                    4,
                    60,
                )
            cou = lisser([(-1.4, -15.4), (-2.2, -20.4), (-3.6, -25.0)], 8)
            remplir(
                ruban(cou, (5.4, 3.4, 3.0)),
                degrade(-5, 0, 1, 0, "#FFF6E4", "#D9BE9E", "#8E6A50"),
            )
            ovale(-4.0, -26.4, 2.15, 2.05, "#D9BE9E")
            with decoupe(ruban(cou, (5.4, 3.4, 3.0))):
                pelage(
                    [(-1.0, -16.4), (-2.0, -21), (-3.6, -25.4)],
                    2.7,
                    0.8,
                    -0.1,
                    1,
                    ("#8E6A50", "#FFF3DC", "#A8846A"),
                    0.15,
                    7,
                    170,
                )
            pelage(
                [(-4.8, -27.2), (-3.6, -27.4), (-2.8, -26)],
                1.1,
                0.7,
                0.3,
                1,
                ("#8E6A50", "#FFF3DC"),
                0.14,
                8,
                50,
            )
            remplir(
                trace(
                    (-5.2, -28.0),
                    (-8.4, -31.4, -11.2, -35.6),
                    (-8.0, -31.0, -5.6, -26.0),
                ),
                degrade(-11, -35, -5, -27, "#4E6E8E", "#8EB0C9"),
            )
            ligne(-5.6, -27.2, -10.6, -34.6, "#33506E", 0.15)
            ovale(-4.6, -27.2, 0.62, 0.62, "#FFE27A")
            ovale(-4.65, -27.2, 0.3, 0.3, "#120C14")

    # 1.7 -- Iguane marin ------------------------------------------------------

    def iguane(x, y, e, sens):
        noir, gris, rouge = "#2A2632", "#5E5866", "#B9483E"
        with repere(x, y, e, 0, sens):
            halo(2, 0.5, 13, 1.2, "#100A1C", 190)
            queue = lisser([(5, -1.8), (10, -0.6), (15, -1.4), (19, 0.2)], 8)
            remplir(
                ruban(queue, (3.0, 1.8, 1.0, 0.1)), degrade(5, 0, 19, 0, gris, noir)
            )
            for pts in (
                [(4.0, -2.4), (6.4, -2.2), (6.0, 0.2)],
                [(-2.8, -2.6), (-1.0, -1.8), (-2.2, 0.3)],
            ):
                remplir(ruban(lisser(pts, 5), (1.6, 1.2, 0.8)), noir)
                for k in (-1.0, -0.3, 0.4):
                    ligne(
                        pts[2][0],
                        pts[2][1] - 0.1,
                        pts[2][0] + k - 0.6,
                        pts[2][1] + 0.4,
                        noir,
                        0.26,
                    )
            corps = trace(
                (-6.0, -4.4),
                (-2, -6.6, 3, -5.2),
                (6.4, -4.2, 6.6, -2.0),
                (3, -0.2, -3.0, -0.6),
                (-6.4, -1.4, -6.0, -4.4),
            )
            remplir(corps, degrade(0, -6, 0, 0, "#8E7E84", gris, noir))
            with decoupe(corps):
                alea = random.Random(5)
                for _ in range(60 if detail else 20):
                    ovale(
                        alea.uniform(-6, 6),
                        alea.uniform(-6, -1),
                        0.42,
                        0.26,
                        rgba(
                            alea.choice((rouge, "#4FA08A", "#1A1622", "#A8989E")), 190
                        ),
                    )
            tete = trace(
                (-5.0, -5.0),
                (-6.4, -8.4, -8.6, -8.4),
                (-11.0, -8.0, -11.2, -6.0),
                (-11.0, -4.4, -8.6, -4.2),
                (-6.4, -3.4, -4.6, -2.0),
            )
            remplir(tete, degrade(0, -8, 0, -3, "#A89A9A", gris, noir))
            for px, py in (
                (-10.4, -6.8),
                (-9.6, -7.6),
                (-8.6, -7.8),
                (-9.4, -6.6),
                (-7.6, -7.4),
            ):
                ovale(px, py, 0.42, 0.34, "#E9DCCB")
            ovale(-8.5, -6.4, 0.42, 0.4, "#D98A3E")
            ovale(-8.5, -6.4, 0.2, 0.26, "#0A0810")
            courbe(-11.0, -5.2, -9.4, -4.8, -7.4, -5.2, "#15101C", 0.17)
            for k in range(17):
                px = -7.4 + k * 0.86
                py = (
                    -7.9 + 0.36 * k - 0.004 * k * k * 2
                    if k < 6
                    else -5.7 + 0.07 * (k - 6) + 0.012 * (k - 6) ** 2
                )
                remplir(
                    trace(
                        (px - 0.3, py + 0.4),
                        (px + 0.4, py - 1.5 + 0.05 * k),
                        (px + 0.5, py + 0.4),
                    ),
                    ("#C9BCC0", "#8E8290")[k % 2],
                )
            patte = lisser([(-4.0, -3.4), (-6.0, -2.4), (-6.2, 0.4)], 6)
            remplir(ruban(patte, (2.0, 1.4, 0.9)), gris)
            for k in (-1.2, -0.5, 0.2):
                ligne(-6.2, 0.2, -6.4 + k, 0.8, gris, 0.28)

    # 1.8 -- Chuquiraga et colibri ---------------------------------------------

    def chuquiraga():
        branche(
            [(101, 74), (97, 66), (93, 58), (91.6, 50)],
            (1.1, 0.8, 0.6, 0.3),
            "#4A3A34",
            "#7E6448",
            "#C9A67E",
        )
        branche(
            [(97, 66), (100, 58), (100.4, 51)],
            (0.7, 0.5, 0.25),
            "#4A3A34",
            "#7E6448",
            "#C9A67E",
        )
        alea = random.Random(3)
        for x1, y1, x2, y2 in ((99.6, 72, 91.8, 52), (97.4, 66, 100.4, 53)):
            for k in range(26 if detail else 14):
                t = k / 26
                x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                for s in (-1, 1):
                    plume(
                        x,
                        y,
                        -90 + s * alea.uniform(34, 66),
                        2.0,
                        0.62,
                        alea.choice(("#3E7A4A", "#6EA45A", "#28583E")),
                        rgba("#D9F0A8", 150),
                    )
        for x, y, r in ((91.6, 49.6, 1.0), (100.2, 50.6, 0.9), (95.0, 60.4, 0.8)):
            for k in range(17):
                a = -168 + 156 * k / 16
                plume(
                    x,
                    y,
                    a,
                    3.7 * r,
                    0.5 * r,
                    ("#F2701E", "#FFA02E", "#E24E1E")[k % 3],
                    rgba("#FFE27A", 150),
                )
            remplir(
                trace(
                    (x - 1.2 * r, y - 0.6 * r),
                    (x, y - 1.6 * r, x + 1.2 * r, y - 0.6 * r),
                    (x + 0.8 * r, y + 1.8 * r),
                    (x - 0.8 * r, y + 1.8 * r),
                ),
                degrade(0, y - r, 0, y + 1.8 * r, "#FFC23E", "#C8641E", "#6E8E3E"),
            )

    def colibri(x, y, e):
        """Étoile équatorienne, colibri des hauts páramos."""
        with repere(x, y, e):
            for i in range(9):  # aile lointaine
                plume(
                    0.6,
                    -1.4,
                    -118 + 9 * i,
                    7.0 - 0.25 * i,
                    1.0,
                    rgba("#7E9AC0", 190),
                    rgba("#E9F3FF", 120),
                )
            for i in range(4):
                plume(
                    -3.4,
                    1.6,
                    146 + 9 * i,
                    5.4,
                    0.95,
                    ("#1F3E4E", "#3E7E7E")[i % 2],
                    rgba("#D9F0F0", 130),
                )
            corps = trace(
                (3.0, -3.0),
                (0.6, -3.0, -2.4, -0.6, -4.2, 2.4),
                (-1.6, 2.6, 2.6, 1.6, 4.0, -1.0),
            )
            remplir(
                corps, degrade(-2, -2, 2, 2, "#2FA07E", "#4FC490", "#F7FBF4", "#D9E2EC")
            )
            ovale(
                4.2,
                -2.4,
                2.0,
                1.8,
                radial(3.6, -3.2, 3, "#B45AF2", "#6E2AC8", "#3A1480"),
            )
            remplir(
                trace((2.6, -0.9), (4.2, -0.2, 5.6, -1.0), (4.4, 0.4, 2.8, 0.2)),
                "#14121E",
            )
            trait(
                trace((5.9, -2.6), (8.4, -3.0, 10.6, -2.4), ferme=False),
                "#14121E",
                0.32,
            )
            ovale(5.0, -2.8, 0.36, 0.36, "#0A0810")
            ovale(4.9, -2.95, 0.12, 0.12, "#FFFFFF")
            for i in range(10):  # aile proche
                plume(
                    0.4,
                    -1.0,
                    -170 + 10 * i,
                    8.4 - 0.3 * abs(i - 4),
                    1.15,
                    (rgba("#4E6E9A", 225), rgba("#8EB0D2", 225))[i % 2],
                    rgba("#FFFFFF", 130),
                )

    # 1.9 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            for y, hb, c in (
                (0, h / 2, "#FFDD00"),
                (h / 2, h / 4, "#034EA2"),
                (3 * h / 4, h / 4, "#ED1C24"),
            ):
                painter.fillRect(QRectF(0, y, l, hb + 0.05), QColor(c))
            painter.translate(l / 2, 6.7)
            for s in (-1, 1):  # drapeaux et rameaux entourant l'écu
                for k, c in enumerate(("#FFDD00", "#034EA2", "#ED1C24")):
                    courbe(
                        s * 1.1,
                        2.4 - 0.2 * k,
                        s * (2.7 - 0.26 * k),
                        1.4,
                        s * (2.3 - 0.3 * k),
                        -1.4,
                        c,
                        0.42,
                    )
                ligne(s * 0.6, 2.6, s * 2.6, -1.9, "#8E6A2E", 0.13)
                courbe(s * 0.5, 2.6, s * 2.6, 1.0, s * 1.7, -1.0, "#3E9A3E", 0.22)
            ovale(0, 0.3, 1.32, 1.85, "#D9A62E")
            ovale(0, 0.3, 1.14, 1.66, "#8ECFF2")
            ecu = QPainterPath()
            ecu.addEllipse(QPointF(0, 0.3), 1.14, 1.66)
            with decoupe(ecu):
                remplir(
                    trace((-1.2, 0.6), (-0.2, -0.5), (0.2, -0.3), (1.2, 0.6)), "#7E9AB9"
                )
                remplir(
                    trace((-0.62, 0), (-0.2, -0.5), (0.2, -0.3), (0.5, 0)), "#FFFFFF"
                )
                remplir(rect(-1.2, 0.5, 2.4, 1.6), "#3E9A3E")
                remplir(trace((-1.2, 2), (0.2, 0.6), (0.5, 0.6), (0.4, 2)), "#2F8ED9")
                ovale(0, -0.9, 0.24, 0.24, "#FFE23E")
            for s in (-1, 1):  # condor aux ailes déployées
                remplir(
                    trace(
                        (0, -1.5),
                        (s * 1.0, -2.6, s * 2.7, -2.6),
                        (s * 2.4, -1.7, s * 1.3, -1.5),
                        (s * 0.6, -1.2, 0, -1.2),
                    ),
                    "#3A2A24",
                )
            ovale(0, -1.9, 0.42, 0.6, "#3A2A24")
            ovale(0.05, -2.3, 0.24, 0.2, "#FFFFFF")
            remplir(rect(-1.0, 2.3, 2.0, 0.5), "#A8742E")

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        cotopaxi()
        volee(((46, 26, 0.7), (49.4, 24.6, 0.55), (43, 24.8, 0.5)), "#4A5A8E")
        paramo()
        quito()
        basilique(13.6, 60, 0.82)
        chagra(42, 60.4, 0.84)
        rivage()
        opuntia(85, 81, 0.95)
        tortue(24.6, 95.0, 1.02, -1)
        fou_bleu(65.4, 90.6, 1.0, 1)
        iguane(84.4, 96.0, 0.98, 1)
        chuquiraga()
        colibri(79.6, 50.8, 0.98)
        assombrir_bords("#14183E", 95)
        drapeau()
    finally:
        painter.restore()
