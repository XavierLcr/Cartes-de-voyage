################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.244 – Tuvalu                                                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_tuvalu_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Langue de terre de Funafuti entre océan et lagon.

    Toute la scène partage la même géométrie :
    - une ligne d'horizon unique (HORIZON) sur laquelle fuient les arêtes ;
    - une taille apparente proportionnelle à la distance à cet horizon ;
    - un soleil bas à gauche, donc des ombres portées vers la droite ;
    - des reflets obtenus en redessinant chaque objet avec des hauteurs inversées.
    """

    HORIZON = 32.0
    FUITE_GAUCHE = (-20.0, HORIZON)
    FUITE_DROITE = (170.0, HORIZON)

    bois = "#8B5432"
    bois_clair = "#C98C54"
    bois_sombre = "#4B2D1F"
    vert = "#357A4C"
    vert_clair = "#63A354"
    vert_sombre = "#1C5039"
    sable = "#F2DDB0"
    chaume = "#B98F4F"
    chaume_ombre = "#7C5A30"
    peau = "#8E5436"
    blanc = "#FFF8EA"
    ecume = "#F2FFF9"

    # Graine fixe : vaguelettes identiques à chaque dessin.
    alea = random.Random(244)

    # 1.1 -- Outils de base ----------------------------------------------------

    def forme(depart, *segments):
        """Contour fermé : (x, y) = droite, (cx, cy, x, y) = courbe quadratique."""
        path = QPainterPath(QPointF(*depart))
        for seg in segments:
            if len(seg) == 2:
                path.lineTo(*seg)
            else:
                path.quadTo(*seg)
        path.closeSubpath()
        return path

    def poly(points):
        return forme(points[0], *points[1:])

    def degrade(p1, p2, *couleurs):
        g = QLinearGradient(QPointF(*p1), QPointF(*p2))
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QColor(couleur) if isinstance(couleur, str) else couleur
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(path, brosse)

    def stylo(couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        return pen

    def tracer(path, couleur, epaisseur):
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(stylo(couleur, epaisseur))
        painter.drawPath(path)
        painter.setPen(Qt.PenStyle.NoPen)

    def trait(p1, p2, couleur, epaisseur):
        painter.setPen(stylo(couleur, epaisseur))
        painter.drawLine(QPointF(*p1), QPointF(*p2))
        painter.setPen(Qt.PenStyle.NoPen)

    def courbe(p1, controle, p2, couleur, epaisseur):
        path = QPainterPath(QPointF(*p1))
        path.quadTo(*controle, *p2)
        tracer(path, couleur, epaisseur)

    def disque(x, y, rx, ry, couleur, contour=None, epaisseur=0.2):
        painter.setBrush(QColor(couleur))
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(stylo(contour, epaisseur))
        painter.drawEllipse(QPointF(x, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

    def echelle(y):
        """Facteur de perspective d'un point du sol : 1 au bas de l'image."""
        return (y - HORIZON) / (100 - HORIZON)

    def ombre(x, y, longueur, largeur, opacite=75):
        """Ombre portée au sol, toujours à l'opposé du soleil (vers la droite)."""
        disque(
            x + longueur * 0.45,
            y + largeur * 0.25,
            longueur * 0.55,
            largeur,
            QColor(30, 45, 45, opacite),
        )

    # 1.2 -- Géométrie de la langue de terre -----------------------------------

    # (ordonnée, abscisse de l'axe) : un long « S » qui fuit vers l'horizon.
    axe = [
        (32, 30),
        (35, 33.5),
        (40, 40),
        (48, 47),
        (60, 43),
        (68, 39),
        (78, 30),
        (90, 22),
        (100, 19),
        (108, 17),
    ]

    def centre_terre(y):
        for i in range(len(axe) - 1):
            (y1, x1), (y2, x2) = axe[i], axe[i + 1]
            if y1 <= y <= y2:
                y0, x0 = axe[max(i - 1, 0)]
                y3, x3 = axe[min(i + 2, len(axe) - 1)]
                m1 = (x2 - x0) / (y2 - y0) * (y2 - y1)
                m2 = (x3 - x1) / (y3 - y1) * (y2 - y1)
                t = (y - y1) / (y2 - y1)
                t2, t3 = t * t, t * t * t
                return (
                    (2 * t3 - 3 * t2 + 1) * x1
                    + (t3 - 2 * t2 + t) * m1
                    + (-2 * t3 + 3 * t2) * x2
                    + (t3 - t2) * m2
                )
        return axe[-1][1]

    def largeur_terre(y):
        # Largeur en perspective, élargie au niveau du bourg et du village.
        return (
            0.62 * (y - HORIZON)
            + 12 * math.exp(-(((y - 63) / 7) ** 2))
            + 8 * math.exp(-(((y - 45) / 7) ** 2))
        )

    def x_terre(y, t):
        """t = -0.5 sur la côte océan, +0.5 sur la côte lagon."""
        return centre_terre(y) + t * largeur_terre(y)

    ordonnees = [HORIZON + i * 1.0 for i in range(70)]

    def bande(t1, t2, y1=HORIZON, y2=101):
        ys = [y for y in ordonnees if y1 <= y <= y2]
        return poly(
            [(x_terre(y, t1), y) for y in ys]
            + [(x_terre(y, t2), y) for y in reversed(ys)]
        )

    terre = bande(-0.5, 0.5)
    lagon = poly(
        [(x_terre(y, 0.49), y) for y in ordonnees] + [(101, 101), (101, HORIZON)]
    )
    ocean = poly(
        [(-1, HORIZON)] + [(x_terre(y, -0.49), y) for y in ordonnees] + [(-1, 101)]
    )

    # 1.3 -- Ciel --------------------------------------------------------------

    def nuage(x, y, e):
        """Cumulus à base plate, éclairé par le soleil venant de la gauche."""
        base = y + 1.6 * e
        for dx, dy, r in (
            (-5.0, 0.2, 2.6),
            (-1.8, -1.4, 3.9),
            (2.4, -0.6, 3.3),
            (5.6, 0.4, 2.2),
        ):
            disque(x + dx * e, y + dy * e, r * e, r * e * 0.72, "#E9B9A4")
            disque(
                x + (dx - 0.6) * e,
                y + (dy - 0.5) * e,
                r * e * 0.86,
                r * e * 0.6,
                "#FFF0DA",
            )
        disque(x, base, 8.4 * e, 1.0 * e, "#D9A8A6")

    nuages = (
        (42, 9, 1.05),
        (72, 18, 0.95),
        (93, 7, 0.8),
        (56, 25.5, 0.5),
        (84, 28, 0.36),
        (27, 27, 0.38),
    )

    def fregate(x, y, e):
        remplir(
            forme(
                (x, y),
                (x - 3 * e, y - 2.6 * e, x - 7 * e, y - 0.2 * e),
                (x - 3.4 * e, y - 1.0 * e, x - 0.8 * e, y + 0.9 * e),
                (x - 1.8 * e, y + 3.6 * e),
                (x, y + 1.4 * e),
                (x + 1.0 * e, y + 3.2 * e),
                (x + 0.8 * e, y + 0.9 * e),
                (x + 3.6 * e, y - 1.6 * e, x + 7 * e, y - 1.4 * e),
                (x + 3 * e, y - 3.4 * e, x, y),
            ),
            "#3B3550",
        )

    # 1.4 -- Végétation --------------------------------------------------------

    def palmier(x, y, hauteur, penche):
        """Cocotier dont tous les détails sont proportionnels à sa hauteur."""
        tete = (x + penche * hauteur, y - hauteur)
        stipe = QPainterPath(QPointF(x, y))
        stipe.quadTo(x - penche * hauteur * 0.2, y - hauteur * 0.55, *tete)
        tracer(stipe, bois_sombre, hauteur * 0.07)
        # Liseré clair côté soleil.
        painter.save()
        painter.translate(-hauteur * 0.012, 0)
        tracer(stipe, "#B08552", hauteur * 0.028)
        painter.restore()

        tx, ty = tete
        portee = hauteur * 0.40
        for i, (dx, dy) in enumerate(
            (
                (-1.0, 0.34),
                (-0.92, -0.30),
                (-0.42, -0.68),
                (0.20, -0.74),
                (0.78, -0.46),
                (1.02, 0.08),
                (0.70, 0.55),
            )
        ):
            palme = QPainterPath(QPointF(tx, ty))
            palme.quadTo(
                tx + dx * portee * 0.5,
                ty + dy * portee * 0.5 - portee * 0.4,
                tx + dx * portee,
                ty + dy * portee,
            )
            # Palmes plus claires du côté éclairé.
            couleur = vert_clair if dx < -0.3 else (vert if dx < 0.5 else vert_sombre)
            for k in range(1, 11):
                t = k / 11
                p = palme.pointAtPercent(t)
                a = math.radians(-palme.angleAtPercent(t))
                long = portee * 0.3 * math.sin(math.pi * (0.12 + 0.84 * t))
                for cote in (-1, 1):
                    b = a + cote * 0.95
                    trait(
                        (p.x(), p.y()),
                        (
                            p.x() + long * math.cos(b),
                            p.y() + long * (math.sin(b) + 0.32),
                        ),
                        couleur,
                        max(0.18, hauteur * 0.018),
                    )
            tracer(palme, "#8FAE55", max(0.15, hauteur * 0.012))
        for dx, dy in ((-0.028, 0.035), (0.028, 0.032), (0.0, 0.062)):
            disque(
                tx + dx * hauteur,
                ty + dy * hauteur,
                hauteur * 0.032,
                hauteur * 0.035,
                "#8D7A32",
            )

    def buisson(x, y, r):
        ombre(x, y + r * 0.3, r * 2.0, r * 0.4, 60)
        disque(x, y - r * 0.2, r, r * 0.72, vert_sombre)
        disque(x - r * 0.3, y - r * 0.45, r * 0.68, r * 0.48, vert)
        disque(x - r * 0.45, y - r * 0.6, r * 0.3, r * 0.2, vert_clair)

    # (ordonnée du pied, position en travers, facteur de taille, inclinaison)
    palmiers = [
        (35.5, -0.34, 0.9, -0.10),
        (37.0, 0.38, 0.8, 0.12),
        (39.5, -0.42, 0.7, -0.16),
        (41.5, 0.42, 0.7, 0.14),
        (44.0, -0.43, 0.75, -0.08),
        (50.0, -0.44, 0.85, -0.18),
        (56.5, 0.42, 0.65, 0.22),
        (80.0, -0.41, 1.05, -0.13),
    ]

    def pied_palmier(y, t, facteur, penche):
        return x_terre(y, t), y, 44 * echelle(y) * facteur, penche

    # 1.5 -- Constructions -----------------------------------------------------

    def maison(x, y, toit_clair, toit_ombre):
        """Maison au toit de tôle, arêtes fuyant vers le même point d'horizon."""
        e = echelle(y)
        large, haut = 20 * e, 9 * e
        fuite = (30.0, HORIZON)

        def recul(p, k=0.2):
            return (p[0] + (fuite[0] - p[0]) * k, p[1] + (fuite[1] - p[1]) * k)

        g, d = (x - large / 2, y), (x + large / 2, y)
        gh, dh = (g[0], y - haut), (d[0], y - haut)
        faite = (x, y - haut - 5.5 * e)
        ombre(g[0] + large * 0.3, y, large * 1.3, 1.6 * e)
        # Mur latéral visible, puis pignon de façade.
        a, ah = (g, gh) if x > fuite[0] else (d, dh)
        remplir(poly([a, recul(a), recul(ah), ah]), "#B7AA9C")
        remplir(poly([g, d, dh, faite, gh]), "#F6EBD5")
        remplir(poly([gh, faite, recul(faite), recul(gh)]), toit_clair)
        remplir(poly([faite, dh, recul(dh), recul(faite)]), toit_ombre)
        trait(gh, faite, blanc, 0.8 * e)
        trait(faite, dh, blanc, 0.8 * e)
        remplir(
            poly(
                [
                    (x - 1.8 * e, y),
                    (x - 1.8 * e, y - 5 * e),
                    (x + 1.8 * e, y - 5 * e),
                    (x + 1.8 * e, y),
                ]
            ),
            "#3E6F86",
        )
        for dx in (-5.6, 3.4):
            painter.fillRect(
                QRectF(x + dx * e, y - 5.2 * e, 2.4 * e, 2.4 * e), QColor("#41657A")
            )

    def vers(p, fuite, dx):
        """Point situé à l'abscisse dx sur la droite allant de p au point de fuite."""
        return (dx, p[1] + (fuite[1] - p[1]) * (dx - p[0]) / (fuite[0] - p[0]))

    def croisement(p1, p2, p3, p4):
        """Intersection des droites (p1 p2) et (p3 p4)."""
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = p1, p2, p3, p4
        d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        a, b = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
        return (
            (a * (x3 - x4) - (x1 - x2) * b) / d,
            (a * (y3 - y4) - (y1 - y2) * b) / d,
        )

    def maneapa(miroir=1):
        """Maison commune ouverte, vue de trois quarts (deux points de fuite).

        miroir = -1 inverse toutes les hauteurs et donne le reflet exact.
        """
        a = (38.0, 65.5)
        b = vers(a, FUITE_DROITE, 56.5)
        c = vers(a, FUITE_GAUCHE, 28.5)
        d = croisement(b, FUITE_GAUCHE, c, FUITE_DROITE)

        def h(p, hauteur):
            """Point élevé au-dessus de p, à l'échelle de sa distance."""
            return (p[0], p[1] - miroir * hauteur * echelle(p[1]) / echelle(a[1]))

        def milieu(p, q, t=0.5):
            return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

        # Plateforme de corail.
        remplir(poly([c, a, b, h(b, 1.4), h(a, 1.4), h(c, 1.4)]), "#C9B99B")
        remplir(poly([h(c, 1.4), h(a, 1.4), h(b, 1.4), h(d, 1.4)]), "#E5D5B2")
        # Pénombre intérieure et natte.
        remplir(
            poly([h(c, 8.6), h(d, 8.6), h(b, 8.6), h(b, 1.4), h(a, 1.4), h(c, 1.4)]),
            QColor(64, 39, 34, 175),
        )
        remplir(poly([h(c, 1.6), h(a, 1.6), h(b, 1.6), h(d, 1.6)]), "#B9945C")

        # Personnes assises à l'ombre.
        for t, couleur in ((0.25, "#C9474A"), (0.52, "#2F7FA8"), (0.76, "#E0A13C")):
            p = milieu(milieu(c, d, t), milieu(a, b, t), 0.45)
            q = h(p, 1.6)
            remplir(
                poly([(q[0] - 1.3, q[1]), (q[0], h(p, 4.6)[1]), (q[0] + 1.3, q[1])]),
                couleur,
            )
            disque(q[0], h(p, 5.2)[1], 0.75, 0.75, peau)

        # Poteaux des deux façades visibles, avec leur face éclairée.
        for p1, p2, n in ((c, a, 3), (a, b, 5)):
            for i in range(n):
                p = milieu(p1, p2, i / (n - 1) * 0.96 + 0.02)
                ep = 1.1 * echelle(p[1]) / echelle(a[1])
                trait(h(p, 1.4), h(p, 9.0), bois_sombre, ep)
                trait(
                    (h(p, 1.4)[0] - ep * 0.22, h(p, 1.4)[1]),
                    (h(p, 9.0)[0] - ep * 0.22, h(p, 9.0)[1]),
                    bois_clair,
                    ep * 0.45,
                )

        # Toit à quatre pans en pandanus.
        ac = (a[0] - 1.6, a[1] + 0.6)
        bc = (b[0] + 2.0, b[1] - 0.1)
        cc = (c[0] - 2.0, c[1] - 0.1)
        f1 = h(milieu(milieu(c, d), milieu(a, c), 0.45), 18.5)
        f2 = h(milieu(milieu(b, d), milieu(a, b), 0.45), 18.5)
        ea, eb, ec = h(ac, 8.4), h(bc, 8.4), h(cc, 8.4)
        pignon = poly([ec, ea, f1])
        pan = poly([ea, eb, f2, f1])
        remplir(pignon, degrade(ec, ea, "#E5BC72", chaume))
        remplir(pan, degrade(f1, eb, chaume, chaume_ombre))
        # Rangs de feuilles, parallèles aux bords du toit.
        for k in range(1, 6):
            t = k / 6
            trait(milieu(ea, f1, t), milieu(eb, f2, t), "#6D4C27", 0.3)
            trait(milieu(ec, f1, t), milieu(ea, f1, t), "#8A6433", 0.3)
        for k in range(27):
            t = k / 26
            bas, haut = milieu(ea, eb, t), milieu(f1, f2, t)
            for j in range(5):
                p, q = milieu(bas, haut, j / 6 + 0.02), milieu(bas, haut, j / 6 + 0.1)
                trait(p, q, "#E9C988", 0.16)
        tracer(pignon, chaume_ombre, 0.35)
        tracer(pan, chaume_ombre, 0.35)
        trait(f1, f2, bois_sombre, 0.9)
        trait(ea, f1, "#F1D393", 0.5)
        trait(ec, ea, bois_sombre, 0.65)
        trait(ea, eb, bois_sombre, 0.65)

    def ponton(miroir=1):
        """Ponton qui avance dans le lagon en fuyant vers l'horizon."""
        fuite_x = 24.0

        def point(k, cote):
            y = HORIZON + 8.0 * k
            return (fuite_x + 18.0 * k + cote * 0.9 * k, y - cote * 0.25 * k)

        k1, k2 = 1.62, 2.45

        def tablier(k, cote):
            x, y = point(k, cote)
            return (x, y - miroir * 0.8 * k)

        for i in range(5):
            k = k1 + (k2 - k1) * i / 4
            for cote in (-0.9, 0.9):
                trait(point(k, cote), tablier(k, cote), bois_sombre, 0.28 * k)

        remplir(
            poly([tablier(k1, -1), tablier(k2, -1), tablier(k2, 1), tablier(k1, 1)]),
            bois_clair,
        )
        for i in range(13):
            k = k1 + (k2 - k1) * i / 12
            trait(tablier(k, -1), tablier(k, 1), bois, 0.08 * k)
        trait(tablier(k1, -1), tablier(k2, -1), bois_sombre, 0.3)
        trait(tablier(k1, 1), tablier(k2, 1), "#EDBE83", 0.3)

    def pirogue(cx, cy, e, miroir=1):
        """Paopao à balancier, construite en volume : (long, travers, hauteur)."""

        def p(u, v, h):
            return (
                cx + e * (19.0 * u - 2.4 * v),
                cy + e * (6.5 * u + 5.0 * v - miroir * h * (1 + 0.1 * u)),
            )

        def demi(u):
            return 0.95 * max(0.0, 1 - u * u) ** 0.55

        def plat(u):
            return 5.0 + 2.4 * u**4

        def quille(u):
            return plat(u) * u**8

        us = [-1 + i / 20 for i in range(41)]
        bord_pres = [p(u, demi(u), plat(u)) for u in us]
        bord_loin = [p(u, -demi(u), plat(u)) for u in us]
        eau = [p(u, demi(u) * 0.6, quille(u)) for u in us]

        # Intérieur creusé dans le tronc.
        remplir(poly(bord_pres + bord_loin[::-1]), "#4A2A1B")
        remplir(
            poly(
                bord_loin + [p(u, -demi(u) * 0.75, plat(u) - 2.2) for u in reversed(us)]
            ),
            "#A9693C",
        )
        for u in (-0.55, -0.1, 0.72):
            trait(
                p(u, -demi(u), plat(u) - 0.5),
                p(u, demi(u), plat(u) - 0.5),
                "#D9A066",
                1.1 * e,
            )

        # Flanc proche, du plat-bord à la flottaison.
        remplir(
            poly(bord_pres + eau[::-1]),
            degrade(p(0, 0, 5), p(0, 0, 0), "#D0904F", "#8A4E2C", "#4F2A19"),
        )
        for niveau in (0.35, 0.68):
            ligne = [
                p(
                    u,
                    demi(u) * (0.6 + 0.4 * niveau),
                    quille(u) + (plat(u) - quille(u)) * niveau,
                )
                for u in us
            ]
            for a, b in zip(ligne[3:-3], ligne[4:-2]):
                trait(a, b, "#6E3B22", 0.28 * e)
        # Liston peint et plats-bords.
        for a, b in zip(bord_pres, bord_pres[1:]):
            trait(a, b, "#F3D9A4", 0.9 * e)
        for a, b in zip(bord_loin, bord_loin[1:]):
            trait(a, b, bois_clair, 0.65 * e)
        for u in (-0.78, -0.66, -0.54):
            x, y = p(u, demi(u), plat(u) - 1.8)
            disque(x, y, 0.55 * e, 0.55 * e, blanc)

        # Rameur assis, dessiné au-dessus (ou sous) la flottaison.
        painter.save()
        painter.translate(*p(0.42, 0, 0))
        painter.scale(e, e * miroir)
        ep = [(-2.3, -10.8), (2.2, -10.8)]
        remplir(
            forme(
                (-2.5, -4.4),
                (-3.2, -9.5, *ep[0]),
                (0, -12.0, *ep[1]),
                (3.0, -9.0, 2.0, -4.4),
            ),
            "#C8414B",
        )
        for x, y in ((-1.0, -9.0), (1.0, -7.4), (-0.6, -6.0)):
            disque(x, y, 0.45, 0.45, blanc)
        disque(0.0, -13.6, 2.1, 2.3, peau)
        disque(0.7, -14.3, 1.9, 1.8, "#221A1B")
        disque(-1.0, -13.7, 0.25, 0.25, "#221A1B")
        courbe((-2.2, -15.0), (0, -17.0), (2.3, -15.0), "#F2D27C", 0.9)
        trait((-3.6, -12.4), (-11.2, 3.6), "#E3B276", 0.75)
        remplir(
            forme((-10.6, 2.4), (-13.8, 4.8, -13.0, 7.6), (-10.2, 6.4, -10.6, 2.4)),
            "#E3B276",
        )
        courbe(ep[0], (-5.6, -9.0), (-4.6, -10.3), peau, 1.5)
        courbe(ep[1], (-0.5, -5.0), (-7.4, -4.4), peau, 1.5)
        courbe((-15.0, 6.6), (-11.8, 8.4), (-8.4, 6.6), ecume, 0.5)
        painter.restore()

        # Balancier (ama) et bras de liaison, au premier plan.
        us_ama = [-0.68 + i * 1.36 / 16 for i in range(17)]
        haut = [p(u, 2.5, 1.9 - 1.0 * (u / 0.68) ** 6) for u in us_ama]
        bas = [p(u, 2.5, 0.9 * (u / 0.68) ** 6) for u in us_ama]
        remplir(
            poly(haut + bas[::-1]),
            degrade(p(0, 2.5, 2), p(0, 2.5, 0), "#D29858", "#6B3D24"),
        )
        for a, b in zip(haut, haut[1:]):
            trait(a, b, "#EDBB7C", 0.4 * e)
        for u in (-0.36, 0.2):
            depart = p(u, -demi(u), plat(u) + 0.5)
            coude = p(u, 2.0, plat(u) + 0.2)
            fin = p(u, 2.5, 1.6)
            for couleur, ep in ((bois_sombre, 1.05), (bois_clair, 0.55)):
                trait(depart, coude, couleur, ep * e)
                trait(coude, fin, couleur, ep * e)
            for x, y in (p(u, demi(u), plat(u) + 0.3), fin):
                trait(
                    (x - 0.8 * e, y - 0.5 * e),
                    (x + 0.8 * e, y + 0.5 * e),
                    "#F0DDAA",
                    0.35 * e,
                )
                trait(
                    (x + 0.8 * e, y - 0.5 * e),
                    (x - 0.8 * e, y + 0.5 * e),
                    "#F0DDAA",
                    0.35 * e,
                )

    pirogues = ((79.0, 43.0, 0.17), (90.0, 56.0, 0.38), (73.0, 83.0, 1.0))

    def motus(miroir=1):
        """Îlots lointains de l'autre côté du lagon."""
        for x0, x1, h in ((45, 55, 1.7), (61, 66, 1.1), (73, 90, 2.3), (95, 101, 1.6)):
            y = HORIZON + 0.5
            remplir(
                forme((x0, y), ((x0 + x1) / 2, y - miroir * h * 1.9, x1, y)), "#4F7E78"
            )
            for i in range(int((x1 - x0) / 1.4)):
                x = x0 + 1.0 + i * 1.4
                t = y - miroir * (h + 0.7 * math.sin(i * 2.3))
                trait((x, y), (x + 0.2, t), "#3E6B68", 0.18)
                disque(x + 0.2, t, 0.8, 0.42, "#3E6B68")

    # 1.6 -- Personnages du fatele ---------------------------------------------

    def danseuse(x, y, sens, haut_costume):
        """Jupe titi à lanières, couronne de fleurs (fou) et bras en mouvement."""
        k = echelle(y) / 0.57
        ombre(x, y, 6.5 * k, 0.9 * k)
        painter.save()
        painter.translate(x, y)
        painter.scale(k, k)
        for dx in (-0.6, 0.6):
            trait((dx, -2.6), (dx * 1.3, 0), peau, 0.7)
        couleurs = ("#E23F45", "#F6C63C", "#3D9B59", "#F28B30", "#F5EBCF")
        for i in range(15):
            dx = -2.4 + i * 0.343
            trait(
                (dx * 0.38, -5.0),
                (dx * 1.12, -1.7 - 0.4 * (i % 2)),
                couleurs[i % 5],
                0.5,
            )
        trait((-1.0, -5.0), (1.0, -5.0), "#F6C63C", 0.7)
        remplir(
            poly([(-0.9, -5.0), (-1.2, -7.8), (1.2, -7.8), (0.9, -5.0)]), haut_costume
        )
        courbe(
            (-1.0, -7.5), (-2.6 * sens - 1, -6.3), (-3.3 * sens - 0.4, -8.6), peau, 0.65
        )
        courbe((1.0, -7.5), (2.3 + sens, -8.0), (3.0 + 0.5 * sens, -10.0), peau, 0.65)
        disque(0, -9.1, 1.15, 1.3, peau)
        disque(0.3, -9.4, 1.0, 1.0, "#221A1B")
        for i, c in enumerate(("#FFFFFF", "#FFD23F", "#F4607A", "#FFFFFF", "#FFD23F")):
            a = math.radians(-165 + i * 37)
            disque(1.25 * math.cos(a), -9.3 + 1.25 * math.sin(a), 0.48, 0.48, c)
        painter.restore()

    def percussionniste(x, y):
        """Il rythme le fatele en frappant une caisse en bois."""
        k = echelle(y) / 0.57
        ombre(x, y, 8 * k, 1.0 * k)
        painter.save()
        painter.translate(x, y)
        painter.scale(k, k)
        remplir(forme((-3.2, 0), (-1.0, -2.2, 0.6, -0.8), (0.4, 0.4)), "#2D5F86")
        remplir(
            poly([(-2.6, -1.0), (-2.4, -5.0), (-0.2, -5.0), (0.2, -0.8)]), "#F5EBCF"
        )
        disque(-1.2, -6.3, 1.15, 1.25, peau)
        disque(-1.5, -6.7, 1.0, 0.9, "#221A1B")
        remplir(poly([(0.9, -2.2), (4.2, -2.2), (4.2, 0.2), (0.9, 0.2)]), bois)
        remplir(poly([(0.9, -2.2), (1.8, -3.0), (5.0, -3.0), (4.2, -2.2)]), bois_clair)
        remplir(poly([(4.2, -2.2), (5.0, -3.0), (5.0, -0.6), (4.2, 0.2)]), bois_sombre)
        courbe((-0.6, -4.4), (1.4, -4.4), (2.3, -2.8), peau, 0.65)
        courbe((-2.0, -4.4), (0.2, -2.6), (1.4, -2.6), peau, 0.65)
        painter.restore()

    # 1.7 -- Premier plan ------------------------------------------------------

    def pulaka(x, y, longueur, angle):
        """Grande feuille en fer de flèche du taro des marais."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        lg = longueur
        limbe = forme(
            (0, 0),
            (-lg * 0.28, lg * 0.16, -lg * 0.24, -lg * 0.14),
            (-lg * 0.34, -lg * 0.52, 0, -lg),
            (lg * 0.34, -lg * 0.52, lg * 0.24, -lg * 0.14),
            (lg * 0.28, lg * 0.16, 0, 0),
        )
        remplir(
            limbe,
            degrade((-lg * 0.3, 0), (lg * 0.3, 0), "#7DBB55", "#3C8A4A", "#1E5A3A"),
        )
        tracer(limbe, vert_sombre, 0.35)
        trait((0, 0), (0, -lg * 0.92), "#C4DE8A", 0.55)
        for k in (0.14, 0.32, 0.50, 0.68):
            for cote in (-1, 1):
                courbe(
                    (0, -lg * k),
                    (cote * lg * 0.1, -lg * (k + 0.06)),
                    (cote * lg * 0.2 * (1 - k * 0.5), -lg * (k + 0.18)),
                    "#B2D27C",
                    0.28,
                )
        painter.restore()

    def couronne(x, y):
        """Couronne fou posée à plat : un cercle vu en perspective."""
        disque(x + 2.0, y + 1.4, 9.0, 3.8, QColor(80, 55, 25, 70))
        fleurs = sorted(range(16), key=lambda i: math.sin(i * math.pi / 8))
        for i in fleurs:
            a = i * math.pi / 8
            fx, fy = x + 7.0 * math.cos(a), y + 3.0 * math.sin(a)
            r = 1.45 + 0.35 * math.sin(a)
            disque(fx - 0.9, fy + 0.5, r, r * 0.45, vert)
            couleur = ("#FFF7E4", "#F4607A", "#FFD23F", "#FFF7E4")[i % 4]
            for j in range(5):
                b = j * 2 * math.pi / 5 + i
                disque(
                    fx + r * 0.62 * math.cos(b),
                    fy + r * 0.4 * math.sin(b),
                    r * 0.55,
                    r * 0.4,
                    couleur,
                    contour="#B9745A",
                    epaisseur=0.12,
                )
            disque(fx, fy, r * 0.3, r * 0.22, "#F2A31C")

    # 1.8 -- Drapeau -----------------------------------------------------------

    def encadrer(x, y, l, h, motif):
        """Drapeau dans un cartouche arrondi, comme sur les autres pays."""
        painter.save()
        painter.translate(x, y)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        painter.strokePath(fond, QPen(QColor("#FFF1D6"), 1.5))
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        motif(l, h)
        painter.restore()

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def aplat(couleur, *points):
        p = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            p.lineTo(*point)
        p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def astre(x, y, r, couleur, n=5, creux=0.382, angle=-90):
        """Étoile à n branches."""
        points = []
        for i in range(2 * n):
            a, d = math.radians(angle + i * 180 / n), r * (creux if i % 2 else 1)
            points.append((x + d * math.cos(a), y + d * math.sin(a)))
        aplat(couleur, *points)

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            p = QPainterPath(QPointF(x1, y1))
            p.lineTo(x2, y2)
            plat, droit = Qt.PenCapStyle.FlatCap, Qt.PenStyle.SolidLine
            painter.strokePath(p, QPen(QColor(couleur), epaisseur, droit, plat))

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
            triangles.moveTo(l / 2, h / 2)
            triangles.lineTo(*a)
            triangles.lineTo(*b)
            triangles.closeSubpath()
        painter.save()
        painter.setClipPath(triangles, Qt.ClipOperation.IntersectClip)
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, rouge, h * 0.133)
        painter.restore()
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def tuvalu(l, h):
        """Pavillon bleu clair, neuf étoiles pour neuf îles."""
        bandeau(0, 0, l, h, "#009CDE")
        union_jack(l / 2, h / 2)
        k = h / 100
        for x, y, angle in (
            (185.6, 13.0, -90),
            (168.2, 29.6, 90),
            (150.6, 36.4, 90),
            (185.6, 53.0, -90),
            (168.2, 64.0, -90),
            (130.0, 65.0, 90),
            (150.6, 79.4, 90),
            (130.0, 85.0, -90),
            (109.2, 90.0, -90),
        ):
            astre(x * k, y * k, 8.4 * k, "#FEDD00", angle=angle)

    painter.save()

    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.8.1 -- Ciel de fin d'après-midi ------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 0.5),
            degrade((0, 0), (0, HORIZON), "#3D78C2", "#82B6E0", "#F6DCC0", "#FFC78C"),
        )
        halo = QRadialGradient(QPointF(11, 23.4), 24)
        halo.setColorAt(0.0, QColor(255, 244, 190, 240))
        halo.setColorAt(1.0, QColor(255, 244, 190, 0))
        painter.fillRect(QRectF(0, 0, 36, HORIZON), halo)
        disque(11, 23.4, 4.8, 4.8, "#FFF2B0")
        for x, y, e in nuages:
            nuage(x, y, e)
        fregate(57, 14, 0.75)
        fregate(84, 9, 0.5)
        fregate(66, 21, 0.33)

        # 1.8.2 -- Lagon et ses reflets ----------------------------------------
        painter.fillRect(
            QRectF(0, HORIZON, 100, 100 - HORIZON),
            degrade((0, HORIZON), (0, 100), "#F4C79A", "#77C5BF", "#27A6AC", "#14788F"),
        )
        painter.save()
        painter.setClipPath(lagon, Qt.ClipOperation.IntersectClip)
        # Ciel réfléchi : symétrie par rapport à l'horizon.
        painter.save()
        painter.setOpacity(0.5)
        painter.translate(0, 2 * HORIZON)
        painter.scale(1, -1)
        for x, y, e in nuages:
            nuage(x, y, e)
        painter.restore()

        # Haut-fond sableux le long du rivage, et patates de corail.
        for t, opacite in ((0.82, 60), (0.66, 80)):
            remplir(bande(0.4, t), QColor(190, 245, 214, opacite))
        for x, y in ((66, 49), (88, 68), (52, 72), (94, 93), (60, 97)):
            e = echelle(y)
            disque(x, y, 9 * e, 2.0 * e, QColor(20, 85, 95, 80))

        # Reflets des objets (mêmes dessins, hauteurs inversées).
        painter.save()
        painter.setOpacity(0.38)
        motus(-1)
        maneapa(-1)
        ponton(-1)
        for y, t, f, penche in palmiers:
            if t > 0:
                x, y0, hauteur, _ = pied_palmier(y, t, f, penche)
                painter.save()
                painter.translate(0, 2 * y0)
                painter.scale(1, -1)
                palmier(x, y0, hauteur, penche)
                painter.restore()
        for x, y, e in pirogues:
            pirogue(x, y, e, -1)
        painter.restore()

        # Rides horizontales qui fragmentent les reflets, plus larges au premier plan.
        for i in range(230):
            y = HORIZON + 1 + 68 * alea.random() ** 1.3
            x = alea.uniform(32, 100)
            long = (1.2 + 6 * echelle(y)) * alea.uniform(0.6, 1.3)
            couleur = QColor(215, 250, 235, 110) if i % 3 else QColor(20, 112, 135, 120)
            trait((x, y), (x + long, y), couleur, 0.12 + 0.42 * echelle(y))
        painter.restore()

        motus()

        # 1.8.3 -- Océan, houle et récif ---------------------------------------
        remplir(
            ocean,
            degrade((0, HORIZON), (0, 100), "#6D8FB0", "#1F6495", "#104A7A", "#0A355E"),
        )
        painter.save()
        painter.setClipPath(ocean, Qt.ClipOperation.IntersectClip)
        # Platier corallien, plus clair, entre le large et la plage.
        remplir(bande(-0.86, -0.4), QColor(72, 190, 184, 215))
        # Houle : les crêtes se resserrent vers l'horizon.
        for i in range(1, 17):
            y = HORIZON + 68 * (i / 16) ** 1.9
            e = echelle(y)
            for j in range(-1, 7):
                x = j * (6 + 14 * e) + (i % 2) * (3 + 7 * e)
                courbe(
                    (x, y),
                    (x + 4 * e + 1, y - 2.4 * e - 0.2),
                    (x + 9 * e + 2, y),
                    QColor(160, 214, 230, 150),
                    0.14 + 0.55 * e,
                )
        # Sillage de lumière à l'aplomb du soleil.
        for i in range(24):
            y = HORIZON + 0.7 + 52 * (i / 23) ** 1.5
            demi = 1.2 + 4.5 * echelle(y) + alea.uniform(-0.7, 0.7)
            x = 11 + alea.uniform(-1.4, 1.4)
            trait(
                (x - demi, y),
                (x + demi, y),
                QColor(255, 222, 140, 185),
                0.2 + 0.55 * echelle(y),
            )
        # Déferlantes au bord du platier.
        for i in range(2, len(ordonnees) - 1):
            y1, y2 = ordonnees[i], ordonnees[i + 1]
            dx = 0.9 * echelle(y1) * math.sin(i * 1.7)
            trait(
                (x_terre(y1, -0.86) + dx, y1),
                (x_terre(y2, -0.86) - dx, y2),
                ecume,
                0.3 + 1.7 * echelle(y1),
            )
        painter.restore()

        # 1.8.4 -- La langue de terre ------------------------------------------
        remplir(terre, degrade((0, HORIZON), (0, 100), "#E6C9A0", sable, "#E3C48C"))
        remplir(
            bande(-0.40, 0.36),
            degrade((0, HORIZON), (0, 100), "#6E9468", "#77A552", "#4E8745"),
        )
        # Piste d'aviation, puis chemin de sable corallien.
        remplir(bande(-0.24, 0.03, 33, 56), QColor("#8D948C"))
        y = 34.0
        while y < 54:
            long = 0.6 + 4.0 * echelle(y)
            trait(
                (x_terre(y, -0.105), y),
                (x_terre(y + long, -0.105), y + long),
                blanc,
                0.12 + 1.1 * echelle(y),
            )
            y += long * 1.9
        remplir(bande(0.10, 0.22), "#E9D3A4")
        remplir(bande(-0.30, 0.36, 58, 75), QColor(236, 214, 164, 235))
        for bord in (-0.5, 0.5):
            for y1, y2 in zip(ordonnees, ordonnees[1:]):
                trait(
                    (x_terre(y1, bord), y1),
                    (x_terre(y2, bord), y2),
                    ecume,
                    0.2 + 0.9 * echelle(y1),
                )

        # 1.8.5 -- Objets dressés, du plus lointain au plus proche -------------
        objets = []
        for y, t, f, penche in palmiers:
            x, y0, hauteur, _ = pied_palmier(y, t, f, penche)

            def dessin(x=x, y=y0, h=hauteur, i=penche):
                ombre(x, y, h * 0.8, h * 0.05)
                palmier(x, y, h, i)

            objets.append((y, dessin))
        for y, t, clair, fonce in (
            (38.0, -0.02, "#D6584B", "#9D3B39"),
            (43.0, 0.34, "#4E94C4", "#2D6690"),
            (48.5, 0.33, "#E8EEEE", "#A9B8BC"),
            (54.0, -0.28, "#D6584B", "#9D3B39"),
        ):
            objets.append(
                (y, lambda x=x_terre(y, t), y=y, c=clair, f=fonce: maison(x, y, c, f))
            )
        for y, t, r in (
            (36, 0.3, 1.0),
            (40, -0.3, 1.5),
            (45, 0.38, 1.9),
            (52, 0.36, 2.2),
            (56, -0.34, 2.6),
            (76, 0.3, 3.0),
            (78, -0.2, 3.3),
            (86, 0.3, 3.4),
        ):
            objets.append((y, lambda x=x_terre(y, t), y=y, r=r: buisson(x, y, r)))
        objets.append((65.5, maneapa))
        objets.append((71.0, lambda: percussionniste(27.5, 71.0)))
        for x, y, sens, c in (
            (34.5, 72.5, 1, "#2F6FA5"),
            (41.0, 74.0, -1, "#C8414B"),
            (47.0, 71.5, 1, "#6A4A9C"),
        ):
            objets.append((y, lambda x=x, y=y, s=sens, c=c: danseuse(x, y, s, c)))
        # Le ponton part du rivage : palmiers et maneapa plus proches le masquent.
        ponton()
        for _, dessin in sorted(objets, key=lambda o: o[0]):
            dessin()

        # 1.8.6 -- Sur le lagon ------------------------------------------------
        for x, y, e in pirogues:
            disque(x + 3.0 * e, y + 2.0 * e, 21 * e, 3.2 * e, QColor(5, 50, 70, 70))
            pirogue(x, y, e)
            # Clapot au ras de la coque.
            for dx, dy, long in (
                (-20, -3, 8),
                (-4, 8.5, 9),
                (15, 9.5, 8),
                (-19, 14, 7),
                (6, 17, 6),
            ):
                trait(
                    (x + dx * e, y + dy * e),
                    (x + (dx + long) * e, y + dy * e),
                    QColor(222, 252, 240, 170),
                    0.45 * e,
                )

        # 1.8.7 -- Premier plan : pulaka et couronne de fleurs -----------------
        disque(7, 100, 17, 6.5, "#5D4A30")
        for x, y, longueur, angle in (
            (7, 93, 19, -48),
            (10, 92, 21, -8),
            (13, 95, 17, 38),
            (4, 99, 17, -76),
            (15, 100, 14, 68),
        ):
            courbe((8, 101), ((8 + x) / 2, y + 3), (x, y), "#5F8F45", 1.2)
            pulaka(x, y, longueur, angle)
        couronne(31.0, 92.5)

        # 1.8.8 -- Drapeau -----------------------------------------------------
        encadrer(3, 3, 23, 11.5, tuvalu)
    finally:
        painter.restore()
