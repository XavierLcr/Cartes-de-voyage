################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Icones                                                     #
# 4.3.15 – Script de création d'un icône de parchemin                          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
)

# 1 -- Classe de création de l'icône -------------------------------------------


def _dessiner_icone_parchemin(
    painter: QPainter, centre: QPointF, taille: float
) -> None:
    """Parchemin ancien avec une plume d'oie élégante et détaillée."""

    # Palette du parchemin
    OMBRE = QColor("#C9B383")
    CREME = QColor("#E8D9B5")
    CREME_CLAIR = QColor("#F1E4C4")
    ENCRE = QColor("#8A7658")

    # Palette de la plume
    PLUME_FONCEE = QColor("#493525")
    PLUME_MEDIANE = QColor("#79563A")
    PLUME_CLAIRE = QColor("#A9845C")
    NERVURE = QColor("#3A291E")

    painter.save()

    try:
        cx, cy = centre.x(), centre.y()
        largeur = taille * 0.5
        hauteur_corps = taille * 0.62

        rx_roul = largeur / 2
        ry_roul_ombre = taille * 0.065
        ry_roul_face = taille * 0.045

        x_gauche = cx - largeur / 2
        y_haut = cy - hauteur_corps / 2
        y_bas = cy + hauteur_corps / 2

        # ------------------------------------------------------------------
        # 1. Parchemin
        # ------------------------------------------------------------------

        painter.setPen(Qt.PenStyle.NoPen)

        painter.setBrush(QBrush(OMBRE))
        painter.drawEllipse(QPointF(cx, y_haut), rx_roul, ry_roul_ombre)
        painter.drawEllipse(QPointF(cx, y_bas), rx_roul, ry_roul_ombre)

        painter.setBrush(QBrush(CREME))
        painter.drawRect(QRectF(x_gauche, y_haut, largeur, hauteur_corps))

        painter.setBrush(QBrush(CREME_CLAIR))
        painter.drawEllipse(QPointF(cx, y_haut), rx_roul * 0.94, ry_roul_face)
        painter.drawEllipse(QPointF(cx, y_bas), rx_roul * 0.94, ry_roul_face)

        # ------------------------------------------------------------------
        # 2. Écriture sur le parchemin
        # ------------------------------------------------------------------

        lignes_largeur = [0.72, 0.82, 0.58, 0.68]

        y0 = y_haut + hauteur_corps * 0.30
        espace_ligne = hauteur_corps * 0.15

        pen_ligne = QPen(ENCRE)
        pen_ligne.setWidthF(taille * 0.014)
        pen_ligne.setCapStyle(Qt.PenCapStyle.RoundCap)

        painter.setPen(pen_ligne)
        painter.setOpacity(0.75)

        for i, frac in enumerate(lignes_largeur):
            yl = y0 + i * espace_ligne
            lw = largeur * 0.72 * frac
            xl = cx - lw / 2

            painter.drawLine(QPointF(xl, yl), QPointF(xl + lw, yl))

        painter.setOpacity(1.0)

        # ------------------------------------------------------------------
        # 3. Plume d'oie
        # ------------------------------------------------------------------

        nib = QPointF(x_gauche + largeur * 0.22, y_bas - hauteur_corps * 0.14)

        angle_deg = 40.0
        longueur = taille * 0.43
        largeur_plume = taille * 0.1

        painter.save()

        try:
            painter.translate(nib)
            painter.rotate(angle_deg)

            L = longueur
            W = largeur_plume

            # --------------------------------------------------------------
            # 3.1 Silhouette de la plume
            # --------------------------------------------------------------

            pointe = QPointF(0, -L)

            contour = QPainterPath(pointe)

            # Bord gauche : forme naturellement bombée
            contour.cubicTo(
                QPointF(-W * 0.12, -L * 0.78),
                QPointF(-W * 0.95, -L * 0.60),
                QPointF(-W * 0.95, -L * 0.40),
            )

            contour.cubicTo(
                QPointF(-W * 0.95, -L * 0.25),
                QPointF(-W * 0.42, -L * 0.17),
                QPointF(0, -L * 0.16),
            )

            # Bord droit
            contour.cubicTo(
                QPointF(W * 0.42, -L * 0.17),
                QPointF(W * 0.95, -L * 0.25),
                QPointF(W * 0.95, -L * 0.40),
            )

            contour.cubicTo(
                QPointF(W * 0.95, -L * 0.60), QPointF(W * 0.12, -L * 0.78), pointe
            )

            contour.closeSubpath()

            # Dégradé subtil : côté clair et côté ombragé
            degrade = QLinearGradient(-W, -L * 0.5, W, -L * 0.5)
            degrade.setColorAt(0.0, PLUME_FONCEE)
            degrade.setColorAt(0.35, PLUME_MEDIANE)
            degrade.setColorAt(0.72, PLUME_CLAIRE)
            degrade.setColorAt(1.0, PLUME_MEDIANE)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(degrade))
            painter.drawPath(contour)

            # --------------------------------------------------------------
            # 3.2 Barbes de la plume
            # --------------------------------------------------------------

            pen_barbes = QPen(QColor("#C4A17A"))
            pen_barbes.setWidthF(max(taille * 0.004, 0.5))
            pen_barbes.setCapStyle(Qt.PenCapStyle.RoundCap)

            painter.setPen(pen_barbes)
            painter.setBrush(Qt.BrushStyle.NoBrush)

            # Barbes de chaque côté de la nervure
            for t in (0.13, 0.23, 0.33, 0.43, 0.53, 0.63, 0.73, 0.83, 0.91):
                y = -L * (0.18 + 0.78 * t)

                # Largeur variable selon la position sur la plume
                largeur_locale = W * math.sin(math.pi * t) ** 0.85

                for cote in (-1, 1):
                    debut = QPointF(0, y)

                    fin = QPointF(cote * largeur_locale * 0.88, y + L * 0.075)

                    barbe = QPainterPath(debut)

                    barbe.cubicTo(
                        QPointF(cote * largeur_locale * 0.35, y + L * 0.015),
                        QPointF(cote * largeur_locale * 0.70, y + L * 0.055),
                        fin,
                    )

                    painter.drawPath(barbe)

            # --------------------------------------------------------------
            # 3.3 Nervure centrale
            # --------------------------------------------------------------

            pen_nervure = QPen(NERVURE)
            pen_nervure.setWidthF(taille * 0.012)
            pen_nervure.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen_nervure.setJoinStyle(Qt.PenJoinStyle.RoundJoin)

            painter.setPen(pen_nervure)

            nervure = QPainterPath(QPointF(0, -L * 0.98))
            nervure.cubicTo(
                QPointF(-W * 0.02, -L * 0.68),
                QPointF(W * 0.015, -L * 0.35),
                QPointF(0, -L * 0.12),
            )

            painter.drawPath(nervure)

            # --------------------------------------------------------------
            # 3.4 Hampe et pointe d'écriture
            # --------------------------------------------------------------

            pen_hampe = QPen(PLUME_FONCEE)
            pen_hampe.setWidthF(taille * 0.018)
            pen_hampe.setCapStyle(Qt.PenCapStyle.RoundCap)

            painter.setPen(pen_hampe)

            painter.drawLine(QPointF(0, -L * 0.12), QPointF(0, L * 0.12))

        finally:
            painter.restore()

        # ------------------------------------------------------------------
        # 4. Pointe d'encre sur le parchemin
        # ------------------------------------------------------------------

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(ENCRE))

        painter.drawEllipse(nib, taille * 0.015, taille * 0.015)

    finally:
        painter.restore()
