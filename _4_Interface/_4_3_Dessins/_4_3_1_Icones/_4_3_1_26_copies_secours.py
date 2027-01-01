################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.26 – Icône des copies de secours                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPen


# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_copies_secours(
    painter: QPainter, centre: QPointF, taille: float
) -> None:
    """Icône "copies de secours" : trois feuilles en éventail et une horloge,
    pour des versions gardées au fil du temps."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)

    largeur, hauteur = taille * 0.46, taille * 0.60
    arrondi = taille * 0.06

    # -- Feuilles, de la plus ancienne à la plus récente ---------------------------
    for angle, clair, fonce in (
        (-17, "#A9C9F2", "#7FA9E0"),
        (-4, "#B9B3F5", "#8F88E6"),
        (9, "#FFFFFF", "#E4E8FA"),
    ):
        painter.save()
        painter.translate(-taille * 0.05, taille * 0.34)
        painter.rotate(angle)
        feuille = QRectF(-largeur / 2, -hauteur - taille * 0.06, largeur, hauteur)
        degrade = QLinearGradient(feuille.topLeft(), feuille.bottomRight())
        degrade.setColorAt(0.0, QColor(clair))
        degrade.setColorAt(1.0, QColor(fonce))
        painter.setPen(QPen(QColor("#6A66C2"), taille * 0.022))
        painter.setBrush(degrade)
        painter.drawRoundedRect(feuille, arrondi, arrondi)

        # Lignes de texte de la feuille du dessus
        if angle == 9:
            trait = QPen(QColor("#A9A4EE"), taille * 0.045)
            trait.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(trait)
            for part_y, part_x in ((0.24, 0.80), (0.44, 0.62)):
                y = feuille.top() + hauteur * part_y
                painter.drawLine(
                    QPointF(feuille.left() + largeur * 0.2, y),
                    QPointF(feuille.left() + largeur * part_x, y),
                )
        painter.restore()

    # -- Horloge -------------------------------------------------------------------
    cadran = QPointF(taille * 0.23, taille * 0.23)
    rayon = taille * 0.205
    painter.setPen(QPen(QColor("#FFFFFF"), taille * 0.035))
    painter.setBrush(QColor("#2FA9BC"))
    painter.drawEllipse(cadran, rayon, rayon)

    aiguille = QPen(QColor("#FFFFFF"), taille * 0.045)
    aiguille.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(aiguille)
    painter.drawLine(cadran, cadran + QPointF(0, -rayon * 0.58))
    painter.drawLine(cadran, cadran + QPointF(rayon * 0.45, rayon * 0.18))

    painter.restore()
