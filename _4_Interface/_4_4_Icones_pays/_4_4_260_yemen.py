################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.260 – Yémen                                                              #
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


def draw_yemen_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Matin limpide au Yémen : Dar al-Hajar, le « palais du rocher », dresse ses étages
    de brique brodés de blanc au-dessus des terrasses ; au loin, les tours de terre
    de Shibam et la mer de Socotra. Sous un dragonnier marche un léopard d'Arabie ;
    un homme portant la jambiya verse le café, près d'un gros-bec de Socotra perché
    sur un caféier. La frise reprend les vitraux en demi-lune, les « qamariya ».

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (57.0, 20.0)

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

    # 1.2 -- Ciel, montagnes en terrasses et mer -------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#1E52B4", "#3E9AE0", "#9EDCEE", "#FFEFC4", "#FFCE94"),
        )
        halo(*SOLEIL, 50, 34, "#FFF6B4", 235)
        rayons(*SOLEIL, 36, 122, "#FFFDDE", 54)
        ovale(*SOLEIL, 5.8, 5.8, "#FFFEEE")
        alea = random.Random(1986)
        for x, y, l, h in ((44, 7, 9, 2.2), (92, 11, 11, 2.8), (6, 27, 8, 2.0)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0CE", "#7EB6DE", alea, 30)

    def montagnes():
        for pts, tons in (
            (
                (
                    (-2, 46),
                    (8, 40),
                    (16, 42),
                    (26, 37),
                    (38, 43),
                    (48, 47),
                    (58, 45),
                    (68, 48),
                    (80, 45.6),
                    (102, 48),
                ),
                ("#A8B0DA", "#C8B8D2", "#F2D2BE"),
            ),
            (
                (
                    (-2, 53),
                    (10, 47),
                    (22, 50),
                    (36, 47.4),
                    (48, 52),
                    (60, 53.6),
                    (70, 55),
                    (102, 55.6),
                ),
                ("#A88AB4", "#C89E9E", "#E9C096"),
            ),
        ):
            crete = lisser(pts, 6)
            remplir(trace((-2, 62), *crete, (102, 62)), degrade(0, 38, 0, 60, *tons))
            for (x, y), _ in zip(crete[2::5], range(20)):
                courbe(
                    x, y + 0.4, x - 1.0, y + 4, x - 3.4, y + 10, rgba(tons[0], 90), 0.42
                )
        halo(50, 57, 60, 4, "#FFF2D2", 170)

    def mer():
        alea = random.Random(12)
        remplir(
            rect(44, 55.4, 58, 20),
            degrade(0, 55, 0, 70, "#BEF0EA", "#4EC4D2", "#1E94BE"),
        )
        vagues(56, 72, ("#FFFFFF", "#CFF9F2", "#1882AE"), alea, 110, 52, 101)
        voilier(93.4, 60.0, 0.5, "#FFF6E2", "#F2C07A", "#7E4632", "#1882AE")

    def terrasses():
        """Cultures en gradins de Haraz, soutenues par des murets."""
        alea = random.Random(2400)
        versant = trace(
            (-2, 84),
            (-2, 56.6),
            (30, 57),
            (46, 57.2, 56, 58.6),
            (66, 61, 71, 67.4),
            (75, 73, 78, 84),
        )
        remplir(versant, degrade(0, 57, 0, 80, "#B4D66E", "#6EA850"))
        with decoupe(versant):
            for k in range(9):
                y = 58.4 + 0.9 * k + 0.17 * k * k
                pts = lisser(
                    [
                        (-4, y + 0.6),
                        (12, y - 0.9 + 0.5 * math.sin(k)),
                        (30, y + 0.9),
                        (48, y - 0.6 + 0.6 * math.cos(k)),
                        (80, y + 1.0),
                    ],
                    6,
                )
                forme = trace((-4, 84), *pts, (80, 84))
                remplir(
                    forme,
                    degrade(
                        0,
                        y - 1,
                        0,
                        y + 5,
                        ("#CFE87E", "#A8D466", "#8EC45A")[k % 3],
                        ("#7EB452", "#5E9E4A", "#6EAE4E")[k % 3],
                    ),
                )
                for a, b in zip(pts, pts[1:]):
                    ligne(*a, *b, "#E2BE8E", 0.5 + 0.05 * k)
                    ligne(
                        a[0], a[1] + 0.5, b[0], b[1] + 0.5, rgba("#8E5E46", 170), 0.24
                    )
                for _ in range(nombre(13)):
                    x = alea.uniform(-2, 70)
                    ovale(
                        x,
                        y + 1.0,
                        0.75,
                        0.5,
                        alea.choice(("#3E8E46", "#5EAE4E", "#2E7A44")),
                    )
                    ovale(x - 0.2, y + 0.8, 0.32, 0.2, "#D2F08E")

    def shibam(x, y, e):
        """Gratte-ciel de terre crue de l'Hadramaout."""
        alea = random.Random(1532)
        with repere(x, y, e):
            halo(0, 0.6, 20, 1.6, "#8E5E3E", 150)
            for rang, (n, h1, h2, c) in enumerate(
                (
                    (9, 13, 18, ("#EEC08E", "#C48A62")),
                    (10, 9, 14.6, ("#F9D9A8", "#D29A6A")),
                    (11, 6, 10, ("#FFE6BE", "#E2AE78")),
                )
            ):
                for k in range(n):
                    l = alea.uniform(3.2, 4.2)
                    px = -17 + 34 * (k + 0.5) / n - l / 2
                    h = alea.uniform(h1, h2) - 0.012 * (px + l / 2) ** 2
                    b = 0.5 * rang
                    remplir(
                        trace(
                            (px, b),
                            (px + 0.24, b - h),
                            (px + l - 0.24, b - h),
                            (px + l, b),
                        ),
                        degrade(px, 0, px + l, 0, c[0], c[1]),
                    )
                    remplir(rect(px + 0.2, b - h - 0.1, l - 0.4, 1.4), "#FFFBF0")
                    for j in range(int((h - 2) / 2.1)):
                        for i in range(3):
                            remplir(
                                rect(
                                    px + l * (0.2 + 0.24 * i),
                                    b - h + 2.2 + 2.0 * j,
                                    0.42,
                                    0.95,
                                ),
                                "#7E4A3A",
                            )

    # 1.3 -- Dar al-Hajar ------------------------------------------------------

    def fenetre(px, y, l, vitrail):
        """Ouverture à encadrement de gypse, surmontée d'une qamariya."""
        remplir(
            trace(
                (px - l * 0.72, y + l * 1.5),
                (px - l * 0.72, y - l * 0.1),
                (px - l * 0.7, y - l * 1.06, px, y - l * 1.12),
                (px + l * 0.7, y - l * 1.06, px + l * 0.72, y - l * 0.1),
                (px + l * 0.72, y + l * 1.5),
            ),
            "#FFFBF2",
        )
        remplir(rect(px - l * 0.45, y + l * 0.12, l * 0.9, l * 1.2), "#4E342E")
        ligne(px, y + l * 0.12, px, y + l * 1.3, "#C89468", l * 0.1)
        remplir(
            trace(
                (px - l * 0.46, y - l * 0.1),
                (px - l * 0.46, y - l * 0.8, px, y - l * 0.84),
                (px + l * 0.46, y - l * 0.8, px + l * 0.46, y - l * 0.1),
            ),
            vitrail,
        )
        for a in (-125, -90, -55):
            t = math.radians(a)
            ligne(
                px,
                y - l * 0.12,
                px + l * 0.6 * math.cos(t),
                y - l * 0.12 + l * 0.62 * math.sin(t),
                "#FFFBF2",
                l * 0.07,
            )

    def tour_brique(x1, x2, haut, bas, etages, n, graine):
        alea = random.Random(graine)
        l = x2 - x1
        mur = rect(x1, haut, l, bas - haut)
        remplir(mur, degrade(x1, 0, x2, 0, "#F6B880", "#D28A5C", "#8E5048"))
        with decoupe(mur):
            for _ in range(nombre(int(l * (bas - haut) * 0.9))):
                remplir(
                    rect(alea.uniform(x1, x2), alea.uniform(haut, bas), 0.8, 0.3),
                    rgba(alea.choice(("#FFD9A8", "#8E4A3E", "#E29E6C")), 130),
                )
        pas = (bas - haut) / etages
        for r in range(etages):
            y = haut + pas * r
            remplir(rect(x1, y - 0.18, l, 0.44), "#FFFBF2")  # frises de gypse
            m = max(4, int(l / 0.8))
            for k in range(m):
                px = x1 + l * (k + 0.5) / m
                remplir(
                    trace((px - 0.36, y + 0.26), (px, y + 0.86), (px + 0.36, y + 0.26)),
                    "#FFFBF2",
                )
            t = min(1.32, 0.34 * pas)
            for k in range(n):
                fenetre(
                    x1 + l * (k + 0.5) / n,
                    y + pas * 0.56,
                    t,
                    ("#3EB4D2", "#F2B43E", "#E2503E", "#4EB46E")[(k + r + graine) % 4],
                )
        m = max(3, round(l / 1.3))
        for k in range(m):  # merlons blancs
            px = x1 + l * (k + 0.5) / m
            remplir(
                trace(
                    (px - 0.5, haut),
                    (px - 0.5, haut - 0.8),
                    (px, haut - 1.7),
                    (px + 0.5, haut - 0.8),
                    (px + 0.5, haut),
                ),
                "#FFFBF2",
            )

    def rocher_palais():
        alea = random.Random(1920)
        roc = trace(
            (7.0, 80),
            (5.0, 72, 9.0, 66),
            (6.8, 60, 11.0, 54.6),
            (10.4, 50.4, 14, 47.6),
            (30, 44),
            (41.0, 45.4),
            (45.6, 49.0, 43.4, 53.4),
            (47.6, 57.4, 44.4, 62.0),
            (47.0, 67.0, 44.0, 71.0),
            (47.0, 76, 46.0, 80),
        )
        remplir(roc, degrade(7, 0, 46, 0, "#FFDCA8", "#E29E6A", "#A8604E", "#7E4448"))
        with decoupe(roc):
            for k in range(22):  # strates arrondies
                y = 47 + 1.55 * k + alea.uniform(-0.4, 0.4)
                pts = lisser(
                    [
                        (3, y + 1),
                        (14, y + alea.uniform(-1, 1)),
                        (26, y + 1.2),
                        (38, y + alea.uniform(-1, 1)),
                        (50, y + 1),
                    ],
                    5,
                )
                remplir(
                    ruban(pts, (0.4, 1.0, 0.5, 1.2, 0.4)),
                    rgba(("#FFF0CC", "#8E4A42", "#F2B47A")[k % 3], 105),
                )
            for _ in range(nombre(24)):
                x, y = alea.uniform(6, 46), alea.uniform(50, 76)
                courbe(
                    x,
                    y,
                    x + alea.uniform(-1, 1),
                    y + 2.4,
                    x + alea.uniform(-1.4, 1.4),
                    y + 5,
                    rgba("#6E3440", 130),
                    0.36,
                )

    def dar_al_hajar():
        rocher_palais()
        tour_brique(28.0, 41.6, 25.0, 47.6, 4, 3, 1)
        tour_brique(33.4, 41.6, 18.8, 35.4, 3, 2, 2)
        tour_brique(14.6, 24.0, 33.4, 55.0, 4, 2, 3)
        tour_brique(21.0, 32.6, 22.4, 50.0, 5, 3, 4)
        tour_brique(24.4, 30.4, 18.8, 23.2, 1, 2, 5)
        tour_brique(9.6, 16.8, 45.0, 62.6, 3, 2, 6)
        tour_brique(36.6, 43.4, 40.4, 51.8, 2, 2, 7)
        # Enceinte basse et portail
        tour_brique(5.6, 14.2, 66.6, 77.0, 1, 2, 8)
        tour_brique(14.0, 41.0, 71.0, 77.6, 1, 6, 9)
        remplir(
            trace(
                (24.6, 77.6),
                (24.6, 73.6),
                (24.8, 71.6, 27, 71.2),
                (29.2, 71.6, 29.4, 73.6),
                (29.4, 77.6),
            ),
            "#FFFBF2",
        )
        remplir(
            trace(
                (25.4, 77.6),
                (25.4, 74.0),
                (25.6, 72.4, 27, 72.0),
                (28.4, 72.4, 28.6, 74.0),
                (28.6, 77.6),
            ),
            degrade(0, 72, 0, 77.6, "#6E3E32", "#A8683E"),
        )

    # 1.4 -- Dragonnier de Socotra ---------------------------------------------

    def dragonnier(x, y, e):
        """Arbre national : parasol de feuilles raides sur une ramure en éventail."""
        alea = random.Random(77)
        bois = ("#7E5A56", "#C0A08C", "#F2DDC2")
        with repere(x, y, e):
            halo(2, 0.4, 16, 1.6, "#6E3E32", 170)
            dessous = trace(
                (-19.4, -26.6),
                (-10, -21.8, 0, -21.4),
                (10, -21.8, 19.4, -26.6),
                (0, -32, -19.4, -26.6),
            )
            remplir(dessous, degrade(0, -30, 0, -21, "#12503E", "#1E6E4A"))
            branche([(-0.6, 1.0), (0.4, -6.0), (0, -12.4)], (5.4, 3.8, 3.6), *bois, 1)
            for bx, by, cx, cy, l in (
                (-16.4, -26.0, -7.6, -17.4, 1.7),
                (-10.8, -26.4, -4.8, -18.4, 1.9),
                (-4.8, -27.0, -2.4, -19.0, 1.7),
                (0.6, -27.4, 0.2, -19.4, 1.8),
                (6.0, -27.0, 2.8, -19.0, 1.7),
                (11.6, -26.4, 5.2, -18.2, 1.9),
                (16.8, -26.0, 8.0, -17.2, 1.7),
            ):
                branche(
                    [(0.18 * cx, -10.6), (cx, cy), (bx, by)],
                    (l, 0.72 * l, 0.36),
                    *bois,
                    int(20 + bx)
                )
                for d in (-1.9, 1.9):
                    courbe(
                        cx + 0.4 * (bx - cx),
                        cy + 0.4 * (by - cy),
                        bx + 0.4 * d,
                        by + 2.0,
                        bx + d,
                        by - 0.4,
                        "#B0907E",
                        0.42,
                    )
            remplir(
                trace(
                    (-5.4, 2.4),
                    (-4.6, 0.2, -1.6, 0.4),
                    (1.4, -0.4, 3.6, 0.6),
                    (5.4, 1.0, 5.8, 2.6),
                    (0, 3.4, -5.4, 2.4),
                ),
                degrade(0, 0, 0, 3, "#F6BE7C", "#EEAE6E"),
            )
            dome = trace(
                (-20.6, -26.4),
                (-19.0, -32.6, -9, -35.8),
                (0, -38.0, 9, -35.8),
                (19.0, -32.6, 20.6, -26.4),
                (15, -25.0, 10, -25.6),
                (5, -24.6, 0, -25.2),
                (-5, -24.6, -10, -25.6),
                (-15, -25.0, -20.6, -26.4),
            )
            remplir(dome, degrade(0, -37, 0, -25, "#6EB452", "#2E8A4A", "#12573E"))
            for _ in range(nombre(330)):  # rosettes de feuilles en épée
                px = alea.uniform(-19.8, 19.8)
                haut = -36.6 + 0.024 * px * px
                py = alea.uniform(haut, -26.0)
                a = math.radians(-90 + 2.4 * px + alea.uniform(-34, 34))
                l = alea.uniform(1.3, 2.4)
                ligne(
                    px,
                    py,
                    px + l * math.cos(a),
                    py + l * math.sin(a),
                    alea.choice(
                        ("#C4E67E", "#5EB04E", "#2E7E46", "#8ECB62", "#12573E")
                    ),
                    0.3,
                )

    # 1.5 -- Premier plan ------------------------------------------------------

    def sol():
        alea = random.Random(6)
        forme = trace(
            (-2, 97),
            (-2, 78.6),
            (16, 76.4, 36, 77.6),
            (58, 74.6, 72, 70.4),
            (86, 67.4, 102, 68.4),
            (102, 97),
        )
        remplir(forme, degrade(0, 68, 0, 95, "#FFD08A", "#E2945A", "#A85C46"))
        with decoupe(forme):
            for _ in range(nombre(110)):
                x, y = alea.uniform(-1, 101), alea.uniform(70, 95)
                t = 0.3 + (y - 66) / 30
                ovale(
                    x,
                    y,
                    1.3 * t,
                    0.42 * t,
                    rgba(alea.choice(("#FFE9BE", "#8E4A3E", "#C8784E")), 150),
                )
            for _ in range(nombre(40)):
                x, y = alea.uniform(-1, 101), alea.uniform(72, 93)
                courbe(x - 3, y, x, y - 0.8, x + 3, y, rgba("#8E4A3E", 90), 0.24)
        for x, y, rx, ry in (
            (52, 78.4, 2.6, 1.6),
            (97.6, 73.4, 4.0, 2.6),
            (68.6, 74.4, 2.2, 1.3),
            (47.6, 79.6, 1.6, 1.0),
        ):
            rocher(x, y, rx, ry, "#FFDCA8", "#C8845C", "#7E4848", alea)
        herbes(46, (46, 78, 101, 84), 2.0, ("#D9D27E", "#7EA24E", "#4E7E46"), alea, 0.6)

    def rosette(x, y, r, a):
        with repere(x, y, r, a):
            ovale(0, 0, 0.72, 0.6, rgba("#C87E3A", 170))
            for k in range(5):
                b = math.radians(72 * k)
                ovale(0.84 * math.cos(b), 0.74 * math.sin(b), 0.4, 0.33, "#3A2020")

    def leopard(x, y, e):
        """Léopard d'Arabie, animal national, en marche."""
        or_, fauve, creme, ombre, nuit = (
            "#FFE2A6",
            "#F2BE72",
            "#FFF6E4",
            "#C48A52",
            "#3A2020",
        )
        alea = random.Random(2008)
        with repere(x, y, e):
            halo(0, 0.4, 19, 1.5, "#6E2E2E", 200)
            queue = lisser(
                [
                    (13.0, -12.0),
                    (18.0, -10.8),
                    (20.4, -5.4),
                    (24.2, -3.4),
                    (26.6, -6.4),
                ],
                9,
            )
            forme = ruban(queue, (2.4, 2.0, 1.8, 1.7, 1.5))
            remplir(forme, degrade(0, -13, 0, -2, or_, fauve, ombre))
            with decoupe(forme):
                for i in range(5, len(queue), 3):
                    ovale(*queue[i], 0.55, 1.0, nuit)
            ovale(*queue[-1], 0.85, 0.85, nuit)
            for membre in (
                (
                    (-10.4, -9.6),
                    (-13.6, -6.4, -16.6, -3.2),
                    (-18.8, -2.4, -19.4, -0.9),
                    (-19.4, 0.3, -18.6, 0.3),
                    (-15.2, 0.2),
                    (-13.2, -2.4, -9.4, -4.4),
                    (-6.4, -6.6, -6.4, -9.6),
                ),
                (
                    (4.6, -9.6),
                    (3.6, -6.2, 2.2, -4.2),
                    (1.0, -2.2, -0.8, -1.0),
                    (-1.4, 0.3, -0.6, 0.3),
                    (3.0, 0.3),
                    (5.4, -2.4, 7.6, -4.4),
                    (9.6, -7, 9.6, -9.6),
                ),
            ):
                pate = trace(*membre)
                remplir(pate, degrade(0, -10, 0, 0, "#D9A05E", "#C48A52", "#E2B47A"))
                with decoupe(pate):
                    for _ in range(9):
                        ovale(
                            alea.uniform(-18, 9), alea.uniform(-8, -1), 0.42, 0.34, nuit
                        )
            corps = trace(
                (-13.4, -10.4),
                (-13.0, -15.6, -7.6, -15.2),
                (-1.6, -13.8, 4.6, -14.8),
                (10.4, -15.9, 14.0, -12.6),
                (15.6, -9.6, 13.4, -6.8),
                (8.0, -7.4, 2.0, -6.2),
                (-4.0, -4.8, -9.4, -5.6),
                (-13.4, -6.4, -13.4, -10.4),
            )
            remplir(corps, degrade(0, -15.6, 0, -5, or_, fauve, creme))
            with decoupe(corps):
                halo(0, -5.6, 11, 1.3, creme, 220)
                halo(-1, -15.0, 11, 0.9, "#FFF4D2", 170)
            for membre in (
                (
                    (-12.9, -11.0),
                    (-13.8, -7.2, -12.2, -4.4),
                    (-11.9, -2.6, -12.6, -1.2),
                    (-14.8, -1.0, -15.2, 0.2),
                    (-14.8, 0.8, -14.2, 0.7),
                    (-10.4, 0.7),
                    (-9.6, -2.0, -9.2, -4.4),
                    (-7.0, -7.8, -7.2, -11.2),
                    (-10, -14.6, -12.9, -11.0),
                ),
                (
                    (7.0, -11.6),
                    (6.0, -8.0, 8.6, -5.8),
                    (10.8, -4.4, 10.4, -2.4),
                    (10.0, -1.2, 8.4, -0.9),
                    (7.4, 0.2, 8.0, 0.7),
                    (12.6, 0.7),
                    (13.2, -1.8, 13.2, -4.0),
                    (16.0, -7.4, 14.6, -11.4),
                    (11.0, -15.8, 7.0, -11.6),
                ),
            ):
                pate = trace(*membre)
                remplir(pate, degrade(0, -14, 0, 0, rgba(fauve, 0), fauve, or_, creme))
                with decoupe(pate):
                    for _ in range(34):
                        px, py = alea.uniform(-14, 16), alea.uniform(-7.0, -1.2)
                        ovale(px, py, 0.5, 0.42, nuit)
                        ovale(
                            px + (1.6 if px < 0 else -1.6), py - 0.9, 0.42, 0.36, nuit
                        )
            pochoir = corps.united(
                trace((6.4, -12), (7.0, -7.4), (9.4, -6.0), (15.4, -6.6), (14.6, -12))
            ).united(trace((-13.2, -11), (-13.0, -6.6), (-8.4, -6.6), (-7.2, -11)))
            with decoupe(pochoir):
                for j in range(4):
                    for i in range(12):
                        px, py = -12.6 + 2.35 * i + 1.17 * (j % 2), -13.4 + 2.05 * j
                        rosette(
                            px + alea.uniform(-0.3, 0.3),
                            py + alea.uniform(-0.3, 0.3),
                            0.96 - 0.12 * (j == 3),
                            30 * i + 20 * j,
                        )
            courbe(7.0, -10.4, 6.6, -7.8, 8.6, -5.8, rgba(ombre, 200), 0.3)
            courbe(-7.4, -10.6, -7.2, -7.6, -9.2, -4.6, rgba(ombre, 200), 0.3)
            for px in (-14.4, -12.9, 8.6, 10.2, -18.4, -17.0):
                courbe(px, 0.6, px - 0.2, -0.1, px + 0.3, -0.5, ombre, 0.2)
            # Encolure et tête de trois quarts
            remplir(
                trace(
                    (-7.4, -15.0),
                    (-12.0, -17.8, -16.0, -18.4),
                    (-19.0, -15.0, -16.6, -11.0),
                    (-14.0, -8.4, -10.4, -8.0),
                    (-7.4, -10.6, -7.4, -15.0),
                ),
                degrade(-18, 0, -7, 0, creme, or_, rgba(fauve, 0)),
            )
            for px, py in (
                (-10.6, -15.0),
                (-12.2, -16.2),
                (-9.6, -12.8),
                (-12.0, -10.2),
                (-10.4, -10.6),
                (-13.4, -9.4),
            ):
                ovale(px, py, 0.5, 0.42, nuit)
            with repere(-16.0, -15.6, 0.98, 4):
                for s in (-1, 1):
                    ovale(4.0 * s, -4.5, 1.7, 1.65, fauve)
                    ovale(4.0 * s, -4.3, 1.0, 1.0, "#8E4E3E")
                tete = trace(
                    (0, -5.6),
                    (3.2, -5.6, 4.8, -2.6),
                    (5.8, -0.2, 5.1, 1.7),
                    (4.1, 4.1, 2.4, 4.9),
                    (0, 6.0, -2.4, 4.9),
                    (-4.1, 4.1, -5.1, 1.7),
                    (-5.8, -0.2, -4.8, -2.6),
                    (-3.2, -5.6, 0, -5.6),
                )
                remplir(tete, degrade(0, -5.6, 0, 5, or_, fauve, or_))
                with decoupe(tete):
                    for s in (-1, 1):
                        halo(1.6 * s, 3.2, 2.5, 2.0, "#FFFFFF", 250)
                        halo(2.2 * s, -2.3, 1.4, 0.7, "#FFFFFF", 200)
                        for px, py, r in (
                            (0.6, -4.6, 0.32),
                            (1.7, -4.2, 0.36),
                            (2.9, -3.5, 0.38),
                            (0.5, -3.5, 0.27),
                            (1.4, -3.2, 0.27),
                            (4.1, -1.4, 0.38),
                            (4.5, 0.4, 0.36),
                            (4.0, 1.8, 0.34),
                            (3.2, 0.9, 0.27),
                            (3.3, 2.9, 0.28),
                        ):
                            ovale(px * s, py, r, r * 0.8, nuit)
                        courbe(
                            0.95 * s, -0.5, 0.75 * s, 0.6, 0.95 * s, 1.5, ombre, 0.27
                        )
                for s in (-1, 1):
                    remplir(
                        trace(
                            (0.85 * s, -0.2),
                            (2.0 * s, -2.0, 3.5 * s, -1.4),
                            (3.0 * s, 0.4, 0.85 * s, -0.2),
                        ),
                        nuit,
                    )
                    ovale(2.2 * s, -0.8, 0.8, 0.68, "#8ED2B4")
                    ovale(2.15 * s, -0.8, 0.35, 0.41, "#140A12")
                    ovale(2.15 * s - 0.27, -1.05, 0.19, 0.19, "#FFFFFF")
                remplir(
                    trace(
                        (-1.1, 1.6),
                        (0, 1.1, 1.1, 1.6),
                        (0.7, 2.6, 0, 2.8),
                        (-0.7, 2.6, -1.1, 1.6),
                    ),
                    "#D2707A",
                )
                ligne(0, 2.8, 0, 3.4, nuit, 0.2)
                for s in (-1, 1):
                    courbe(0, 3.4, 0.9 * s, 4.2, 1.9 * s, 3.6, nuit, 0.22)
                    for k in range(3):
                        ovale(
                            s * (1.35 + 0.5 * k), 2.6 + 0.3 * (k % 2), 0.13, 0.13, nuit
                        )
                        courbe(
                            s * (1.5 + 0.4 * k),
                            2.8,
                            s * 4.5,
                            2.2 + 0.7 * k,
                            s * 7.0,
                            2.6 + 1.1 * k,
                            rgba("#FFFFFF", 235),
                            0.13,
                        )

    def homme(x, y, e):
        """Yéménite à la jambiya, versant le café d'une jabana de terre cuite."""
        peau = "#B87C54"
        with repere(x, y, e):
            halo(0, 0.4, 6.4, 0.9, "#6E2E2E", 190)
            for px in (-1.5, 1.5):
                remplir(rect(px - 0.6, -3.6, 1.2, 3.2), peau)
                remplir(
                    trace(
                        (px - 0.9, -0.5),
                        (px + 0.9, -0.5),
                        (px + 1.7, 0.5),
                        (px - 1.0, 0.5),
                    ),
                    "#7E4632",
                )
            futa = trace(
                (-3.0, -13.0),
                (3.0, -13.0),
                (4.2, -8, 4.0, -3.0),
                (0, -2.0, -4.0, -3.0),
                (-4.2, -8, -3.0, -13.0),
            )
            remplir(futa, degrade(-4, 0, 4, 0, "#FFFFFF", "#F0E6DE", "#B8A4B4"))
            with decoupe(futa):
                for yy, c in ((-4.4, "#C8323E"), (-5.4, "#1E7E72"), (-6.2, "#C8323E")):
                    courbe(-5, yy, 0, yy + 1.1, 5, yy, c, 0.44)
                for px in (-1.6, 0.6, 2.2):
                    courbe(
                        px, -12, px + 0.4, -8, px + 0.8, -3, rgba("#8E7A94", 120), 0.26
                    )
            torse = trace(
                (-3.1, -12.6),
                (-3.8, -18.2, -2.9, -20.4),
                (0, -21.2, 2.9, -20.4),
                (3.8, -18.2, 3.1, -12.6),
            )
            remplir(torse, "#FFFFFF")
            for s in (-1, 1):  # veste ouverte
                remplir(
                    trace(
                        (1.0 * s, -21.0),
                        (3.0 * s, -20.4),
                        (4.0 * s, -18.0, 3.5 * s, -12.0),
                        (1.5 * s, -12.0),
                        (1.2 * s, -17, 1.0 * s, -21.0),
                    ),
                    degrade(-3.4, 0, 3.4, 0, "#4E6EA2", "#24345E"),
                )
            # Ceinture brodée et jambiya
            remplir(
                trace(
                    (-3.4, -14.6),
                    (0, -13.8, 3.4, -14.6),
                    (3.4, -12.4),
                    (0, -11.6, -3.4, -12.4),
                ),
                degrade(-3.4, 0, 3.4, 0, "#2E9E6E", "#1E6E52"),
            )
            for k in range(8):
                remplir(
                    trace(
                        (-3.1 + 0.88 * k, -13.0),
                        (-2.7 + 0.88 * k, -13.6),
                        (-2.3 + 0.88 * k, -13.0),
                        (-2.7 + 0.88 * k, -12.4),
                    ),
                    "#FFD25E",
                )
            fourreau = trace(
                (-1.2, -13.6),
                (1.3, -13.6),
                (1.3, -12.0),
                (1.6, -10.9, 2.7, -11.3),
                (3.0, -12.6),
                (4.4, -11.2, 3.2, -9.7),
                (0.6, -8.4, -0.9, -10.4),
                (-1.3, -11.4, -1.2, -13.6),
            )
            remplir(fourreau, degrade(-1.2, 0, 4, 0, "#4EC48A", "#1E8E62", "#125E4A"))
            trait(fourreau, "#FFD25E", 0.26)
            for yy in (-12.9, -11.8):
                ligne(-1.1, yy, 1.2, yy, "#FFE9A8", 0.3)
            remplir(
                trace(
                    (-0.7, -13.4), (-1.3, -16.4), (0.1, -15.8, 1.5, -16.4), (0.9, -13.4)
                ),
                degrade(-1.2, 0, 1.4, 0, "#F2D9B0", "#A8703E"),
            )
            for yy in (-15.6, -14.2):
                ovale(0.1, yy, 0.3, 0.3, "#FFD25E")
            # Bras, jabana et tasse
            for pts in (
                [(-2.9, -19.6), (-6.0, -17.4), (-7.6, -15.0)],
                [(2.9, -19.6), (6.0, -18.2), (8.2, -19.6)],
            ):
                remplir(
                    ruban(lisser(pts, 8), (2.5, 2.1, 1.4)),
                    degrade(0, -20, 0, -15, "#4E6EA2", "#24345E"),
                )
                ovale(*pts[2], 0.8, 0.76, peau)
            ovale(-7.8, -14.4, 1.25, 0.42, "#FFFFFF")  # tasse
            remplir(
                trace(
                    (-9.0, -14.4),
                    (-8.6, -12.8, -7.8, -12.8),
                    (-7.0, -12.8, -6.6, -14.4),
                    (-7.8, -14.0, -9.0, -14.4),
                ),
                degrade(-9, 0, -6.6, 0, "#FFFFFF", "#C8D2E6"),
            )
            ovale(-7.8, -14.4, 0.95, 0.28, "#5E3222")
            with repere(8.6, -21.0, 1, -14):
                remplir(
                    trace(
                        (-0.8, -3.6),
                        (0.8, -3.6),
                        (0.7, -2.2),
                        (3.0, -1.2, 2.6, 1.0),
                        (1.8, 2.6, 0, 2.6),
                        (-1.8, 2.6, -2.6, 1.0),
                        (-3.0, -1.2, -0.7, -2.2),
                    ),
                    degrade(-2.6, 0, 2.6, 0, "#E2885E", "#B8543E", "#7E3232"),
                )
                courbe(-2.2, -0.4, -4.0, -1.0, -4.8, -2.8, "#B8543E", 0.72)
                courbe(1.6, -1.8, 4.6, -2.0, 2.6, 0.8, "#8E3E36", 0.5)
                ovale(0, -3.7, 0.9, 0.34, "#7E3232")
                courbe(-2.0, 0.6, 0, 1.4, 2.0, 0.6, "#FFE2B0", 0.24)
            for k in range(3):  # arôme
                courbe(
                    -8.4 + 0.6 * k,
                    -15.4,
                    -9.4 + 0.7 * k,
                    -17.0,
                    -8.2 + 0.6 * k,
                    -18.6,
                    rgba("#FFFFFF", 170),
                    0.24,
                )
            remplir(rect(-0.8, -22.2, 1.6, 1.7), "#9E6644")
            ovale(0, -24.2, 2.1, 2.35, peau)
            remplir(
                trace(
                    (-2.0, -23.6),
                    (-1.0, -23.4, 0, -23.2),
                    (1.0, -23.4, 2.0, -23.6),
                    (2.0, -21.4, 0, -21.2),
                    (-2.0, -21.4, -2.0, -23.6),
                ),
                "#2A1A1E",
            )
            courbe(-0.6, -22.6, 0, -22.1, 0.6, -22.6, "#F2C4B0", 0.26)
            for s in (-1, 1):
                ovale(0.8 * s, -24.7, 0.25, 0.3, "#1E1218")
                courbe(0.4 * s, -25.5, 0.9 * s, -25.8, 1.4 * s, -25.4, "#2A1A1E", 0.26)
            # Turban noué
            remplir(
                trace(
                    (-2.5, -25.4),
                    (-3.4, -28.8, 0, -29.4),
                    (3.4, -28.8, 2.5, -25.4),
                    (0, -26.6, -2.5, -25.4),
                ),
                degrade(-2.8, 0, 2.8, 0, "#FFF2D9", "#E2B87E", "#A8704E"),
            )
            for a, b, c in (
                (-2.6, 2.2, "#C8323E"),
                (-2.8, 2.6, "#1E7E72"),
                (-2.2, 2.6, "#C8323E"),
            ):
                k = {"#1E7E72": 1}.get(c, 0)
                courbe(
                    a,
                    -26.2 - 0.9 * k,
                    0,
                    -28.2 - 0.6 * k,
                    b,
                    -26.9 - 0.6 * k,
                    rgba(c, 220),
                    0.34,
                )
            remplir(
                trace(
                    (2.2, -26.4),
                    (4.0, -25.4, 4.2, -21.4),
                    (3.0, -22.0),
                    (3.2, -24.4, 1.8, -25.6),
                ),
                degrade(0, -26, 0, -21, "#FFF2D9", "#E2404E"),
            )

    def cafeier():
        """Rameau de caféier : fleurs blanches et cerises rouges."""
        branche(
            [(-3, 93), (5, 88.6), (13, 86.4), (21.6, 87.4)],
            (2.0, 1.4, 1.0, 0.4),
            "#5E3E32",
            "#9A7254",
            "#D9B88C",
            4,
        )
        for x, y, a, l in (
            (1.6, 90.4, -112, 8.6),
            (3.0, 89.6, 62, 7.0),
            (8.0, 87.6, -58, 8.0),
            (10.0, 87.4, 100, 7.0),
            (15.0, 86.6, -100, 6.4),
            (16.6, 86.8, 58, 7.0),
            (21.0, 87.4, 14, 7.4),
            (20.6, 87.2, -46, 6.6),
        ):
            feuille(x, y, a, l, 1.7, "#1E7E4A", "#8ED67E")
        alea = random.Random(850)
        for x, y in ((5.0, 89.4), (12.4, 87.6), (18.4, 87.8)):
            for k in range(6):
                px, py = x + alea.uniform(-1.7, 1.7), y + alea.uniform(0.2, 2.2)
                ovale(
                    px,
                    py,
                    0.98,
                    0.92,
                    degrade(
                        px - 1, py - 1, px + 1, py + 1, "#FF7E5E", "#D2283A", "#8E1430"
                    ),
                )
                ovale(px - 0.32, py - 0.34, 0.26, 0.2, "#FFE2D2")
        for x, y, r in ((1.0, 91.6, 1.7), (8.4, 86.4, 1.9), (15.4, 85.6, 1.7)):
            corolle(x, y, r, 5, -90, "#FFFFFF", "#F2F0E2", 0.3, 0.2)
            for k in range(5):
                a = math.radians(72 * k - 54)
                ligne(
                    x,
                    y,
                    x + 0.75 * math.cos(a),
                    y + 0.75 * math.sin(a),
                    "#E2B43E",
                    0.24,
                )

    def grosbec(x, y, e):
        """Gros-bec de Socotra, oiseau national aux ailes d'or."""
        gris, clair, nuit, or_ = "#A89EA8", "#E2DCDC", "#2A2430", "#FFC82E"
        with repere(x, y, e):
            for k in range(5):
                plume(4.4, 2.0, 38 + 5 * k, 9.0, 1.2, (nuit, "#4E4656")[k % 2], or_)
            for px in (-1.0, 1.2):
                ligne(px, 3.6, px - 0.1, 5.6, "#D2A08E", 0.4)
                for s in (-0.8, 0.2, 0.9):
                    courbe(
                        px - 0.1, 5.4, px + 0.5 * s, 5.4, px + s, 6.2, "#D2A08E", 0.32
                    )
            corps = trace(
                (-3.6, -4.8),
                (-6.2, -1.2, -4.2, 2.2),
                (-1.4, 5.2, 3.0, 4.0),
                (6.4, 2.4, 5.8, -0.6),
                (4.4, -4.0, 1.4, -5.6),
            )
            remplir(corps, degrade(-5, 0, 6, 0, "#FFFFFF", clair, gris))
            for k in range(9):
                plume(
                    0.4 + 0.34 * k,
                    -3.8 + 0.5 * k,
                    36 + 2.6 * k,
                    8.4 - 0.4 * k,
                    1.35,
                    (nuit, or_, "#4E4656")[k % 3],
                    "#FFE9A0" if k % 3 == 1 else "#8E8694",
                )
            remplir(
                trace((0.6, -4.2), (3.4, -3.4, 4.6, -1.0), (2.6, -1.2, 0.8, -2.2)), or_
            )
            tete = trace(
                (-5.2, -5.6),
                (-5.4, -9.4, -1.6, -9.6),
                (2.4, -9.4, 2.2, -5.4),
                (0.8, -3.2, -2.4, -3.2),
                (-4.8, -3.6, -5.2, -5.6),
            )
            remplir(tete, degrade(-5, 0, 2, 0, "#F6F2F2", clair, gris))
            remplir(
                trace(
                    (-5.4, -7.6),
                    (-3.4, -8.2, -1.2, -7.2),
                    (-1.4, -5.4, -3.4, -4.4),
                    (-4.8, -4.2, -5.2, -5.2),
                ),
                nuit,
            )
            remplir(
                trace((-4.6, -7.6), (-7.2, -7.8, -8.4, -5.2), (-6.8, -4.4, -4.6, -4.6)),
                degrade(-8, 0, -4.6, 0, "#7E7682", "#C4BCC4", "#8E8694"),
            )
            courbe(-4.8, -6.0, -6.8, -5.9, -8.0, -5.2, "#4E4656", 0.2)
            ovale(-2.4, -6.9, 0.62, 0.62, "#120C14")
            ovale(-2.6, -7.1, 0.22, 0.22, "#FFFFFF")

    def frise():
        """Suite de qamariya, vitraux en demi-lune sertis de gypse."""
        remplir(rect(-1, 94.4, 102, 7), "#8E3E32")
        remplir(rect(-1, 94.4, 102, 0.5), "#FFF9EE")
        remplir(rect(-1, 99.5, 102, 0.7), "#FFF9EE")
        tons = ("#E2404E", "#FFC22E", "#2EA2D2", "#3EB46E", "#FFC22E", "#E2404E")
        for i in range(14):
            cx, cy, r = 3.4 + 7.8 * i, 99.3, 3.5
            demi = trace(
                (cx - r, cy),
                (cx - r, cy - r * 1.32, cx, cy - r * 1.32),
                (cx + r, cy - r * 1.32, cx + r, cy),
            )
            remplir(demi, "#FFF9EE")
            for k in range(6):
                a1, a2 = (
                    math.pi + math.pi * (k + 0.1) / 6,
                    math.pi + math.pi * (k + 0.9) / 6,
                )
                m = (a1 + a2) / 2
                p = lambda a, q: (
                    cx + q * math.cos(a),
                    cy - 0.24 + 1.12 * q * math.sin(a),
                )
                remplir(
                    trace(
                        p(a1, 1.25),
                        p(a1, 2.75),
                        (*p(m, 3.0), *p(a2, 2.75)),
                        p(a2, 1.25),
                    ),
                    tons[(k + i) % 6],
                )
            remplir(
                trace(
                    (cx - 0.95, cy - 0.2),
                    (cx - 0.95, cy - 1.36, cx, cy - 1.36),
                    (cx + 0.95, cy - 1.36, cx + 0.95, cy - 0.2),
                ),
                ("#2EA2D2", "#E2404E")[i % 2],
            )
            px = cx + 3.9
            remplir(
                trace((px - 0.55, 95.6), (px, 94.9), (px + 0.55, 95.6), (px, 96.3)),
                "#FFC22E",
            )

    # 1.6 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 18.0, 12.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#CE1126", "#FFFFFF", "#1A1614")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3 + 0.05), QColor(c))

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        mer()
        terrasses()
        shibam(56.4, 66.0, 0.56)
        dar_al_hajar()
        volee(((70, 13, 0.55), (74, 15.4, 0.45), (49, 32, 0.5)), "#2E5E9E")
        sol()
        dragonnier(81.0, 73.4, 0.98)
        homme(43.0, 92.6, 0.86)
        leopard(77.4, 91.6, 0.92)
        cafeier()
        grosbec(19.4, 81.8, 0.94)
        frise()
        assombrir_bords("#3E1E3E", 75)
        drapeau()
    finally:
        painter.restore()
