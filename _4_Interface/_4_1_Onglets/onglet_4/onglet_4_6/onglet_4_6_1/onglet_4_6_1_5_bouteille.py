################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_1                   #
# Onglet 4.6.1.5 – Bouteille de verre plantée dans le sable                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QTransform,
)

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    melanger,
    ruban,
    translucide,
)


# 1 -- Classe de la bouteille --------------------------------------------------


class BouteilleVerre:
    """
    Bouteille au long col, un peu penchée, comme échouée sur la plage.

    ``placer`` fixe sa taille et sa position. Ses parois sont ensuite connues
    à l'écran (``interieur``, ``goulot``) : le sable peut ainsi tomber droit et
    rester à plat, quelle que soit l'inclinaison du verre.

    Le verre se dessine en deux temps, derrière puis devant le sable.
    """

    # Largeur de la bouteille par rapport à sa hauteur
    PROPORTION = 0.60

    def __init__(self, angle_inclinaison: float = 10.0) -> None:

        self.angle_inclinaison = angle_inclinaison
        self.placer(QRectF(0, 0, 60, 100))

    # 1.1 -- Géométrie ---------------------------------------------------------

    def placer(self, rect: QRectF) -> None:
        """Place la bouteille, qui penche autour du milieu de son pied."""

        self.rect = QRectF(rect)

        self._rotation = QTransform()
        self._rotation.translate(rect.center().x(), rect.bottom())
        self._rotation.rotate(self.angle_inclinaison)
        self._rotation.translate(-rect.center().x(), -rect.bottom())

        # Milieu de l'ouverture et contour intérieur, à l'écran
        self.goulot = self._rotation.map(QPointF(rect.center().x(), rect.top()))
        self.interieur = self._rotation.map(self._contour(rect.width() * 0.042))

    def hauteur_epaules(self) -> float:
        """Ordonnée, à l'écran, du sable quand la bouteille est pleine."""

        rect = self.rect
        return self._rotation.map(
            QPointF(rect.center().x(), rect.top() + rect.height() * 0.335)
        ).y()

    def _contour(self, marge: float = 0.0) -> QPainterPath:
        """Contour du verre, rétréci de ``marge`` pour sa face intérieure."""

        x0, x1 = self.rect.left() + marge, self.rect.right() - marge
        haut, h = self.rect.top(), self.rect.height()
        bas = self.rect.bottom() - marge * 1.7
        cx = self.rect.center().x()
        col = self.rect.width() * 0.185 - marge
        rayon = self.rect.width() * 0.17
        ventre = self.rect.width() * 0.020

        chemin = QPainterPath(QPointF(cx - col, haut))
        # Col, un peu évasé vers l'épaule
        chemin.cubicTo(
            cx - col,
            haut + h * 0.12,
            cx - col * 0.96,
            haut + h * 0.17,
            cx - col * 1.06,
            haut + h * 0.235,
        )
        # Épaule arrondie
        chemin.cubicTo(
            cx - col * 1.25,
            haut + h * 0.335,
            x0,
            haut + h * 0.300,
            x0,
            haut + h * 0.470,
        )
        # Flanc à peine bombé, puis fond aux coins ronds
        chemin.quadTo(x0 - ventre, haut + h * 0.72, x0, bas - rayon)
        chemin.quadTo(x0, bas, x0 + rayon, bas)
        chemin.quadTo(cx, bas - marge * 1.2, x1 - rayon, bas)
        chemin.quadTo(x1, bas, x1, bas - rayon)
        chemin.quadTo(x1 + ventre, haut + h * 0.72, x1, haut + h * 0.470)
        chemin.cubicTo(
            x1,
            haut + h * 0.300,
            cx + col * 1.25,
            haut + h * 0.335,
            cx + col * 1.06,
            haut + h * 0.235,
        )
        chemin.cubicTo(
            cx + col * 0.96, haut + h * 0.17, cx + col, haut + h * 0.12, cx + col, haut
        )
        chemin.closeSubpath()

        return chemin

    # 1.2 -- Verre derrière le sable -------------------------------------------

    def dessiner_arriere(self, painter: QPainter, palette: dict) -> None:
        """Teinte le verre et dessine le bord arrière du goulot."""

        verre = palette["verre"]
        clair = melanger(verre, "#FFFFFF", 0.55)
        x0, x1 = self.rect.left(), self.rect.right()

        painter.save()
        painter.setTransform(self._rotation, True)

        teinte = QLinearGradient(x0, 0, x1, 0)
        teinte.setColorAt(0.0, translucide(verre, 120))
        teinte.setColorAt(0.22, translucide(clair, 62))
        teinte.setColorAt(0.60, translucide(clair, 48))
        teinte.setColorAt(1.0, translucide(verre, 135))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(teinte)
        painter.drawPath(self._contour())

        largeur = self.rect.width() * 0.44
        painter.setPen(crayon(translucide(melanger(verre, "#10303A", 0.45), 150), 0.9))
        painter.setBrush(translucide(verre, 70))
        painter.drawEllipse(
            QPointF(self.rect.center().x(), self.rect.top()),
            largeur / 2,
            largeur * 0.13,
        )
        painter.restore()

    # 1.3 -- Verre devant le sable ---------------------------------------------

    def dessiner_avant(self, painter: QPainter, palette: dict) -> None:
        """Dessine l'épaisseur du verre, ses reflets, le goulot et la ficelle."""

        verre = palette["verre"]
        sombre = melanger(verre, "#0C2A36", 0.55)
        eclat = 1.0 - 0.45 * palette["nuit"]
        rect = self.rect
        x0, cx, haut = rect.left(), rect.center().x(), rect.top()
        w, h = rect.width(), rect.height()

        painter.save()
        painter.setTransform(self._rotation, True)

        # Épaisseur de la paroi
        exterieur = self._contour()
        paroi = exterieur.subtracted(self._contour(w * 0.042))
        epaisseur = QLinearGradient(x0, 0, rect.right(), 0)
        epaisseur.setColorAt(0.0, translucide(sombre, 120))
        epaisseur.setColorAt(0.5, translucide(verre, 105))
        epaisseur.setColorAt(1.0, translucide(sombre, 150))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(epaisseur)
        painter.drawPath(paroi)

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(crayon(translucide(sombre, 205), max(1.0, w * 0.022)))
        painter.drawPath(exterieur)

        # Grand reflet courbe à gauche, plus fin à droite
        def reflet(points: list, largeur: float, alpha: int) -> None:
            n = len(points)
            largeurs = [
                largeur
                * w
                * (0.25 + 0.75 * min(1.0, 2.6 * min(i, n - 1 - i) / (n - 1)))
                for i in range(n)
            ]
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(255, 255, 255, round(alpha * eclat)))
            painter.drawPath(
                ruban([(x0 + w * x, haut + h * y) for x, y in points], largeurs)
            )

        reflet(
            [
                (0.235, 0.405),
                (0.135, 0.475),
                (0.115, 0.60),
                (0.115, 0.72),
                (0.125, 0.84),
            ],
            0.060,
            190,
        )
        reflet([(0.225, 0.50), (0.215, 0.60), (0.215, 0.69)], 0.026, 130)
        reflet([(0.865, 0.52), (0.885, 0.64), (0.885, 0.76), (0.865, 0.87)], 0.030, 120)
        reflet([(0.395, 0.075), (0.390, 0.135), (0.392, 0.205)], 0.040, 185)

        # Bague du goulot
        bague = QRectF(cx - w * 0.235, haut - h * 0.012, w * 0.47, h * 0.052)
        verre_bague = QLinearGradient(bague.left(), 0, bague.right(), 0)
        verre_bague.setColorAt(0.0, translucide(verre, 235))
        verre_bague.setColorAt(0.28, translucide(melanger(verre, "#FFFFFF", 0.70), 235))
        verre_bague.setColorAt(0.65, translucide(verre, 225))
        verre_bague.setColorAt(1.0, translucide(sombre, 225))
        painter.setPen(crayon(translucide(sombre, 215), max(0.9, w * 0.018)))
        painter.setBrush(verre_bague)
        painter.drawRoundedRect(bague, h * 0.024, h * 0.024)

        # Ficelle enroulée autour du col
        for i in range(3):
            y = haut + h * (0.168 + 0.020 * i)
            tour = QPainterPath(QPointF(cx - w * 0.190, y))
            tour.quadTo(cx, y + h * 0.024, cx + w * 0.190, y)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(crayon("#8A6233", h * 0.021))
            painter.drawPath(tour)
            painter.setPen(crayon("#DDBB82", h * 0.012))
            painter.drawPath(tour)
        noeud = self._rotation.map(QPointF(cx + w * 0.150, haut + h * 0.205))
        painter.restore()

        self._dessiner_etiquette(painter, noeud, palette)

    def _dessiner_etiquette(
        self, painter: QPainter, noeud: QPointF, palette: dict
    ) -> None:
        """Dessine l'étiquette de voyage, qui pend bien droite sous la ficelle."""

        h = self.rect.height()
        carton = melanger("#F6E3BE", palette["mer_bas"], 0.35 * palette["nuit"])
        contour = melanger("#8A6233", palette["mer_bas"], 0.35 * palette["nuit"])
        large, haut = h * 0.115, h * 0.165

        painter.save()
        painter.translate(noeud)
        painter.rotate(-7)
        painter.setPen(crayon(contour, h * 0.012))
        painter.drawLine(QPointF(0, 0), QPointF(0, h * 0.060))
        painter.translate(0, h * 0.048)

        # Coins du haut coupés, comme une étiquette de bagage
        forme = QPainterPath(QPointF(-large * 0.22, 0))
        forme.lineTo(large * 0.22, 0)
        forme.lineTo(large * 0.50, haut * 0.24)
        forme.lineTo(large * 0.50, haut)
        forme.lineTo(-large * 0.50, haut)
        forme.lineTo(-large * 0.50, haut * 0.24)
        forme.closeSubpath()
        painter.setBrush(carton)
        painter.drawPath(forme)
        painter.setBrush(contour)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(0, haut * 0.17), h * 0.009, h * 0.009)

        # Petit cœur
        r = large * 0.17
        coeur = QPainterPath(QPointF(0, haut * 0.80))
        coeur.cubicTo(-r * 2.6, haut * 0.50, -r * 0.9, haut * 0.30, 0, haut * 0.52)
        coeur.cubicTo(r * 0.9, haut * 0.30, r * 2.6, haut * 0.50, 0, haut * 0.80)
        painter.setBrush(QColor("#D8513F"))
        painter.drawPath(coeur)
        painter.restore()


# 2 -- Bouchon -----------------------------------------------------------------


def dessiner_bouchon(
    painter: QPainter, centre: QPointF, taille: float, angle: float = 0.0
) -> None:
    """Dessine le bouchon de liège, tombé dans le sable."""

    painter.save()
    painter.translate(centre)
    painter.rotate(angle)
    painter.scale(taille, taille)

    liege = QLinearGradient(0, -0.32, 0, 0.32)
    liege.setColorAt(0.0, QColor("#E9C896"))
    liege.setColorAt(0.5, QColor("#CFA068"))
    liege.setColorAt(1.0, QColor("#99693A"))
    painter.setPen(crayon("#6E4722", 0.055))
    painter.setBrush(liege)
    corps = QPainterPath(QPointF(-0.42, -0.27))
    corps.lineTo(0.42, -0.33)
    corps.quadTo(0.58, 0.0, 0.42, 0.33)
    corps.lineTo(-0.42, 0.27)
    corps.quadTo(-0.56, 0.0, -0.42, -0.27)
    painter.drawPath(corps)
    painter.setBrush(QColor("#E2BD88"))
    painter.drawEllipse(QPointF(0.42, 0.0), 0.12, 0.33)

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(110, 71, 34, 170))
    for x, y in (
        (-0.25, -0.08),
        (-0.05, 0.10),
        (0.12, -0.13),
        (-0.12, -0.19),
        (0.18, 0.15),
    ):
        painter.drawEllipse(QPointF(x, y), 0.045, 0.030)
    painter.restore()
