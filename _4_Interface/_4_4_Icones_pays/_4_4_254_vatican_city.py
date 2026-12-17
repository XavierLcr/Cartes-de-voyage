################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.254 – Vatican                                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_vatican_city_icon(painter: QPainter, centre: QPointF, taille: float):
    """Basilique et place Saint-Pierre en perspective (zone 100 x 100)."""

    def forme(depart, *segments):
        """Contour fermé : (x, y) = droite, (cx, cy, x, y) = courbe."""
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            if len(s) == 2:
                path.lineTo(*s)
            else:
                path.quadTo(*s)
        path.closeSubpath()
        return path

    def degrade(x1, y1, x2, y2, *couleurs):
        g = QLinearGradient(x1, y1, x2, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, brosse):
        painter.fillPath(path, brosse)

    def bloc(x, y, largeur, hauteur, couleur):
        painter.fillRect(QRectF(x, y, largeur, hauteur), QColor(couleur))

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        painter.setPen(Qt.PenStyle.NoPen)

    def disque(x, y, rx, ry, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(couleur))
        painter.drawEllipse(QPointF(x, y), rx, ry)

    def coupole(cx, base, demi_l, haut):
        """Coupole nervurée, éclairée par la gauche, avec lanternon et croix."""
        sommet = base - haut
        dome = forme(
            (cx - demi_l, base),
            (cx - demi_l, sommet + haut * 0.12, cx, sommet),
            (cx + demi_l, sommet + haut * 0.12, cx + demi_l, base),
        )
        remplir(
            dome,
            degrade(cx - demi_l, 0, cx + demi_l, 0, "#A9C0C9", "#7D98A8", "#4F6678"),
        )
        for k in (-0.68, -0.34, 0, 0.34, 0.68):
            nervure = QPainterPath(QPointF(cx + k * demi_l, base))
            nervure.quadTo(cx + k * demi_l, sommet + haut * 0.2, cx, sommet)
            painter.strokePath(nervure, QPen(QColor("#D9E0DC"), demi_l * 0.045))

        # Lanternon, boule et croix
        l = demi_l * 0.15
        bloc(cx - l, sommet - l * 1.5, l * 2, l * 1.8, "#EBDDBD")
        bloc(cx - l * 0.35, sommet - l * 1.2, l * 0.7, l * 1.2, "#6A5A4A")
        remplir(
            forme(
                (cx - l, sommet - l * 1.5),
                (cx, sommet - l * 3),
                (cx + l, sommet - l * 1.5),
            ),
            QColor("#6D8797"),
        )
        disque(cx, sommet - l * 3.2, l * 0.45, l * 0.45, "#E4B84F")
        ligne(cx, sommet - l * 3.4, cx, sommet - l * 5, "#8A6420", l * 0.28)
        ligne(
            cx - l * 0.6,
            sommet - l * 4.5,
            cx + l * 0.6,
            sommet - l * 4.5,
            "#8A6420",
            l * 0.28,
        )

    def colonnade(cote):
        """Une aile de la colonnade : cote = 1 (gauche) ou -1 (droite)."""

        def pied(t):
            # Courbe qui part de la façade et revient vers le spectateur
            u = 1 - t
            x = u * u * 27 + 2 * u * t * -3 + t * t * 7
            y = u * u * 63 + 2 * u * t * 65 + t * t * 82
            return (x if cote == 1 else 100 - x), y

        def hauteur(t):
            return 6 + 13 * t

        points = [i / 24 for i in range(25)]
        bas = [pied(t) for t in points]
        haut = [(x, y - hauteur(t)) for (x, y), t in zip(bas, points)]

        # Fond ombragé derrière les colonnes
        remplir(forme(bas[0], *bas[1:], *reversed(haut)), QColor("#8E745C"))

        # Colonnes : plus grandes et plus espacées quand elles sont proches
        for i in range(11):
            t = (i / 10) ** 0.85
            x, y = pied(t)
            h = hauteur(t)
            l = 0.8 + 1.7 * t
            bloc(x - l / 2, y - h, l, h, "#F3E3C0")
            bloc(x + cote * l * 0.1 - l * 0.18, y - h, l * 0.36, h, "#CDB38C")
            bloc(x - l * 0.75, y - 0.9, l * 1.5, 0.9, "#E2CCA2")

        # Entablement et statues
        corniche = [(x, y - 2 - 1.5 * t) for (x, y), t in zip(haut, points)]
        remplir(forme(haut[0], *haut[1:], *reversed(corniche)), QColor("#EAD6AC"))
        for i in range(0, 25, 3):
            x, y = corniche[i]
            t = points[i]
            ligne(x, y, x, y - 1 - 2.2 * t, "#C9AD82", 0.6 + 0.7 * t)

    painter.save()

    try:

        # Mise à l'échelle sur une zone de 100 x 100
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel de fin de journée
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 0, 0, 62, "#7FA6C9", "#E9C9A8", "#FBE3AE"),
        )

        # 1.2 -- Jardins et toits à l'horizon
        remplir(
            forme(
                (0, 52),
                (10, 44, 22, 52),
                (32, 48, 40, 55),
                (60, 55),
                (70, 47, 81, 52),
                (91, 43, 100, 51),
                (100, 66),
                (0, 66),
            ),
            QColor("#86907A"),
        )

        # 1.3 -- Petites coupoles latérales
        for x in (31, 69):
            bloc(x - 4, 40, 8, 8, "#DCC59C")
            coupole(x, 40.5, 4.6, 7)

        # 1.4 -- Tambour et grande coupole
        bloc(36, 31, 28, 17, "#EAD6AC")
        bloc(55, 31, 9, 17, "#CDB38C")
        for x in (38, 42.3, 46.6, 51.8, 56.1, 60.4):
            bloc(x, 34, 1.8, 10, "#7A6552")
            bloc(x - 0.9, 33, 0.8, 12, "#FBEFD0")
        bloc(34.5, 30, 31, 2.5, "#F6E8C6")
        bloc(34.5, 45, 31, 2.5, "#F6E8C6")
        coupole(50, 30.5, 15, 18)

        # 1.5 -- Façade de la basilique
        bloc(25, 46, 50, 18, "#E8D2A6")
        bloc(24, 45, 52, 2.2, "#F8EBCB")
        bloc(24, 50, 52, 1.2, "#C3A67C")
        for x in range(27, 74, 5):
            disque(x + 0.5, 44, 0.55, 1.4, "#B99D75")  # statues
            bloc(x, 47.8, 1.3, 1.8, "#85705A")  # fenêtres hautes

        # Avant-corps central avec fronton
        bloc(39, 47, 22, 17, "#F4E2BA")
        remplir(forme((38, 50.5), (50, 44), (62, 50.5)), QColor("#FBF0D4"))
        remplir(forme((42, 49.4), (50, 45.6), (58, 49.4)), QColor("#D9C094"))

        # Portes et colonnes
        for x in (29.5, 34.5, 42.5, 48.5, 54.5, 63, 68):
            largeur = 3 if 40 < x < 60 else 2.4
            remplir(
                forme(
                    (x, 64),
                    (x, 56),
                    (x + largeur / 2, 53.5, x + largeur, 56),
                    (x + largeur, 64),
                ),
                QColor("#6E5846"),
            )
        for x in (27, 32.5, 38, 40.5, 46, 52.5, 58.5, 60.8, 66, 71.8):
            bloc(x, 51, 1.3, 13, "#FFF4D8")
            bloc(x + 0.85, 51, 0.45, 13, "#C9AD82")

        # 1.6 -- Place : pavés et lignes de fuite
        painter.fillRect(
            QRectF(0, 63.5, 100, 36.5),
            degrade(0, 63, 0, 100, "#D9C29C", "#A98E73", "#75645A"),
        )
        bloc(23, 63.5, 54, 1.2, "#F1DFB8")  # parvis
        bloc(21, 64.7, 58, 1.0, "#B99F7B")
        for x in (-45, -10, 20, 80, 110, 145):
            ligne(50 + (x - 50) * 0.12, 66, x, 100, "#E6D3B0", 0.7)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for rx, ry in ((23, 7), (41, 14)):
            painter.setPen(QPen(QColor("#E6D3B0"), 0.7))
            painter.drawEllipse(QPointF(50, 83), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.7 -- Colonnade du Bernin
        colonnade(1)
        colonnade(-1)

        # 1.8 -- Fontaines
        for x in (27, 73):
            disque(x, 80.5, 5.5, 1.7, "#EBDCBB")
            disque(x, 80.2, 4.5, 1.2, "#8FB5BE")
            bloc(x - 0.6, 76.5, 1.2, 4, "#D5BE96")
            disque(x, 76.5, 2.4, 0.8, "#EBDCBB")
            for dx in (-2.4, 0, 2.4):
                jet = QPainterPath(QPointF(x, 76))
                jet.quadTo(x + dx * 0.5, 70, x + dx, 77)
                painter.strokePath(jet, QPen(QColor("#EEF7F5"), 0.6))

        # 1.9 -- Obélisque et son ombre portée
        remplir(forme((49, 90), (75, 99), (79, 97), (53, 89)), QColor(60, 45, 45, 80))
        remplir(forme((45, 92), (46.5, 86), (53.5, 86), (55, 92)), QColor("#D8C29B"))
        remplir(forme((47.3, 86), (48.6, 61), (50, 58), (50, 86)), QColor("#D9A574"))
        remplir(forme((50, 86), (50, 58), (51.4, 61), (52.7, 86)), QColor("#99694F"))
        ligne(50, 58, 50, 55, "#5C4327", 0.6)
        ligne(48.9, 56, 51.1, 56, "#5C4327", 0.6)

    finally:
        painter.restore()
