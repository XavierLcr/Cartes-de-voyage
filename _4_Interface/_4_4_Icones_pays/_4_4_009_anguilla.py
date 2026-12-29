################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.009 – Anguilla                                                           #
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


def draw_anguilla_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Les adresses internet en « .ai » appartiennent à Anguilla, et la mode de l'intelligence
    artificielle (AI en anglais) rapporte à la petite île près de la moitié de ses recettes. Les
    robots viennent donc y passer leurs vacances : le grand se recharge sur un transat, branché à
    un cocotier, sans voir que l'une des innombrables chèvres de l'île grignote son câble. Au
    large, les sloops de bois à voile immense, sport national. Frise de dauphins, comme sur les
    armoiries ; drapeau d'Anguilla et drapeau du Royaume-Uni.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (60.0, 6.0)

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

    # 1.2 -- La baie -----------------------------------------------------------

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
            QRectF(0, 0, 100, 42), degrade(0, 0, 0, 41, "#0E7ED2", "#3EB2EE", "#B2EEFA")
        )
        halo(*SOLEIL, 26, 22, "#FFFFFF", 170)
        alea = random.Random(3)
        nuage(20.0, 38.6, 17.0, 8.0, "#FFFFFF", "#F6FBFF", "#9ED2F2", alea, 24)
        nuage(69.0, 24.0, 8.0, 3.6, "#FFFFFF", "#F6FBFF", "#9ED2F2", alea, 16)
        nuage(48.0, 40.0, 12.0, 4.4, "#FFFFFF", "#F6FBFF", "#9ED2F2", alea, 18)

    def mer():
        painter.fillRect(
            QRectF(0, 40, 100, 30),
            degrade(0, 40, 0, 66, "#0E72C2", "#12A6D6", "#3EDAD8", "#B2F6E6"),
        )
        vagues(41, 62, ("#FFFFFF", "#8EF2EE", "#0E8ECE"), random.Random(5), 420)

    def sloop(x, y, e, c, gite=-9):
        """Voilier de course : coque de bois et grand-voile démesurée."""
        ovale(x, y + 0.6 * e, 6.6 * e, 0.8 * e, rgba("#0E5EA2", 110))
        with repere(x, y, e, gite):
            ligne(0, 0, 0, -18.6, "#7E4E3A", 0.5)
            ligne(0.4, -1.4, 8.4, -1.0, "#7E4E3A", 0.5)
            voile = trace((0.5, -18.2), (3.6, -9.0, 9.0, -1.8), (4.0, -1.2, 0.5, -1.8))
            remplir(voile, degrade(0, 0, 9, 0, "#FFFFFF", "#EEF6FF"))
            with decoupe(voile):
                remplir(trace((-1, -18.6), (10, -18.6), (10, -10.6), (-1, -13.0)), c)
                for k in range(4):
                    ligne(
                        0, -4.4 - 3.4 * k, 10, -3.4 - 3.4 * k, rgba("#8EAECE", 150), 0.2
                    )
            remplir(
                trace(
                    (-0.5, -15.0), (-1.4, -6.0, -6.4, -1.0), (-2.6, -1.2, -0.5, -1.6)
                ),
                degrade(-6, 0, 0, 0, "#D2E6F6", "#FFFFFF"),
            )
            remplir(
                trace(
                    (-7.0, -1.0),
                    (0, -0.2, 6.6, -0.9),
                    (5.8, 1.6, 4.0, 1.6),
                    (-3.0, 1.8),
                    (-5.6, 1.4, -7.0, -1.0),
                ),
                degrade(0, -1, 0, 1.8, mix(c, "#FFFFFF", 0.25), c),
            )
            ligne(-6.6, -0.9, 6.4, -0.7, "#FFFFFF", 0.3)
            for k in range(4):
                ovale(2.0 + 1.1 * k, -1.6, 0.5, 0.55, "#5E3A32")
                remplir(
                    rect(1.6 + 1.1 * k, -1.4, 0.8, 0.9),
                    "#FFFFFF" if k % 2 else "#FFD23E",
                )
        for k in range(3):
            ligne(
                x + 3.0 * e + 2 * k * e,
                y + (0.7 + 0.4 * k) * e,
                x + 8.4 * e + 2 * k * e,
                y + (0.7 + 0.4 * k) * e,
                rgba("#FFFFFF", 190),
                0.24 * e,
            )

    def plage():
        remplir(
            trace(
                (-2, 62.4),
                (18, 58.6, 40, 62.0),
                (66, 66.0, 102, 58.4),
                (102, 95),
                (-2, 95),
            ),
            rgba("#FFFFFF", 210),
        )
        remplir(
            trace(
                (-2, 63.8),
                (18, 60.2, 40, 63.4),
                (66, 67.2, 102, 60.0),
                (102, 95),
                (-2, 95),
            ),
            degrade(0, 60, 0, 93, "#E2D6BE", "#FFF6E2", "#FFEECE", "#F2D6AE"),
        )
        alea = random.Random(8)
        for _ in range(nombre(90)):
            x, y = alea.uniform(0, 100), alea.uniform(68, 92)
            ovale(
                x,
                y,
                alea.uniform(0.3, 1.2),
                0.2,
                rgba(alea.choice(("#FFFFFF", "#D2AE86")), 140),
            )

    def cocotier():
        """Le cocotier-chargeur, avec sa prise."""
        palmier(
            93.6,
            90.0,
            87.0,
            27.0,
            3.0,
            11,
            ("#0E6E52", "#2E9E5A", "#8ED25E"),
            ("#7E5A52", "#D2A27E"),
            "#D2F28E",
            "#9E6A3E",
        )
        with repere(91.6, 61.4, 1, 6):
            remplir(
                rect(-2.4, -2.8, 4.8, 5.6), degrade(-2, 0, 2, 0, "#FFFFFF", "#D2DAE6")
            )
            for s in (-1, 1):
                ovale(0.9 * s, -0.8, 0.44, 0.6, "#3E4A5E")

    # 1.3 -- Les robots en vacances --------------------------------------------

    def lettres():
        """« .ai » tracé dans le sable."""
        for d, c in ((0.5, "#FFFFFF"), (0, "#C2925E")):
            with repere(6.2, 89.6 + d, 1.0, -3):
                ovale(0, -0.4, 1.1, 0.9, c)
                a = trace(
                    (8.6, -4.4),
                    (6.6, -6.0, 4.6, -4.4),
                    (2.8, -2.2, 4.8, -0.4),
                    (6.8, 0.8, 8.6, -1.2),
                    ferme=False,
                )
                trait(a, c, 1.4)
                ligne(8.8, -5.4, 9.2, 0, c, 1.4)
                ligne(12.4, -5.0, 12.8, 0, c, 1.4)
                ovale(12.2, -7.8, 1.0, 0.9, c)

    def petit_robot(x, y, e, teinte, bouee=False, baton=False):
        """Petit robot rond à écran, jambes courtes."""
        clair = mix(teinte, "#FFFFFF", 0.5)
        fonce = mix(teinte, "#2E2A5E", 0.45)
        ovale(x, y + 0.2 * e, 5.4 * e, 0.9 * e, rgba("#A2764E", 110))
        with repere(x, y, e):
            for s in (-1, 1):
                membre([(2.0 * s, -4.0), (2.2 * s, -0.8)], (0.8, 0.8), "#8E9AB2")
                remplir(
                    trace(
                        (2.2 * s - 1.5, 0),
                        (2.2 * s - 1.5, -1.8, 2.2 * s, -1.8),
                        (2.2 * s + 1.5, -1.8, 2.2 * s + 1.5, 0),
                    ),
                    fonce,
                )
            ligne(0, -14.6, 0, -17.2, "#8E9AB2", 0.5)
            ovale(0, -17.6, 0.9, 0.9, "#FF4E6E")
            corps = trace(
                (-5.0, -9.0),
                (-5.4, -15.0, 0, -15.0),
                (5.4, -15.0, 5.0, -9.0),
                (5.0, -3.0, 0, -3.0),
                (-5.0, -3.0, -5.0, -9.0),
            )
            remplir(corps, degrade(-5, 0, 5, 0, clair, teinte, fonce))
            ecran = trace(
                (-3.8, -10.4),
                (-3.8, -13.4, 0, -13.4),
                (3.8, -13.4, 3.8, -10.4),
                (3.8, -7.6, 0, -7.6),
                (-3.8, -7.6, -3.8, -10.4),
            )
            remplir(ecran, "#1E2E52")
            for s in (-1, 1):
                if bouee:
                    ovale(1.6 * s, -11.0, 1.0, 1.2, "#8EF6FF")
                    ovale(1.6 * s, -10.6, 0.4, 0.5, "#1E2E52")
                else:
                    courbe(
                        1.6 * s - 0.9,
                        -10.6,
                        1.6 * s,
                        -12.2,
                        1.6 * s + 0.9,
                        -10.6,
                        "#8EF6FF",
                        0.6,
                    )
            if bouee:
                trait(
                    trace(
                        (-1.6, -8.7),
                        (-0.8, -9.3),
                        (0, -8.7),
                        (0.8, -9.3),
                        (1.6, -8.7),
                        ferme=False,
                    ),
                    "#8EF6FF",
                    0.4,
                )
                ovale(
                    0,
                    -5.0,
                    7.0,
                    2.3,
                    degrade(-7, 0, 7, 0, "#FFE65E", "#FFC22E", "#F29E1E"),
                )
                ovale(0, -5.9, 4.8, 0.9, fonce)
                membre([(6.0, -5.8), (7.4, -8.6)], (1.1, 0.9), "#FFD23E")
                ovale(7.6, -9.6, 1.9, 1.7, "#FFDC4E")
                remplir(trace((8.8, -10.0), (11.2, -9.2), (8.8, -8.6)), "#FF7E3E")
                ovale(8.0, -10.2, 0.34, 0.4, "#2E2A3E")
                for s in (-1, 1):
                    membre(
                        [(4.6 * s, -9.0), (7.0 * s, -11.4), (6.2 * s, -14.0)],
                        (0.7, 0.6, 0.6),
                        "#8E9AB2",
                    )
                    ovale(6.2 * s, -14.4, 1.0, 1.0, fonce)
            else:
                courbe(-1.4, -9.3, 0, -8.0, 1.4, -9.3, "#8EF6FF", 0.5)
                membre([(4.6, -8.0), (6.8, -5.6)], (0.7, 0.6), "#8E9AB2")
                ovale(6.9, -5.2, 1.0, 1.0, fonce)
            if baton:
                ligne(-5.4, -11.4, -9.4, -0.8, "#8E5E3E", 0.7)
                membre([(-4.6, -8.0), (-7.2, -6.8)], (0.7, 0.6), "#8E9AB2")
                ovale(-7.2, -6.6, 1.1, 1.1, fonce)

    def transat():
        ovale(47, 90.0, 29, 2.2, rgba("#A2764E", 130))
        bois, fonce = "#D29A5E", "#9E6A42"
        for a, b in (
            ((30, 62), (36, 90)),
            ((68, 81.4), (70, 90)),
            ((46, 82), (42, 90)),
        ):
            ligne(*a, *b, fonce, 1.5)
        toile = trace(
            (20.4, 47.0),
            (30.0, 72.0, 45.0, 81.6),
            (58.0, 83.6, 72.0, 80.0),
            (72.6, 82.4),
            (58.0, 86.6, 43.6, 84.4),
            (27.0, 74.6, 17.6, 48.4),
        )
        remplir(toile, "#FFFFFF")
        axe = lisser(
            [(19.0, 47.7), (29.0, 71.0), (44.4, 83.0), (58.0, 84.0), (72.4, 81.2)], 10
        )
        with decoupe(toile):
            for k in range(0, len(axe) - 2, 4):
                trait(trace(*axe[k : k + 3], ferme=False), "#1E6EC2", 6)
        for a, b in (((18.0, 46.4), (45.4, 84.8)), ((42.0, 84.6), (74.0, 82.0))):
            ligne(*a, *b, bois, 1.3)

    def tuyau(points, w, couleur):
        """Bras ou jambe en flexible annelé."""
        membre(points, (w, w), couleur)
        axe = lisser(points, 8)
        for k in range(1, len(axe) - 1):
            (x1, y1), (x2, y2) = axe[k - 1], axe[k + 1]
            d = math.hypot(x2 - x1, y2 - y1) or 1
            nx, ny = -(y2 - y1) / d * w, (x2 - x1) / d * w
            ligne(
                axe[k][0] - nx,
                axe[k][1] - ny,
                axe[k][0] + nx,
                axe[k][1] + ny,
                rgba("#3E4A6E", 120),
                0.3,
            )

    def robot():
        """Grand robot corail allongé, lunettes noires et noix de coco."""
        vif, clair, fonce = "#FF7E5E", "#FFB69A", "#C2425E"
        acier = degrade(0, 50, 0, 90, "#E2EAF6", "#A2AECA", "#7E8AAE")
        # Bras replié derrière la tête
        tuyau([(33.0, 62.0), (17.6, 60.0), (21.0, 48.0)], 1.7, acier)
        # Jambe du fond, repliée
        tuyau([(50.0, 76.0), (59.6, 61.6), (63.6, 77.0)], 2.1, acier)
        remplir(
            trace((60.8, 80.0), (60.6, 75.0, 65.0, 75.4), (71.0, 76.0, 70.6, 80.0)),
            degrade(61, 0, 71, 0, vif, fonce),
        )
        # Torse
        with repere(46.4, 77.4, 1, -36):
            torse = trace(
                (-9.0, -18.0),
                (-9.0, -22.0, -4.0, -22.0),
                (4.0, -22.0),
                (9.0, -22.0, 9.0, -18.0),
                (9.6, -4.0),
                (9.0, 1.6, 3.0, 1.8),
                (-3.0, 1.8),
                (-9.0, 1.6, -9.6, -4.0),
            )
            remplir(torse, degrade(-9, 0, 9, 0, fonce, vif, clair))
            for x, y in ((-7.0, -19.6), (7.0, -19.6), (-7.2, -1.0), (7.2, -1.0)):
                ovale(x, y, 0.7, 0.7, "#FFE2D2")
            # Jauge de charge
            remplir(rect(-5.6, -15.4, 11.2, 6.6), "#1E2E52")
            remplir(rect(-4.4, -14.2, 8.0, 4.2), "#FFFFFF")
            remplir(rect(-3.8, -13.6, 6.8, 3.0), "#1E2E52")
            remplir(rect(3.8, -13.0, 0.8, 1.8), "#FFFFFF")
            for k in range(3):
                remplir(rect(-3.4 + 2.15 * k, -13.2, 1.7, 2.2), "#5EF28E")
            for k in range(3):
                ovale(
                    -3.4 + 3.4 * k, -5.6, 1.1, 1.1, ("#FFD23E", "#5EDAF2", "#FFFFFF")[k]
                )
        # Jambe de devant, croisée
        tuyau([(52.0, 79.6), (60.6, 75.0), (68.4, 69.0)], 2.3, acier)
        with repere(69.6, 67.6, 0.94, -34):
            remplir(
                trace((-2.6, 3.0), (-2.8, -4.6, 1.8, -5.0), (6.0, -5.0, 6.0, 3.0)),
                degrade(-2, 0, 6, 0, clair, vif, fonce),
            )
        # Tête
        with repere(30.0, 48.4, 1.0, -10):
            membre([(1.6, 8.6), (3.0, 12.0)], (2.6, 2.6), acier)
            ligne(0, -9.0, 0, -13.0, "#8E9AB2", 0.8)
            ovale(0, -14.0, 1.6, 1.6, "#FFD23E")
            for s in (-1, 1):
                remplir(rect(10.2 * s - 1.4, -3.0, 2.8, 6.4), fonce)
            crane = trace(
                (-10.4, -4.0),
                (-10.4, -9.4, -5.0, -9.4),
                (5.0, -9.4),
                (10.4, -9.4, 10.4, -4.0),
                (10.4, 4.6),
                (10.4, 9.4, 5.0, 9.4),
                (-5.0, 9.4),
                (-10.4, 9.4, -10.4, 4.6),
            )
            remplir(crane, degrade(-10, -9, 10, 9, clair, vif, fonce))
            plaque = trace(
                (-8.4, -3.6),
                (-8.4, -7.2, -4.6, -7.2),
                (4.6, -7.2),
                (8.4, -7.2, 8.4, -3.6),
                (8.4, 4.0),
                (8.4, 7.4, 4.6, 7.4),
                (-4.6, 7.4),
                (-8.4, 7.4, -8.4, 4.0),
            )
            remplir(plaque, degrade(0, -7, 0, 7, "#FFFFFF", "#FFEEE2"))
            # Lunettes de soleil
            for s in (-1, 1):
                verre = trace(
                    (0.8 * s, -4.6),
                    (7.8 * s, -4.9),
                    (8.0 * s, 0.6, 4.4 * s, 1.0),
                    (1.0 * s, 0.8, 0.8 * s, -4.6),
                )
                remplir(verre, degrade(0, -5, 0, 1, "#1E1A32", "#3E4E9E"))
                ligne(
                    2.4 * s - 0.8, -0.8, 2.4 * s + 1.6, -4.0, rgba("#FFFFFF", 150), 0.8
                )
            ligne(-8.2, -4.7, 8.2, -4.7, "#1E1A32", 0.9)
            for s in (-1, 1):
                ovale(6.0 * s, 3.0, 1.6, 1.0, rgba("#FF5E7E", 150))
            remplir(
                trace(
                    (-3.8, 2.8),
                    (0, 3.8, 3.8, 2.8),
                    (3.2, 6.4, 0, 6.4),
                    (-3.2, 6.4, -3.8, 2.8),
                ),
                "#8E1E3E",
            )
            remplir(
                trace(
                    (-3.0, 3.0),
                    (0, 3.8, 3.0, 3.0),
                    (2.6, 4.2, 0, 4.4),
                    (-2.6, 4.2, -3.0, 3.0),
                ),
                "#FFFFFF",
            )

    def coco():
        """Noix de coco à la paille, tenue par le bras de devant."""
        acier = degrade(0, 50, 0, 76, "#F2F6FF", "#A2AECA")
        tuyau([(44.4, 64.0), (52.0, 69.0), (55.6, 58.6)], 1.9, acier)
        with repere(56.0, 53.4, 1.1, 8):
            ligne(0.6, -4.0, -3.6, -9.4, "#FFFFFF", 0.9)
            ligne(-3.6, -9.4, -5.8, -9.0, "#F2466E", 0.9)
            ligne(1.4, -3.4, 4.4, -8.6, "#9E6A42", 0.5)
            remplir(
                trace(
                    (0.2, -7.4),
                    (3.0, -12.4, 7.8, -9.6),
                    (8.6, -8.2, 8.2, -6.0),
                    (6.4, -7.4, 5.0, -6.6),
                    (3.4, -8.0, 0.2, -7.4),
                ),
                "#F2466E",
            )
            remplir(
                trace(
                    (3.8, -8.0),
                    (4.4, -10.6, 5.2, -10.8),
                    (6.4, -9.4, 6.4, -7.2),
                    (5.4, -7.2, 5.0, -6.6),
                    (4.4, -7.4, 3.8, -8.0),
                ),
                "#FFE25E",
            )
            ovale(
                0, 0, 5.0, 4.4, degrade(-4, -4, 4, 4, "#B27E4E", "#8E5A3A", "#5E3A2E")
            )
            ovale(0, -2.9, 3.7, 1.5, "#FFFFFF")
            ovale(0, -2.7, 2.9, 1.0, "#D2F2EE")
        for k in range(3):
            membre(
                [(52.6, 52.4 + 2.0 * k), (58.0 - 0.4 * k, 53.0 + 2.0 * k)],
                (0.85, 0.75),
                "#C2CCE2",
            )

    # 1.4 -- La chèvre et le câble ---------------------------------------------

    def cable():
        for c, e in (("#3E2A4E", 1.5), ("#7E5EA2", 0.7)):
            trait(
                trace(
                    (37.0, 81.0),
                    (34.0, 91.0, 46.0, 88.4),
                    (58.0, 86.4, 64.0, 90.0),
                    (71.0, 92.6, 73.6, 84.0),
                    (74.6, 80.0, 77.2, 79.0),
                    ferme=False,
                ),
                c,
                e,
            )
            trait(
                trace(
                    (78.0, 78.6),
                    (85.0, 74.0, 87.6, 68.0),
                    (88.0, 63.0, 90.2, 61.6),
                    ferme=False,
                ),
                c,
                e,
            )
        remplir(rect(89.0, 60.0, 3.2, 2.6), "#3E2A4E")

    def chevre():
        """Tous ses poils se dressent."""
        blanc, creme, brun = "#FFFFFF", "#F2DEC6", "#8E5A42"
        ovale(87, 90.4, 10, 1.3, rgba("#A2764E", 130))
        for x, c in (
            (82.6, "#C2A28E"),
            (91.4, "#C2A28E"),
            (80.6, creme),
            (93.6, creme),
        ):
            membre([(x, 80.0), (x + 0.3, 85.0), (x, 88.8)], (1.7, 1.0, 0.9), c)
            remplir(
                trace(
                    (x - 1.2, 88.4), (x + 1.2, 88.4), (x + 1.5, 90.4), (x - 1.5, 90.4)
                ),
                "#4E3A3E",
            )
        alea = random.Random(2)
        for k in range(34):  # poils hérissés
            a = 2 * math.pi * k / 34
            x, y = 87.0 + 8.0 * math.cos(a), 78.0 + 5.0 * math.sin(a)
            plume(
                x,
                y,
                math.degrees(a) + alea.uniform(-8, 8),
                alea.uniform(2.6, 4.0),
                0.7,
                blanc if k % 3 else creme,
            )
        ovale(87.0, 78.0, 9.0, 6.0, radial(84.6, 75.0, 12, blanc, "#FFF6EA", creme))
        remplir(
            trace(
                (88.0, 72.4),
                (94.0, 72.0, 95.6, 77.0),
                (93.6, 81.0, 89.6, 79.6),
                (86.0, 76.6, 88.0, 72.4),
            ),
            brun,
        )
        membre([(82.4, 77.0), (79.0, 72.4)], (3.4, 2.8), "#FFF6EA")
        with repere(76.8, 71.0, 1.12, 6):
            for k in range(11):
                plume(0.6, -1.4, -178 + 17 * k, 6.2, 0.7, blanc if k % 2 else creme)
            for d in (0, 2.4):
                trait(
                    trace((0.6 + d, -3.6), (1.0 + d, -7.6, 4.6 + d, -8.8), ferme=False),
                    "#8E7A72",
                    1.1,
                )
            remplir(
                trace((3.0, -2.4), (7.4, -4.6, 8.4, -2.4), (6.6, -0.2, 3.0, -0.4)), brun
            )
            tete = trace(
                (-3.4, -3.0),
                (-2.0, -5.0, 1.6, -4.6),
                (4.6, -4.0, 4.2, -0.4),
                (3.6, 2.6, 0.6, 5.0),
                (-1.4, 6.8, -3.4, 5.8),
                (-4.6, 4.8, -4.0, 1.6),
            )
            remplir(tete, degrade(-4, 0, 4, 0, blanc, creme))
            ovale(-2.6, 3.4, 0.4, 0.3, "#5E3A3E")
            for x, y, r1 in ((-2.6, -1.6, 1.9), (1.6, -1.4, 2.2)):
                ovale(x, y, r1 + 0.3, r1 + 0.3, "#5E3A3E")
                ovale(x, y, r1, r1, "#FFFFFF")
                ovale(x, y, 0.6, 0.6, "#1E1A2E")
            courbe(-3.0, 5.2, -1.4, 4.6, 0.0, 5.0, "#5E3A3E", 0.5)
            remplir(
                trace((-0.6, 6.0), (0.4, 9.6, 1.6, 9.4), (1.6, 7.0, 1.0, 5.2)), blanc
            )

    def etincelles():
        """Le câble grésille entre ses dents."""
        for k in range(5):
            a = math.radians(66 + 32 * k)
            x, y = 74.0 + 2.6 * math.cos(a), 79.4 + 2.6 * math.sin(a)
            eclair = trace(
                (x, y),
                (x + 2.2 * math.cos(a + 0.5), y + 2.2 * math.sin(a + 0.5)),
                (x + 2.6 * math.cos(a - 0.2), y + 2.6 * math.sin(a - 0.2)),
                (x + 5.0 * math.cos(a), y + 5.0 * math.sin(a)),
                ferme=False,
            )
            trait(eclair, "#FF9E1E", 1.0)
            trait(eclair, "#FFF27E", 0.5)

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Dauphins orange sautant entre deux vagues."""
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#FFFFFF", "#D2F6F6")
        )
        pas = 100 / 8
        for k in range(-1, 9):
            x = pas * k
            remplir(
                trace(
                    (x, 101),
                    (x, 98.6),
                    (x + 0.25 * pas, 96.6, x + 0.5 * pas, 98.2),
                    (x + 0.75 * pas, 99.6, x + pas, 98.6),
                    (x + pas, 101),
                ),
                "#12A6D6",
            )
            with repere(x + 0.5 * pas, 96.6, 0.92):
                remplir(
                    trace(
                        (-5.0, 1.4),
                        (-3.0, -3.2, 1.6, -2.4),
                        (4.0, -1.8, 5.4, 0.6),
                        (3.0, 0.2, 1.4, 0.0),
                        (-2.0, -0.4, -4.0, 1.6),
                        (-4.4, 3.0, -5.8, 3.0),
                        (-5.6, 2.0, -6.4, 1.0),
                        (-5.6, 0.8, -5.0, 1.4),
                    ),
                    "#FF8A1E",
                )
                remplir(
                    trace(
                        (-1.4, -2.2), (-0.6, -4.0, 0.6, -4.0), (0.2, -3.0, 0.6, -2.2)
                    ),
                    "#FF8A1E",
                )
                ovale(3.2, -1.0, 0.3, 0.3, "#5E2A1E")
        ligne(-1, 92.9, 101, 92.9, "#FF8A1E", 0.9)

    def drapeaux():
        """Drapeau d'Anguilla, puis drapeau du Royaume-Uni."""
        l, h = 20.8, 10.4
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#012169"))
            with decoupe(rect(0, 0, l / 2, h / 2)):
                union_jack(l / 2, h / 2)
            with repere(15.6, 5.2):
                ecu = trace(
                    (-2.0, -2.6),
                    (-1.0, -2.0, 0, -2.6),
                    (1.0, -2.0, 2.0, -2.6),
                    (2.4, 1.0, 0, 2.6),
                    (-2.4, 1.0, -2.0, -2.6),
                )
                remplir(ecu, "#FFFFFF")
                with decoupe(ecu):
                    painter.fillRect(QRectF(-3, 0.94, 6, 3), QColor("#9BCBEB"))
                for a in (0, 120, 240):
                    with repere(0, -0.66, 1, a):
                        remplir(
                            trace(
                                (-0.8, -0.95),
                                (0.1, -1.75, 1.05, -0.8),
                                (1.3, -0.3, 1.0, -0.1),
                                (0.3, -0.95, -0.8, -0.95),
                            ),
                            "#FF9900",
                        )
        with cadre_drapeau(l, h, 26.4):
            union_jack(l, h)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        sloop(94.0, 44.0, 0.5, "#FFC23E")
        sloop(60.4, 46.0, 0.66, "#F2466E")
        sloop(78.0, 51.6, 1.0, "#2E9E72")
        plage()
        cocotier()
        petit_robot(8.6, 65.6, 0.72, "#5ED2C2", bouee=True)
        lettres()
        petit_robot(26.6, 89.6, 0.62, "#A27EE2", baton=True)
        transat()
        robot()
        coco()
        cable()
        with repere(98.0, 91.0, 0.9):
            with repere(-98.0, -91.0):
                chevre()
        etincelles()
        assombrir_bords("#0E3E7E", 46)
        frise()
        drapeaux()
    finally:
        painter.restore()
