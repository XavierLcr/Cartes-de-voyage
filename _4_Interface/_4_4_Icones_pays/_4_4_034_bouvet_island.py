################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.034 – Île Bouvet                                                         #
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


def draw_bouvet_island_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    « Allô, la Terre ? » Bouvet, volcan norvégien couvert de glace, est l'île la plus isolée du
    monde ; des radioamateurs bravent la tempête pour émettre quelques jours depuis ses côtes. Ici,
    le gorfou doré a installé sa station dans le canot de sauvetage vide découvert en 1964 dans un
    lagon de l'île, sans équipage ni explication. Son seul auditeur est à trois mètres : un manchot
    à jugulaire, au bout d'une boîte de conserve. L'éléphant de mer, lui, voudrait dormir. Frise
    tricotée à la norvégienne ; drapeau de la Norvège.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (84.0, 40.0)

    # 1.1 -- Outils ------------------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(4, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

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

    # 1.2 -- L'île de glace ----------------------------------------------------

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
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#22346E", "#4E6EB2", "#A2AEDA", "#FFD2B2", "#FFE6BE"),
        )
        halo(88, 50, 34, 20, "#FFE29E", 220)
        alea = random.Random(12)
        nuage(88.0, 24.0, 15.0, 5.0, "#FFE8D6", "#D2BEDE", "#6E7EB6", alea, 24)
        nuage(66.0, 14.0, 9.0, 3.0, "#D2D6F2", "#A2AEDA", "#5E70AE", alea, 16)
        volee([(74, 33, 1.0), (79, 30, 0.8), (70, 29.6, 0.7), (92, 34, 0.7)], "#2E3E72")

    def ile():
        """Calotte de glace sur falaises de lave, fronts de glacier dans la mer."""
        painter.fillRect(
            QRectF(0, 54, 100, 16),
            degrade(0, 54, 0, 68, "#6E92C2", "#2E5E92", "#1E4676"),
        )
        axe = lisser(
            [
                (-4, 30),
                (6, 25.4),
                (16, 22.6),
                (27, 21.0),
                (36, 22.4),
                (45, 26.0),
                (54, 31.6),
                (62, 38.0),
                (69, 46.0),
                (74, 56.0),
            ],
            8,
        )
        roc = trace(*axe, (74, 58), (-4, 58))
        remplir(roc, degrade(0, 34, 0, 58, "#5E5A7E", "#3E3A5E", "#2A2A4A"))
        alea = random.Random(7)
        with decoupe(roc):
            for _ in range(nombre(60)):
                x, y = alea.uniform(0, 74), alea.uniform(36, 57)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-1.4, 1.4),
                    y + alea.uniform(1.5, 5),
                    rgba(alea.choice(("#8E8AB2", "#1E1A36")), 120),
                    0.5,
                )
        # Glace : bord inférieur en langues
        bas = [
            (75, 52.0),
            (71, 48.0),
            (68.6, 57.8),
            (62.4, 58.0),
            (60.6, 47.4),
            (55, 44.4),
            (52.6, 50.0),
            (48.0, 43.4),
            (43.4, 58.0),
            (30.0, 58.2),
            (27.4, 45.6),
            (22.0, 41.0),
            (17.6, 48.0),
            (13.0, 43.4),
            (9.0, 58.0),
            (-4, 58),
        ]
        glace = trace(*axe, *bas)
        remplir(
            glace, degrade(6, 22, 66, 56, "#FFFFFF", "#EEF6FF", "#B2D2F2", "#7EAEE2")
        )
        with decoupe(glace):
            for x1, x2, y in ((29.6, 44.0, 51.6), (61.8, 69.2, 52.4), (-4, 9.6, 51.6)):
                remplir(
                    rect(x1, y, x2 - x1, 8),
                    degrade(0, y, 0, 58, "#C2EAFF", "#5EAEE2", "#2E7EC2"),
                )
                ligne(x1, y, x2, y, "#FFFFFF", 0.7)
                x = x1 + 0.8
                while x < x2:
                    ligne(
                        x,
                        y + 0.6,
                        x + alea.uniform(-0.3, 0.3),
                        58,
                        rgba("#1E5EA2" if alea.random() < 0.6 else "#FFFFFF", 130),
                        0.36,
                    )
                    x += alea.uniform(0.9, 1.7)
            for k in range(9):
                x = 4 + 7.4 * k
                courbe(
                    x,
                    23 + 0.2 * k,
                    x + 3.0,
                    34,
                    x + 1.6 + 0.8 * k,
                    46,
                    rgba("#7E9ED2", 80),
                    0.7,
                )
            halo(66, 40, 14, 12, "#FFE2C2", 170)
        ovale(7.0, 57.8, 9, 0.6, rgba("#FFFFFF", 180))
        ovale(37.0, 58.0, 9, 0.6, rgba("#FFFFFF", 180))
        vagues(
            57, 68, ("#FFFFFF", "#A2C6EA", "#1E3E6E", "#FFE2BE"), random.Random(3), 300
        )
        for x, y, l in ((82.0, 59.4, 5.0), (94.6, 61.6, 3.4), (76.0, 62.6, 2.4)):
            remplir(
                trace(
                    (x - l, y),
                    (x - 0.7 * l, y - 0.6 * l),
                    (x - 0.1 * l, y - 0.9 * l),
                    (x + 0.5 * l, y - 0.4 * l),
                    (x + l, y),
                ),
                degrade(x - l, 0, x + l, 0, "#FFFFFF", "#D2EAFF", "#8EBEEA"),
            )
            ovale(x, y, 1.1 * l, 0.3, rgba("#FFFFFF", 170))

    def greve():
        """Sable noir, galets, lagon gelé."""
        remplir(
            trace(
                (-2, 67.0),
                (20, 63.6, 46, 66.2),
                (72, 68.6, 102, 65.0),
                (102, 95),
                (-2, 95),
            ),
            rgba("#FFFFFF", 210),
        )
        remplir(
            trace(
                (-2, 68.2),
                (20, 64.8, 46, 67.4),
                (72, 69.8, 102, 66.2),
                (102, 95),
                (-2, 95),
            ),
            degrade(0, 65, 0, 93, "#5E5E86", "#46466E", "#32325A"),
        )
        alea = random.Random(4)
        for _ in range(nombre(170)):
            x, y = alea.uniform(-1, 101), 68.5 + 24 * alea.random() ** 0.8
            t = 0.3 + 1.0 * (y - 67) / 26
            ovale(
                x,
                y,
                t * alea.uniform(0.6, 1.3),
                0.5 * t,
                alea.choice(("#7E7EA6", "#2A2A4E", "#9A9ABE", "#3A3A62")),
            )
        for x, y, l in ((94, 74, 7), (6, 71.6, 6), (68, 91.4, 9)):
            ovale(x, y, l, 0.9, rgba("#F2F8FF", 220))
        ovale(48.0, 84.4, 30.0, 6.2, "#C2DEF6")
        ovale(48.0, 84.6, 28.6, 5.4, degrade(0, 79, 0, 90, "#2E6EA2", "#4EA2CE"))
        for k in range(9):
            x = 24 + 6 * k
            ligne(
                x,
                86.6 + 0.9 * math.sin(k),
                x + 3.4,
                86.6 + 0.9 * math.sin(k),
                rgba("#FFFFFF", 150),
                0.34,
            )

    # 1.3 -- La station de radio -----------------------------------------------

    def ondes(x, y):
        """Le signal part dans tout l'Atlantique sud."""
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for k in range(5):
            rr = 4.0 + 4.2 * k
            painter.setPen(
                QPen(
                    rgba("#FFE27E", 235 - 38 * k),
                    1.0 - 0.1 * k,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap,
                )
            )
            for a in (-38, 142):
                painter.drawArc(
                    QRectF(x - rr, y - rr, 2 * rr, 2 * rr), int(a * 16), 76 * 16
                )
        painter.setPen(Qt.PenStyle.NoPen)

    def antenne():
        """Mât du canot changé en antenne."""
        for a, b in ((50.0, 72.0), (76.0, 66.4)):
            ligne(64.4, 24.0, a, b, rgba("#E2E6F6", 200), 0.28)
        ligne(64.4, 78.0, 64.4, 21.0, "#6E4A42", 1.5)
        ligne(64.0, 78.0, 64.0, 21.0, "#B28A6E", 0.5)
        for y, l in ((24.0, 6.4), (28.0, 5.0), (32.0, 3.6)):
            ligne(64.4 - l, y, 64.4 + l, y, "#D2DAEA", 0.8)
            for s in (-1, 1):
                ovale(64.4 + l * s, y, 0.6, 0.6, "#F24E5E")
        ondes(64.4, 20.4)
        ovale(64.4, 20.4, 1.5, 1.5, "#FF4E5E")
        ovale(64.0, 20.0, 0.5, 0.5, "#FFFFFF")

    def canot(devant):
        """Vieux canot de sauvetage ; le bordé cache le bas du gorfou."""
        if not devant:
            remplir(
                trace((20.0, 66.0), (48, 72.0, 78.4, 65.0), (74.0, 74.0), (26.0, 75.0)),
                degrade(0, 66, 0, 74, "#7E5A52", "#4E3642"),
            )
            return
        coque = trace(
            (17.6, 64.6),
            (30.0, 71.4, 48.0, 71.6),
            (66.0, 71.6, 80.6, 63.6),
            (79.6, 76.0, 71.0, 85.2),
            (60.0, 88.4, 46.0, 88.2),
            (34.0, 88.0, 26.6, 85.4),
            (19.6, 77.0, 17.6, 64.6),
        )
        remplir(coque, degrade(0, 64, 0, 88, "#FFFFFF", "#E2E8F2", "#A2AECA"))
        with decoupe(coque):
            for k in range(1, 5):
                y = 71.6 + 3.6 * k
                courbe(
                    16,
                    y - 6.4 + 0.6 * k,
                    48,
                    y + 0.6,
                    82,
                    y - 7.4 + 0.6 * k,
                    rgba("#5E6E92", 130),
                    0.4,
                )
            remplir(
                trace(
                    (14, 62.6),
                    (30, 71.6, 48.0, 71.8),
                    (66.0, 71.8, 84, 61.6),
                    (84, 65.6),
                    (66.0, 75.6, 48.0, 75.6),
                    (30, 75.4, 14, 66.6),
                ),
                "#E2503E",
            )
            alea = random.Random(5)
            for _ in range(nombre(34)):
                x, y = alea.uniform(20, 78), alea.uniform(74, 87)
                ovale(
                    x,
                    y,
                    alea.uniform(0.4, 1.6),
                    alea.uniform(0.2, 0.6),
                    rgba(alea.choice(("#B26E4E", "#7E8EAE")), 110),
                )
        trait(
            trace(
                (17.6, 64.6),
                (30.0, 71.4, 48.0, 71.6),
                (66.0, 71.6, 80.6, 63.6),
                ferme=False,
            ),
            "#8E5E4A",
            1.4,
        )
        trait(
            trace(
                (17.6, 64.0),
                (30.0, 70.8, 48.0, 71.0),
                (66.0, 71.0, 80.6, 63.0),
                ferme=False,
            ),
            "#D2A27E",
            0.6,
        )
        # Reflet et glaçons
        ovale(47.0, 88.0, 21.0, 1.2, rgba("#1E4E7E", 150))
        for x in (24.0, 34.0, 60.0, 70.0):
            y = 71.4 - 0.0062 * (x - 48) ** 2
            for d in range(3):
                remplir(
                    trace(
                        (x + 1.3 * d - 0.5, y),
                        (x + 1.3 * d + 0.5, y),
                        (x + 1.3 * d, y + 2.4 - 0.6 * d),
                    ),
                    "#E6F6FF",
                )

    def poste():
        """Émetteur à lampes, posé sur le banc."""
        remplir(
            rect(51.0, 54.4, 11.6, 16.0),
            degrade(51, 0, 63, 0, "#4E6E5E", "#3E5A52", "#2A3E42"),
        )
        remplir(rect(51.0, 54.4, 11.6, 0.9), "#8EB29E")
        ovale(54.4, 58.8, 2.3, 2.3, "#FFF2C2")
        ligne(54.4, 59.6, 55.8, 57.6, "#D22E3E", 0.4)
        ovale(59.4, 58.8, 1.9, 1.9, "#1E2E32")
        ovale(59.4, 58.8, 1.2, 1.2, "#C2CEDA")
        for k in range(4):
            ligne(52.6 + 0.2, 63.2 + 1.1 * k, 57.4, 63.2 + 1.1 * k, "#1E2E32", 0.5)
        for k, c in enumerate(("#FF5E5E", "#FFD25E", "#5EF29E")):
            ovale(60.0, 63.0 + 1.7 * k, 0.6, 0.6, c)
        for x in (53.0, 56.4, 59.8):
            remplir(
                trace(
                    (x - 1.0, 54.4),
                    (x - 1.0, 50.8, x, 50.6),
                    (x + 1.0, 50.8, x + 1.0, 54.4),
                ),
                rgba("#FFE8B2", 220),
            )
            ligne(x, 53.8, x, 52.0, "#FF8E3E", 0.6)

    def gorfou():
        """Gorfou doré : casque sur les plumes jaunes, bec grand ouvert."""
        noir, bleu, jaune = "#1E2240", "#3E4A7E", "#FFC81E"
        # Dos et ventre
        corps = trace(
            (27.0, 72.0),
            (24.0, 57.0, 32.0, 49.0),
            (40.0, 44.0, 47.0, 50.0),
            (53.0, 58.0, 50.6, 72.0),
        )
        remplir(corps, degrade(25, 0, 52, 0, bleu, noir, noir))
        remplir(
            trace(
                (30.6, 72.0),
                (28.0, 58.0, 35.0, 52.6),
                (41.0, 50.6, 45.6, 54.0),
                (50.4, 60.0, 48.4, 72.0),
            ),
            degrade(28, 0, 50, 0, "#FFFFFF", "#FFFFFF", "#C2CCE6"),
        )
        # Aileron levé
        membre(
            [(29.6, 56.0), (21.0, 52.0), (17.0, 43.6)],
            (3.0, 2.6, 1.0),
            degrade(17, 0, 30, 0, bleu, noir),
        )
        # Aileron sur le bouton du poste
        membre(
            [(47.0, 57.0), (52.0, 63.6), (58.0, 60.4)],
            (2.8, 2.2, 1.0),
            degrade(46, 0, 58, 0, noir, bleu),
        )
        # Tête
        with repere(38.0, 41.0, 1.18, -6):
            remplir(
                trace(
                    (-9.0, 7.0),
                    (-10.6, -2.0, -6.0, -6.6),
                    (0, -10.6, 6.0, -6.6),
                    (10.0, -2.0, 8.6, 7.0),
                    (4.0, 11.6, 0, 11.6),
                    (-5.0, 11.6, -9.0, 7.0),
                ),
                radial(-3, -4, 16, bleu, noir),
            )
            # Plumets jaunes
            for s in (-1, 1):
                for k in range(8):
                    a = (-20 - 11 * k) if s > 0 else (-160 + 11 * k)
                    plume(
                        1.6 * s + 0.5 * s * k,
                        -4.8 - 0.24 * k,
                        a,
                        10.4 - 0.5 * k,
                        0.86,
                        jaune if k % 2 else "#FF9E1E",
                    )
            # Yeux
            for s in (-1, 1):
                ovale(3.6 * s, -0.6, 2.4, 2.5, "#FFFFFF")
                ovale(3.4 * s, -0.4, 1.3, 1.4, "#A21E2E")
                ovale(3.4 * s, -0.4, 0.75, 0.8, "#14101E")
                ovale(3.0 * s, -1.0, 0.42, 0.42, "#FFFFFF")
            # Bec grand ouvert
            remplir(
                trace(
                    (-3.4, 3.0),
                    (0, 0.4, 3.4, 3.0),
                    (4.4, 8.0, 0, 10.6),
                    (-4.4, 8.0, -3.4, 3.0),
                ),
                "#8E3A2A",
            )
            remplir(
                trace(
                    (-2.4, 4.6),
                    (0, 3.6, 2.4, 4.6),
                    (2.8, 7.6, 0, 9.2),
                    (-2.8, 7.6, -2.4, 4.6),
                ),
                "#3E0E1E",
            )
            ovale(0, 7.6, 1.4, 1.0, "#F27E8E")
            remplir(
                trace(
                    (-3.8, 3.4),
                    (-1.6, 0.4, 0, 0.0),
                    (1.6, 0.4, 3.8, 3.4),
                    (1.6, 4.4, 0, 6.0),
                    (-1.6, 4.4, -3.8, 3.4),
                ),
                degrade(0, 0, 0, 6, "#F29A5E", "#D2622E", "#A2422E"),
            )
            # Casque
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor("#E22E4E"), 1.7))
            painter.drawArc(QRectF(-10.0, -11.4, 20.0, 20.0), 14 * 16, 152 * 16)
            painter.setPen(Qt.PenStyle.NoPen)
            for s in (-1, 1):
                ovale(9.4 * s, 1.0, 2.3, 4.0, "#8E1E3E")
                ovale(10.0 * s, 1.0, 1.7, 3.2, "#F24E62")
        # Micro sur pied
        ligne(30.4, 72.0, 28.4, 62.0, "#8E96AE", 0.9)
        ligne(28.4, 62.0, 31.6, 58.6, "#8E96AE", 0.9)
        with repere(32.4, 57.4, 1, 30):
            remplir(
                trace(
                    (-2.3, -1.6),
                    (-2.3, -4.4, 0, -4.4),
                    (2.3, -4.4, 2.3, -1.6),
                    (2.3, 2.0),
                    (2.3, 3.4, 0, 3.4),
                    (-2.3, 3.4, -2.3, 2.0),
                ),
                degrade(-2, 0, 2, 0, "#FFFFFF", "#C2CAD6", "#7E8AA2"),
            )
            for k in range(4):
                ligne(-1.8, -2.4 + 1.3 * k, 1.8, -2.4 + 1.3 * k, "#3E4662", 0.44)

    # 1.4 -- Les voisins -------------------------------------------------------

    def jugulaire():
        """Manchot à jugulaire, boîte de conserve à l'oreille."""
        noir, bleu = "#1E2240", "#46528A"
        # Ficelle tendue jusqu'au poste
        courbe(62.0, 65.0, 72.0, 68.4, 82.6, 66.6, "#FFF2D2", 0.44)
        with repere(89.0, 91.6):
            ovale(0, 0, 8.0, 1.1, rgba("#14163A", 140))
            for s in (-1, 1):
                ovale(2.6 * s, -0.6, 2.6, 1.0, "#F2A28E")
            corps = trace(
                (-6.6, -4.0),
                (-8.4, -14.0, -5.0, -20.0),
                (0, -24.0, 5.0, -20.0),
                (8.6, -13.0, 6.6, -4.0),
                (4.0, -0.8, 0, -0.8),
                (-4.0, -0.8, -6.6, -4.0),
            )
            remplir(corps, degrade(-7, 0, 8, 0, noir, noir, bleu))
            remplir(
                trace(
                    (-5.6, -4.4),
                    (-7.0, -13.0, -4.6, -18.0),
                    (-1.0, -20.4, 2.6, -18.0),
                    (5.6, -12.0, 4.4, -4.0),
                    (2.0, -1.4, -1.0, -1.4),
                    (-4.4, -1.6, -5.6, -4.4),
                ),
                degrade(-6, 0, 5, 0, "#FFFFFF", "#FFFFFF", "#C2CCE6"),
            )
            # Tête : calotte noire, joue blanche, trait de jugulaire
            ovale(0, -25.0, 5.8, 5.6, "#FFFFFF")
            calotte = trace(
                (-5.9, -25.0),
                (-6.0, -31.0, 0.0, -31.0),
                (6.2, -31.0, 6.0, -24.0),
                (5.0, -27.4, 0, -27.2),
                (-3.4, -27.2, -5.9, -25.0),
            )
            remplir(calotte, degrade(-6, 0, 6, 0, noir, noir, bleu))
            trait(
                trace((-5.0, -23.2), (-1.0, -18.4, 5.6, -24.0), ferme=False), noir, 0.55
            )
            for x in (-3.4, 0.4):
                ovale(x, -25.6, 1.35, 1.45, "#5E3A2E")
                ovale(x - 0.2, -25.6, 0.8, 0.9, "#14101E")
                ovale(x - 0.5, -26.0, 0.34, 0.34, "#FFFFFF")
            remplir(
                trace(
                    (-2.6, -23.8),
                    (-4.6, -23.6, -6.0, -22.4),
                    (-3.4, -21.6, -1.0, -22.8),
                ),
                "#2E2A3E",
            )
            # Boîte de conserve
            with repere(-7.4, -25.0, 1, -8):
                remplir(
                    rect(-2.6, -2.4, 4.4, 4.8),
                    degrade(0, -2.4, 0, 2.4, "#FFFFFF", "#B2BED2", "#7E8AA6"),
                )
                remplir(rect(-1.6, -2.4, 2.2, 4.8), "#F24E5E")
                ovale(-2.6, 0, 0.8, 2.4, "#D2DAE6")
            membre(
                [(-5.6, -16.0), (-10.4, -18.0), (-7.2, -22.2)],
                (2.0, 1.7, 0.9),
                degrade(-11, 0, -5, 0, bleu, noir),
            )
            membre([(6.0, -16.6), (9.0, -11.0), (8.6, -6.6)], (1.8, 1.6, 0.7), bleu)

    def elephant_de_mer():
        """Oreiller sur la tête, il voudrait dormir."""
        clair, brun, fonce = "#C2A69A", "#8E7276", "#5E4A5A"
        ovale(12.0, 92.0, 22, 1.6, rgba("#14163A", 150))
        corps = trace(
            (-6.0, 93.0),
            (-6.0, 76.0, 4.0, 74.4),
            (14.0, 73.6, 21.0, 77.0),
            (30.0, 78.6, 33.0, 84.0),
            (35.4, 89.0, 32.6, 92.6),
            (20.0, 93.6, -6.0, 93.0),
        )
        remplir(corps, degrade(0, 74, 0, 93, clair, brun, fonce))
        with decoupe(corps):
            for k in range(6):
                courbe(
                    1.0 + 3.0 * k,
                    74.0,
                    4.0 + 3.0 * k,
                    82,
                    0.6 + 3.0 * k,
                    91,
                    rgba(fonce, 90),
                    0.6,
                )
            halo(8, 77, 11, 3, "#F2DECE", 150)
        # Trompe, bouche boudeuse
        remplir(
            trace(
                (27.4, 82.4),
                (32.4, 80.0, 36.6, 82.8),
                (39.4, 86.0, 37.6, 90.0),
                (35.0, 91.0, 34.0, 88.0),
                (31.0, 89.0, 27.4, 82.4),
            ),
            degrade(27, 0, 39, 0, brun, clair, brun),
        )
        for k in range(3):
            courbe(
                31.4 + 1.9 * k,
                81.8 + 0.5 * k,
                33.4 + 1.6 * k,
                84.0 + 0.6 * k,
                32.6 + 1.6 * k,
                87.0,
                rgba(fonce, 150),
                0.4,
            )
        ovale(36.8, 88.0, 0.5, 0.8, "#3E2E3E")
        courbe(26.4, 90.6, 29.6, 89.0, 32.8, 90.8, "#3E2E3E", 0.6)
        for k in range(3):
            courbe(
                30.4,
                89.0 + 0.5 * k,
                32.6,
                90.0 + 0.8 * k,
                34.2,
                91.4 + 0.4 * k,
                "#FFF2E2",
                0.22,
            )
        # Yeux cernés, à demi fermés
        for x, y in ((25.4, 83.8), (30.4, 82.4)):
            ovale(x, y, 2.0, 1.9, "#FFFFFF")
            ovale(x + 0.3, y + 0.4, 1.0, 1.1, "#1E1626")
            remplir(
                trace(
                    (x - 2.3, y + 0.1),
                    (x - 2.0, y - 2.6, x + 0.2, y - 2.4),
                    (x + 2.2, y - 2.4, x + 2.3, y - 0.3),
                ),
                brun,
            )
            courbe(x - 1.8, y + 2.2, x, y + 3.0, x + 1.8, y + 2.0, fonce, 0.5)
        trait(trace((23.4, 80.6), (26.6, 81.4), ferme=False), "#3E2E3E", 0.8)
        trait(trace((29.0, 80.6), (31.8, 79.4), ferme=False), "#3E2E3E", 0.8)
        # Oreiller plaqué par la nageoire
        oreiller = trace(
            (13.0, 76.0),
            (15.6, 69.0, 21.0, 72.0),
            (27.0, 73.6, 33.4, 70.6),
            (35.0, 74.0, 33.4, 78.0),
            (28.0, 78.6, 24.0, 81.6),
            (19.0, 85.0, 14.6, 85.6),
            (14.0, 81.0, 13.0, 76.0),
        )
        remplir(oreiller, degrade(13, 70, 32, 84, "#FFFFFF", "#EEF2FF", "#B2BEE2"))
        with decoupe(oreiller):
            for k in range(8):
                ligne(10.0 + 4.0 * k, 68, 14.0 + 4.0 * k, 88, rgba("#5E8ED2", 170), 0.7)
        membre(
            [(10.0, 87.0), (13.6, 80.6), (20.6, 76.4)],
            (3.4, 2.8, 1.6),
            degrade(8, 0, 22, 0, fonce, brun, clair),
        )
        for d in range(3):
            membre([(19.6, 75.4 + 1.1 * d), (22.6, 74.8 + 1.1 * d)], (0.8, 0.5), clair)

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Jacquard norvégien : étoiles à huit branches et points."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#A21E32"))
        c = 0.5
        motif = (
            "...X.X...",
            "..XX.XX..",
            ".XXX.XXX.",
            "...XXX...",
            ".XXX.XXX.",
            "..XX.XX..",
            "...X.X...",
        )
        pas = 100 / 11
        for k in range(-1, 12):
            x0 = pas * (k + 0.5) - 4.5 * c * 1.3
            for j, rang in enumerate(motif):
                for i, m in enumerate(rang):
                    if m == "X":
                        remplir(
                            rect(
                                x0 + 1.3 * c * i, 94.9 + c * j, 1.3 * c + 0.03, c + 0.03
                            ),
                            "#FFFFFF",
                        )
            for dy in (-1.1, 0, 1.1):
                t = 0.45 if dy else 0.8
                remplir(
                    trace(
                        (pas * k - t, 96.65 + dy),
                        (pas * k, 96.65 + dy - t),
                        (pas * k + t, 96.65 + dy),
                        (pas * k, 96.65 + dy + t),
                    ),
                    "#FFFFFF",
                )
        for j in range(100):
            for y in (93.9, 99.2):
                remplir(rect(j + 0.1, y, 0.5, 0.5), "#FFFFFF")
        ligne(-1, 92.9, 101, 92.9, "#1E2A5E", 0.9)

    def drapeau():
        """Drapeau de la Norvège."""
        h = 12.6
        l = h * 22 / 16
        u = h / 16
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#BA0C2F"))
            for d, e, c in ((6, 4, "#FFFFFF"), (7, 2, "#00205B")):
                remplir(rect(d * u, -1, e * u, h + 2), c)
                remplir(rect(-1, d * u, l + 2, e * u), c)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ile()
        greve()
        canot(False)
        antenne()
        poste()
        gorfou()
        canot(True)
        elephant_de_mer()
        jugulaire()
        alea = random.Random(20)
        for _ in range(nombre(70)):
            x, y = alea.uniform(0, 100), alea.uniform(14, 90)
            if all(
                math.hypot(x - a, y - b) > d
                for a, b, d in ((38, 41, 12), (89, 67, 7), (28, 84, 8))
            ):
                ovale(x, y, 0.28, 0.28, rgba("#FFFFFF", 190))
        assombrir_bords("#14204E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
