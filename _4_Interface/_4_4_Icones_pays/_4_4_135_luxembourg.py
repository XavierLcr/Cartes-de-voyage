################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.135 – Luxembourg                                                         #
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


def draw_luxembourg_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Matin clair au Luxembourg : le château de Vianden domine sa vallée boisée, le
    pont Adolphe enjambe la Pétrusse devant les flèches de la cathédrale et le
    rocher du Bock. La Gëlle Fra tend sa couronne dorée, des danseurs d'Echternach
    avancent mouchoir en main et un roitelet huppé se perche parmi les roses,
    au-dessus d'une frise de sifflets d'argile et de fleurs.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (53.0, 23.0)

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

    # 1.2 -- Ciel et Ardennes --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#1E66C8", "#5EAEEA", "#BFE2F4", "#FFF0CC", "#FFE0A8"),
        )
        halo(*SOLEIL, 48, 34, "#FFF9D2", 235)
        rayons(*SOLEIL, 30, 114, "#FFFFE9", 44)
        ovale(*SOLEIL, 5.2, 5.2, "#FFFEF4")
        alea = random.Random(963)
        for x, y, l, h in ((38, 9, 11, 2.8), (72, 12, 10, 2.6), (12, 26, 9, 2.1)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF4DC", "#A4C4E6", alea, 28)

    def bois(points, base, tons, graine, r0, n):
        """Colline boisée : houppiers en petites voûtes, plus gros vers le bas."""
        alea = random.Random(graine)
        crete = lisser(points, 6)
        forme = trace((points[0][0], base), *crete, (points[-1][0], base))
        haut = min(y for _, y in crete)
        remplir(forme, degrade(0, haut, 0, base, *tons[:3]))
        with decoupe(forme):
            for _ in range(nombre(n)):
                x, y = alea.uniform(points[0][0], points[-1][0]), alea.uniform(
                    haut, base
                )
                r = (
                    r0
                    * alea.uniform(0.7, 1.2)
                    * (0.8 + 0.5 * (y - haut) / (base - haut))
                )
                courbe(
                    x - r,
                    y + 0.5 * r,
                    x,
                    y - r,
                    x + r,
                    y + 0.5 * r,
                    alea.choice(tons[3:]),
                    0.55 * r0,
                )

    def collines():
        bois(
            [
                (-4, 50),
                (10, 45),
                (24, 47),
                (40, 51),
                (56, 48),
                (74, 44),
                (88, 46),
                (104, 42),
            ],
            66,
            ("#A4CCC8", "#8EBEA8", "#7EAE92", "#C4E2CE", "#6E9E92"),
            1,
            0.8,
            200,
        )
        remplir(rect(26, 60, 40, 24), degrade(0, 60, 0, 82, "#7EB07E", "#4E9460"))
        halo(52, 58, 60, 6, "#FFFBE6", 170)
        bois(
            [(-4, 56), (4, 50.4), (14, 46.4), (24, 46.8), (33, 53), (44, 62)],
            74,
            ("#9EC872", "#5E9E5E", "#2E6E56", "#C4DE7E", "#3E7E56", "#7EB45E"),
            2,
            1.1,
            260,
        )

    # 1.3 -- Château de Vianden ------------------------------------------------

    def vianden(x, base, e):
        mur = ("#FFF6E4", "#EED9C4", "#B8A0AC", "#8E7A98")
        ardoise = ("#8E9CC4", "#5A6696", "#363E6E")
        with repere(x, base, e):
            remplir(
                trace((-17, 3), (-14, -1.4), (-4, -2.0), (8, -1.0), (16, 0.6), (19, 4)),
                degrade(0, -2, 0, 4, "#C4A898", "#8E7478"),
            )

            def corps(px, l, h, t, n):
                remplir(rect(px, -h, l, h + 1.6), degrade(px, 0, px + l, 0, *mur[:3]))
                remplir(
                    trace(
                        (px - 0.5, -h + 0.1),
                        (px + l * 0.14, -h - t),
                        (px + l * 0.86, -h - t),
                        (px + l + 0.5, -h + 0.1),
                    ),
                    degrade(px, 0, px + l, 0, *ardoise),
                )
                for k in range(n):
                    fx = px + l * (k + 0.5) / n
                    for fy in range(int(h / 3.6)):
                        yy = -h + 2.6 + 3.4 * fy
                        remplir(
                            trace(
                                (fx - 0.42, yy + 0.8),
                                (fx - 0.42, yy - 0.5),
                                (fx, yy - 1.1, fx + 0.42, yy - 0.5),
                                (fx + 0.42, yy + 0.8),
                            ),
                            "#4E4670",
                        )

            def tourelle(px, r, h, t):
                remplir(
                    rect(px - r, -h, 2 * r, h + 2.0),
                    degrade(px - r, 0, px + r, 0, *mur),
                )
                remplir(
                    trace(
                        (px - r * 1.35, -h + 0.2),
                        (px, -h - t),
                        (px + r * 1.35, -h + 0.2),
                    ),
                    degrade(px - r, 0, px + r, 0, *ardoise),
                )
                ligne(px, -h - t, px, -h - t - 1.4, "#363E6E", 0.18)
                for k in range(int(h / 4)):
                    remplir(rect(px - 0.26, -h + 1.6 + 3.4 * k, 0.52, 1.1), "#4E4670")

            corps(4.6, 11.4, 6.4, 3.4, 5)
            corps(-9.4, 9.0, 12.6, 5.4, 3)
            corps(-1.6, 8.4, 10.6, 5.8, 3)
            tourelle(-12.4, 1.9, 11.0, 5.4)
            tourelle(-1.0, 1.5, 16.4, 6.4)
            tourelle(7.6, 1.5, 12.0, 5.6)
            tourelle(16.6, 1.7, 5.4, 4.0)
            remplir(rect(-17.4, -3.4, 5.4, 6), degrade(-17.4, 0, -12, 0, *mur[:3]))
            for k in range(5):
                remplir(rect(-17.4 + 1.15 * k, -4.2, 0.7, 1.0), mur[1])

    # 1.4 -- Ville haute, pont Adolphe et Bock ---------------------------------

    def cathedrale(x, base, e):
        pierre = ("#FFF2DC", "#EBD2B8", "#A890A4")
        ardoise = ("#8E9CC4", "#5A6696", "#363E6E")
        with repere(x, base, e):
            remplir(rect(-9, -8.6, 18, 9), degrade(-9, 0, 9, 0, *pierre))
            remplir(
                trace((-9.6, -8.4), (-7, -12.6), (7, -12.6), (9.6, -8.4)),
                degrade(-9, 0, 9, 0, *ardoise),
            )
            for px, l, h, t in (
                (-6.4, 1.9, 12.6, 13.0),
                (6.2, 1.9, 12.6, 13.0),
                (0.6, 1.5, 13.4, 10.6),
            ):
                remplir(
                    rect(px - l, -h, 2 * l, h), degrade(px - l, 0, px + l, 0, *pierre)
                )
                remplir(
                    trace(
                        (px - l * 1.2, -h + 0.1),
                        (px - l * 0.5, -h - t * 0.32),
                        (px, -h - t),
                        (px + l * 0.5, -h - t * 0.32),
                        (px + l * 1.2, -h + 0.1),
                    ),
                    degrade(px - l, 0, px + l, 0, *ardoise),
                )
                ligne(px, -h - t, px, -h - t - 1.8, "#363E6E", 0.2)
                ligne(px - 0.5, -h - t - 1.1, px + 0.5, -h - t - 1.1, "#363E6E", 0.2)
                remplir(
                    trace(
                        (px - 0.6, -h + 4.2),
                        (px - 0.6, -h + 1.8),
                        (px, -h + 0.8, px + 0.6, -h + 1.8),
                        (px + 0.6, -h + 4.2),
                    ),
                    "#4E4670",
                )
            for k in range(6):
                remplir(
                    trace(
                        (-7.6 + 2.9 * k, -2.4),
                        (-7.6 + 2.9 * k, -5.0),
                        (-7.1 + 2.9 * k, -6.2, -6.6 + 2.9 * k, -5.0),
                        (-6.6 + 2.9 * k, -2.4),
                    ),
                    "#4E5E9E",
                )

    def ville_haute():
        alea = random.Random(1867)
        bois(
            [(43, 74), (48, 64), (56, 61.4), (72, 60.6), (88, 60.8), (104, 60)],
            84,
            ("#8EC26A", "#4E9658", "#2A6A54", "#BEDC7A", "#3E7E54", "#6EAE58"),
            4,
            1.15,
            230,
        )
        remplir(
            trace((66, 62.6), (66, 59.6), (102, 58.8), (102, 63.6)),
            degrade(0, 59, 0, 63, "#E9CDB4", "#A88C94"),
        )
        cathedrale(82.0, 59.6, 0.78)
        for x, l, h, c in (
            (67, 4.4, 5.4, "#FFE9C4"),
            (71.4, 4.0, 7.0, "#F6D2B4"),
            (89.6, 4.6, 6.4, "#FFF0DC"),
            (94.2, 4.6, 8.0, "#F2D8C0"),
            (98.8, 4.4, 6.4, "#FFE9C4"),
        ):
            remplir(
                rect(x, 60 - h, l, h),
                degrade(
                    x, 0, x + l, 0, mix(c, "#FFFFFF", 0.3), c, mix(c, "#6E5E8E", 0.32)
                ),
            )
            remplir(
                trace(
                    (x - 0.3, 60 - h + 0.1),
                    (x + 0.7, 60 - h - 2.6),
                    (x + l - 0.7, 60 - h - 2.6),
                    (x + l + 0.3, 60 - h + 0.1),
                ),
                degrade(x, 0, x + l, 0, "#7E8CB8", "#424A7A"),
            )
            for i in range(2):
                for j in range(3):
                    if 60 - h + 1.2 + 2.2 * i < 58.6:
                        remplir(
                            rect(
                                x + l * (0.16 + 0.27 * j),
                                60 - h + 1.2 + 2.2 * i,
                                0.6,
                                1.1,
                            ),
                            alea.choice(("#4E5E9E", "#FFE29A", "#4E5E9E")),
                        )

    def pont_adolphe():
        """Grande arche double de pierre, longtemps la plus grande du monde."""
        jour, moyen, nuit = "#FFF0D2", "#E9C8A4", "#9E8298"
        x1, x2, y = 30.0, 71.0, 61.4
        haut, bas = y - 1.4, 79.0
        masse = QPainterPath()
        masse.addPath(rect(x1, haut, x2 - x1, bas - haut))
        vide = trace(
            (38.2, bas + 1), (39.6, 64.6, 50.6, 64.4), (61.6, 64.6, 63.0, bas + 1)
        )
        masse = masse.subtracted(vide)
        for k in range(4):  # arcades de décharge
            for s in (-1, 1):
                cx = 50.6 + s * (8.6 + 2.75 * k)
                h = 65.4 + 0.7 * k
                if abs(cx - 50.6) < 17:
                    arche = trace(
                        (cx - 0.95, h),
                        (cx - 0.95, 64.0),
                        (cx, 62.8, cx + 0.95, 64.0),
                        (cx + 0.95, h),
                    )
                    masse = masse.subtracted(arche)
        remplir(masse, degrade(x1, 0, x2, 0, jour, moyen, "#D2AE9E", nuit))
        with decoupe(masse):
            for k in range(9):
                ligne(x1, 62.4 + 1.9 * k, x2, 62.4 + 1.9 * k, rgba("#8E6E7E", 60), 0.13)
        trait(
            trace(
                (38.2, bas + 1),
                (39.6, 64.6, 50.6, 64.4),
                (61.6, 64.6, 63.0, bas + 1),
                ferme=False,
            ),
            "#FFF9E6",
            0.72,
        )
        remplir(rect(x1 - 1, haut - 0.7, x2 - x1 + 2, 0.9), "#FFF9E6")
        for k in range(29):
            ligne(x1 + 1.45 * k, haut - 0.7, x1 + 1.45 * k, haut - 1.6, "#FFF9E6", 0.3)
        ligne(x1 - 1, haut - 1.7, x2 + 1, haut - 1.7, "#FFF9E6", 0.4)
        with repere(47.6, haut - 0.8, 1):  # tramway
            remplir(
                trace(
                    (-6, 0), (-6.6, -2.4, -5.0, -2.9), (5.4, -2.9), (6.8, -2.2, 6.4, 0)
                ),
                degrade(0, -3, 0, 0, "#FFFFFF", "#D2DAEA"),
            )
            remplir(rect(-5.4, -2.3, 11, 1.1), "#3E4E82")
            for k, c in enumerate(
                ("#EF3340", "#FF8E3E", "#FFD23E", "#3EB46E", "#00A3E0")
            ):
                remplir(rect(-5.6 + 2.3 * k, -0.9, 2.3, 0.5), c)
            for k in range(4):
                ligne(-3.2 + 2.2 * k, -2.3, -3.2 + 2.2 * k, -1.2, "#FFFFFF", 0.24)

    def vallee():
        alea = random.Random(8)
        bois(
            [
                (-4, 76),
                (12, 71.6),
                (28, 72.4),
                (40, 77.4),
                (54, 78.6),
                (66, 76.4),
                (84, 72.4),
                (104, 71.4),
            ],
            96,
            ("#C4DC7A", "#7EB85A", "#2E7E54", "#D9EC8E", "#5EA04E", "#8EC464"),
            6,
            0.62,
            150,
        )
        petrusse = trace(
            (49.4, 78.0),
            (52.8, 77.8),
            (54, 81, 48, 84.4),
            (40, 89, 46, 96),
            (32, 96),
            (32, 88, 44, 82.6),
            (50, 80, 49.4, 78.0),
        )
        trait(petrusse, "#E2D2A4", 0.9)
        remplir(petrusse, degrade(0, 78, 0, 95, "#C4EEF6", "#5EB8DA", "#2E86BE"))
        with decoupe(petrusse):
            vagues(79, 95, ("#FFFFFF", "#C4EEF6", "#2E7EB4"), alea, 60, 30, 56)
        herbes(
            300, (-1, 80, 101, 94), 2.6, ("#E9F29E", "#7EB84E", "#2E7E4E"), alea, 0.3
        )

    # 1.5 -- Gëlle Fra ---------------------------------------------------------

    def gelle_fra(x, base, e):
        or_ = ("#FFF6B8", "#FFD04E", "#C8862A")
        pierre = ("#FFF6E6", "#E2CDB8", "#9E8698")
        with repere(x, base, e):
            for l, h, y in ((4.4, 1.6, 0), (3.4, 4.0, -1.6), (2.2, 1.0, -5.6)):
                remplir(rect(-l, y - h, 2 * l, h), degrade(-l, 0, l, 0, *pierre))
            remplir(
                trace((-1.6, -6.6), (-1.0, -28.4), (1.0, -28.4), (1.6, -6.6)),
                degrade(-1.6, 0, 1.6, 0, *pierre),
            )
            for k in range(5):
                ligne(
                    -1.5 + 0.08 * k,
                    -10 - 4 * k,
                    1.5 - 0.08 * k,
                    -10 - 4 * k,
                    rgba("#8E7488", 120),
                    0.15,
                )
            ovale(0, -28.6, 1.3, 0.62, or_[1])
            robe = trace(
                (-0.95, -28.4),
                (-1.2, -32, -0.75, -35.0),
                (0.75, -35.0),
                (1.2, -32, 0.95, -28.4),
            )
            remplir(robe, degrade(-1.1, 0, 1.1, 0, *or_))
            for t in (-0.4, 0.1, 0.5):
                ligne(t, -34.4, t * 1.2, -28.6, rgba("#A8661E", 150), 0.14)
            ovale(0, -36.1, 0.62, 0.75, or_[1])
            for s in (-1, 1):
                courbe(s * 0.7, -34.8, s * 1.8, -34.6, s * 2.4, -35.8, or_[1], 0.5)
            couronne = QPainterPath()
            couronne.addEllipse(QPointF(0, -36.0), 2.6, 0.9)
            trait(couronne, or_[0], 0.42)
            for k in range(12):
                a = math.tau * k / 12
                plume(
                    2.6 * math.cos(a),
                    -36.0 + 0.9 * math.sin(a),
                    math.degrees(a) + 60,
                    0.85,
                    0.24,
                    or_[k % 2],
                )
            halo(0, -34, 4.4, 5, "#FFF6B8", 90)

    # 1.6 -- Danseurs d'Echternach ---------------------------------------------

    def danseur(x, y, e, peau, cheveux, femme=False, leve=1):
        with repere(x, y, e):
            ovale(0, 0.4, 3.8, 0.6, rgba("#1E5A3E", 140))
            bas = "#2A3262"
            if femme:
                for px, py in ((-0.8, -0.2), (1.6, -0.9)):
                    ligne(px, -3, px, py, "#F2C8A8", 0.75)
                    ovale(px + 0.35, py, 0.95, 0.42, "#241E3A")
                remplir(
                    trace(
                        (-1.7, -9.0), (-3.4, -2.6), (0, -1.6, 3.6, -2.8), (1.7, -9.0)
                    ),
                    degrade(-3, 0, 3, 0, "#4E5A9A", bas),
                )
            else:
                for pts in (
                    [(-0.8, -9), (-1.2, -4.4), (-1.6, -0.4)],
                    [(0.8, -9), (3.0 * leve, -6.2), (2.4 * leve, -2.4)],
                ):
                    remplir(ruban(lisser(pts, 6), (1.9, 1.5, 1.05)), bas)
                    ovale(pts[2][0] + 0.5, pts[2][1] + 0.3, 1.1, 0.48, "#1A1628")
            for pts in (
                [(-1.9, -15.2), (-4.4, -13.8), (-6.2, -11.8)],
                [(1.9, -15.2), (4.4, -13.8), (6.2, -11.8)],
            ):
                remplir(ruban(lisser(pts, 6), (1.5, 1.35, 0.95)), "#F2EEF6")
                ovale(*pts[2], 0.62, 0.62, peau)
            torse = trace(
                (-2.1, -16),
                (0, -15.2, 2.1, -16),
                (2.0, -12, 1.9, -8.6),
                (-1.9, -8.6),
                (-2.0, -12, -2.1, -16),
            )
            remplir(torse, degrade(-2, 0, 2, 0, "#FFFFFF", "#FFFFFF", "#D9D2E4"))
            for k in range(3):
                ovale(0, -14.0 + 1.6 * k, 0.17, 0.17, "#A8A0BE")
            remplir(rect(-0.55, -17.2, 1.1, 1.5), mix(peau, "#A8604E", 0.3))
            ovale(0, -18.8, 1.6, 1.9, peau)
            for s in (-0.55, 0.55):
                ovale(s, -18.8, 0.2, 0.24, "#241E3A")
            courbe(-0.5, -17.8, 0, -17.3, 0.5, -17.8, "#C8404E", 0.22)
            remplir(
                trace(
                    (-1.7, -18.6),
                    (-1.9, -21.2, 0, -21.1),
                    (1.9, -21.2, 1.7, -18.6),
                    (1.1, -20.0, 0, -20.0),
                    (-1.1, -20.0, -1.7, -18.6),
                ),
                cheveux,
            )
            if femme:
                remplir(
                    trace(
                        (1.3, -20.2), (3.4, -19.4, 2.7, -15.6), (1.7, -17.0, 1.4, -18.6)
                    ),
                    cheveux,
                )

    def mouchoir(x, y):
        remplir(
            trace(
                (x - 1.7, y - 0.7),
                (x, y + 0.2, x + 1.7, y - 0.7),
                (x + 0.9, y + 0.7),
                (x + 0.4, y + 2.2),
                (x - 0.2, y + 0.8),
                (x - 0.9, y + 1.9),
                (x - 1.0, y + 0.5),
            ),
            "#FFFFFF",
        )
        courbe(x - 1.4, y - 0.4, x, y + 0.6, x + 1.4, y - 0.4, "#D2C8E2", 0.17)

    # 1.7 -- Roitelet huppé et roses -------------------------------------------

    def rameau():
        branche(
            [(103, 82), (93, 85.4), (80, 85.8), (68, 88.6), (62, 93)],
            (1.9, 1.5, 1.2, 0.9, 0.5),
            "#4E4A3E",
            "#7E7452",
            "#C4B882",
            4,
        )
        for x, y, a in (
            (90, 85.4, -112),
            (82, 86, 70),
            (74, 87, -128),
            (68, 88.4, 118),
            (96.4, 84.4, 62),
            (99, 83, -100),
            (64.4, 91, -160),
            (86, 86, 118),
        ):
            for d, l in ((0, 4.4), (-46, 3.6), (46, 3.6)):  # folioles
                feuille(x, y, a + d, l, 1.0, "#2E8A4E", "#A8DC7E")
        for x, y, a in ((78, 86.4, 80), (93, 85, -70), (70, 88, -60)):
            remplir(
                trace(
                    (x - 0.5, y),
                    (
                        x + 0.7 * math.cos(math.radians(a)),
                        y + 1.5 * math.sin(math.radians(a)),
                    ),
                    (x + 0.5, y),
                ),
                "#A84E3E",
            )

    def rose(x, y, r, c=("#FFB4C4", "#F2486E", "#B8163E")):
        for a in (20, 92, 164, 236, 308):
            plume(x, y, a, r * 1.3, r * 0.2, "#3E8A4E")
        for k in range(3):
            n = (6, 5, 4)[k]
            rr = r * (1.0 - 0.27 * k)
            for i in range(n):
                a = math.radians(360 * i / n + 31 * k)
                px, py = x + 0.42 * rr * math.cos(a), y + 0.42 * rr * math.sin(a) * 0.92
                ovale(px, py, rr * 0.62, rr * 0.56, mix(c[1], c[2], 0.5))
                ovale(
                    px + 0.05 * rr,
                    py - 0.05 * rr,
                    rr * 0.55,
                    rr * 0.49,
                    degrade(0, y - rr, 0, y + rr, c[0], c[1]),
                )
        ovale(x, y, r * 0.34, r * 0.32, c[2])
        for k in range(3):
            courbe(
                x - r * (0.26 - 0.07 * k),
                y + r * 0.05,
                x,
                y - r * (0.34 - 0.1 * k),
                x + r * (0.26 - 0.07 * k),
                y + r * 0.06,
                c[0],
                r * 0.09,
            )

    def roitelet(x, y, e):
        olive, clair, nuit = "#9AA84E", "#F2ECCF", "#2A2436"
        with repere(x, y, e):
            for k in range(4):
                plume(
                    7.4,
                    -6.2 + 0.32 * k,
                    8 + 5 * k,
                    8.4 - 0.4 * k,
                    0.75,
                    (nuit, "#5E6440")[k % 2],
                    "#C4CC6E",
                )
            corps = trace(
                (-7.0, -9.0),
                (-6.0, -14.4, -0.6, -13.4),
                (5.4, -12.2, 8.6, -6.4),
                (6.0, -2.2, 0.4, -1.6),
                (-5.0, -1.4, -6.6, -4.8),
                (-7.6, -6.8, -7.0, -9.0),
            )
            remplir(corps, degrade(-3, -1, 3, -14, "#FFFBEA", clair, "#C4C27E", olive))
            with decoupe(corps):
                pelage(
                    [(-5, -5), (-1, -3.4), (4, -3.4)],
                    1.9,
                    1.2,
                    0.8,
                    0.7,
                    ("#FFFFFF", "#C4BC94"),
                    0.13,
                    3,
                    100,
                )
            for k in range(7):  # rémiges
                plume(
                    -1.6 + 0.7 * k,
                    -9.4 + 0.8 * k,
                    22 + 1.8 * k,
                    9.0 - 0.7 * k,
                    0.8,
                    (nuit, "#4E4E3E")[k % 2],
                    "#D9DC7E",
                )
            for r, (n, px, py) in enumerate(((6, -1.4, -9.0), (5, -1.8, -10.6))):
                for k in range(n):
                    plume(
                        px + 0.8 * k,
                        py + 0.72 * k,
                        30,
                        3.0,
                        0.85,
                        (
                            (nuit, "#4E4A3E")[k % 2]
                            if r == 0
                            else (olive, "#7E8A3E")[k % 2]
                        ),
                    )
            for r in range(2):  # doubles barres alaires
                for k in range(5):
                    ovale(
                        0.4 + 0.95 * k - 1.2 * r,
                        -7.0 + 0.85 * k - 1.0 * r,
                        0.7,
                        0.42,
                        "#FFFBEA",
                    )
            tete = trace(
                (-3.8, -11.4),
                (-2.6, -16.6, -6.4, -18.6),
                (-11.4, -20.0, -12.4, -14.8),
                (-12.8, -10.6, -9.4, -9.0),
                (-6.0, -8.0, -3.8, -11.4),
            )
            remplir(tete, degrade(-12, 0, -3, 0, "#F6F0DA", "#D9D4A4", olive))
            halo(-9.0, -14.0, 2.2, 2.2, "#FFFFFF", 200)
            remplir(
                trace(
                    (-11.8, -17.2),
                    (-9.4, -20.8, -5.4, -19.2),
                    (-3.2, -17.4, -3.4, -14.4),
                    (-5.0, -17.0, -7.6, -17.6),
                    (-9.8, -17.8, -11.8, -17.2),
                ),
                nuit,
            )
            remplir(
                trace(
                    (-11.2, -17.7),
                    (-9.0, -20.6, -5.6, -19.0),
                    (-4.0, -17.6, -3.8, -15.6),
                    (-5.6, -17.8, -8.0, -18.3),
                    (-9.8, -18.4, -11.2, -17.7),
                ),
                degrade(-11, 0, -4, 0, "#FFE43E", "#FF9A1E"),
            )
            for k in range(4):
                plume(
                    -8.6 + 1.2 * k,
                    -18.6 + 0.2 * k,
                    -58 + 12 * k,
                    2.4,
                    0.36,
                    ("#FFE43E", "#FF8E1E")[k % 2],
                )
            remplir(trace((-12.1, -14.8), (-15.6, -13.7), (-12.0, -13.4)), nuit)
            ligne(-12.2, -14.1, -15.0, -13.8, "#8E869E", 0.13)
            ovale(-9.2, -14.5, 1.12, 1.12, "#171222")
            ovale(-9.55, -14.95, 0.36, 0.36, "#FFFFFF")
            ovale(-8.8, -14.0, 0.17, 0.17, rgba("#FFFFFF", 170))
            courbe(-12.0, -12.6, -11.0, -11.8, -9.6, -11.6, nuit, 0.2)
            for px in (-1.8, 1.8):
                ligne(px, -1.8, px - 0.3, 0.7, "#A8763E", 0.52)
                for d in (-1.0, 0, 1.0):
                    courbe(
                        px - 0.3, 0.5, px + d, 0.4, px + d * 1.1, 1.7, "#A8763E", 0.46
                    )

    def frise():
        """Péckvillercher, oiseaux-sifflets d'argile de l'Éimaischen, et roses."""
        remplir(rect(-1, 94.2, 102, 7), "#1E5E9E")
        for y, c, h in (
            (94.2, "#FFFFFF", 0.45),
            (94.85, "#EF3340", 0.35),
            (99.2, "#EF3340", 0.35),
            (99.7, "#FFFFFF", 0.5),
        ):
            remplir(rect(-1, y, 102, h), c)
        for i in range(11):
            x = 9.6 * i + 2.2
            c = ("#E28A52", "#FFF0D6", "#F2C24E")[i % 3]
            with repere(x, 97.3, 0.86, 0, -1 if i % 2 else 1):
                remplir(
                    trace(
                        (-3.6, -0.9),
                        (-2.4, -1.5, -1.6, -0.9),
                        (-0.6, -0.6, 0.6, -1.2),
                        (0.7, -2.4, 1.9, -2.3),
                        (2.7, -2.2, 2.7, -1.4),
                        (3.5, -1.1),
                        (2.7, -0.8),
                        (2.6, 1.2, 0.6, 1.5),
                        (-1.6, 1.6, -2.4, 0.1),
                        (-3.4, 0.1, -3.6, -0.9),
                    ),
                    c,
                )
                ovale(1.9, -1.5, 0.2, 0.2, "#241E3A")
                courbe(-1.0, 0.3, 0.2, 1.1, 1.4, 0.0, "#8E3A2E", 0.27)
                for k in range(3):
                    ovale(-0.7 + 0.7 * k, -0.3 + 0.12 * k, 0.17, 0.17, "#8E3A2E")
            cx = x + 4.8
            corolle(cx, 97.2, 1.25, 5, -90, "#FF8EA4", "#FFE9A4", 0.5)
            ovale(cx, 97.2, 0.34, 0.34, "#FFD23E")
            for s in (-1, 1):
                plume(cx + s * 1.1, 97.5, 90 - s * 68, 1.2, 0.36, "#7ED28E")

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 12.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#EF3340", "#FFFFFF", "#00A3E0")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3 + 0.02), QColor(c))

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        collines()
        vianden(18.6, 47.0, 0.94)
        volee(((40, 28, 0.6), (43, 26, 0.45), (66, 24, 0.5)), "#4E6EA8")
        ville_haute()
        pont_adolphe()
        vallee()
        gelle_fra(91.0, 77.0, 0.96)
        for x, p, c, f, s in (
            (5.4, "#F6CFAE", "#6E4A32", False, 1),
            (15.6, "#F9DCC2", "#E2B45E", True, 1),
            (25.8, "#C89A72", "#2A1E22", False, 1),
            (36.0, "#F6CFAE", "#A85E32", True, 1),
        ):
            danseur(x, 91.6, 0.86, p, c, f, s)
        for x in (10.5, 20.7, 30.9):
            mouchoir(x, 81.6)
        rameau()
        for x, y, r in (
            (61.6, 90.4, 3.6),
            (97.6, 87.4, 3.9),
            (88.6, 90.8, 2.9),
            (71.0, 92.0, 2.4),
        ):
            rose(x, y, r)
        roitelet(79.6, 84.2, 1.16)
        frise()
        assombrir_bords("#1A2A5E", 80)
        drapeau()
    finally:
        painter.restore()
