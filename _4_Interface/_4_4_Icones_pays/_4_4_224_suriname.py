################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.224 – Suriname                                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_suriname_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Cathédrale Saint-Pierre-et-Saint-Paul de Paramaribo (zone 100 x 100)."""

    # Palette inspirée de la façade restaurée : bois jaune, structure bleu-gris
    # et détails blancs. La vue est volontairement frontale pour conserver
    # la symétrie des deux tours et la lisibilité de la rosace.
    bleu = "#344F68"
    bleu_clair = "#58758A"
    bleu_sombre = "#172D40"
    jaune = "#E9BD55"
    jaune_clair = "#F6D77F"
    jaune_ombre = "#C9963F"
    blanc = "#F4F0E3"
    vitrail = "#DDE5E5"
    rouge = "#7A3435"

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

    def degrade_x(x1, x2, *couleurs):
        g = QLinearGradient(x1, 0, x2, 0)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def degrade_y(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QColor(couleur) if isinstance(couleur, str) else couleur
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(path, brosse)

    def trait(p1, p2, couleur, epaisseur):
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawLine(QPointF(*p1), QPointF(*p2))
        painter.setPen(Qt.PenStyle.NoPen)

    def disque(x, y, rx, ry, couleur, contour=None, epaisseur=0.25):
        painter.setBrush(QColor(couleur))
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(QPen(QColor(contour), epaisseur))
        painter.drawEllipse(QPointF(x, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

    def rectangle(x, y, w, h, couleur, contour=None, epaisseur=0.25):
        painter.setBrush(QColor(couleur))
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(QPen(QColor(contour), epaisseur))
        painter.drawRect(QRectF(x, y, w, h))
        painter.setPen(Qt.PenStyle.NoPen)

    def fenetre_en_arc(
        x0,
        x1,
        y_haut,
        y_bas,
        couleur_fond=bleu_sombre,
        couleur_cadre=bleu,
        treillis=True,
        barreaux=3,
    ):
        """Fenêtre cintrée, avec encadrement bleu et vitrage clair ou sombre."""
        largeur = x1 - x0
        marge = max(0.35, largeur * 0.09)
        rayon = (y_bas - y_haut) * 0.28
        y_depart_arc = y_haut + rayon

        cadre = QPainterPath()
        cadre.moveTo(x0 - marge, y_bas + 0.25)
        cadre.lineTo(x0 - marge, y_depart_arc)
        cadre.quadTo((x0 + x1) / 2, y_haut - marge, x1 + marge, y_depart_arc)
        cadre.lineTo(x1 + marge, y_bas + 0.25)
        cadre.closeSubpath()
        remplir(cadre, couleur_cadre)

        interieur = QPainterPath()
        interieur.moveTo(x0, y_bas)
        interieur.lineTo(x0, y_depart_arc)
        interieur.quadTo((x0 + x1) / 2, y_haut, x1, y_depart_arc)
        interieur.lineTo(x1, y_bas)
        interieur.closeSubpath()
        remplir(interieur, couleur_fond)

        painter.save()
        painter.setClipPath(interieur, Qt.ClipOperation.IntersectClip)
        if treillis:
            # Montants verticaux et traverses : vitrage stylisé, lisible à petite taille.
            for i in range(1, barreaux + 1):
                x = x0 + largeur * i / (barreaux + 1)
                trait((x, y_haut + 1), (x, y_bas), vitrail, 0.28)
            for j in (0.36, 0.66):
                y = y_haut + (y_bas - y_haut) * j
                trait((x0, y), (x1, y), vitrail, 0.28)
            trait(((x0 + x1) / 2, y_haut + 0.8), ((x0 + x1) / 2, y_bas), blanc, 0.35)
        else:
            # Abat-son du clocher : lames horizontales foncées.
            for j in range(4):
                y = y_haut + (y_bas - y_haut) * (0.3 + j * 0.16)
                trait((x0 + 0.2, y), (x1 - 0.2, y), bleu_clair, 0.42)
        painter.restore()

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(bleu_sombre), 0.32))
        painter.drawPath(interieur)
        painter.setPen(Qt.PenStyle.NoPen)

    def petite_arcade(x, y, largeur, hauteur, couleur=bleu_clair):
        """Petit arc décoratif sous une corniche."""
        path = QPainterPath(QPointF(x, y + hauteur))
        path.lineTo(x, y + hauteur * 0.48)
        path.quadTo(
            x + largeur / 2, y - hauteur * 0.22, x + largeur, y + hauteur * 0.48
        )
        path.lineTo(x + largeur, y + hauteur)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(couleur), 0.45))
        painter.drawPath(path)
        painter.setPen(Qt.PenStyle.NoPen)

    def croix(x, y, echelle=1.0):
        """Croix dorée au sommet d'une flèche."""
        trait((x, y + 1.9 * echelle), (x, y - 2.4 * echelle), "#C99B42", 0.65 * echelle)
        trait(
            (x - 1.15 * echelle, y - 1.1 * echelle),
            (x + 1.15 * echelle, y - 1.1 * echelle),
            "#C99B42",
            0.58 * echelle,
        )

    def fleche_tour(cx):
        """Flèche élancée et petits pinacles d'une tour néogothique."""
        # Base de la toiture et pinacles latéraux.
        remplir(
            poly(
                [
                    (cx - 7.6, 21.2),
                    (cx - 6.1, 17.8),
                    (cx - 4.8, 21.2),
                    (cx + 4.8, 21.2),
                    (cx + 6.1, 17.8),
                    (cx + 7.6, 21.2),
                ]
            ),
            bleu,
        )
        remplir(
            poly(
                [
                    (cx - 5.3, 19.2),
                    (cx - 3.4, 14.4),
                    (cx - 1.7, 19.2),
                ]
            ),
            bleu_clair,
        )
        remplir(
            poly(
                [
                    (cx + 1.7, 19.2),
                    (cx + 3.4, 14.4),
                    (cx + 5.3, 19.2),
                ]
            ),
            bleu_clair,
        )

        # Grande flèche centrale, avec arêtes sombres et face éclairée.
        remplir(
            poly(
                [
                    (cx - 4.2, 19.4),
                    (cx, 4.2),
                    (cx + 4.2, 19.4),
                    (cx + 2.6, 20.3),
                    (cx - 2.6, 20.3),
                ]
            ),
            degrade_x(cx - 4.2, cx + 4.2, "#9BAAB0", "#E1DED1", "#738994"),
        )
        trait((cx, 4.2), (cx, 19.7), "#F5F0E2", 0.38)
        trait((cx, 4.2), (cx + 2.7, 19.9), "#536A78", 0.36)
        croix(cx, 3.3, 0.85)

    def clocher(cx):
        """Tour carrée à trois registres, avec baies cintrées."""
        x0, x1 = cx - 8.2, cx + 8.2

        # Corps bleu, puis panneau de bois jaune légèrement ombré.
        remplir(poly([(x0, 20.2), (x1, 20.2), (x1, 87.6), (x0, 87.6)]), bleu)
        remplir(
            poly(
                [
                    (x0 + 1.25, 21.1),
                    (x1 - 1.25, 21.1),
                    (x1 - 1.25, 86.4),
                    (x0 + 1.25, 86.4),
                ]
            ),
            degrade_x(x0 + 1.25, x1 - 1.25, jaune_clair, jaune, jaune_ombre),
        )

        # Pilastres d'angle et lignes de séparation des étages.
        for x in (x0 + 0.8, x1 - 0.8):
            rectangle(x - 0.52, 21.1, 1.04, 65.3, bleu_clair)
        for y in (39.0, 55.8, 72.5, 85.7):
            rectangle(x0 + 0.1, y, 16.2, 0.9, bleu)
            rectangle(x0 + 0.9, y - 0.65, 14.6, 0.35, jaune_clair)

        # Planchage horizontal du bois.
        for y in range(24, 85, 3):
            trait((x0 + 1.5, y), (x1 - 1.5, y), QColor(126, 87, 42, 65), 0.18)

        # Registre supérieur : deux baies de clocher à abat-son.
        fenetre_en_arc(
            cx - 5.9,
            cx - 1.15,
            23.8,
            37.7,
            couleur_fond=bleu_sombre,
            couleur_cadre=bleu,
            treillis=False,
        )
        fenetre_en_arc(
            cx + 1.15,
            cx + 5.9,
            23.8,
            37.7,
            couleur_fond=bleu_sombre,
            couleur_cadre=bleu,
            treillis=False,
        )

        # Étage médian : deux ouvertures plus étroites.
        fenetre_en_arc(
            cx - 5.8,
            cx - 1.35,
            42.0,
            54.5,
            couleur_fond=bleu_sombre,
            couleur_cadre=bleu,
            treillis=False,
        )
        fenetre_en_arc(
            cx + 1.35,
            cx + 5.8,
            42.0,
            54.5,
            couleur_fond=bleu_sombre,
            couleur_cadre=bleu,
            treillis=False,
        )

        # Étage inférieur : hautes fenêtres à réseau clair.
        fenetre_en_arc(
            cx - 5.5,
            cx - 1.15,
            59.0,
            70.9,
            couleur_fond="#31495A",
            couleur_cadre=bleu,
            treillis=True,
            barreaux=2,
        )
        fenetre_en_arc(
            cx + 1.15,
            cx + 5.5,
            59.0,
            70.9,
            couleur_fond="#31495A",
            couleur_cadre=bleu,
            treillis=True,
            barreaux=2,
        )

        # Panneaux et ornements du soubassement.
        rectangle(cx - 5.6, 75.0, 11.2, 8.6, jaune_clair, contour=bleu, epaisseur=0.45)
        for x in (cx - 3.3, cx, cx + 3.3):
            trait((x, 75.8), (x, 82.8), jaune_ombre, 0.28)
        rectangle(x0 - 0.3, 86.2, 16.6, 1.8, bleu)
        rectangle(x0 - 0.3, 85.7, 16.6, 0.45, jaune_clair)

        fleche_tour(cx)

    def rosace(cx, cy, rayon):
        """Grande rosace circulaire à remplage blanc, au centre du pignon."""
        disque(cx, cy, rayon + 1.65, rayon + 1.65, bleu_sombre)
        disque(cx, cy, rayon + 1.05, rayon + 1.05, jaune_clair)
        disque(cx, cy, rayon + 0.55, rayon + 0.55, bleu)
        disque(cx, cy, rayon - 0.15, rayon - 0.15, "#E9E7D9")
        disque(cx, cy, rayon - 1.15, rayon - 1.15, "#D5E0DF")

        # Cercle intérieur et rayons de la verrière.
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(bleu), 0.48))
        painter.drawEllipse(QPointF(cx, cy), rayon - 1.2, rayon - 1.2)
        painter.setPen(Qt.PenStyle.NoPen)
        for i in range(12):
            angle = 2 * math.pi * i / 12
            x1 = cx + math.cos(angle) * 1.25
            y1 = cy + math.sin(angle) * 1.25
            x2 = cx + math.cos(angle) * (rayon - 1.35)
            y2 = cy + math.sin(angle) * (rayon - 1.35)
            trait((x1, y1), (x2, y2), blanc, 0.58)

            # Petits arcs périphériques qui évoquent le remplage gothique.
            a1 = angle - math.pi / 12
            a2 = angle + math.pi / 12
            p = QPainterPath(
                QPointF(
                    cx + math.cos(a1) * (rayon - 2.0),
                    cy + math.sin(a1) * (rayon - 2.0),
                )
            )
            p.quadTo(
                cx + math.cos(angle) * (rayon - 0.35),
                cy + math.sin(angle) * (rayon - 0.35),
                cx + math.cos(a2) * (rayon - 2.0),
                cy + math.sin(a2) * (rayon - 2.0),
            )
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(bleu_clair), 0.42))
            painter.drawPath(p)
            painter.setPen(Qt.PenStyle.NoPen)

        disque(cx, cy, 1.55, 1.55, blanc, contour=bleu, epaisseur=0.42)
        disque(cx, cy, 0.55, 0.55, jaune_ombre)

    def portail(cx, largeur, y_haut, y_bas, porte_couleur):
        """Portail à arc plein cintre, encadrement bleu et vantaux de bois."""
        x0, x1 = cx - largeur / 2, cx + largeur / 2
        rayon = (y_bas - y_haut) * 0.42
        ys = y_haut + rayon

        cadre = QPainterPath()
        cadre.moveTo(x0 - 0.85, y_bas)
        cadre.lineTo(x0 - 0.85, ys)
        cadre.quadTo(cx, y_haut - 1.0, x1 + 0.85, ys)
        cadre.lineTo(x1 + 0.85, y_bas)
        cadre.closeSubpath()
        remplir(cadre, bleu)

        ouverture = QPainterPath()
        ouverture.moveTo(x0, y_bas)
        ouverture.lineTo(x0, ys)
        ouverture.quadTo(cx, y_haut, x1, ys)
        ouverture.lineTo(x1, y_bas)
        ouverture.closeSubpath()
        remplir(ouverture, porte_couleur)

        # Vantaux, panneaux et poignée.
        trait((cx, ys + 0.25), (cx, y_bas), "#3A3030", 0.42)
        for cote in (-1, 1):
            xx = cx + cote * largeur * 0.25
            trait((xx, ys + 1.1), (xx, y_bas - 0.8), "#A45D52", 0.28)
        disque(cx - 0.65, (ys + y_bas) / 2 + 1, 0.22, 0.22, "#E0BD69")
        disque(cx + 0.65, (ys + y_bas) / 2 + 1, 0.22, 0.22, "#E0BD69")

        # Archivolte intérieure et seuil.
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(jaune_clair), 0.34))
        painter.drawPath(ouverture)
        painter.setPen(Qt.PenStyle.NoPen)
        rectangle(x0 - 1.35, y_bas, largeur + 2.7, 0.75, bleu_clair)

    painter.save()

    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel tropical et silhouettes urbaines -------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade_y(0, 100, "#86B9D2", "#C9DDE0", "#E9E5D8"),
        )

        # Nuages légers, volontairement discrets.
        for x, y, w in ((7, 13, 9), (79, 10, 11), (91, 25, 6)):
            disque(x, y, w * 0.55, 1.25, QColor(255, 255, 255, 105))
            disque(x + w * 0.45, y - 0.45, w * 0.42, 1.1, QColor(255, 255, 255, 90))

        # Quelques toitures basses pour situer la cathédrale dans Paramaribo.
        remplir(poly([(0, 62), (8, 57), (17, 61), (17, 83), (0, 83)]), "#E8E3D7")
        remplir(poly([(0, 59), (8, 55), (18, 60), (17, 63), (0, 62)]), "#A65E4B")
        rectangle(2, 65, 5, 12, "#B9C9C6")
        rectangle(10, 66, 4, 10, "#D3D7CF")
        remplir(poly([(83, 62), (91, 56), (100, 59), (100, 84), (83, 84)]), "#E6E0D2")
        remplir(poly([(81, 61), (91, 55), (100, 58), (100, 62), (83, 65)]), "#8E5749")
        rectangle(88, 67, 5, 11, "#B8C6C1")
        rectangle(96, 66, 3, 12, "#D2D1C6")

        # 1.2 -- Sol et place devant la cathédrale ------------------------------
        remplir(
            poly([(0, 87), (100, 87), (100, 100), (0, 100)]),
            degrade_y(87, 100, "#B9A99A", "#8F8075"),
        )
        # Pavage en perspective très douce.
        for y in (90, 94, 98):
            trait((0, y), (100, y), "#796F67", 0.28)
        for x in range(-10, 111, 10):
            trait((50 + (x - 50) * 0.72, 87), (x, 100), "#88796E", 0.24)
        # Ombre portée de la façade.
        remplir(
            poly([(17, 85.5), (83, 85.5), (96, 95), (5, 95)]), QColor(35, 49, 56, 55)
        )

        # 1.3 -- Corps principal et pignon central ------------------------------
        # Façade centrale : bois jaune, bordée de charpente bleu-gris.
        facade = poly(
            [
                (27.7, 34.0),
                (50, 20.0),
                (72.3, 34.0),
                (72.3, 87.0),
                (27.7, 87.0),
            ]
        )
        remplir(facade, bleu)
        facade_interieure = poly(
            [
                (29.0, 34.4),
                (50, 21.9),
                (71.0, 34.4),
                (71.0, 85.9),
                (29.0, 85.9),
            ]
        )
        remplir(facade_interieure, degrade_x(29, 71, jaune_clair, jaune, jaune_ombre))

        # Planches horizontales du pignon et du mur central.
        painter.save()
        painter.setClipPath(facade_interieure, Qt.ClipOperation.IntersectClip)
        for y in range(25, 86, 2):
            trait((27, y), (73, y), QColor(132, 91, 42, 65), 0.18)
        painter.restore()

        # Contour du pignon, bandeaux et corniche.
        trait((27.7, 34), (50, 20), bleu_sombre, 1.15)
        trait((50, 20), (72.3, 34), bleu_sombre, 1.15)
        trait((29, 34.2), (71, 34.2), bleu_clair, 0.8)
        trait((29, 35.1), (71, 35.1), jaune_clair, 0.35)
        rectangle(28.8, 84.9, 42.4, 1.65, bleu)
        rectangle(29.3, 84.45, 41.4, 0.5, jaune_clair)

        # Frises verticales sous les rampants du pignon.
        for i in range(13):
            x = 33.0 + i * 2.82
            y_bas = 33.0 - abs(x - 50) * 0.62
            trait((x, y_bas - 2.1), (x, y_bas), bleu, 0.62)
        trait((50, 20.8), (50, 23.0), bleu, 0.55)
        croix(50, 18.7, 0.55)

        # Trois baies étroites sous le sommet du pignon.
        fenetre_en_arc(
            44.0,
            46.4,
            27.1,
            33.0,
            couleur_fond=bleu_sombre,
            couleur_cadre=bleu,
            treillis=False,
        )
        fenetre_en_arc(
            48.8,
            51.2,
            26.0,
            33.0,
            couleur_fond=bleu_sombre,
            couleur_cadre=bleu,
            treillis=False,
        )
        fenetre_en_arc(
            53.6,
            56.0,
            27.1,
            33.0,
            couleur_fond=bleu_sombre,
            couleur_cadre=bleu,
            treillis=False,
        )

        # 1.4 -- Tours latérales et leurs flèches -------------------------------
        clocher(20.3)
        clocher(79.7)

        # 1.5 -- Rosace centrale et arcatures -----------------------------------
        rosace(50, 46.4, 7.9)

        # Bandeau inférieur de la rosace et frise de petits arcs.
        rectangle(30.0, 57.0, 40.0, 1.0, bleu)
        for i in range(8):
            petite_arcade(31.3 + i * 4.75, 58.2, 3.7, 3.0, bleu)
        rectangle(30.0, 61.0, 40.0, 0.75, bleu_clair)

        # Fenêtres latérales en hauteur, sous la rosace.
        fenetre_en_arc(
            31.5,
            36.3,
            64.0,
            81.0,
            couleur_fond="#31495A",
            couleur_cadre=bleu,
            treillis=True,
            barreaux=2,
        )
        fenetre_en_arc(
            63.7,
            68.5,
            64.0,
            81.0,
            couleur_fond="#31495A",
            couleur_cadre=bleu,
            treillis=True,
            barreaux=2,
        )

        # 1.6 -- Entrée à trois portails ----------------------------------------
        # Auvent triangulaire au-dessus de l'entrée centrale.
        remplir(poly([(38.7, 68.2), (50, 62.0), (61.3, 68.2)]), bleu)
        remplir(poly([(40.0, 67.8), (50, 62.8), (60.0, 67.8)]), jaune_clair)
        trait((40.0, 67.8), (50, 62.8), bleu_clair, 0.55)
        trait((50, 62.8), (60.0, 67.8), bleu_clair, 0.55)
        croix(50, 63.0, 0.42)

        # Trois arcs : le portail central est plus large que les deux autres.
        portail(50, 8.4, 69.0, 84.5, rouge)
        portail(41.8, 5.4, 70.7, 84.5, "#263B4B")
        portail(58.2, 5.4, 70.7, 84.5, "#263B4B")

        # Colonnettes bleues et chapiteaux stylisés entre les ouvertures.
        for x in (37.9, 45.7, 54.3, 62.1):
            rectangle(x - 0.62, 69.3, 1.24, 15.4, bleu_clair)
            rectangle(x - 0.94, 68.8, 1.88, 0.75, bleu)
            rectangle(x - 0.8, 84.3, 1.6, 0.55, bleu)
            disque(x, 69.0, 0.88, 0.35, jaune_clair)

        # Petites fenêtres / niches au-dessus des portails latéraux.
        for x in (40.5, 59.5):
            disque(x, 66.0, 1.2, 1.2, bleu, contour=jaune_clair, epaisseur=0.45)
            disque(x, 66.0, 0.5, 0.5, jaune_clair)

        # Escalier de pierre au pied de la cathédrale.
        remplir(
            poly([(27.0, 86.5), (73.0, 86.5), (76.0, 89.2), (24.0, 89.2)]), "#D7D1C4"
        )
        remplir(
            poly([(24.0, 89.2), (76.0, 89.2), (79.0, 91.0), (21.0, 91.0)]), "#BEB8AC"
        )
        trait((24.0, 89.2), (76.0, 89.2), "#F1EBDD", 0.4)
        trait((21.0, 91.0), (79.0, 91.0), "#8F877C", 0.35)

        # 1.7 -- Détails décoratifs et végétation de bord de cadre -------------
        # Quelques palmes discrètes encadrent la scène sans masquer les tours.
        trait((5.5, 82), (7.5, 48), "#6E654C", 0.75)
        for angle in (-78, -48, -18, 18, 48, 78):
            a = math.radians(angle - 90)
            x2 = 7.5 + 7.5 * math.cos(a)
            y2 = 48 + 5.8 * math.sin(a)
            trait((7.5, 48), (x2, y2), "#47724F", 0.65)
        trait((94.0, 82), (92.0, 51), "#6E654C", 0.72)
        for angle in (-75, -45, -15, 15, 45, 75):
            a = math.radians(angle - 90)
            x2 = 92.0 + 6.5 * math.cos(a)
            y2 = 51 + 5.2 * math.sin(a)
            trait((92.0, 51), (x2, y2), "#47724F", 0.62)

        # Quelques feuilles au pied des bâtiments.
        for x, y in ((4, 86), (9, 88), (91, 88), (96, 86)):
            disque(x, y, 1.8, 0.8, "#527A52")
            trait((x - 1.5, y + 0.2), (x + 1.5, y - 0.4), "#355C43", 0.28)

    finally:
        painter.restore()
