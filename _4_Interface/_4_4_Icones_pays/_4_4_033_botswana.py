################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.033 – Botswana                                                           #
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


def draw_botswana_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Sur les plaines de sel du Makgadikgadi, les suricates ont l'habitude des visiteurs : pour
    guetter les rapaces par-dessus l'herbe haute, ils grimpent sur le perchoir le plus proche,
    chapeau de photographe compris. Celui-ci les cherche au loin, au téléobjectif, pendant que
    toute la famille monte la garde sur lui. Derrière : les baobabs au lever du soleil, les zèbres
    en migration, un éléphant et son petit. Frise inspirée des paniers tressés de l'Okavango.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))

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

    # 1.2 -- Le Makgadikgadi au lever du jour ----------------------------------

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
            degrade(0, 0, 0, 57, "#E2566E", "#FF8E5E", "#FFBE62", "#FFE692"),
        )
        halo(66, 42, 62, 44, "#FFF2A2", 210)
        ovale(
            66, 42, 14.6, 14.6, degrade(0, 28, 0, 57, "#FFFFF2", "#FFF6B2", "#FFD25E")
        )
        alea = random.Random(2)
        for x, y, l, c in (
            (40, 12, 20, "#FFD2A2"),
            (84, 18, 17, "#FFE2AE"),
            (52, 23, 13, "#FFEEBE"),
            (94, 9, 14, "#FFC29A"),
        ):
            for k in range(5):
                ovale(
                    x + alea.uniform(-0.4, 0.4) * l,
                    y + 0.9 * k,
                    l * alea.uniform(0.4, 0.8),
                    0.5,
                    rgba(c, 150),
                )
        flamants = [
            (44 + 3.4 * k, 30.5 - 1.1 * k + 0.2 * k * k, 0.52) for k in range(7)
        ]
        volee(flamants, "#E2466E")

    def plaine():
        """Croûte de sel craquelée, puis herbes dorées."""
        painter.fillRect(
            QRectF(-1, 56.6, 102, 38),
            degrade(0, 56, 0, 93, "#FFF6DA", "#FFEAC2", "#F2C27E", "#D28E4E"),
        )
        ligne(-1, 56.7, 101, 56.7, "#E2A272", 0.4)
        alea = random.Random(7)
        fentes = QPainterPath()
        for _ in range(nombre(90)):
            p = alea.random()
            x, y, l = alea.uniform(-2, 102), 58 + 15 * p, 1.2 + 4.0 * p
            fentes.moveTo(x, y)
            fentes.lineTo(x + 0.6 * l, y + 0.16 * l)
            fentes.lineTo(x + l, y - 0.1 * l)
            fentes.moveTo(x + 0.6 * l, y + 0.16 * l)
            fentes.lineTo(x + 0.4 * l, y + 0.4 * l)
        trait(fentes, rgba("#C28A62", 150), 0.22)
        halo(66, 60, 26, 5, "#FFFFFF", 200)

    def baobab(x, y, e, graine, sens=1):
        """Tronc ventru, branches en racines dressées vers le ciel."""
        with repere(x, y, e, 0, sens):
            ombre, moyen, clair = "#7E3E5E", "#B2627A", "#F29E82"
            halo(0, 0.6, 17, 2.2, "#8E4A5E", 170)
            alea = random.Random(graine)
            for angle, l, r in (
                (-168, 13, 1.5),
                (-150, 17, 2.0),
                (-128, 18, 2.3),
                (-104, 18, 2.4),
                (-80, 18, 2.4),
                (-56, 18, 2.2),
                (-32, 16, 1.9),
                (-12, 12, 1.4),
            ):
                a = math.radians(angle)
                x0, y0 = 4.4 * math.cos(a), -25.0 + 1.6 * math.sin(a)
                xb, yb = x0 + l * math.cos(a), y0 + l * 0.86 * math.sin(a)
                xm, ym = (x0 + xb) / 2 + alea.uniform(-1.2, 1.2), (y0 + yb) / 2 - 1.2
                branche(
                    [(x0, y0), (xm, ym), (xb, yb)],
                    (r, 0.6 * r, 0.24 * r),
                    ombre,
                    moyen,
                    clair,
                    graine,
                )
                for _ in range(5):
                    t, b = alea.uniform(0.45, 1.0), a + alea.uniform(-1.0, 1.0)
                    xc, yc = x0 + t * (xb - x0), y0 + t * (yb - y0)
                    lg = l * alea.uniform(0.16, 0.32)
                    xd, yd = xc + lg * math.cos(b), yc + 0.9 * lg * math.sin(b)
                    courbe(
                        xc, yc, (xc + xd) / 2, (yc + yd) / 2 - 0.5, xd, yd, moyen, 0.44
                    )
                    for d in (-0.5, 0.5):
                        ligne(
                            xd,
                            yd,
                            xd + 0.36 * lg * math.cos(b + d),
                            yd + 0.36 * lg * math.sin(b + d),
                            moyen,
                            0.26,
                        )
            tronc = trace(
                (-9.4, 0),
                (-7.4, -3.0, -7.8, -11.0),
                (-8.4, -20.0, -5.4, -27.0),
                (0, -29.4, 5.4, -27.0),
                (8.6, -20.0, 7.8, -11.0),
                (7.4, -3.0, 9.6, 0),
                (0, 1.6, -9.4, 0),
            )
            remplir(tronc, degrade(-9, 0, 9, 0, ombre, moyen, clair))
            with decoupe(tronc):
                for k in range(nombre(26)):
                    u = alea.uniform(-0.95, 0.95)
                    yh = alea.uniform(-26, -4)
                    courbe(
                        8 * u,
                        yh,
                        8.6 * u,
                        yh + 4,
                        8.2 * u,
                        yh + alea.uniform(4, 9),
                        rgba(ombre if k % 2 else "#FFC2A2", 120),
                        0.36,
                    )

    def zebre(x, y, e):
        """Petit zèbre au pas, au loin."""
        with repere(x, y, e):
            for u, v in ((-1.9, -0.5), (-1.3, 0.3), (1.2, -0.3), (1.8, 0.5)):
                ligne(u, -1.8, u + v, 0, "#4E2E4E", 0.4)
            corps = trace(
                (-2.6, -3.0),
                (-1.0, -3.8, 1.4, -3.4),
                (2.2, -4.8, 3.0, -5.2),
                (4.4, -4.4),
                (4.2, -3.8),
                (3.2, -3.9),
                (2.4, -1.8),
                (0, -1.2, -2.2, -1.7),
                (-2.9, -2.2, -2.6, -3.0),
            )
            remplir(corps, "#FFF6E6")
            with decoupe(corps):
                for k in range(9):
                    ligne(-2.6 + 0.78 * k, -5.6, -2.3 + 0.7 * k, -0.6, "#4E2E4E", 0.3)
            ligne(-2.6, -2.8, -3.2, -1.4, "#4E2E4E", 0.26)

    def elephant(x, y, e, sens=1):
        """Silhouette mauve dans la lumière."""
        with repere(x, y, e, 0, sens):
            c = "#A2567A"
            p = trace(
                (-5.0, 0),
                (-5.6, -4.6, -5.2, -6.6),
                (-4.0, -9.4, 0.4, -9.0),
                (2.4, -10.2, 4.4, -9.0),
                (6.2, -8.0, 6.0, -5.4),
                (6.0, -3.0, 6.8, -1.6),
                (7.2, -0.8, 7.9, -1.4),
                (7.8, 0.2, 6.6, 0),
                (4.8, -0.8, 4.6, -4.0),
                (3.4, -3.8),
                (3.2, 0),
                (1.2, 0),
                (1.0, -3.2),
                (-1.6, -3.2),
                (-2.0, 0),
            )
            remplir(p, c)
            remplir(
                trace(
                    (1.0, -8.6),
                    (3.6, -8.8, 3.4, -5.8),
                    (2.4, -3.8, 1.0, -4.8),
                    (0.2, -7.0, 1.0, -8.6),
                ),
                "#C27A8E",
            )
            courbe(4.6, -5.0, 6.4, -4.0, 7.4, -4.8, "#FFF2D2", 0.44)

    # 1.3 -- Le photographe et ses guetteurs -----------------------------------

    def suricate(regard=0.6, geste="visiere", bouche="calme"):
        """Debout sur les pattes arrière, tête de trois quarts. Origine aux pieds, hauteur 17."""
        sable, clair, dos, brun, noir = (
            "#EEB272",
            "#FFE8BE",
            "#B2724A",
            "#5E3236",
            "#2A1626",
        )
        sens = 1 if regard >= 0 else -1
        membre(
            [(-1.6 * sens, -1.4), (-4.2 * sens, -0.6), (-7.0 * sens, -1.4)],
            (0.9, 0.7, 0.35),
            dos,
        )
        ovale(-7.2 * sens, -1.5, 0.7, 0.4, brun)
        corps = trace(
            (-2.6, -0.2),
            (-4.0, -5.0, -2.1, -10.8),
            (2.1, -10.8),
            (4.0, -5.0, 2.6, -0.2),
        )
        remplir(corps, degrade(-3.6 * sens, 0, 3.6 * sens, 0, dos, sable, sable))
        with decoupe(corps):
            ovale(0.6 * sens, -4.8, 2.0, 5.4, clair)
            for k in range(4):
                courbe(
                    -4 * sens,
                    -8.6 + 1.9 * k,
                    -2.6 * sens,
                    -8.2 + 1.9 * k,
                    -1.7 * sens,
                    -8.8 + 1.9 * k,
                    brun,
                    0.4,
                )
        for x in (-1.5, 1.5):
            ovale(x + 0.4 * sens, -0.2, 1.5, 0.7, sable)
        for x in (-3.3, 3.3):
            ovale(x, -13.6, 0.85, 1.1, brun)
        ovale(0, -13.8, 3.6, 3.3, degrade(0, -17, 0, -10.6, "#E2A262", sable, clair))
        dx = 0.8 * regard
        ovale(dx, -12.4, 1.9, 1.55, clair)
        for s in (-1, 1):
            x = 1.45 * s + 0.7 * dx
            with repere(x, -14.2, 1, 24 * s):
                ovale(0, 0, 1.15, 1.0, brun)
            ovale(x, -14.2, 0.66, 0.7, noir)
            ovale(x + 0.24 * sens, -14.45, 0.26, 0.28, "#FFFFFF")
        ovale(1.3 * dx, -13.0, 0.72, 0.5, noir)
        if bouche == "ravie":
            remplir(
                trace(
                    (1.3 * dx - 0.8, -12.1),
                    (1.3 * dx, -11.9, 1.3 * dx + 0.8, -12.1),
                    (1.3 * dx, -10.8, 1.3 * dx - 0.8, -12.1),
                ),
                "#B22E46",
            )
        else:
            courbe(
                1.3 * dx - 0.7,
                -12.0,
                1.3 * dx,
                -11.6,
                1.3 * dx + 0.7,
                -12.0,
                brun,
                0.26,
            )
        if geste == "visiere":  # patte en visière
            membre(
                [(-1.8 * sens, -9.6), (-2.6 * sens, -7.4), (0.2 * sens, -6.6)],
                (0.85, 0.75, 0.65),
                sable,
            )
            membre(
                [(1.9 * sens, -9.8), (4.6 * sens, -11.4), (3.2 * sens, -15.6)],
                (0.85, 0.75, 0.6),
                sable,
            )
            membre([(3.4 * sens, -15.7), (1.8 * sens, -16.2)], (0.6, 0.5), dos)
        elif geste == "coucou":  # grand signe de la patte
            membre(
                [(-1.8 * sens, -9.6), (-3.6 * sens, -7.4), (-1.8 * sens, -5.8)],
                (0.85, 0.75, 0.65),
                sable,
            )
            membre(
                [(1.8 * sens, -9.7), (5.2 * sens, -10.4), (6.4 * sens, -14.0)],
                (0.85, 0.8, 0.7),
                sable,
            )
            for d in (-34, -12, 10, 32):
                a = math.radians(-90 + 18 * sens + d)
                ligne(
                    6.5 * sens,
                    -14.2,
                    6.5 * sens + 1.9 * math.cos(a),
                    -14.2 + 1.9 * math.sin(a),
                    sable,
                    0.62,
                )
            for q in (3.4, 4.6):
                a = math.radians(-90 + 18 * sens)
                for d in (-0.9, 0.9):
                    courbe(
                        6.5 * sens + q * math.cos(a + d),
                        -14.2 + q * math.sin(a + d),
                        6.5 * sens + 1.08 * q * math.cos(a + 1.25 * d),
                        -14.2 + 1.08 * q * math.sin(a + 1.25 * d),
                        6.5 * sens + q * math.cos(a + 1.5 * d),
                        -14.2 + q * math.sin(a + 1.5 * d),
                        "#FFFFFF",
                        0.4,
                    )
        else:  # pattes jointes sur le ventre
            for s in (-1, 1):
                membre(
                    [(2.0 * s, -9.6), (2.4 * s, -7.0), (0.5 * s, -6.2)],
                    (0.85, 0.75, 0.65),
                    sable,
                )

    def photographe():
        """Assis dans l'herbe, l'œil au viseur, tourné vers la droite."""
        peau, vert, fonce, kaki, marine = (
            "#A2683E",
            "#1E9E92",
            "#126A72",
            "#F2DCA2",
            "#3E3A6E",
        )
        halo(8, 0.4, 24, 2.6, "#7E3E3E", 170)
        # Trépied et jambe du fond
        for d in (-4.6, 0.6, 5.2):
            ligne(30.0, -22.6, 30.0 + d, 0.2, "#3E3246", 0.9)
        membre([(3.0, -4.6), (15.4, -13.0), (19.0, -2.6)], (3.8, 3.0, 2.1), "#2E2A56")
        remplir(
            trace((16.8, -3.0), (21.0, -3.0), (24.0, -2.0, 24.0, 0.4), (16.8, 0.4)),
            "#6E3E2E",
        )
        remplir(rect(16.8, -0.2, 7.4, 0.9), "#3E2A2E")
        # Dos et sac
        torse = trace(
            (-6.0, -0.6),
            (-9.0, -12.0, -5.6, -21.6),
            (-1.0, -26.4, 5.4, -23.4),
            (8.6, -15.0, 6.6, -2.6),
            (0, 0.6, -6.0, -0.6),
        )
        remplir(torse, degrade(-8, 0, 8, 0, fonce, vert, "#4EC2AE"))
        gilet = trace(
            (-6.4, -1.4),
            (-9.4, -12.0, -5.8, -21.8),
            (-3.0, -24.6, 0, -24.8),
            (2.6, -13.0, 1.4, -0.4),
        )
        remplir(gilet, degrade(-8, 0, 2, 0, "#C29A5E", kaki))
        for y in (-15.0, -8.0):
            remplir(rect(-4.6, y, 4.6, 4.2), "#D2B26E")
            remplir(rect(-4.8, y - 0.4, 5.0, 1.3), "#B28E52")
        # Jambe de devant
        membre(
            [(1.0, -4.4), (12.4, -12.6), (14.4, -2.6)],
            (4.4, 3.4, 2.3),
            degrade(0, -12, 14, 0, marine, "#5E5A9E"),
        )
        remplir(
            trace((12.0, -3.2), (16.6, -3.2), (20.0, -2.2, 20.0, 0.5), (12.0, 0.5)),
            "#8E5236",
        )
        remplir(rect(11.8, -0.2, 8.4, 0.9), "#3E2A2E")
        # Tête
        membre([(1.6, -23.6), (4.6, -27.0)], (2.6, 2.4), peau)
        tete = trace(
            (0.2, -30.0),
            (0.4, -35.4, 6.0, -35.4),
            (10.6, -35.0, 10.6, -30.6),
            (12.6, -29.0, 12.0, -28.2),
            (10.8, -27.8),
            (10.8, -25.0, 8.4, -23.8),
            (4.6, -23.0, 2.0, -25.8),
            (0, -27.4, 0.2, -30.0),
        )
        remplir(tete, degrade(0, 0, 12, 0, "#8E5632", peau, "#C2865A"))
        remplir(
            trace((0.0, -30.6), (-0.6, -26.8, 2.6, -25.0), (3.4, -28.0, 3.0, -31.0)),
            "#3A2226",
        )
        ovale(3.6, -28.8, 1.2, 1.7, peau)
        courbe(3.2, -29.4, 4.2, -29.0, 3.6, -27.8, "#7E4A2E", 0.34)
        courbe(7.0, -31.0, 8.2, -30.2, 9.4, -30.8, "#2A1626", 0.5)
        courbe(6.6, -33.0, 8.4, -34.0, 10.0, -32.8, "#3A2226", 0.7)
        courbe(7.6, -26.0, 9.0, -24.9, 10.6, -26.0, "#6E2E2E", 0.44)
        remplir(
            trace(
                (9.2, -25.5),
                (10.8, -26.0),
                (11.6, -24.4, 10.4, -24.0),
                (9.4, -24.2, 9.2, -25.5),
            ),
            "#F2626E",
        )  # langue de concentration
        ovale(7.0, -27.8, 1.2, 0.8, rgba("#F2624E", 120))
        # Appareil et téléobjectif
        remplir(rect(12.0, -31.6, 6.4, 6.6), "#2E2A3A")
        remplir(rect(13.2, -33.0, 3.4, 1.6), "#3E3A4E")
        remplir(
            trace((11.0, -31.0), (12.4, -31.2), (12.4, -28.8), (11.0, -28.9)), "#5E5A6E"
        )
        ovale(16.4, -26.6, 0.6, 0.6, "#FF4E4E")
        fut = degrade(0, -32, 0, -24.4, "#FFFFFF", "#F2EEE6", "#A29EAE")
        remplir(rect(18.2, -31.0, 7.0, 5.4), "#3E3A4E")
        remplir(rect(25.0, -31.6, 10.0, 6.6), fut)
        remplir(rect(35.0, -32.4, 7.4, 8.2), fut)
        remplir(rect(42.4, -33.2, 3.4, 9.8), "#2E2A3A")
        remplir(rect(35.8, -32.4, 0.9, 8.2), "#E2344E")
        for x in (19.8, 21.4, 23.0, 27.0, 28.4):
            ligne(x, -30.6, x, -26.0, rgba("#8E8A9E", 170), 0.4)
        remplir(rect(27.6, -25.2, 5.0, 2.8), "#3E3A4E")
        # Bras
        membre(
            [(1.0, -20.4), (9.0, -14.6), (14.8, -23.6)],
            (3.1, 2.5, 1.9),
            degrade(0, 0, 15, 0, vert, "#4EC2AE"),
        )
        membre([(13.4, -21.6), (15.4, -24.6)], (1.7, 1.7), peau)
        for k in range(3):
            ligne(14.0 + 1.3 * k, -26.4, 14.4 + 1.3 * k, -24.4, "#8E5632", 0.4)
        # Chapeau à large bord
        remplir(
            trace((-0.6, -34.2), (-0.2, -41.0, 5.4, -40.4), (11.0, -40.6, 11.2, -34.0)),
            degrade(0, 0, 11, 0, "#B28A52", "#E6C27E", "#FFE6AE"),
        )
        remplir(
            trace(
                (-0.6, -34.0),
                (5.4, -35.4, 11.2, -33.8),
                (11.2, -35.8),
                (5.4, -37.4, -0.5, -36.0),
            ),
            "#7E3E2E",
        )
        remplir(
            ruban(
                lisser([(-6.4, -32.2), (0, -34.2), (8.0, -34.0), (15.4, -32.4)], 7),
                (0.5, 1.1, 1.1, 0.35),
            ),
            degrade(-6, 0, 16, 0, "#A27A46", "#F2D28E"),
        )

    def terrier(x, y):
        """Monticule de sable d'où sortent deux petits."""
        with repere(x, y):
            remplir(
                trace((-12, 3), (-8, -5.6, 0, -5.8), (8, -5.4, 12.6, 3)),
                degrade(0, -6, 0, 3, "#FFD292", "#E2A25E", "#B2723E"),
            )
            ovale(0.4, -1.4, 5.8, 3.0, "#5E2A2E")
            trou = trace(
                (-9, -14),
                (9, -14),
                (9, -1.4),
                (6.2, -1.4),
                (6.0, 1.5, 0.4, 1.6),
                (-5.2, 1.5, -5.4, -1.4),
                (-9, -1.4),
            )
            with decoupe(trou):
                for u, e, g in ((-2.2, 0.62, -0.5), (2.8, 0.56, -0.7)):
                    with repere(u, 5.0, e):
                        suricate(g, "jointes", "ravie")

    # 1.4 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Vannerie de l'Okavango : spires de paille et zigzags bruns."""
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#FFE6B2", "#E2B472")
        )
        n = 34
        for k in range(-1, n + 1):
            x, l = 100 * k / n, 100 / n
            for rang in range(4):
                y = 93.6 + 1.62 * rang
                haut = (k + rang) % 4
                if haut == 0 or (k - rang) % 4 == 0:
                    remplir(
                        trace(
                            (x, y),
                            (x + l, y),
                            (x + 0.86 * l, y + 1.5),
                            (x - 0.14 * l, y + 1.5),
                        ),
                        "#7E3A2A" if haut == 0 else "#C2662E",
                    )
        tresse = QPainterPath()
        for rang in range(5):
            y = 93.5 + 1.62 * rang
            tresse.moveTo(-1, y)
            tresse.lineTo(101, y)
        trait(tresse, rgba("#8E5A36", 170), 0.24)
        if detail:
            brins = QPainterPath()
            for k in range(170):
                x = 0.6 * k
                for rang in range(4):
                    y = 93.6 + 1.62 * rang
                    brins.moveTo(x, y + 0.1)
                    brins.lineTo(x - 0.24, y + 1.5)
            trait(brins, rgba("#A27242", 90), 0.12)
        ligne(-1, 92.9, 101, 92.9, "#5E2A2A", 0.7)

    def drapeau():
        """Bleu de la pluie, bande noire bordée de blanc."""
        h = 12.6
        with cadre_drapeau(18.9, h):
            painter.fillRect(QRectF(0, 0, 18.9, h), QColor("#6DA9D2"))
            remplir(rect(-1, 9 * h / 24, 21, 6 * h / 24), "#FFFFFF")
            remplir(rect(-1, 10 * h / 24, 21, 4 * h / 24), "#000000")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        plaine()
        elephant(83.0, 58.4, 0.72, -1)
        elephant(91.0, 58.6, 0.4, -1)
        baobab(96.0, 62.0, 0.62, 5, -1)
        for k, (x, y) in enumerate(
            ((97.6, 66.4), (91.0, 67.6), (85.0, 69.2), (99.0, 72.4), (91.6, 74.4))
        ):
            zebre(x, y, 1.0 + 0.1 * (k // 3))
        baobab(14.0, 66.0, 0.98, 2)
        herbes(
            300,
            (0, 68, 100, 90),
            5.2,
            ("#E2A24E", "#C27E3E", "#FFD27E", "#FFE6A2"),
            random.Random(9),
            0.2,
        )
        with repere(24.0, 90.6, 1.0):
            photographe()
        with repere(29.6, 50.6, 0.94):
            suricate(0.9, "visiere")
        with repere(17.0, 69.4, 0.84):
            suricate(-0.8, "visiere")
        with repere(56.4, 59.0, 0.78):
            suricate(0.7, "jointes")
        remplir(
            trace((69.0, 93), (70.8, 77.6, 78.4, 75.4), (84.6, 75.4, 87.0, 93)),
            degrade(68, 0, 86, 0, "#A2623E", "#E29A5E", "#FFC282"),
        )
        with repere(79.0, 76.2, 1.0):
            suricate(-0.9, "coucou", "ravie")
        terrier(91.0, 90.4)
        herbes(
            90,
            (0, 88, 100, 93.4),
            5.0,
            ("#E2A24E", "#A2623E", "#FFE6A2"),
            random.Random(4),
            0.2,
        )
        assombrir_bords("#7E1E4E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
