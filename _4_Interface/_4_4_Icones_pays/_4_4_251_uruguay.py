################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.251 – Uruguay                                                            #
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
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_uruguay_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine l'Uruguay dans une zone locale de 100 x 100.

    Fin d'après-midi sur la rambla de Montevideo : le Palacio Salvo, la ville
    et le Cerro reflétés dans le Río de la Plata, puis sur le parapet de granit
    un mate, son thermos et une branche de ceibo, avec le drapeau.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 500))
    HORIZON = 60.0

    # 1.1 -- Outils de dessin --------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(6, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

    def melanger(c1, c2, t):
        a, b = QColor(c1), QColor(c2)
        t = max(0.0, min(1.0, t))
        return QColor(
            *(
                int(u + (v - u) * t)
                for u, v in (
                    (a.red(), b.red()),
                    (a.green(), b.green()),
                    (a.blue(), b.blue()),
                )
            )
        )

    def degrade(x1, y1, x2, y2, *arrets):
        g = QLinearGradient(x1, y1, x2, y2)
        for position, couleur in arrets:
            g.setColorAt(
                position, rgba(couleur) if isinstance(couleur, str) else couleur
            )
        return g

    def remplir(path, couleur):
        painter.fillPath(
            path, QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def arc(x1, y1, cx, cy, x2, y2):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        return path

    def poly(points, ferme=True):
        path = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            path.lineTo(*point)
        if ferme:
            path.closeSubpath()
        return path

    def forme(depart, *segments):
        path = QPainterPath(QPointF(*depart))
        for segment in segments:
            path.cubicTo(*segment)
        path.closeSubpath()
        return path

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def lueur(x, y, rx, ry, couleur, alpha):
        """Tache de lumière ou de fumée aux bords fondus."""
        painter.save()
        painter.translate(x, y)
        painter.scale(rx, ry)
        g = QRadialGradient(QPointF(0, 0), 1)
        g.setColorAt(0, rgba(couleur, alpha))
        g.setColorAt(0.55, rgba(couleur, alpha * 0.65))
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 1, 1, g)
        painter.restore()

    def crete(points, rugosite, graine, niveaux=5):
        """Affine une ligne de relief par déplacements successifs des milieux."""
        alea = random.Random(graine)
        for _ in range(niveaux):
            nouveaux = [points[0]]
            for (x1, y1), (x2, y2) in zip(points, points[1:]):
                nouveaux.append(
                    ((x1 + x2) / 2, (y1 + y2) / 2 + alea.uniform(-rugosite, rugosite))
                )
                nouveaux.append((x2, y2))
            points, rugosite = nouveaux, rugosite * 0.55
        return points

    def vegetation(ligne_haute, bas, couleur, graine, rayon, quantite):
        """Masse végétale : un fond plein hérissé de petites feuilles."""
        alea = random.Random(graine)
        fond = poly(ligne_haute + [(ligne_haute[-1][0], bas), (ligne_haute[0][0], bas)])
        remplir(fond, couleur)
        for _ in range(nombre(quantite)):
            x, y = alea.choice(ligne_haute)
            x += alea.uniform(-1.2, 1.2)
            y += alea.uniform(-rayon * 0.4, rayon)
            painter.save()
            painter.translate(x, y)
            painter.rotate(alea.uniform(-70, 70))
            ovale(
                0,
                0,
                rayon * alea.uniform(0.25, 0.5),
                rayon * alea.uniform(0.6, 1.2),
                couleur,
            )
            painter.restore()

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        if not avec_ciel:
            painter.fillRect(QRectF(0, 0, 100, HORIZON), QColor("#6E9BA3"))
            return
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON),
            QBrush(
                degrade(
                    0,
                    0,
                    0,
                    HORIZON,
                    (0.0, "#1B4A7E"),
                    (0.38, "#4A82AE"),
                    (0.66, "#A7BFC2"),
                    (0.84, "#F6CE95"),
                    (1.0, "#F59C62"),
                )
            ),
        )
        lueur(12, 54, 48, 26, "#FFD98C", 210)
        lueur(12, 54, 11, 11, "#FFF1C4", 255)
        ovale(12, 54, 5.6, 5.6, "#FFF6D8")
        # Nuages en bancs étirés, éclairés par-dessous.
        alea = random.Random(251)
        for cx, cy, l in (
            (76, 12, 24),
            (94, 25, 17),
            (68, 31, 16),
            (9, 33, 19),
            (24, 45, 17),
            (84, 43, 22),
        ):
            for _ in range(nombre(75)):
                x, y = cx + alea.gauss(0, l * 0.27), cy + alea.gauss(0, 1.0)
                r = alea.uniform(0.8, 3.2)
                lueur(
                    x,
                    y + 0.45,
                    r * 2.1,
                    r * 0.26,
                    "#B57C86" if cy > 20 else "#86A0BE",
                    110,
                )
                lueur(x, y - 0.2, r * 1.7, r * 0.18, "#FFE3BA", 135)
        if detail:
            for x, y, e in (
                (65, 24, 0.9),
                (70, 21, 0.65),
                (73, 26, 0.55),
                (25, 30, 0.5),
            ):
                trait(
                    arc(x - 3 * e, y + 0.3 * e, x - e, y - 1.5 * e, x, y),
                    "#1D2F4A",
                    0.38 * e,
                )
                trait(
                    arc(x, y, x + e, y - 1.5 * e, x + 3 * e, y + 0.3 * e),
                    "#1D2F4A",
                    0.38 * e,
                )

    # 1.3 -- Cerro et front de ville -------------------------------------------

    def cerro():
        relief = crete(
            [(46, HORIZON), (56, 54), (64, 47), (72, 46.5), (84, 53), (104, 57)],
            0.7,
            31,
        )
        colline = poly(relief + [(104, HORIZON)])
        remplir(
            colline,
            degrade(
                56,
                46,
                84,
                HORIZON,
                (0.0, "#8A7466"),
                (0.5, "#4F5F5E"),
                (1.0, "#394B5A"),
            ),
        )
        painter.save()
        painter.setClipPath(colline, Qt.ClipOperation.IntersectClip)
        alea = random.Random(32)
        for _ in range(nombre(500)):
            x, y = alea.uniform(46, 102), alea.uniform(46, HORIZON)
            ovale(
                x,
                y,
                alea.uniform(0.25, 0.8),
                alea.uniform(0.2, 0.45),
                rgba(
                    alea.choice(("#26403A", "#3F5942", "#B89A72")),
                    alea.randint(70, 170),
                ),
            )
        painter.restore()
        # Forteresse bastionnée, coupole et fanal.
        remplir(
            poly([(61.5, 47.5), (62.3, 44.6), (74.2, 44.4), (75.2, 47.3)]), "#D9B68E"
        )
        ligne(62.1, 44.5, 74.4, 44.3, "#F8E1BC", 0.45)
        for x in (63.5, 66, 70.5, 73):
            ovale(x, 46.1, 0.28, 0.5, "#5A4250")
        remplir(
            poly([(66.9, 44.4), (67.2, 40.6), (69.2, 40.6), (69.5, 44.4)]),
            degrade(66.9, 0, 69.5, 0, (0.0, "#FFF2D4"), (1.0, "#A8908C")),
        )
        ligne(66.7, 40.5, 69.7, 40.5, "#3E3442", 0.4)
        remplir(
            forme(
                (67.3, 40.3),
                (67.3, 38.6, 68, 38.2, 68.2, 37.8),
                (68.5, 38.2, 69.1, 38.6, 69.1, 40.3),
                (68.6, 40.4, 67.8, 40.4, 67.3, 40.3),
            ),
            "#A9483F",
        )
        lueur(68.2, 39.6, 2.4, 2, "#FFE7A0", 190)

    def immeuble(x, y, l, mur, graine):
        alea = random.Random(graine)
        remplir(
            poly([(x, y), (x + l, y), (x + l, HORIZON), (x, HORIZON)]),
            degrade(
                x,
                0,
                x + l,
                0,
                (0.0, melanger(mur, "#FFD49A", 0.4)),
                (1.0, melanger(mur, "#2A3050", 0.35)),
            ),
        )
        ligne(x, y, x + l, y, "#F6D3A6", 0.4)
        remplir(
            poly(
                [
                    (x + l * 0.3, y),
                    (x + l * 0.3, y - 1.1),
                    (x + l * 0.62, y - 1.1),
                    (x + l * 0.62, y),
                ]
            ),
            melanger(mur, "#2A3050", 0.2),
        )
        if not detail:
            return
        yy = y + 1.0
        while yy < HORIZON - 1:
            xx = x + 0.6
            while xx < x + l - 0.8:
                allumee = alea.random() < 0.12
                painter.fillRect(
                    QRectF(xx, yy, 0.55, 0.85),
                    QColor("#FFD583") if allumee else rgba("#23324E", 170),
                )
                xx += 1.15
            yy += 1.6

    def ville():
        for i, (x, y, l, mur) in enumerate(
            (
                (-2, 53, 7, "#8E8494"),
                (4, 56, 6, "#B29088"),
                (9, 50.5, 6, "#8F93A6"),
                (14.5, 55, 8, "#C09A86"),
                (22, 47, 7, "#9C8A96"),
                (28, 53, 6, "#B8A092"),
                (52, 49, 7, "#A58C90"),
                (58.5, 54, 6, "#8F93A6"),
                (64, 56.5, 8, "#C09A86"),
                (71.5, 55, 6, "#8E8494"),
                (77, 57, 9, "#B29088"),
                (85.5, 54.5, 7, "#8F93A6"),
                (92, 56, 10, "#B8A092"),
            )
        ):
            immeuble(x, y, l, mur, 40 + i)

    # 1.4 -- Palacio Salvo -----------------------------------------------------

    def salvo():
        x = 43.0

        def bloc(cx, demi, haut, bas):
            """Volume de pierre : face, ombre latérale et corniche."""
            remplir(
                poly(
                    [
                        (cx - demi, haut),
                        (cx + demi, haut),
                        (cx + demi, bas),
                        (cx - demi, bas),
                    ]
                ),
                degrade(
                    cx - demi,
                    0,
                    cx + demi,
                    0,
                    (0.0, "#FFE3AE"),
                    (0.3, "#E4B989"),
                    (0.72, "#BC8E76"),
                    (1.0, "#76586A"),
                ),
            )
            remplir(
                poly(
                    [
                        (cx - demi - 0.55, haut - 0.55),
                        (cx + demi + 0.55, haut - 0.55),
                        (cx + demi + 0.25, haut + 0.35),
                        (cx - demi - 0.25, haut + 0.35),
                    ]
                ),
                "#FFEBC4",
            )
            ligne(
                cx - demi,
                haut + 0.75,
                cx + demi,
                haut + 0.75,
                rgba("#4A2F44", 160),
                0.4,
            )

        def fenetres(cx, demi, haut, bas, colonnes, graine):
            alea = random.Random(graine)
            pas = 2 * demi / colonnes
            for i in range(colonnes):
                xx = cx - demi + pas * (i + 0.5)
                if not detail:
                    ligne(xx, haut + 1, xx, bas - 1, rgba("#4A3550", 170), pas * 0.35)
                    continue
                # Pilastre clair entre les travées.
                ligne(
                    xx - pas / 2,
                    haut + 0.8,
                    xx - pas / 2,
                    bas,
                    rgba("#FFE8BE", 130),
                    0.18,
                )
                yy = haut + 1.3
                while yy < bas - 1.2:
                    l = pas * 0.46
                    baie = QPainterPath()
                    baie.addRoundedRect(
                        QRectF(xx - l / 2, yy, l, 1.25), l / 2.5, l / 2.5
                    )
                    remplir(baie, "#FFD079" if alea.random() < 0.14 else "#41304A")
                    ligne(
                        xx - l / 2 - 0.1,
                        yy + 1.45,
                        xx + l / 2 + 0.1,
                        yy + 1.45,
                        "#F6D2A0",
                        0.2,
                    )
                    yy += 2.15

        def coupole(cx, base, demi, haut):
            dome = forme(
                (cx - demi, base),
                (
                    cx - demi * 1.1,
                    base - haut * 0.55,
                    cx - demi * 0.35,
                    base - haut * 0.7,
                    cx,
                    base - haut,
                ),
                (
                    cx + demi * 0.35,
                    base - haut * 0.7,
                    cx + demi * 1.1,
                    base - haut * 0.55,
                    cx + demi,
                    base,
                ),
            )
            remplir(
                dome,
                degrade(
                    cx - demi,
                    0,
                    cx + demi,
                    0,
                    (0.0, "#F7C08A"),
                    (0.45, "#B9745E"),
                    (1.0, "#57374C"),
                ),
            )
            if detail:
                for k in (-0.55, 0.0, 0.55):
                    trait(
                        arc(
                            cx + demi * k,
                            base,
                            cx + demi * k * 0.9,
                            base - haut * 0.55,
                            cx,
                            base - haut,
                        ),
                        rgba("#4C2C3A", 150),
                        0.15,
                    )
            ligne(cx, base - haut, cx, base - haut - 1.4, "#59404E", 0.3)
            ovale(cx, base - haut - 1.4, 0.28, 0.28, "#FFD99A")

        # Corps principal et son socle à arcades.
        bloc(x, 11.5, 42, HORIZON)
        fenetres(x, 11.3, 42, 55.5, 11, 1)
        bloc(x, 12, 56, HORIZON)
        for i in range(8):
            xx = x - 10.5 + i * 3.0
            arche = QPainterPath(QPointF(xx - 0.95, HORIZON))
            arche.lineTo(xx - 0.95, 58.4)
            arche.arcTo(QRectF(xx - 0.95, 57.45, 1.9, 1.9), 180, -180)
            arche.lineTo(xx + 0.95, HORIZON)
            remplir(arche, "#FFC66E" if i % 3 == 1 else "#3A2840")

        # Tourelles d'angle.
        for s in (-1, 1):
            cx = x + s * 9.4
            bloc(cx, 2.1, 35, 42)
            fenetres(cx, 1.9, 35.3, 41.8, 2, 3 + s)
            bloc(cx, 1.55, 32.5, 35)
            coupole(cx, 32.2, 1.8, 4.3)
            coupole(x + s * 6.6, 41.6, 0.9, 2.6)

        # Tour centrale par étages en retrait.
        bloc(x, 6.2, 27, 42)
        fenetres(x, 6, 27.3, 41.6, 6, 5)
        for s in (-1, 1):
            bloc(x + s * 5.2, 1.0, 24.5, 27)
            coupole(x + s * 5.2, 24.3, 1.1, 2.8)
        bloc(x, 4.4, 20.5, 27)
        fenetres(x, 4.2, 20.8, 26.8, 5, 6)
        bloc(x, 3.3, 16.5, 20.5)
        fenetres(x, 3.1, 16.6, 20.6, 4, 7)
        bloc(x, 2.3, 14, 16.5)
        coupole(x, 13.6, 2.8, 6.4)
        ligne(x, 6, x, 2.5, "#3E3044", 0.3)
        for y in (3.4, 4.5):
            ligne(x - 0.6, y, x + 0.6, y, "#3E3044", 0.18)

    def paysage():
        ciel()
        cerro()
        ville()
        salvo()
        # Arbres de la rive.
        vegetation(
            crete(
                [(-2, 58.8), (16, 58), (34, 59.2), (54, 58.2), (76, 59), (102, 58)],
                0.7,
                51,
                6,
            ),
            HORIZON,
            "#24393A",
            52,
            0.75,
            500,
        )

    # 1.5 -- Río de la Plata ---------------------------------------------------

    def fleuve():
        eau = QPainterPath()
        eau.addRect(QRectF(0, HORIZON, 100, 40))
        remplir(eau, "#8A7468")
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        painter.translate(0, HORIZON)
        painter.scale(1, -0.72)
        painter.translate(0, -HORIZON)
        painter.setOpacity(painter.opacity() * 0.8)
        paysage()
        painter.restore()
        remplir(
            eau,
            degrade(
                0,
                HORIZON,
                0,
                83,
                (0.0, rgba("#D59A78", 40)),
                (0.5, rgba("#7D7480", 95)),
                (1.0, rgba("#22486A", 210)),
            ),
        )
        alea = random.Random(81)
        for _ in range(nombre(850)):
            prof = alea.random() ** 1.3
            y = HORIZON + 0.4 + prof * 22
            x = alea.uniform(-5, 105)
            l = 0.6 + prof * 4.5 * alea.uniform(0.4, 1.2)
            trait(
                arc(x - l / 2, y, x, y - 0.25 * prof, x + l / 2, y),
                rgba(
                    alea.choice(
                        ("#F6C894", "#FFE6C0", "#5C5F74", "#2B4F70", "#B4826E")
                    ),
                    alea.randint(55, 160),
                ),
                0.1 + prof * 0.32,
            )
        for _ in range(nombre(230)):
            prof = alea.random()
            y = HORIZON + 0.6 + prof * 20
            x = 12 + alea.gauss(0, 1.2 + prof * 3)
            l = alea.uniform(0.3, 0.9 + prof * 2)
            ligne(
                x - l,
                y,
                x + l,
                y,
                rgba(alea.choice(("#FFD583", "#FFF0C4", "#FFB865")), 230 - 120 * prof),
                0.14 + prof * 0.25,
            )
        ligne(0, HORIZON + 0.15, 100, HORIZON + 0.15, rgba("#FFDDAE", 130), 0.22)

    # 1.6 -- Parapet de granit -------------------------------------------------

    def parapet():
        face = poly([(-1, 84), (101, 84), (101, 101), (-1, 101)])
        dessus = poly([(-1, 80.5), (101, 80.5), (101, 85), (-1, 85)])
        remplir(face, degrade(0, 84, 0, 101, (0.0, "#8A665F"), (1.0, "#3A2A36")))
        remplir(dessus, degrade(0, 80.5, 0, 85, (0.0, "#F5D2A6"), (1.0, "#C59A82")))
        alea = random.Random(91)
        for _ in range(nombre(2200)):
            x, y = alea.uniform(0, 100), alea.uniform(80.7, 100)
            ovale(
                x,
                y,
                alea.uniform(0.08, 0.32),
                alea.uniform(0.07, 0.22),
                rgba(
                    alea.choice(("#FFE9C8", "#4A303A", "#A87866", "#2E2230")),
                    alea.randint(70, 170),
                ),
            )
        ligne(-1, 80.6, 101, 80.6, "#FFEBC4", 0.45)
        ligne(-1, 85.3, 101, 85.3, rgba("#2A1824", 190), 0.65)
        for x, y1, y2 in (
            (31, 80.8, 85),
            (83, 80.8, 85),
            (13, 85.5, 93),
            (50, 85.5, 93),
            (88, 85.5, 93),
            (31, 93.4, 101),
            (72, 93.4, 101),
        ):
            ligne(x, y1, x - 0.3, y2, rgba("#33202C", 170), 0.35)
        ligne(-1, 93.2, 101, 93.2, rgba("#33202C", 170), 0.45)

    # 1.7 -- Thermos, mate et bombilla -----------------------------------------

    def thermos():
        lueur(89, 89.3, 12, 2.2, "#1C0E18", 210)
        anse = forme(
            (91, 52.5),
            (101, 50, 101.5, 70, 93, 71.5),
            (98, 68, 98, 54, 91, 55.5),
            (91, 54.5, 91, 53.5, 91, 52.5),
        )
        remplir(anse, degrade(91, 0, 101, 0, (0.0, "#39434E"), (1.0, "#0E131A")))
        corps_ = QPainterPath()
        corps_.addRoundedRect(QRectF(80.5, 47.5, 13, 41.5), 2.6, 2.6)
        acier = degrade(
            80.5,
            0,
            93.5,
            0,
            (0.0, "#8A6E60"),
            (0.13, "#F9E4C4"),
            (0.24, "#8E9AA2"),
            (0.5, "#DCE4E4"),
            (0.68, "#7D8C98"),
            (0.9, "#46566A"),
            (1.0, "#8FA0AE"),
        )
        remplir(corps_, acier)
        painter.save()
        painter.setClipPath(corps_, Qt.ClipOperation.IntersectClip)
        alea = random.Random(95)
        for _ in range(nombre(420)):
            y = alea.uniform(48, 89)
            x = alea.uniform(80, 93)
            ligne(
                x,
                y,
                x + alea.uniform(1, 5),
                y,
                rgba(alea.choice(("#FFFFFF", "#38485A")), alea.randint(20, 75)),
                0.09,
            )
        painter.restore()
        for y in (53, 81.5):
            bague = poly([(80.4, y), (93.6, y), (93.6, y + 2), (80.4, y + 2)])
            remplir(
                bague,
                degrade(
                    80.5,
                    0,
                    93.5,
                    0,
                    (0.0, "#39434E"),
                    (0.2, "#77848E"),
                    (1.0, "#10161E"),
                ),
            )
            ligne(80.5, y, 93.5, y, rgba("#FFFFFF", 150), 0.18)
        col = degrade(
            82, 0, 92, 0, (0.0, "#4A545E"), (0.25, "#2C343E"), (1.0, "#0C1016")
        )
        bouchon = QPainterPath()
        bouchon.addRoundedRect(QRectF(82.5, 42.5, 9, 5.5), 1.2, 1.2)
        remplir(bouchon, col)
        remplir(poly([(83, 43.2), (78.8, 41.6), (83, 46.4)]), col)
        for i in range(8):
            ligne(83.6 + i, 43.4, 83.6 + i, 47.2, rgba("#8A96A0", 110), 0.2)

    def mate():
        lueur(70, 92, 21, 3.2, "#1C0E18", 225)
        corps_ = forme(
            (57, 66),
            (50.5, 74, 52, 91, 66.5, 92),
            (82, 93.5, 88, 77, 79, 66),
            (72, 68.5, 64, 68.5, 57, 66),
        )
        remplir(
            corps_,
            degrade(
                52,
                0,
                85,
                0,
                (0.0, "#D58A4E"),
                (0.28, "#A75C33"),
                (0.68, "#66301F"),
                (1.0, "#2E1418"),
            ),
        )
        painter.save()
        painter.setClipPath(corps_, Qt.ClipOperation.IntersectClip)
        alea = random.Random(96)
        # Grain du cuir.
        for _ in range(nombre(1100)):
            x, y = alea.uniform(51, 85), alea.uniform(65, 93)
            ovale(
                x,
                y,
                alea.uniform(0.1, 0.34),
                alea.uniform(0.08, 0.2),
                rgba(
                    alea.choice(("#2A0F0C", "#F0AE74", "#5A2416")),
                    alea.randint(45, 125),
                ),
            )
        # Bande ciselée et surpiqûres.
        bande = arc(52, 77, 68, 83.5, 86, 77)
        trait(bande, "#3A1A14", 3.6)
        for decalage in (-1.35, 1.35):
            for i in range(32):
                p = bande.pointAtPercent((i + 0.5) / 32)
                ligne(
                    p.x() - 0.28,
                    p.y() + decalage - 0.18,
                    p.x() + 0.28,
                    p.y() + decalage + 0.18,
                    "#F4CE96",
                    0.22,
                )
        for i in range(1, 11):
            p = bande.pointAtPercent(i / 11)
            remplir(
                poly(
                    [
                        (p.x(), p.y() - 0.8),
                        (p.x() + 0.75, p.y()),
                        (p.x(), p.y() + 0.8),
                        (p.x() - 0.75, p.y()),
                    ]
                ),
                "#C88A56",
            )
        lueur(58.5, 74, 2.6, 7.5, "#FFE0B0", 120)
        lueur(83, 80, 2.2, 10, "#8FA8C8", 85)
        painter.restore()

        # Virole d'argent ciselé.
        virole = forme(
            (55.5, 63),
            (55.3, 65, 55.8, 67, 57, 68),
            (64, 70.6, 72, 70.6, 79.5, 68),
            (80.6, 67, 80.9, 65, 80.6, 63),
            (72, 66.5, 64, 66.5, 55.5, 63),
        )
        argent = degrade(
            55.5,
            0,
            80.6,
            0,
            (0.0, "#C9A88A"),
            (0.14, "#FFF8E8"),
            (0.3, "#8D9AA2"),
            (0.55, "#EEF2F0"),
            (0.78, "#6E7C8A"),
            (1.0, "#B4C0C8"),
        )
        remplir(virole, argent)
        if detail:
            guirlande = arc(56.3, 65.6, 68, 70.8, 80, 65.6)
            for i in range(19):
                p = guirlande.pointAtPercent((i + 0.5) / 19)
                trait(
                    arc(p.x() - 0.6, p.y(), p.x(), p.y() + 1.2, p.x() + 0.6, p.y()),
                    rgba("#3E4A56", 190),
                    0.18,
                )
                ovale(p.x(), p.y() - 0.45, 0.17, 0.17, "#4A5662")
        ovale(68.05, 63, 12.6, 3, argent)
        ovale(68.05, 63.2, 11.1, 2.25, "#2C1C14")

        # Yerba en « montagne », brin par brin.
        mont = forme(
            (57, 63.4),
            (57.5, 59, 61.5, 55.6, 65.5, 56.6),
            (68.5, 58, 70, 61.8, 73, 63.6),
            (68, 65.8, 61, 65.8, 57, 63.4),
        )
        remplir(
            mont,
            degrade(
                58, 56, 72, 65, (0.0, "#B4BA5A"), (0.6, "#6C7E34"), (1.0, "#384A20")
            ),
        )
        for _ in range(nombre(520)):
            x, y = alea.uniform(57.5, 72.5), alea.uniform(56, 65.3)
            if mont.contains(QPointF(x, y)):
                dx, dy = alea.uniform(-0.45, 0.45), alea.uniform(-0.3, 0.3)
                ligne(
                    x,
                    y,
                    x + dx,
                    y + dy,
                    rgba(
                        alea.choice(("#E2E390", "#98A845", "#33461C", "#B39A58")), 230
                    ),
                    0.2,
                )

        # Bombilla d'argent à bague dorée.
        tube = QPainterPath(QPointF(73.6, 63.8))
        tube.cubicTo(73.4, 56, 75.5, 49, 79, 45.2)
        for couleur, epaisseur in (
            ("#2E3A46", 1.75),
            ("#AEBBC2", 1.2),
            ("#FFF9EA", 0.35),
        ):
            trait(tube, couleur, epaisseur)
            ligne(79, 45.2, 82, 43.3, couleur, epaisseur * 1.35)
        for t in (0.34, 0.68):
            p = tube.pointAtPercent(t)
            ovale(p.x(), p.y(), 1.15, 0.8, "#D9A848")
            ovale(p.x() - 0.3, p.y() - 0.2, 0.4, 0.22, "#FFEBAE")

    # 1.8 -- Ceibo -------------------------------------------------------------

    def ceibo():
        def feuille(x, y, angle, l):
            painter.save()
            painter.translate(x, y)
            painter.rotate(angle)
            limbe = forme(
                (0, 0),
                (l * 0.2, -l * 0.42, l * 0.7, -l * 0.3, l, 0),
                (l * 0.7, l * 0.3, l * 0.2, l * 0.42, 0, 0),
            )
            remplir(
                limbe,
                degrade(
                    0,
                    -l * 0.3,
                    0,
                    l * 0.3,
                    (0.0, "#79974A"),
                    (0.5, "#43683A"),
                    (1.0, "#1D3B2C"),
                ),
            )
            ligne(0, 0, l * 0.92, 0, "#B8CC7A", 0.18)
            if detail:
                for i in range(2, 7):
                    for s in (-1, 1):
                        ligne(
                            l * i / 9,
                            0,
                            l * (i + 1.4) / 9,
                            s * l * 0.17,
                            rgba("#B8CC7A", 120),
                            0.1,
                        )
            painter.restore()

        def fleur(x, y, angle, e):
            """Étendard arqué, carène et étamines de la fleur de ceibo."""
            painter.save()
            painter.translate(x, y)
            painter.rotate(angle)
            painter.scale(e, e)
            trait(arc(0, 3.5, 0.3, 1.5, 0, 0), "#6E2A20", 0.55)
            etendard = forme(
                (0, 0.4),
                (-3.8, -1, -3.6, -7, 0.8, -9.2),
                (3.6, -9, 4.8, -6.5, 3.8, -4.5),
                (3.2, -2, 1.8, 0, 0, 0.4),
            )
            remplir(
                etendard,
                degrade(
                    -3, -8, 3, 0, (0.0, "#FF7A55"), (0.45, "#D8243A"), (1.0, "#7C0E28")
                ),
            )
            for k in (-1.6, -0.3, 1.0):
                trait(
                    arc(0.1, -0.2, k, -4, k * 1.2 + 0.7, -7.8),
                    rgba("#FFB09A", 120),
                    0.14,
                )
            carene = forme(
                (0, 0), (1.2, -1.8, 3.8, -2.4, 5.8, -0.8), (4, 0.9, 1.8, 1.1, 0, 0)
            )
            remplir(carene, degrade(0, -2, 5.8, 0, (0.0, "#8E1028"), (1.0, "#E0404A")))
            trait(arc(0.6, -0.8, 2.8, -4.2, 4.8, -4.6), "#C9303C", 0.28)
            ovale(4.9, -4.6, 0.34, 0.24, "#FFD060")
            painter.restore()

        branche = QPainterPath(QPointF(-3, 97))
        branche.cubicTo(8, 95, 17, 90, 28, 76)
        trait(branche, "#3B2620", 1.5)
        trait(branche, rgba("#C08A5C", 150), 0.35)
        alea = random.Random(97)
        for t, angle in (
            (0.12, -100),
            (0.2, 25),
            (0.36, -125),
            (0.47, 35),
            (0.62, -150),
            (0.7, 30),
            (0.82, -130),
        ):
            p = branche.pointAtPercent(t)
            for ecart, taille_ in ((-34, 6.2), (0, 7.8), (34, 6.0)):
                feuille(p.x(), p.y(), angle + ecart, taille_ * alea.uniform(0.85, 1.1))
        for x, y, angle, e in (
            (8, 91.5, -32, 1.0),
            (15, 87.5, 28, 0.9),
            (20.5, 83.5, -28, 1.05),
            (25, 79.5, 40, 0.82),
            (27.5, 76, 5, 0.78),
            (13.5, 92, 70, 0.72),
            (3, 87, -48, 0.82),
        ):
            fleur(x, y, angle, e)
        for x, y in ((28.5, 72.5), (30.5, 74), (29.8, 70.5)):
            ligne(28, 76, x, y, "#6E2A20", 0.3)
            ovale(x, y, 0.6, 1.0, "#B81E34")

    # 1.9 -- Drapeau de l'Uruguay, sans mât ------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        painter.save()
        painter.translate(5, 5)
        cadre = QPainterPath()
        cadre.addRoundedRect(QRectF(0, 0, l, h), 0.7, 0.7)
        for d, a in ((1.0, 30), (0.6, 45), (0.3, 60)):
            ombre = QPainterPath()
            ombre.addRoundedRect(QRectF(d * 0.6, d, l, h), 1.0, 1.0)
            remplir(ombre, rgba("#000000", a))
        painter.setClipPath(cadre, Qt.ClipOperation.IntersectClip)

        painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
        bande = h / 9
        for i in (1, 3, 5, 7):
            painter.fillRect(QRectF(0, i * bande, l, bande), QColor("#0038A8"))
        cote = bande * 5
        painter.fillRect(QRectF(0, 0, cote, cote), QColor("#FFFFFF"))

        # Soleil de Mai : huit rayons droits, huit ondulés, et un visage.
        c, r = cote / 2, cote * 0.45
        for i in range(16):
            painter.save()
            painter.translate(c, c)
            painter.rotate(i * 22.5)
            if i % 2 == 0:
                rayon_ = poly([(-0.4, -r * 0.42), (0, -r), (0.4, -r * 0.42)])
            else:
                rayon_ = forme(
                    (-0.22, -r * 0.42),
                    (0.55, -r * 0.6, -0.7, -r * 0.75, 0, -r * 0.95),
                    (-0.15, -r * 0.75, 1.0, -r * 0.6, 0.25, -r * 0.42),
                )
            remplir(rayon_, "#FCD116")
            trait(rayon_, "#7B3F00", 0.09)
            painter.restore()
        ovale(c, c, r * 0.47, r * 0.47, "#7B3F00")
        ovale(c, c, r * 0.43, r * 0.43, "#FCD116")
        if detail:
            for s in (-1, 1):
                ovale(c + s * 0.42, c - 0.22, 0.17, 0.11, "#5A2C00")
                trait(
                    arc(
                        c + s * 0.18,
                        c - 0.5,
                        c + s * 0.45,
                        c - 0.72,
                        c + s * 0.75,
                        c - 0.45,
                    ),
                    "#7B3F00",
                    0.09,
                )
            ligne(c, c - 0.2, c, c + 0.22, "#7B3F00", 0.09)
            trait(
                arc(c - 0.4, c + 0.52, c, c + 0.78, c + 0.4, c + 0.52), "#7B3F00", 0.13
            )

        plis = degrade(
            0,
            0,
            l,
            2,
            (0.0, rgba("#000000", 0)),
            (0.3, rgba("#FFFFFF", 30)),
            (0.52, rgba("#000000", 30)),
            (0.75, rgba("#FFFFFF", 25)),
            (1.0, rgba("#000000", 45)),
        )
        painter.fillRect(QRectF(0, 0, l, h), QBrush(plis))
        painter.restore()

    # 1.10 -- Composition générale ---------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        paysage()
        fleuve()
        parapet()
        thermos()
        mate()
        ceibo()
        drapeau()
    finally:
        painter.restore()
