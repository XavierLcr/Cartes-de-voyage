################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.156 – Mexique                                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
    QTransform,
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_mexico_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_cadre: bool = False,
):
    """
    Dessine le Mexique dans une zone locale de 100 x 100.

    El Castillo (pyramide de Kukulcán) à Chichén Itzá, jungle du Yucatán,
    drapeau flottant, papel picado, nopal, agave bleu, cactus cierge,
    dahlias, cempasúchil, toucan, colibri, monarques et iguane,
    avec en option un cadre à grecques mayas et carreaux de talavera
    (avec_cadre=False : la scène occupe toute la zone).
    La densité des détails suit la taille demandée.
    """

    detail = taille >= 96  # détails moyens
    fin = taille >= 220  # détails très fins

    # 1.1 -- Outils ------------------------------------------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
        return path

    def rect(x, y, l, h, r=0):
        path = QPainterPath()
        path.addRoundedRect(QRectF(x, y, l, h), r, r)
        return path

    def courbe(depart, *segments, ferme=True):
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            path.cubicTo(*s)
        if ferme:
            path.closeSubpath()
        return path

    def arc(x1, y1, cx, cy, x2, y2):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        return path

    def rgba(c, a=255):
        q = QColor(c)
        q.setAlpha(a)
        return q

    def mix(c1, c2, t):
        a, b = QColor(c1), QColor(c2)
        return QColor(
            int(a.red() + (b.red() - a.red()) * t),
            int(a.green() + (b.green() - a.green()) * t),
            int(a.blue() + (b.blue() - a.blue()) * t),
        )

    def degrade(x1, y1, x2, y2, *couleurs):
        g = QLinearGradient(x1, y1, x2, y2)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def remplir(path, couleur):
        if isinstance(couleur, str):
            couleur = QColor(couleur)
        painter.fillPath(path, QBrush(couleur))

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur, angle=0):
        path = QPainterPath()
        path.addEllipse(QPointF(0, 0), rx, ry)
        t = QTransform()
        t.translate(x, y)
        t.rotate(angle)
        remplir(t.map(path), couleur)

    def disque(x, y, r, couleur):
        ovale(x, y, r, r, couleur)

    def halo(x, y, r, couleur):
        g = QRadialGradient(QPointF(x, y), r)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur.name(), 0))
        disque(x, y, r, g)

    # 1.2 -- Ciel et nuages ----------------------------------------------------

    def ciel():
        remplir(
            rect(0, 0, 100, 72),
            degrade(0, 7, 0, 70, "#0F4C8A", "#2C7FC0", "#72BCDD", "#BFE3E4", "#FBE3BC"),
        )
        halo(19, 25, 26, rgba("#FFE9A8", 170))
        if detail:
            for i in range(16):
                a = i * math.pi / 8
                r = 12 if i % 2 == 0 else 9.5
                ligne(
                    19 + math.cos(a) * 6.5,
                    25 + math.sin(a) * 6.5,
                    19 + math.cos(a) * r,
                    25 + math.sin(a) * r,
                    rgba("#FFF3C4", 150),
                    0.45,
                )
        disque(19, 25, 5.2, degrade(19, 20, 19, 30, "#FFFDF0", "#FFD873"))

        # Cumulus : amas de disques à base plate
        for x, y, e, graine in (
            (35, 27, 1.0, 3),
            (66, 40, 1.15, 5),
            (9, 50, 0.9, 8),
            (90, 49, 0.8, 11),
        ):
            alea = random.Random(graine)
            nuage = QPainterPath()
            nuage.setFillRule(Qt.FillRule.WindingFill)
            for i in range(5):
                dx = (i - 2) * 2.7 * e
                r = (4.0 - abs(i - 2) * 1.0 + alea.uniform(-0.3, 0.6)) * e
                nuage.addEllipse(QPointF(x + dx, y - r * 0.5), r, r)
            nuage = nuage.simplified().intersected(rect(x - 14 * e, y - 12, 28 * e, 12))
            remplir(
                nuage,
                degrade(0, y - 5 * e, 0, y, rgba("#FFFFFF", 240), rgba("#CFE0EE", 190)),
            )

        # Vol d'oiseaux au loin
        for x, y, e in ((30, 37, 1.0), (33.5, 35, 0.8), (27, 34, 0.6)):
            trait(arc(x - 1.6 * e, y, x - 0.7 * e, y - e, x, y), "#24425C", 0.25)
            trait(arc(x, y, x + 0.7 * e, y - e, x + 1.6 * e, y), "#24425C", 0.25)

    # 1.3 -- Jungle du Yucatán -------------------------------------------------

    def palmier(x, y, h, e):
        trait(
            arc(x, y, x + 1.5 * e, y - h * 0.5, x + 0.5 * e, y - h), "#6B4A2E", 1.1 * e
        )
        if fin:
            for i in range(6):
                yy = y - h * (i + 1) / 8
                ligne(x + 0.3 * e, yy, x + 1.4 * e, yy - 0.2, "#4A321E", 0.2)
        sx, sy = x + 0.5 * e, y - h
        for dx, dy in ((-7, 2), (-6, -2.5), (-2, -5), (3, -5), (6.5, -2), (7, 2.5)):
            feuille = courbe(
                (sx, sy),
                (
                    sx + dx * 0.3 * e,
                    sy + (dy - 3) * e,
                    sx + dx * 0.8 * e,
                    sy + (dy - 2) * e,
                    sx + dx * e,
                    sy + dy * e,
                ),
                (
                    sx + dx * 0.7 * e,
                    sy + (dy - 0.3) * e,
                    sx + dx * 0.3 * e,
                    sy + dy * 0.2 * e,
                    sx,
                    sy,
                ),
            )
            remplir(feuille, "#2F6B35")
            trait(
                arc(
                    sx,
                    sy,
                    sx + dx * 0.5 * e,
                    sy + (dy - 2.3) * e,
                    sx + dx * e,
                    sy + dy * e,
                ),
                "#7FAE4E",
                0.25,
            )
        for dx in (-0.8, 0.8, 0):
            disque(sx + dx * e, sy + 0.8 * e, 0.7 * e, "#7A5A1E")

    def jungle():
        palmier(12, 68, 17, 0.85)
        palmier(91, 68, 12, 0.7)
        alea = random.Random(21)
        couches = (
            (63.5, "#6F9E8A", 2.4, "#89B49A"),
            (66.5, "#3F7A52", 2.8, "#5B9660"),
            (69.5, "#255A35", 2.5, "#3E7A40"),
        )
        for base, sombre, rayon, clair in couches:
            x = 3
            while x < 98:
                r = alea.uniform(rayon * 0.7, rayon * 1.35)
                y = base + alea.uniform(-1.6, 1.0)
                disque(x, y, r, sombre)
                if detail:
                    disque(x - r * 0.25, y - r * 0.3, r * 0.6, clair)
                if fin:
                    for _ in range(9):
                        disque(
                            x + alea.uniform(-r, r) * 0.8,
                            y - alea.uniform(-0.3, 0.9) * r,
                            alea.uniform(0.18, 0.4),
                            rgba("#B9D88A", 120),
                        )
                x += r * 1.15
        remplir(rect(0, 69.5, 100, 4), "#255A35")

    # 1.4 -- Esplanade et chemin -----------------------------------------------

    def esplanade():
        sol = courbe(
            (0, 71.5),
            (25, 69.5, 70, 72.5, 100, 70.5),
            (100, 80, 100, 90, 100, 100),
            (70, 100, 30, 100, 0, 100),
        )
        remplir(sol, degrade(0, 70, 0, 93, "#8DA64A", "#6F8F36", "#4E6B24"))
        # Chemin de sable menant à l'escalier nord
        chemin = courbe(
            (37, 80),
            (38, 85, 31, 89, 27, 100),
            (45, 100, 55, 100, 66, 100),
            (58, 90, 47, 85, 45, 80),
        )
        remplir(chemin, degrade(0, 79, 0, 93, "#D9C28F", "#C2A169"))
        alea = random.Random(33)
        if detail:
            for _ in range(550 if fin else 160):
                x, y = alea.uniform(7, 93), alea.uniform(72, 93)
                if chemin.contains(QPointF(x, y)):
                    ovale(
                        x,
                        y,
                        alea.uniform(0.15, 0.55),
                        0.22,
                        alea.choice(("#A8895A", "#E8D6AC", "#8E7248")),
                    )
                else:
                    h = 0.5 + (y - 72) * 0.07
                    ligne(
                        x,
                        y,
                        x + alea.uniform(-0.6, 0.6),
                        y - h,
                        alea.choice(("#A9C25C", "#3F5A1C", "#C3CF74")),
                        0.2,
                    )

    # 1.5 -- El Castillo (Kukulcán) --------------------------------------------
    # Petite projection 3D : u = largeur, v = profondeur, z = hauteur.

    cx, base_y = 50.0, 79.5
    demi_base, demi_sommet = 25.5, 11.0
    nb_niveaux, h_niv = 9, 2.9
    hauteur = nb_niveaux * h_niv

    def proj(u, v, z):
        return (cx + u + v * 0.35, base_y - z - (v + demi_base) * 0.10)

    def face_avant(u1, u2, v, z1, z2):
        return poly(proj(u1, v, z1), proj(u2, v, z1), proj(u2, v, z2), proj(u1, v, z2))

    def face_cote(u, v1, v2, z1, z2):
        return poly(proj(u, v1, z1), proj(u, v2, z1), proj(u, v2, z2), proj(u, v1, z2))

    def demi_largeur(i):
        return demi_base - (demi_base - demi_sommet) * i / nb_niveaux

    def patine(path, graine, nb, sombre):
        """Joints de pierre, taches et mousse, limités à la face."""
        if not detail:
            return
        alea = random.Random(graine)
        zone = path.boundingRect()
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        for _ in range(nb if fin else nb // 3):
            x = alea.uniform(zone.left(), zone.right())
            y = alea.uniform(zone.top(), zone.bottom())
            tirage = alea.random()
            if tirage < 0.45:
                ligne(x, y, x + alea.uniform(0.5, 1.6), y, rgba(sombre, 110), 0.13)
            elif tirage < 0.65:
                ligne(x, y, x, y + alea.uniform(0.4, 1.0), rgba(sombre, 110), 0.13)
            elif tirage < 0.9:
                ovale(
                    x,
                    y,
                    alea.uniform(0.2, 0.9),
                    0.3,
                    rgba(alea.choice(("#FFF2CF", sombre, "#5E5138")), 55),
                )
            else:
                disque(x, y, alea.uniform(0.15, 0.45), rgba("#5F7A35", 120))
        painter.restore()

    def pyramide():
        # Ombre portée
        remplir(
            poly(
                proj(-demi_base, -demi_base, 0),
                proj(demi_base, -demi_base, 0),
                (95, 78),
                (80, 72),
            ),
            rgba("#1E2E10", 90),
        )
        # Neuf terrasses
        for i in range(nb_niveaux):
            w, wt = demi_largeur(i), demi_largeur(i) - 0.55
            z1, z2 = i * h_niv, (i + 1) * h_niv
            avant = poly(
                proj(-w, -w, z1), proj(w, -w, z1), proj(wt, -wt, z2), proj(-wt, -wt, z2)
            )
            cote = poly(
                proj(w, -w, z1), proj(w, w, z1), proj(wt, wt, z2), proj(wt, -wt, z2)
            )
            y_bas, y_haut = proj(0, -w, z1)[1], proj(0, -w, z2)[1]
            remplir(
                avant, degrade(0, y_haut, 0, y_bas, "#F1DFB4", "#D6BC89", "#B1966A")
            )
            remplir(cote, degrade(0, y_haut - 4, 0, y_bas, "#A98F6B", "#77634A"))
            remplir(
                poly(
                    proj(-wt, -wt, z2),
                    proj(wt, -wt, z2),
                    proj(wt, wt, z2),
                    proj(-wt, wt, z2),
                ),
                "#C7AD7C",
            )
            patine(avant, 100 + i, 70, "#6E5737")
            patine(cote, 200 + i, 35, "#3F3222")
            # Panneaux en creux caractéristiques
            if detail:
                pas = 3.4
                u = 6.0
                while u + 2.3 < wt:
                    for a, b in ((u, u + 2.3), (-u - 2.3, -u)):
                        remplir(
                            face_avant(a, b, -w + 0.25, z1 + 0.65, z2 - 0.75),
                            rgba("#6E5737", 85),
                        )
                        ligne(
                            *proj(a, -w + 0.25, z1 + 0.65),
                            *proj(b, -w + 0.25, z1 + 0.65),
                            "#F7E8C2",
                            0.18
                        )
                    u += pas
                v = -w + 1.0
                while v + 2.3 < w - 0.8:
                    if abs(v + 1.15) > 5.5:
                        remplir(
                            face_cote(w - 0.25, v, v + 2.3, z1 + 0.65, z2 - 0.75),
                            rgba("#2E2418", 75),
                        )
                    v += pas
            # Corniche éclairée et ombre
            ligne(*proj(-wt, -wt, z2), *proj(wt, -wt, z2), "#FFF1C9", 0.42)
            ligne(*proj(wt, -wt, z2), *proj(wt, wt, z2), "#C4AB80", 0.35)
            ligne(
                *proj(-wt, -wt, z2 - 0.5),
                *proj(wt, -wt, z2 - 0.5),
                rgba("#5A4428", 130),
                0.3
            )
            ligne(*proj(w, -w, z1), *proj(wt, -wt, z2), "#8A704A", 0.3)
        escalier_cote()
        escalier_nord()
        temple()

    def escalier_cote():
        v0, u0 = 4.6, demi_base + 2.2
        marches = poly(
            proj(u0, -v0, 0),
            proj(u0, v0, 0),
            proj(demi_sommet, v0 - 0.8, hauteur),
            proj(demi_sommet, -v0 + 0.8, hauteur),
        )
        remplir(marches, "#927B5B")
        n = 45 if fin else 18
        for i in range(1, n):
            t = i / n
            u = u0 + (demi_sommet - u0) * t
            v = v0 - 0.8 * t
            ligne(*proj(u, -v, hauteur * t), *proj(u, v, hauteur * t), "#5B4A33", 0.18)
        for s in (-1, 1):
            ligne(
                *proj(u0, s * v0, 0),
                *proj(demi_sommet, s * (v0 - 0.8), hauteur),
                "#B59D76",
                0.9
            )

    def escalier_nord():
        v_bas, v_haut = -demi_base - 2.4, -demi_sommet
        larg_bas, larg_haut = 4.6, 3.7

        def point(u_rel, t):
            larg = larg_bas + (larg_haut - larg_bas) * t
            return proj(u_rel * larg, v_bas + (v_haut - v_bas) * t, hauteur * t)

        marches = poly(point(-1, 0), point(1, 0), point(1, 1), point(-1, 1))
        remplir(
            marches, degrade(0, point(0, 1)[1], 0, point(0, 0)[1], "#EBD8AC", "#C3A878")
        )
        patine(marches, 7, 90, "#6E5737")
        n = 45 if fin else 18
        for i in range(1, n):
            t = i / n
            ligne(*point(-1, t), *point(1, t), "#7C6341", 0.2)
            x1, y1 = point(-1, t)
            x2, y2 = point(1, t)
            ligne(x1, y1 + 0.2, x2, y2 + 0.2, rgba("#FFF4D2", 170), 0.13)
        # Rampes (alfardas)
        for s in (-1, 1):
            rampe = poly(
                point(s, 0), point(s * 1.34, 0), point(s * 1.34, 1), point(s, 1)
            )
            remplir(rampe, "#CDB384" if s < 0 else "#A78D65")
            trait(rampe, "#6E5737", 0.22)
            ligne(*point(s * 1.15, 0.02), *point(s * 1.15, 0.98), "#F3E2B6", 0.25)
        # Triangles de lumière du serpent (phénomène des équinoxes)
        if detail:
            for i in range(7):
                t = 0.08 + i * 0.125
                remplir(
                    poly(
                        point(-1.34, t), point(-1.0, t + 0.035), point(-1.34, t + 0.075)
                    ),
                    rgba("#FFF6B8", 210),
                )
        # Têtes de serpent à plumes au pied des rampes
        for s in (-1, 1):
            x, y = point(s * 1.17, 0)
            tete_serpent(x, y + 0.2, s)

    def tete_serpent(x, y, s):
        painter.save()
        painter.translate(x, y)
        painter.scale(s, 1)
        # Mâchoire supérieure, gueule ouverte et mâchoire inférieure
        crane = courbe(
            (-1.5, -0.9),
            (-1.2, -2.8, 1.2, -2.6, 2.4, -1.4),
            (3.4, -1.0, 3.5, -0.2, 2.9, 0.1),
            (1.5, -0.2, 0, -0.1, -1.5, 0.2),
        )
        remplir(crane, degrade(0, -2.6, 0, 0.2, "#E4CF9F", "#A58B61"))
        trait(crane, "#59452A", 0.22)
        remplir(poly((-1, 0), (2.9, 0.1), (2.3, 1.0), (-0.8, 1.1)), "#5C1F16")
        remplir(rect(-1.5, 1.0, 4.2, 0.9, 0.4), "#B59B6E")
        for dx in (0.3, 1.2, 2.1):
            remplir(poly((dx, 0), (dx + 0.5, 0), (dx + 0.25, 0.7)), "#FFF6DC")
        ligne(1.8, 0.7, 3.9, 1.3, "#C0392B", 0.35)
        disque(0.5, -1.3, 0.55, "#3D2B16")
        disque(0.65, -1.45, 0.17, "#F4C542")
        for i in range(3):
            trait(
                arc(-0.9, -1.8 + i * 0.6, -2.0, -2.4 + i * 0.7, -2.5, -1.6 + i * 0.8),
                "#8C744E",
                0.35,
            )
        painter.restore()

    def temple():
        z0 = hauteur
        w, d = 8.0, 7.2
        avant = face_avant(-w, w, -d, z0, z0 + 6.4)
        cote = face_cote(w, -d, d, z0, z0 + 6.4)
        remplir(
            avant,
            degrade(
                0, proj(0, -d, z0 + 6.4)[1], 0, proj(0, -d, z0)[1], "#EAD6A9", "#BFA475"
            ),
        )
        remplir(cote, "#8C7555")
        patine(avant, 61, 60, "#6E5737")
        patine(cote, 62, 30, "#3F3222")
        # Entrée nord : trois baies séparées par deux colonnes-serpents
        remplir(face_avant(-4.6, 4.6, -d, z0, z0 + 3.9), "#24170C")
        for u in (-1.6, 1.6):
            remplir(face_avant(u - 0.55, u + 0.55, -d, z0, z0 + 3.9), "#D2BA8A")
            if detail:
                for k in range(5):
                    disque(
                        *proj(u + (0.2 if k % 2 else -0.2), -d, z0 + 0.6 + k * 0.7),
                        0.22,
                        "#80663F"
                    )
        remplir(face_avant(-5.3, 5.3, -d - 0.2, z0 + 3.9, z0 + 4.6), "#F3E2B6")
        # Porte latérale
        remplir(face_cote(w, -1.7, 1.7, z0, z0 + 3.6), "#24170C")
        # Moulures en saillie et frise
        for z1, z2 in ((z0 + 4.9, z0 + 5.35), (z0 + 6.4, z0 + 7.1)):
            remplir(face_avant(-w - 0.5, w + 0.5, -d - 0.5, z1, z2), "#F6E6BA")
            remplir(face_cote(w + 0.5, -d - 0.5, d + 0.5, z1, z2), "#AE9570")
        if detail:
            for i in range(11):
                disque(*proj(-7.0 + i * 1.4, -d, z0 + 5.9), 0.3, "#8E7249")
        # Toit plat et merlons à degrés
        z = z0 + 7.1
        remplir(
            poly(
                proj(-w - 0.5, -d - 0.5, z),
                proj(w + 0.5, -d - 0.5, z),
                proj(w + 0.5, d + 0.5, z),
                proj(-w - 0.5, d + 0.5, z),
            ),
            "#C9AF80",
        )

        def merlon(u, v, couleur):
            x, y = proj(u, v, z)
            remplir(
                poly(
                    (x - 0.7, y),
                    (x - 0.7, y - 0.6),
                    (x - 0.35, y - 0.6),
                    (x - 0.35, y - 1.25),
                    (x + 0.35, y - 1.25),
                    (x + 0.35, y - 0.6),
                    (x + 0.7, y - 0.6),
                    (x + 0.7, y),
                ),
                couleur,
            )

        for i in range(5, 0, -1):
            merlon(w, -d + i * 2.8, "#A38A65")
        for i in range(8):
            merlon(-w + i * 2.28, -d, "#E6D0A1")

    # 1.6 -- Drapeau flottant --------------------------------------------------

    def drapeau():
        x0, y0, larg, haut = 67.0, 18.0, 22.0, 12.6

        def onde(t):
            return math.sin(t * math.pi * 2.3) * 1.15 * t

        def bande(t1, t2):
            pts = [t1 + (t2 - t1) * i / 16 for i in range(17)]
            return poly(
                *[(x0 + t * larg, y0 + onde(t)) for t in pts],
                *[(x0 + t * larg, y0 + haut + onde(t)) for t in reversed(pts)]
            )

        ligne(x0 - 0.4, y0 - 1.5, x0 - 0.4, 70, "#5E4930", 0.9)
        ligne(x0 - 0.6, y0 - 1.5, x0 - 0.6, 70, "#D8BE8A", 0.3)
        disque(x0 - 0.4, y0 - 2.1, 0.9, "#E3B53B")
        entier = bande(0, 1)
        remplir(bande(0, 1 / 3), "#006847")
        remplir(bande(1 / 3, 2 / 3), "#FFFFFF")
        remplir(bande(2 / 3, 1), "#CE1126")
        aigle(x0 + larg / 2, y0 + haut / 2 + onde(0.5))
        # Plis du tissu
        plis = QLinearGradient(x0, 0, x0 + larg, 0)
        for t, c in (
            (0, rgba("#000000", 0)),
            (0.22, rgba("#FFFFFF", 55)),
            (0.45, rgba("#000000", 45)),
            (0.68, rgba("#000000", 0)),
            (0.82, rgba("#FFFFFF", 45)),
            (1, rgba("#000000", 55)),
        ):
            plis.setColorAt(t, c)
        remplir(entier, plis)
        trait(entier, rgba("#5A3A20", 150), 0.25)

    def aigle(x, y):
        """Armoiries : aigle royal sur un nopal, dévorant un serpent."""
        painter.save()
        painter.translate(x, y)
        # Couronne de chêne et de laurier
        for i in range(15):
            a = math.radians(12 + i * 11.1)
            ovale(
                math.cos(a) * 3.1,
                0.5 + math.sin(a) * 3.1,
                0.55,
                0.26,
                "#3F7A2C" if i % 2 else "#6C8F2F",
                math.degrees(a) + 60,
            )
        ovale(0, 3.6, 0.7, 0.35, "#CE1126")
        # Rocher, lagune et nopal
        ovale(0, 2.6, 1.9, 0.45, "#4E9FD0")
        ovale(0, 2.25, 1.0, 0.4, "#8A7A66")
        for dx, dy, a in ((0, 1.6, 0), (-1.1, 1.4, -40), (1.1, 1.4, 40)):
            ovale(dx, dy, 0.5, 0.75, "#3E8E41", a)
        # Aigle (profil gauche, aile levée)
        ovale(0.25, 0.1, 1.15, 0.85, "#7A4A1E", -20)
        aile = courbe(
            (0, -0.2),
            (0.2, -1.8, 1.3, -2.9, 2.5, -2.8),
            (2.0, -2.2, 2.5, -1.9, 1.9, -1.4),
            (2.2, -0.9, 1.6, -0.3, 0.9, 0.2),
        )
        remplir(aile, "#9A6328")
        trait(aile, "#4F2E10", 0.18)
        remplir(poly((1.0, 0.4), (2.4, 1.2), (0.8, 1.0)), "#5E3614")
        disque(-0.7, -0.85, 0.6, "#8C5722")
        remplir(poly((-1.15, -1.05), (-1.95, -0.65), (-1.2, -0.55)), "#F2B705")
        disque(-0.85, -1.0, 0.13, "#000000")
        ligne(0.1, 0.8, -0.1, 1.3, "#F2B705", 0.22)
        trait(
            courbe(
                (-1.8, -0.7),
                (-3.0, -0.2, -1.2, 0.5, -2.2, 1.1),
                (-1.6, 1.8, -0.6, 0.7, 0, 1.1),
                ferme=False,
            ),
            "#2F6B2A",
            0.32,
        )
        painter.restore()

    # 1.7 -- Papel picado ------------------------------------------------------

    def papel_picado():
        couleurs = ("#E91E63", "#FF9800", "#FFEB3B", "#43A047", "#00ACC1", "#8E24AA")

        def y_fil(x):
            t = (x - 7) / 86
            return 7.6 + 4 * t * (1 - t) * 3.6

        trait(arc(7, 7.6, 50, 14.8, 93, 7.6), "#F5E6C8", 0.28)
        for i in range(9):
            x = 8.4 + i * 9.45
            y1, y2 = y_fil(x), y_fil(x + 7.6)
            fanion = poly(
                (x, y1),
                (x + 7.6, y2),
                (x + 7.6, y2 + 6.2),
                (x + 6.33, y2 + 5.0),
                (x + 5.07, y2 + 6.2),
                (x + 3.8, (y1 + y2) / 2 + 5.0),
                (x + 2.53, y1 + 6.2),
                (x + 1.27, y1 + 5.0),
                (x, y1 + 6.2),
            )
            trous = QPainterPath()
            my = (y1 + y2) / 2 + 2.6
            if detail:
                trous.addEllipse(QPointF(x + 3.8, my), 0.6, 0.6)
                for k in range(8):
                    a = k * math.pi / 4
                    trous.addEllipse(
                        QPointF(x + 3.8 + math.cos(a) * 1.55, my + math.sin(a) * 1.55),
                        0.34,
                        0.34,
                    )
                for dx in (0.9, 6.7):
                    for dy in (-1.3, 0.1, 1.5):
                        trous.addPath(
                            poly(
                                (x + dx, my + dy - 0.55),
                                (x + dx + 0.4, my + dy),
                                (x + dx, my + dy + 0.55),
                                (x + dx - 0.4, my + dy),
                            )
                        )
            remplir(fanion.subtracted(trous), rgba(couleurs[i % len(couleurs)], 235))

    # 1.8 -- Végétation du premier plan ----------------------------------------

    def nopal(x, y):
        raquettes = (
            (0, -3.5, 3.2, 4.6, 0),
            (-3.6, -8.5, 2.6, 4.0, -35),
            (3.0, -9.0, 2.8, 4.2, 28),
            (-4.8, -14.2, 1.9, 2.9, -8),
            (4.6, -15.0, 2.0, 3.0, 5),
        )
        for dx, dy, rx, ry, a in raquettes:
            ovale(x + dx, y + dy, rx + 0.25, ry + 0.25, "#2E5A2A", a)
            ovale(x + dx, y + dy, rx, ry, "#4F8F3A", a)
            ovale(
                x + dx - rx * 0.25,
                y + dy - ry * 0.2,
                rx * 0.5,
                ry * 0.6,
                rgba("#A7D46F", 90),
                a,
            )
            if detail:
                for i in range(-1, 2):
                    for j in range(-2, 3):
                        px = x + dx + i * rx * 0.55
                        py = y + dy + j * ry * 0.32 + (i % 2) * 0.5
                        disque(px, py, 0.17, "#F6EFC8")
                        if fin:
                            ligne(px, py, px + 0.45, py - 0.45, "#F6EFC8", 0.09)
        # Tunas (figues de Barbarie) et fleurs
        for dx, dy, a in (
            (-5.9, -16.9, -25),
            (-4.2, -17.4, 8),
            (3.6, -18.2, -10),
            (5.8, -17.8, 22),
            (5.6, -10.8, 60),
        ):
            ovale(x + dx, y + dy, 0.85, 1.25, "#C2185B", a)
            ovale(x + dx - 0.2, y + dy - 0.35, 0.3, 0.45, "#F06292", a)
        fleur(x - 1.0, y - 14.0, 1.5, "#FFCA28", "#F57C00", 8)

    def agave_bleu(x, y, e):
        for i, ang in enumerate((-82, 82, -64, 64, -46, 46, -28, 28, -12, 12, 0)):
            a = math.radians(ang)
            longueur = (10.5 - abs(ang) * 0.025) * e
            ex = x + math.sin(a) * longueur
            ey = y - math.cos(a) * longueur
            nx, ny = math.cos(a) * 1.15 * e, math.sin(a) * 1.15 * e
            mx, my = x + (ex - x) * 0.45, y + (ey - y) * 0.45
            feuille = courbe(
                (x - nx, y - ny),
                (mx - nx * 1.2, my - ny * 1.2, ex, ey, ex, ey),
                (ex, ey, mx + nx * 1.2, my + ny * 1.2, x + nx, y + ny),
            )
            remplir(feuille, ("#5F8F8C", "#7FAFA8", "#4C7A7C")[i % 3])
            trait(feuille, "#2F5254", 0.2)
            ligne(
                x,
                y,
                mx + (ex - mx) * 0.7,
                my + (ey - my) * 0.7,
                rgba("#CFEAE2", 130),
                0.22,
            )
            ligne(x + (ex - x) * 0.94, y + (ey - y) * 0.94, ex, ey, "#4A2A18", 0.4)

    def cierge(x, y):
        """Cactus cierge (pitayo) : tronc court et ligneux, bras coudés."""
        # Ombre et butte de terre
        ovale(x + 1.5, y + 0.3, 8.0, 1.7, rgba("#1E2E10", 100))
        ovale(x, y, 4.8, 1.2, "#9A7B4F")

        # (écart, hauteur, départ sur le tronc, épaisseur)
        bras = ((-4.3, 18, 6.5, 2.4), (4.2, 21, 8.0, 2.5), (0, 25, 4.0, 3.2))
        tiges = []
        for dx, h, depart, ep in bras:
            tige = QPainterPath(QPointF(x, y - depart))
            if dx:
                tige.cubicTo(
                    x + dx * 0.75,
                    y - depart,
                    x + dx,
                    y - depart - 1.2,
                    x + dx,
                    y - depart - 4.5,
                )
            tige.lineTo(x + dx, y - h)
            tiges.append((tige, dx, h, depart, ep))

        # Contours d'abord, puis remplissage : jonctions sans coupure
        for tige, _, _, _, ep in tiges:
            trait(tige, "#1F3D20", ep + 0.5)
        for tige, _, _, _, ep in tiges:
            trait(tige, "#4B7F3B", ep)

        # Tronc évasé, écorce brune qui verdit vers le haut
        tronc = courbe(
            (x - 3.3, y + 0.4),
            (x - 1.9, y - 0.8, x - 1.7, y - 2.5, x - 1.6, y - 6.5),
            (x - 0.8, y - 7.2, x + 0.8, y - 7.2, x + 1.6, y - 6.5),
            (x + 1.7, y - 2.5, x + 1.9, y - 0.8, x + 3.3, y + 0.4),
            (x + 1.0, y + 1.0, x - 1.0, y + 1.0, x - 3.3, y + 0.4),
        )
        fondu = QLinearGradient(0, y, 0, y - 7)
        fondu.setColorAt(0.0, QColor("#6E5433"))
        fondu.setColorAt(0.45, QColor("#77703A"))
        fondu.setColorAt(1.0, rgba("#4B7F3B", 0))
        remplir(tronc, fondu)
        for s in (-1, 1):
            trait(
                courbe(
                    (x + s * 3.3, y + 0.4),
                    (x + s * 1.9, y - 0.8, x + s * 1.7, y - 2.5, x + s * 1.6, y - 5.5),
                    ferme=False,
                ),
                "#2F2A16",
                0.3,
            )

        if detail:
            # Côtes et épines des bras
            for tige, dx, h, depart, ep in tiges:
                for k, teinte in (
                    (-0.25, "#8DBB63"),
                    (0.08, "#2F5C2C"),
                    (0.3, "#2F5C2C"),
                ):
                    trait(tige.translated(k * ep, 0), teinte, 0.22)
                yy = y - depart - (5.0 if dx else 3.5)
                while yy > y - h:
                    for k in (-0.5, 0.5):
                        disque(x + dx + k * ep, yy, 0.18, "#F6EFC8")
                    yy -= 1.4
            # Crevasses de l'écorce
            for dx, y1, y2 in (
                (-1.0, 0.0, 2.6),
                (-0.3, 1.0, 4.2),
                (0.6, 0.2, 3.1),
                (1.3, 0.6, 2.2),
                (0.1, -0.4, 1.0),
            ):
                trait(
                    arc(
                        x + dx,
                        y - y1,
                        x + dx + 0.3,
                        y - (y1 + y2) / 2,
                        x + dx * 0.8,
                        y - y2,
                    ),
                    "#3B2D18",
                    0.22,
                )

        for _, dx, h, _, ep in tiges:
            fleur(x + dx, y - h - ep * 0.45, 0.85, "#FFF8E1", "#FFB300", 7)

        # Cailloux et touffes d'herbe au pied
        for dx, dy, rx, ry in (
            (-4.2, 0.6, 1.3, 0.8),
            (-2.4, 1.3, 0.8, 0.5),
            (3.5, 1.0, 1.6, 0.9),
            (5.4, 0.5, 0.8, 0.55),
        ):
            ovale(x + dx, y + dy, rx, ry, "#8A775A")
            ovale(x + dx - rx * 0.2, y + dy - ry * 0.3, rx * 0.6, ry * 0.5, "#C7B48E")
        for dx in (-5.6, -3.2, 2.0, 4.8):
            for k in (-0.9, -0.3, 0.4, 1.0):
                trait(
                    arc(
                        x + dx,
                        y + 1.4,
                        x + dx + k * 0.3,
                        y,
                        x + dx + k,
                        y - 1.2 + abs(k),
                    ),
                    "#A9C25C" if k > 0 else "#3F5A1C",
                    0.25,
                )

    def fleur(x, y, r, couleur, coeur, nb):
        for i in range(nb):
            a = i * 360 / nb
            ovale(
                x + math.cos(math.radians(a)) * r * 0.6,
                y + math.sin(math.radians(a)) * r * 0.6,
                r * 0.6,
                r * 0.32,
                couleur,
                a,
            )
        disque(x, y, r * 0.35, coeur)

    def dahlia(x, y, r, couleur):
        """Dahlia, fleur nationale du Mexique."""
        ligne(x, y, x + 0.4, y + 6, "#35652A", 0.5)
        for s in (-1, 1):
            ovale(x + s * 1.7, y + 3.8, 1.9, 0.8, "#3F7A2C", s * -28)
        for couche, (nb, k) in enumerate(((14, 1.0), (11, 0.74), (8, 0.48))):
            teinte = mix(couleur, "#FFFFFF", couche * 0.14)
            for i in range(nb):
                a = math.radians(i * 360 / nb + couche * 13)
                px, py = x + math.cos(a) * r * k, y + math.sin(a) * r * k
                petale = courbe(
                    (x, y),
                    (
                        x + math.cos(a - 0.45) * r * k * 0.8,
                        y + math.sin(a - 0.45) * r * k * 0.8,
                        px,
                        py,
                        px,
                        py,
                    ),
                    (
                        px,
                        py,
                        x + math.cos(a + 0.45) * r * k * 0.8,
                        y + math.sin(a + 0.45) * r * k * 0.8,
                        x,
                        y,
                    ),
                )
                remplir(petale, teinte)
                if detail:
                    trait(petale, mix(couleur, "#000000", 0.3), 0.12)
        disque(x, y, r * 0.18, "#FFC107")

    def cempasuchil(x, y, r, graine):
        """Œillet d'Inde du Jour des Morts."""
        alea = random.Random(graine)
        ligne(x, y, x, y + 4, "#35652A", 0.45)
        ovale(x + 1.1, y + 2.8, 1.3, 0.5, "#3F7A2C", -30)
        disque(x, y, r, "#E65100")
        for k, couleur, nb in (
            (0.78, "#FB8C00", 11),
            (0.45, "#FFA726", 8),
            (0.15, "#FFC947", 4),
        ):
            for i in range(nb):
                a = i * 2 * math.pi / nb + alea.uniform(-0.2, 0.2)
                disque(
                    x + math.cos(a) * r * k, y + math.sin(a) * r * k, r * 0.3, couleur
                )

    # 1.9 -- Faune -------------------------------------------------------------

    def toucan(x, y):
        """Toucan à carène, sur sa branche."""
        trait(
            courbe((5, y + 6), (13, y + 4.5, 18, y + 7, 27, y + 4.8), ferme=False),
            "#5D4030",
            1.5,
        )
        for fx, fy, a in (
            (10, y + 3.6, -35),
            (24, y + 3.6, -20),
            (26.5, y + 6.4, 30),
            (9, y + 7.2, 25),
        ):
            ovale(fx, fy, 2.2, 0.9, "#3F7A2C", a)
            ligne(fx - 1.6, fy + 0.3, fx + 1.6, fy - 0.3, "#86B65A", 0.18)
        painter.save()
        painter.translate(x, y)
        # Queue et tache rouge sous la queue
        remplir(poly((-3.0, 1.0), (-7.0, 10.0), (-4.6, 10.4), (-0.6, 3.2)), "#151515")
        ovale(-1.6, 3.2, 1.3, 1.0, "#D32F2F", -30)
        # Corps, gorge jaune et aile
        ovale(-0.4, 0.4, 3.0, 4.2, "#171717", 30)
        ovale(1.7, -1.0, 1.9, 2.9, "#FFE135", 30)
        ovale(2.0, -1.4, 1.0, 1.8, "#FFF176", 30)
        ovale(-1.6, 0.8, 1.7, 3.6, "#262B30", 38)
        disque(1.5, -4.0, 2.2, "#171717")
        ovale(2.4, -3.3, 1.4, 1.5, "#FFE135")
        # Grand bec multicolore
        bec = courbe(
            (3.1, -5.2),
            (6.5, -6.6, 10.3, -4.8, 10.9, -1.2),
            (9.2, -2.6, 6.0, -2.4, 3.4, -2.8),
        )
        remplir(bec, "#8BC34A")
        painter.save()
        painter.setClipPath(bec, Qt.ClipOperation.IntersectClip)
        ovale(6.4, -5.4, 2.7, 1.0, "#FF9800", 14)
        ovale(6.0, -2.5, 3.0, 0.8, "#29B6F6", 4)
        ovale(10.4, -2.2, 1.6, 2.0, "#C62828")
        painter.restore()
        trait(bec, "#33471A", 0.2)
        trait(arc(3.3, -3.9, 7.5, -4.6, 10.6, -1.7), "#33471A", 0.2)
        disque(2.3, -4.6, 0.85, "#7CB342")
        disque(2.4, -4.6, 0.5, "#000000")
        disque(2.55, -4.78, 0.16, "#FFFFFF")
        # Pattes
        for dx in (-0.8, 0.9):
            ligne(dx, 3.6, dx + 0.2, 5.3, "#5C7FA8", 0.55)
        painter.restore()

    def colibri(x, y, e, sens):
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        aile_arriere = courbe(
            (0, -0.6), (-1, -4, -3, -5.5, -5, -5.4), (-3.6, -3.5, -2.2, -1.4, -0.8, 0)
        )
        remplir(aile_arriere, rgba("#2E7D6B", 170))
        remplir(
            poly((-1.8, 0.4), (-6, 2.8), (-4.6, 1.2), (-6.2, 0.6), (-1.8, -0.6)),
            "#1B5E4A",
        )
        ovale(0, 0, 2.5, 1.4, "#00A87A", -18)
        ovale(0.3, 0.5, 1.8, 0.8, "#DCEFE2", -18)
        disque(2.1, -1.0, 1.15, "#009688")
        ovale(2.2, -0.2, 0.9, 0.65, "#E91E63", -15)
        ligne(3.0, -1.1, 6.4, -0.6, "#1A1A1A", 0.28)
        disque(2.45, -1.3, 0.28, "#000000")
        disque(2.55, -1.38, 0.09, "#FFFFFF")
        aile = courbe(
            (0.6, -0.5),
            (0.4, -3.6, -0.8, -5.6, -2.8, -6.2),
            (-2.2, -3.8, -1.8, -1.6, -0.8, 0),
        )
        remplir(aile, rgba("#4DB6AC", 215))
        if detail:
            for i in range(3):
                trait(
                    arc(0, -0.6, -0.4 - i * 0.6, -2.6, -2.3, -5.4 + i * 1.3),
                    rgba("#E0F7FA", 170),
                    0.15,
                )
        painter.restore()

    def monarque(x, y, e, angle):
        """Papillon monarque, qui hiverne au Michoacán."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(e, e)
        for s in (-1, 1):
            painter.save()
            painter.scale(s, 1)
            haute = courbe(
                (0, -0.6),
                (1.2, -3.4, 4.2, -4.2, 4.8, -3.0),
                (4.6, -1.2, 2.6, 0, 0, 0.2),
            )
            basse = courbe(
                (0, 0.1), (2.4, 0, 3.8, 1.0, 3.2, 2.4), (2.0, 3.6, 0.4, 2.0, 0, 0.8)
            )
            for aile in (haute, basse):
                remplir(aile, "#F57C00")
                trait(aile, "#1A1008", 0.55)
            if detail:
                for ex, ey in ((3.9, -3.0), (4.0, -1.5), (2.6, -0.5)):
                    ligne(0, -0.3, ex, ey, "#1A1008", 0.18)
                for ex, ey in ((2.9, 1.3), (2.4, 2.5), (1.1, 2.3)):
                    ligne(0, 0.4, ex, ey, "#1A1008", 0.18)
                for px, py in (
                    (3.6, -3.55),
                    (4.4, -3.0),
                    (4.45, -2.0),
                    (3.2, 2.2),
                    (2.3, 2.85),
                ):
                    disque(px, py, 0.16, "#FFFFFF")
            painter.restore()
        ovale(0, 0.3, 0.35, 1.7, "#1A1008")
        for s in (-1, 1):
            trait(arc(0, -1.2, s * 0.4, -2.6, s * 1.2, -3.1), "#1A1008", 0.18)
            disque(s * 1.2, -3.1, 0.22, "#1A1008")
        painter.restore()

    def iguane(x, y):
        painter.save()
        painter.translate(x, y)
        painter.scale(1.12, 1.12)
        # Pierre chaude
        pierre = courbe(
            (-7.5, 3.8),
            (-7, 0.5, -2, -0.2, 2, 0.6),
            (6, 0.6, 8, 2.5, 7.5, 4.2),
            (3, 5.4, -4, 5.4, -7.5, 3.8),
        )
        remplir(pierre, degrade(0, 0, 0, 5, "#C7B48E", "#75644A"))
        # Queue annelée
        queue = courbe((-3, -0.3), (-6.5, -0.4, -6.5, 3.2, -11.5, 2.6), ferme=False)
        trait(queue, "#26330F", 1.45)
        trait(queue, "#8FB53E", 1.0)
        if detail:
            for i in range(1, 8):
                p = queue.pointAtPercent(i / 8.5)
                disque(p.x(), p.y(), 0.42, "#35471B")
        # Pattes
        for dx, s in ((-2.4, -1), (2.6, 1)):
            trait(arc(dx, -0.2, dx + s * 1.6, -0.4, dx + s * 1.2, 1.7), "#4E6B24", 0.9)
            for k in (-0.6, 0, 0.6):
                ligne(dx + s * 1.2, 1.7, dx + s * 1.2 + k, 2.4, "#35471B", 0.22)
        # Corps, fanon, tête et crête
        ovale(0, -0.4, 4.25, 1.85, "#26330F", -6)
        ovale(0, -0.4, 4.0, 1.6, "#8FB53E", -6)
        ovale(0.3, -0.8, 3.0, 0.8, "#BEDB6A", -6)
        remplir(poly((3.0, -0.4), (5.0, -0.6), (4.0, 1.4)), "#A9B85C")
        ovale(4.6, -1.7, 2.02, 1.37, "#26330F", -18)
        ovale(4.6, -1.7, 1.8, 1.15, "#8FB53E", -18)
        disque(4.9, -2.0, 0.38, "#F4B400")
        disque(4.95, -2.0, 0.17, "#000000")
        ligne(5.0, -1.2, 6.2, -1.7, "#2E3D16", 0.18)
        disque(4.0, -1.0, 0.45, "#B7C77A")
        for i in range(11):
            px = -3.2 + i * 0.68
            py = -1.75 - math.sin(i / 10 * math.pi) * 0.35
            remplir(
                poly((px - 0.3, py + 0.2), (px + 0.3, py + 0.2), (px - 0.1, py - 0.8)),
                "#C9A23A",
            )
        painter.restore()

    # 1.10 -- Cadre ------------------------------------------------------------

    def anneau(marge_ext, marge_int, r_ext, r_int):
        ext = rect(
            marge_ext, marge_ext, 100 - 2 * marge_ext, 100 - 2 * marge_ext, r_ext
        )
        interieur = rect(
            marge_int, marge_int, 100 - 2 * marge_int, 100 - 2 * marge_int, r_int
        )
        return ext.subtracted(interieur)

    def grecque(x, y):
        """Motif maya « escalier et volute » sur 5 x 4 unités."""
        chemin = QPainterPath(QPointF(x - 2.6, y + 1.5))
        for px, py in (
            (-1.7, 1.5),
            (-1.7, 0.5),
            (-0.8, 0.5),
            (-0.8, -0.5),
            (0.1, -0.5),
            (0.1, -1.5),
            (2.1, -1.5),
            (2.1, 0.5),
            (0.9, 0.5),
            (0.9, -0.4),
        ):
            chemin.lineTo(x + px, y + py)
        trait(chemin, "#F2CC7A", 0.5)

    def carreau(x, y):
        """Carreau de talavera aux angles."""
        remplir(rect(x - 4.3, y - 4.3, 8.6, 8.6, 1.0), "#E0A82E")
        remplir(rect(x - 3.8, y - 3.8, 7.6, 7.6, 0.7), "#FAF6EA")
        if detail:
            for dx in (-1, 1):
                for dy in (-1, 1):
                    disque(x + dx * 3.8, y + dy * 3.8, 1.9, "#1F4E9B")
                    disque(x + dx * 3.8, y + dy * 3.8, 1.1, "#FAF6EA")
        fleur(x, y, 3.0, "#1F4E9B", "#FAF6EA", 8)
        fleur(x, y, 1.7, "#F2A20C", "#C0392B", 6)

    def cadre():
        remplir(
            anneau(0.4, 7.0, 5, 2.5),
            degrade(0, 0, 100, 100, "#8E2A1C", "#6A1B12", "#8E2A1C"),
        )
        trait(rect(0.6, 0.6, 98.8, 98.8, 4.8), "#3A0F0A", 0.9)
        trait(rect(1.5, 1.5, 97, 97, 4), "#E3B53B", 0.55)
        if detail:
            # La grecque tourne avec chaque côté du cadre
            for quart in range(4):
                painter.save()
                painter.translate(50, 50)
                painter.rotate(quart * 90)
                painter.translate(-50, -50)
                for i in range(14):
                    x = 13.4 + i * 5.63
                    if abs(x - 50) > 4.5:
                        grecque(x, 4.2)
                disque(50, 4.2, 2.3, "#E3B53B")
                disque(50, 4.2, 1.8, "#0F7C6C")
                disque(49.5, 3.7, 0.55, "#7FD3BF")
                painter.restore()
        trait(rect(6.4, 6.4, 87.2, 87.2, 2.8), "#E3B53B", 0.9)
        trait(rect(7.1, 7.1, 85.8, 85.8, 2.4), rgba("#2A0A05", 190), 0.5)
        for x in (6.0, 94.0):
            for y in (6.0, 94.0):
                carreau(x, y)

    # 1.11 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # Scène, découpée à l'intérieur du cadre
        painter.save()
        if not avec_cadre:
            # L'intérieur du cadre est agrandi à toute la zone 100 x 100
            painter.scale(100 / 87, 100 / 87)
            painter.translate(-6.5, -6.5)
        painter.setClipPath(rect(6.5, 6.5, 87, 87, 2.8), Qt.ClipOperation.IntersectClip)
        ciel()
        drapeau()
        jungle()
        esplanade()
        pyramide()
        toucan(16, 45)
        cierge(85.5, 83)
        nopal(15, 87)
        agave_bleu(27.5, 91.5, 0.85)
        iguane(71.5, 84.5)
        dahlia(80.5, 89.2, 2.8, "#D81B60")
        dahlia(88.3, 88.3, 2.2, "#C62828")
        cempasuchil(9.8, 87.5, 2.1, 1)
        cempasuchil(20.5, 89.5, 1.8, 2)
        cempasuchil(84.8, 91, 1.6, 3)
        monarque(30, 55, 0.8, -18)
        monarque(74, 49, 0.65, 22)
        if detail:
            monarque(24.5, 65, 0.45, 15)
        colibri(81, 58, 0.95, 1)
        papel_picado()
        painter.restore()

        if avec_cadre:
            cadre()
    finally:
        painter.restore()
