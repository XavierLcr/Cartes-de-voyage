################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.031 – Bonaire, Saint-Eustache et Saba                                    #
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


def draw_bonaire_sint_eustatius_and_saba_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    Les salines roses de Bonaire accueillent des milliers de flamants, et l'île est aussi connue
    pour ses ânes, descendants des bêtes qui transportaient le sel. Ici, un âne gris rêve d'être un
    flamant rose : boa de plumes, une seule patte dans l'eau, même pose que les autres. Le poussin,
    gris lui aussi, y croit très fort. Derrière, les pyramides de sel et un obélisque, puis les
    deux autres îles avec leurs drapeaux : Saba sous son nuage et Saint-Eustache avec le volcan
    Quill. Frise en dentelle de Saba ; drapeau de Bonaire et drapeau des Pays-Bas.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56.0, 34.0)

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

    def plumes(axe_1, axe_2, rangs, n, angle, l, w, couleurs, rachis=None):
        """
        Rangées de plumes imbriquées entre deux lignes (listes de points) ; le premier
        rang est posé en dernier, comme sur une aile.
        """
        a1, a2 = lisser(axe_1, 8), lisser(axe_2, 8)
        for r in range(rangs - 1, -1, -1):
            t = r / max(1, rangs - 1)
            c = mix(couleurs[0], couleurs[1], t)
            for i in range(n):
                s = (i + 0.5 * (r % 2)) / n
                x1, y1 = a1[min(len(a1) - 1, int(s * (len(a1) - 1)))]
                x2, y2 = a2[min(len(a2) - 1, int(s * (len(a2) - 1)))]
                plume(
                    x1 + (x2 - x1) * t,
                    y1 + (y2 - y1) * t,
                    angle(s, t) if callable(angle) else angle,
                    l,
                    w,
                    c if (i + r) % 2 else mix(c, couleurs[2], 0.28),
                    rachis,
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

    # 1.2 -- Les trois îles ----------------------------------------------------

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
            QRectF(0, 0, 100, 50),
            degrade(0, 0, 0, 47, "#7E72D2", "#C28EE2", "#FFAEC2", "#FFDCA8"),
        )
        x, y = SOLEIL
        halo(x, y, 40, 26, "#FFF2B2", 230)
        ovale(x, y, 8.4, 8.4, "#FFF9DE")
        alea = random.Random(6)
        nuage(80.0, 18.6, 11.0, 4.0, "#FFF6EE", "#FFD2C2", "#C28ECE", alea, 20)
        nuage(58.0, 13.0, 6.0, 2.4, "#FFF6EE", "#FFD2C2", "#C28ECE", alea, 14)

    def pavillon(x, y, l, dessin):
        """Petit drapeau planté sur un sommet."""
        h = l / 1.5
        ligne(x, y, x, y - 9.0, "#5E4272", 0.5)
        with repere(x, y - 9.2, 1, 4):
            remplir(rect(-0.2, -0.2, l + 0.4, h + 0.4), "#FFF6E6")
            with decoupe(rect(0, 0, l, h)):
                dessin(l, h)

    def saba(l, h):
        remplir(rect(0, 0, l, h / 2), "#DC171D")
        remplir(rect(0, h / 2, l, h / 2), "#002D86")
        remplir(trace((l / 2, 0), (l, h / 2), (l / 2, h), (0, h / 2)), "#FFFFFF")
        remplir(etoile(l / 2, 0.53 * h, 0.29 * h), "#F9D90F")

    def saint_eustache(l, h):
        remplir(rect(0, 0, l, h), "#DC171D")
        for x in (0.03, 0.515):
            for y in (0.04, 0.52):
                remplir(rect(x * l, y * h, 0.455 * l, 0.44 * h), "#002D86")
        remplir(
            trace(
                (l / 2, 0.23 * h),
                (0.79 * l, h / 2),
                (l / 2, 0.77 * h),
                (0.21 * l, h / 2),
            ),
            "#DC171D",
        )
        remplir(
            trace(
                (l / 2, 0.3 * h), (0.73 * l, h / 2), (l / 2, 0.7 * h), (0.27 * l, h / 2)
            ),
            "#FFFFFF",
        )
        remplir(
            trace(
                (0.33 * l, 0.6 * h),
                (0.5 * l, 0.56 * h),
                (0.6 * l, 0.44 * h),
                (0.68 * l, 0.6 * h),
            ),
            "#00862E",
        )

    def iles():
        # Saba, cône abrupt coiffé de son nuage
        axe = lisser(
            [
                (17.0, 48.0),
                (22.0, 43.0),
                (26.0, 34.6),
                (29.4, 31.0),
                (32.6, 31.6),
                (36.4, 38.0),
                (41.0, 44.0),
                (45.0, 48.0),
            ],
            7,
        )
        remplir(trace(*axe), degrade(0, 31, 0, 48, "#5E6EAE", "#8E8ECA", "#D2AEDA"))
        pavillon(31.0, 32.0, 7.0, saba)
        nuage(
            30.6, 35.0, 8.0, 2.6, "#FFFFFF", "#FFE6E2", "#C2A2DA", random.Random(9), 14
        )
        for x, y in (
            (25.0, 43.0),
            (28.0, 41.6),
            (31.4, 43.2),
            (34.0, 41.8),
            (36.6, 44.2),
        ):
            remplir(rect(x - 0.7, y - 0.8, 1.4, 1.0), "#FFFFFF")
            remplir(
                trace((x - 1.0, y - 0.7), (x, y - 1.7), (x + 1.0, y - 0.7)), "#D23E4E"
            )
        # Saint-Eustache : collines au nord, Quill au sud
        axe = lisser(
            [
                (62.0, 48.0),
                (66.0, 45.0),
                (70.0, 43.6),
                (75.0, 45.6),
                (81.0, 45.0),
                (86.0, 39.0),
                (89.0, 34.6),
                (91.0, 35.4),
                (93.4, 35.2),
                (95.6, 34.4),
                (99.0, 39.6),
                (104.0, 45.0),
                (106, 48),
            ],
            7,
        )
        remplir(trace(*axe), degrade(0, 34, 0, 48, "#6E72B2", "#9E96CE", "#DEB2DA"))
        pavillon(89.6, 35.2, 7.0, saint_eustache)

    def obelisque(x, y, h, c):
        """Repère peint qui guidait les navires du sel."""
        remplir(
            trace((x - 0.13 * h, y), (x - 0.045 * h, y - 0.9 * h), (x, y - h), (x, y)),
            mix(c, "#FFFFFF", 0.3),
        )
        remplir(
            trace((x + 0.13 * h, y), (x + 0.045 * h, y - 0.9 * h), (x, y - h), (x, y)),
            mix(c, "#3E1E4E", 0.25),
        )

    def salines():
        painter.fillRect(
            QRectF(0, 46.6, 100, 8), degrade(0, 46.6, 0, 53, "#5E7ECE", "#6EB2DE")
        )
        vagues(47.4, 52, ("#FFFFFF", "#C2D2FF"), random.Random(2), 120)
        painter.fillRect(
            QRectF(0, 52, 100, 42),
            degrade(0, 52, 0, 93, "#FFC2CE", "#FF8EB6", "#F2629E", "#D23E8E"),
        )
        remplir(
            trace(
                (-1, 52.6),
                (30, 51.4, 60, 52.6),
                (80, 53.4, 101, 52.0),
                (101, 56.4),
                (-1, 57.2),
            ),
            degrade(0, 52, 0, 57, "#FFFFFF", "#FFE6E6"),
        )
        # Pyramides de sel
        for x, h, l in (
            (4.0, 8.4, 8.6),
            (16.0, 9.4, 9.4),
            (70.0, 8.8, 9.0),
            (96.0, 9.6, 10.0),
            (83.0, 10.4, 10.6),
        ):
            remplir(
                trace(
                    (x - l, 57.0),
                    (x - 0.8, 57.0 - h),
                    (x + 0.2, 56.8 - h),
                    (x + 0.24 * l, 57.0),
                ),
                degrade(x - l, 0, x, 0, "#FFFFFF", "#FFF6F6"),
            )
            remplir(
                trace(
                    (x + 0.2, 56.8 - h),
                    (x + 1.0, 57.0 - h),
                    (x + l, 57.0),
                    (x + 0.2 * l, 57.0),
                ),
                degrade(x, 0, x + l, 0, "#E2B6DE", "#C296D2"),
            )
        obelisque(28.0, 57.6, 11.0, "#F27E2E")
        # Croûtes de sel entre les bassins
        for pts in (
            (
                (-2, 64.0),
                (24, 61.6, 50, 64.6),
                (76, 67.6, 102, 63.0),
                (102, 64.4),
                (76, 69.0, 50, 66.0),
                (24, 63.2, -2, 65.8),
            ),
            ((-2, 82.0), (12, 77.0, 30, 84.0), (38, 88.0, 34, 95), (-2, 95)),
            ((102, 80.0), (92, 80.0, 84, 87.0), (78, 91.0, 80, 95), (102, 95)),
        ):
            remplir(trace(*pts), rgba("#FFFFFF", 90))
        vagues(58, 92, ("#FFFFFF", "#FFD2E2", "#E2468E"), random.Random(4), 420)
        # Cristaux au premier plan
        alea = random.Random(5)
        for _ in range(nombre(60)):
            x = alea.choice((alea.uniform(0, 22), alea.uniform(86, 100)))
            y = alea.uniform(88.6, 93)
            t = alea.uniform(0.6, 1.5)
            remplir(
                trace((x - t, y), (x, y - 1.2 * t), (x + t, y), (x, y + 0.5 * t)),
                alea.choice(("#FFFFFF", "#FFEEF4", "#F2D2EA")),
            )

    # 1.3 -- Les flamants ------------------------------------------------------

    def flamant(x, y, e, sens, regard, teinte=0.0):
        """Debout sur une patte, tourné vers la gauche si sens = 1."""
        vif = mix("#FF6E7E", "#FFC2D2", teinte)
        clair = mix("#FFA69E", "#FFDCE2", teinte)
        fonce = mix("#E2425E", "#F29EBE", teinte)
        ovale(x, y, 5 * e, 0.8 * e, rgba("#FFFFFF", 130))
        ligne(x, y, x + 0.3 * e, y + 2.4 * e, rgba(fonce, 90), 0.8 * e)
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        try:
            membre([(0.6, -22.0), (0.2, -11.0), (0, 0)], (0.75, 0.6, 0.55), fonce)
            ovale(0.2, -11.4, 1.0, 1.1, fonce)
            membre([(3.0, -21.0), (9.0, -14.4), (3.0, -11.6)], (0.75, 0.7, 0.5), fonce)
            remplir(trace((3.4, -12.2), (0.2, -10.6), (1.0, -9.4), (3.6, -11.0)), fonce)
            for k in range(4):
                plume(7.0, -26.0 + 0.7 * k, 6 + 11 * k, 7.6, 1.3, fonce, clair)
            # Cou en S, corps
            membre(
                [
                    (-5.0, -26.0),
                    (-11.4, -28.6),
                    (-10.6, -35.6),
                    (-6.4, -40.4),
                    (-7.0, -46.0),
                    (-10.4, -47.2),
                ],
                (3.0, 2.0, 1.5, 1.35, 1.4, 2.0),
                degrade(0, -48, 0, -24, vif, clair, vif),
            )
            remplir(
                trace(
                    (-8.4, -26.0),
                    (-7.0, -33.4, 1.0, -32.6),
                    (9.0, -31.6, 11.0, -25.0),
                    (7.0, -20.0, 0.0, -20.0),
                    (-7.6, -20.4, -8.4, -26.0),
                ),
                degrade(0, -33, 0, -20, clair, vif, fonce),
            )
            plumes(
                [(-4.0, -29.0), (2.0, -29.6), (7.0, -27.0)],
                [(-4.4, -25.0), (2.0, -24.4), (7.6, -23.4)],
                3,
                7,
                22,
                5.0,
                1.1,
                (vif, fonce, clair),
                "#FFE2DE",
            )
            # Tête et bec coudé
            ovale(-10.6, -47.2, 2.5, 2.2, vif)
            remplir(
                trace(
                    (-12.0, -48.8),
                    (-15.6, -48.6, -17.0, -45.4),
                    (-17.6, -42.4, -15.6, -41.0),
                    (-14.8, -43.4, -13.0, -44.6),
                    (-11.6, -45.0, -11.4, -46.0),
                ),
                "#FFE8D2",
            )
            remplir(
                trace(
                    (-16.8, -45.8),
                    (-18.0, -42.4, -15.6, -40.4),
                    (-14.6, -43.0, -13.8, -44.0),
                    (-15.4, -44.2, -16.8, -45.8),
                ),
                "#2E2234",
            )
            courbe(-12.0, -46.2, -14.6, -45.8, -15.8, -42.4, "#5E3A4A", 0.3)
            if regard == "choque":
                ovale(-10.8, -48.2, 1.7, 1.7, "#FFFFFF")
                ovale(-11.4, -48.2, 0.6, 0.6, "#2E1A2E")
                courbe(-12.4, -50.8, -10.8, -51.8, -9.2, -50.6, "#A21E4E", 0.5)
            else:
                ovale(-10.8, -48.0, 1.5, 1.4, "#FFFFFF")
                ovale(-11.6, -47.8, 0.6, 0.7, "#2E1A2E")
                remplir(trace((-12.6, -48.4), (-10.8, -50.4, -9.0, -48.2)), fonce)
        finally:
            painter.restore()

    def lointains():
        """Le reste de la troupe, tous sur une patte."""
        for x, y, e, s in (
            (10.0, 62.4, 0.2, 1),
            (3.4, 61.6, 0.18, 1),
            (97.4, 61.6, 0.18, 1),
            (74.0, 62.0, 0.19, 1),
        ):
            flamant(x, y, e, s, "calme", 0.3)

    def poussin():
        """Poussin gris, sur une patte lui aussi, plein d'admiration."""
        gris, clair, fonce = "#B2AEC2", "#E6E2EE", "#7E7A96"
        with repere(33.6, 90.4):
            ovale(0, 0, 4.4, 0.7, rgba("#FFFFFF", 130))
            membre([(0, -7.6), (0, 0)], (0.6, 0.5), fonce)
            membre([(1.0, -7.4), (-3.0, -4.6), (0.2, -3.6)], (0.55, 0.5, 0.4), fonce)
            remplir(
                trace(
                    (-5.0, -10.0),
                    (-4.0, -14.6, 0.8, -14.0),
                    (5.4, -13.0, 4.8, -9.4),
                    (3.6, -6.0, -0.4, -6.2),
                    (-4.6, -6.6, -5.0, -10.0),
                ),
                degrade(0, -14, 0, -6, clair, gris, fonce),
            )
            pelage(
                [(-4.6, -9.6), (-2.4, -7.2), (2.4, -7.0), (4.6, -9.6)],
                0.8,
                1.6,
                -0.3,
                0.8,
                (clair, gris, fonce),
                0.3,
                2,
                50,
            )
            membre(
                [(3.4, -11.4), (6.4, -14.4), (4.6, -18.4)],
                (1.9, 1.5, 1.5),
                degrade(0, -18, 0, -10, clair, gris),
            )
            ovale(5.0, -19.4, 3.0, 2.8, degrade(0, -22, 0, -17, clair, gris))
            for a in (-120, -95, -70):
                plume(4.8, -21.6, a, 2.0, 0.4, clair)
            remplir(
                trace(
                    (7.2, -20.8), (10.2, -20.6, 10.6, -17.4), (9.2, -18.6, 7.4, -18.0)
                ),
                "#5E5672",
            )
            ovale(6.0, -20.2, 1.35, 1.45, "#FFFFFF")
            ovale(6.4, -20.6, 0.85, 0.95, "#2E1A2E")
            ovale(6.7, -21.0, 0.36, 0.38, "#FFFFFF")
            ovale(4.4, -18.2, 0.8, 0.5, rgba("#FF6E8E", 180))
            coeur(-1.6, -26.6, 0.66, -12)
            coeur(2.4, -30.0, 0.44, 10)

    def coeur(x, y, e, angle):
        with repere(x, y, e, angle):
            remplir(
                trace(
                    (0, 3.0),
                    (-4.6, -0.4, -3.0, -2.6),
                    (-1.2, -4.0, 0, -1.6),
                    (1.2, -4.0, 3.0, -2.6),
                    (4.6, -0.4, 0, 3.0),
                ),
                "#FFFFFF",
            )

    # 1.4 -- L'âne -------------------------------------------------------------

    def ane():
        """Une patte dans l'eau, les trois autres repliées, l'air très concentré."""
        clair, gris, fonce, creme = "#C2BECE", "#9A94AC", "#6A6480", "#FFF6EE"
        rose = "#FF7EA2"
        ovale(68.4, 90.8, 8.0, 1.1, rgba("#FFFFFF", 150))
        # Pattes repliées du fond
        membre([(51.0, 70.0), (46.4, 76.6), (52.0, 79.6)], (2.2, 1.7, 1.3), fonce)
        membre([(73.0, 66.0), (80.4, 73.0), (76.0, 79.0)], (3.2, 2.0, 1.3), fonce)
        for x, y, a in ((53.0, 80.0, -70), (75.0, 80.2, 34)):
            with repere(x, y, 1, a):
                remplir(
                    trace((-1.5, -1.0), (1.5, -1.0), (1.8, 1.6), (-1.8, 1.6)), "#3E3450"
                )
        # Queue
        membre([(76.6, 57.6), (80.6, 62.0), (80.0, 68.0)], (0.9, 0.7, 0.6), fonce)
        for a in (60, 78, 96, 114):
            plume(80.0, 67.6, a, 6.4, 1.1, rose, "#FFD2DE")
            # Corps
        corps = trace(
            (44.4, 58.0),
            (46.0, 50.6, 54.0, 52.0),
            (62.0, 54.6, 69.0, 51.8),
            (78.0, 51.0, 78.0, 60.0),
            (77.4, 69.0, 69.0, 71.0),
            (60.0, 74.0, 52.0, 71.6),
            (44.4, 69.0, 44.4, 58.0),
        )
        remplir(corps, degrade(0, 51, 0, 73, clair, gris, "#7E7896"))
        for pts in (
            [(47.0, 66.4), (51.0, 69.4), (56.4, 71.0)],
            [(56.0, 71.2), (59.0, 71.6), (62.0, 71.0)],
        ):
            pelage(pts, 0.9, 2.0, -0.1, 0.9, (clair, gris, fonce), 0.34, 3, 44)
        # Patte arrière d'appui, patte de devant repliée
        appui = trace(
            (63.6, 58.0),
            (76.0, 56.0, 77.6, 62.0),
            (77.6, 70.0, 71.4, 76.0),
            (70.2, 78.0, 70.4, 80.0),
            (70.0, 84.0, 70.4, 88.0),
            (66.4, 88.0),
            (66.6, 83.0, 66.0, 79.0),
            (65.0, 72.0, 62.0, 67.0),
            (61.0, 61.0, 63.6, 58.0),
        )
        remplir(appui, degrade(0, 60, 0, 88, rgba(gris, 0), gris, "#8A84A0", fonce))
        courbe(66.4, 78.4, 68.2, 80.0, 70.2, 78.0, fonce, 0.5)
        remplir(
            trace((66.2, 87.4), (70.6, 87.4), (71.4, 91.0), (65.4, 91.0)), "#3E3450"
        )
        membre(
            [(49.0, 64.0), (44.0, 73.6), (50.0, 77.4)],
            (3.8, 2.0, 1.4),
            degrade(0, 60, 0, 78, rgba(gris, 0), gris, fonce),
        )
        with repere(51.2, 78.2, 1, -60):
            remplir(
                trace((-1.5, -1.0), (1.5, -1.0), (1.8, 1.6), (-1.8, 1.6)), "#3E3450"
            )
        # Cou et crinière
        for k in range(13):
            plume(
                50.8 + 0.03 * k,
                32.6 + 1.6 * k,
                -46 + 5 * k,
                5.4,
                1.2,
                "#4E4462",
                "#6A6480",
            )
        encolure = trace(
            (55.4, 53.6),
            (51.4, 47.0, 53.0, 37.0),
            (45.0, 33.0, 43.4, 40.0),
            (43.0, 49.0, 44.6, 62.0),
            (52.0, 64.0, 55.4, 53.6),
        )
        remplir(encolure, degrade(43, 0, 55, 0, clair, gris, fonce))
        # Oreilles
        for x, a in ((50.6, -58), (46.4, -98)):
            with repere(x, 32.6, 1, a):
                plume(0, 0, 0, 13.0, 2.6, fonce if a > -80 else gris)
                plume(1.4, 0, 0, 10.0, 1.4, "#F2B6C6")
        # Tête
        tete = trace(
            (52.6, 35.0),
            (51.0, 28.6, 45.0, 30.0),
            (41.0, 31.4, 38.0, 36.6),
            (34.4, 41.0, 33.6, 44.4),
            (33.6, 48.6, 38.0, 48.4),
            (42.4, 47.4, 46.0, 45.0),
            (53.0, 42.0, 52.6, 35.0),
        )
        remplir(tete, degrade(38, 30, 48, 48, clair, gris, fonce))
        with decoupe(tete):
            ovale(35.4, 46.4, 5.2, 4.6, creme)
        # Yeux à la même hauteur, tournés vers le flamant
        for x, t in ((43.0, 2.15), (47.5, 2.35)):
            ovale(x, 35.8, t + 0.75, t + 0.85, creme)
        for x, t in ((43.0, 2.15), (47.5, 2.35)):
            ovale(x, 35.8, t, t + 0.1, "#FFFFFF")
            ovale(x - 0.75, 36.0, 1.1, 1.25, "#2E1A2E")
            ovale(x - 0.4, 35.5, 0.4, 0.4, "#FFFFFF")
            trait(
                trace((x - 1.9, 32.6), (x, 31.0, x + 1.9, 32.6), ferme=False),
                "#4E4462",
                0.8,
            )
        ovale(35.0, 43.8, 0.6, 0.45, "#5E4A5E")
        courbe(34.8, 46.8, 37.8, 47.2, 40.6, 44.8, "#5E4A5E", 0.5)
        remplir(
            trace(
                (37.0, 46.6),
                (39.0, 45.8),
                (39.6, 49.0, 38.4, 49.4),
                (37.0, 49.4, 37.0, 46.6),
            ),
            "#FF6E8E",
        )
        ovale(41.0, 41.0, 1.6, 1.0, rgba("#FF6E8E", 160))
        # Boa de plumes
        alea = random.Random(4)
        axe = lisser(
            [
                (55.6, 47.0),
                (52.0, 53.0),
                (46.6, 54.0),
                (42.4, 49.6),
                (41.4, 56.0),
                (42.4, 63.0),
            ],
            7,
        )
        for px, py in axe:
            for k in range(5):
                plume(
                    px,
                    py,
                    72 * k + alea.uniform(-24, 24),
                    alea.uniform(2.4, 3.7),
                    0.8,
                    alea.choice((rose, "#FF9EBA", "#FFC2D2", "#F2527E")),
                )
        # Il vacille
        for s, x in ((-1, 63.0), (1, 73.8)):
            for d in (0, 1.6):
                courbe(
                    x + s * d,
                    83.0 - d,
                    x + s * (1.4 + d),
                    85.0,
                    x + s * d,
                    87.0 + d,
                    "#FFFFFF",
                    0.5,
                )

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Dentelle de Saba : fils tirés en soleils et en croisillons."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#A22E72"))
        pas = 100 / 13
        blanc = "#FFF6FA"
        for k in range(14):
            x = pas * k
            for a in range(0, 180, 30):
                c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
                ligne(
                    x - 2.7 * c,
                    96.9 - 2.7 * d,
                    x + 2.7 * c,
                    96.9 + 2.7 * d,
                    blanc,
                    0.28,
                )
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for rr, e in ((2.8, 0.55), (1.5, 0.3)):
                painter.setPen(QPen(QColor(blanc), e))
                painter.drawEllipse(QPointF(x, 96.9), rr, rr)
            painter.setPen(Qt.PenStyle.NoPen)
            m = x + pas / 2
            for dx, dy in ((0, -2.2), (0, 2.2), (-0.9, 0), (0.9, 0)):
                remplir(
                    trace(
                        (m + dx - 0.7, 96.9 + dy),
                        (m + dx, 95.9 + dy),
                        (m + dx + 0.7, 96.9 + dy),
                        (m + dx, 97.9 + dy),
                    ),
                    blanc,
                )
        for y, e in ((93.0, 1.0), (100.0, 0.8)):
            ligne(-1, y, 101, y, blanc, e)

    def bonaire(l, h):
        remplir(rect(0, 0, l, h), "#FFFFFF")
        remplir(trace((0, 0), (0.415 * l, 0), (0, 0.415 * h)), "#FFD704")
        remplir(trace((l, 0), (l, h), (0, h)), "#003087")
        x, y, r1 = 0.279 * l, 0.43 * h, 0.144 * l
        for a in range(0, 360, 90):
            with repere(x, y, r1, a):
                remplir(trace((-0.16, -0.95), (0, -1.16), (0.16, -0.95)), "#10191F")
        ovale(x, y, r1, r1, "#10191F")
        ovale(x, y, 0.86 * r1, 0.86 * r1, "#FFFFFF")
        remplir(etoile(x, y, 0.58 * r1, 0.577, 6), "#D50032")

    def drapeaux():
        """Drapeau de Bonaire, puis drapeau des Pays-Bas."""
        l, h = 15.6, 10.4
        with cadre_drapeau(l, h):
            bonaire(l, h)
        with cadre_drapeau(l, h, 21.2):
            for k, c in enumerate(("#AE1C28", "#FFFFFF", "#21468B")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3), QColor(c))

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        iles()
        salines()
        lointains()
        flamant(16.0, 88.0, 0.92, -1, "choque")
        flamant(90.0, 87.4, 0.94, 1, "calme")
        ane()
        poussin()
        assombrir_bords("#5E1E5E", 46)
        frise()
        drapeaux()
    finally:
        painter.restore()
