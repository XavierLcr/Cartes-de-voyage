################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_4                                #
# Onglet 4.4.7 – Temple grec                                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_09_brasero import (
    BraseroMarbre,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade,
    degrade_horizontal,
    degrade_vertical,
    dessiner_laurier,
    dessiner_tache,
    melanger,
    polygone,
)


# 1 -- Classe du temple grec ---------------------------------------------------


class TempleGrec:
    """
    Dessine un temple grec monumental, peint comme dans l'Antiquité.

    Tout le temple s'aligne sur les axes de ses colonnes :
        - un triglyphe au-dessus de chaque colonne et de chaque milieu de travée ;
        - la porte, l'escalier et la voie dallée dans la travée centrale ;
        - un brasero au milieu de chacune des travées voisines.

    Les couleurs viennent du thème de la scène. Seules les flammes bougent :
    elles sont dessinées à part, par `dessiner_flammes`.
    """

    # Répartition de la hauteur du temple
    PART_FRONTON = 0.225
    PART_ENTABLEMENT = 0.130
    PART_DEGRES = 0.115

    # Distance entre le bord du temple et l'axe de la première colonne
    MARGE_COLONNES = 0.085

    def __init__(
        self,
        proportion_largeur: float = 0.74,
        proportion_hauteur: float = 0.55,
        proportion_sol: float = 0.40,
        pied: float = 1 / 3,
        n_colonnes: int = 4,
    ):
        """pied : position du pied du temple dans la hauteur du sol."""

        self.proportion_largeur = proportion_largeur
        self.proportion_hauteur = proportion_hauteur
        self.proportion_sol = proportion_sol
        self.pied = pied

        # Un nombre pair laisse une travée au centre, pour la porte
        self.n_colonnes = max(4, n_colonnes + n_colonnes % 2)

        self.braseros = [BraseroMarbre(graine=31), BraseroMarbre(graine=67)]

    @property
    def largeur_travee(self) -> float:
        """Distance entre deux colonnes, en part de la largeur de la scène."""

        return (
            self.proportion_largeur
            * (1 - 2 * self.MARGE_COLONNES)
            / (self.n_colonnes - 1)
        )

    def animer(self, delta_s: float) -> None:
        """Fait évoluer les flammes."""

        for brasero in self.braseros:
            brasero.animer(delta_s)

    # 1.1 -- Couleurs ----------------------------------------------------------

    @staticmethod
    def _palette(theme) -> dict:
        """Construit les nuances du marbre, des peintures et des dorures."""

        clair = theme.couleur("pierre_claire")
        fonce = theme.couleur("pierre_foncee")

        return {
            "lumiere": melanger(clair, "#FFFDF8", 0.82),
            "clair": melanger(clair, "#FFFDF8", 0.55),
            "marbre": melanger(clair, "#FFFDF8", 0.28),
            "moyen": clair,
            "ombre": melanger(clair, fonce, 0.60),
            "fonce": melanger(fonce, "#413D39", 0.18),
            "joint": melanger(fonce, "#413D39", 0.30),
            "mur": melanger(fonce, "#4A3B3A", 0.36),
            "mur_sombre": melanger(fonce, "#2B2428", 0.66),
            "bleu": theme.couleur("bleu"),
            "rouge": theme.couleur("rouge"),
            "dore": theme.couleur("dore"),
            "dore_clair": melanger(theme.couleur("dore"), "#FFF3C4", 0.55),
            "dore_sombre": melanger(theme.couleur("dore"), "#4E3410", 0.50),
        }

    # 1.2 -- Géométrie ---------------------------------------------------------

    def _geometrie(self, rect_scene: QRectF) -> dict:
        """Calcule les axes des colonnes et les niveaux du temple."""

        largeur = rect_scene.width() * self.proportion_largeur
        hauteur = rect_scene.height() * self.proportion_hauteur
        h_sol = rect_scene.height() * self.proportion_sol
        y_bas = rect_scene.bottom() - h_sol * (1 - self.pied)

        rect = QRectF(
            rect_scene.center().x() - largeur / 2, y_bas - hauteur, largeur, hauteur
        )

        marge = largeur * self.MARGE_COLONNES
        travee = rect_scene.width() * self.largeur_travee
        axes = [rect.left() + marge + i * travee for i in range(self.n_colonnes)]

        y_fronton = rect.top() + hauteur * self.PART_FRONTON
        y_colonnes = y_fronton + hauteur * self.PART_ENTABLEMENT
        y_stylobate = rect.bottom() - hauteur * self.PART_DEGRES

        return {
            "rect": rect,
            "axes": axes,
            "travee": travee,
            "colonne": min(travee * 0.20, (y_stylobate - y_colonnes) * 0.205),
            "y_fronton": y_fronton,
            "y_colonnes": y_colonnes,
            "y_stylobate": y_stylobate,
        }

    def _rectangles_braseros(self, geo: dict) -> list[QRectF]:
        """Place un brasero au milieu des travées voisines de la porte."""

        hauteur = (geo["y_stylobate"] - geo["y_colonnes"]) * 0.62
        largeur = min(geo["travee"] * 0.42, hauteur * 0.62)
        centre = geo["rect"].center().x()

        return [
            QRectF(
                centre + cote * geo["travee"] - largeur / 2,
                geo["y_stylobate"] - hauteur,
                largeur,
                hauteur,
            )
            for cote in (-1, 1)
        ]

    # 1.3 -- Degrés et escalier ------------------------------------------------

    def _dessiner_marche(
        self, painter: QPainter, rect: QRectF, couleurs: dict, clarte: float
    ) -> None:
        """Dessine une marche : giron éclairé, contremarche, ombre du nez."""

        giron = QRectF(rect.left(), rect.top(), rect.width(), rect.height() * 0.30)
        face = QRectF(giron.bottomLeft(), rect.bottomRight())
        teinte = melanger(couleurs["ombre"], couleurs["marbre"], clarte)

        painter.fillRect(giron, melanger(teinte, couleurs["lumiere"], 0.75))
        painter.fillRect(
            face,
            degrade_vertical(
                face,
                (0.0, melanger(teinte, couleurs["fonce"], 0.42)),
                (0.35, teinte),
                (1.0, melanger(teinte, couleurs["fonce"], 0.16)),
            ),
        )
        painter.setPen(QPen(_QColor_avec_alpha(couleurs["joint"], 150), 0.7))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rect)

    def _dessiner_degres(self, painter: QPainter, geo: dict, couleurs: dict) -> None:
        """Dessine les trois degrés, puis l'escalier dans l'axe de la porte."""

        rect, axes = geo["rect"], geo["axes"]
        h = (rect.bottom() - geo["y_stylobate"]) / 3
        haut = axes[0] - geo["colonne"] * 0.95 - rect.left()

        for i in range(3):
            marge = haut * i / 2
            marche = QRectF(
                rect.left() + marge,
                rect.bottom() - h * (i + 1),
                rect.width() - 2 * marge,
                h,
            )
            self._dessiner_marche(painter, marche, couleurs, 0.35 + 0.30 * i)

            # Joints des blocs, sur les axes et les milieux de travée
            painter.setPen(QPen(_QColor_avec_alpha(couleurs["joint"], 110), 0.7))
            decalage = geo["travee"] / 4 if i % 2 else 0.0
            x = rect.center().x() + decalage
            while x < marche.right():
                for abscisse in {x, 2 * rect.center().x() - x}:
                    painter.drawLine(
                        QPointF(abscisse, marche.top() + h * 0.30),
                        QPointF(abscisse, marche.bottom()),
                    )
                x += geo["travee"] / 2

        # Escalier : deux fois plus de marches, entre deux murets
        largeur = geo["travee"] - geo["colonne"] * 1.05
        avancee = h * 0.42
        n = 6
        pas = (3 * h + avancee) / n

        dessiner_tache(
            painter,
            QPointF(rect.center().x() + h * 0.5, rect.bottom() + avancee),
            largeur * 0.70,
            h * 0.75,
            _QColor_avec_alpha(couleurs["mur_sombre"], 130),
            coeur=0.6,
        )

        for i in range(n):
            # Les marches basses, plus proches, sont un peu plus larges
            demi = largeur / 2 * (0.94 + 0.012 * i)
            self._dessiner_marche(
                painter,
                QRectF(
                    rect.center().x() - demi,
                    geo["y_stylobate"] + i * pas,
                    2 * demi,
                    pas,
                ),
                couleurs,
                0.90 - 0.07 * i,
            )

        epaisseur = geo["colonne"] * 0.36
        for cote in (-1, 1):
            x_haut = rect.center().x() + cote * largeur / 2 * 0.94
            x_bas = rect.center().x() + cote * largeur / 2
            muret = polygone(
                (x_haut, geo["y_stylobate"]),
                (x_haut + cote * epaisseur, geo["y_stylobate"]),
                (x_bas + cote * epaisseur * 1.15, rect.bottom() + avancee),
                (x_bas, rect.bottom() + avancee),
            )
            painter.setPen(QPen(_QColor_avec_alpha(couleurs["joint"], 170), 0.7))
            painter.setBrush(
                degrade_horizontal(
                    muret.boundingRect(),
                    (0.0, couleurs["lumiere"]),
                    (1.0, couleurs["marbre"] if cote < 0 else couleurs["clair"]),
                )
            )
            painter.drawPolygon(muret)

    # 1.4 -- Naos --------------------------------------------------------------

    def _dessiner_mur(
        self, painter: QPainter, rect: QRectF, geo: dict, couleurs: dict
    ) -> None:
        """Dessine le mur appareillé du naos, à l'ombre du portique."""

        painter.fillRect(
            rect,
            degrade_vertical(
                rect,
                (0.0, couleurs["mur_sombre"]),
                (0.35, couleurs["mur"]),
                (1.0, melanger(couleurs["mur"], couleurs["marbre"], 0.26)),
            ),
        )

        # Assises de pierre, centrées sur l'axe du temple
        n_assises = 9
        h = rect.height() / n_assises
        l = geo["travee"] / 4
        creux = _QColor_avec_alpha(couleurs["mur_sombre"], 105)
        arete = _QColor_avec_alpha(couleurs["lumiere"], 34)

        for i in range(n_assises):
            y = rect.top() + i * h
            painter.setPen(QPen(creux, 0.8))
            painter.drawLine(QPointF(rect.left(), y), QPointF(rect.right(), y))
            painter.setPen(QPen(arete, 0.8))
            painter.drawLine(
                QPointF(rect.left(), y + 0.9), QPointF(rect.right(), y + 0.9)
            )
            painter.setPen(QPen(creux, 0.7))
            x = rect.center().x() + (l / 2 if i % 2 else 0.0)
            while x < rect.right():
                for abscisse in {x, 2 * rect.center().x() - x}:
                    painter.drawLine(QPointF(abscisse, y), QPointF(abscisse, y + h))
                x += l

        # Soubassement peint, souligné d'un filet doré
        plinthe = QRectF(rect.left(), rect.bottom() - 2 * h, rect.width(), 2 * h)
        painter.fillRect(
            plinthe,
            _QColor_avec_alpha(melanger(couleurs["rouge"], "#2B1A1C", 0.25), 150),
        )
        painter.fillRect(
            QRectF(rect.left(), plinthe.top() - 1.2, rect.width(), 1.4),
            _QColor_avec_alpha(couleurs["dore"], 170),
        )

        # Ombre des colonnes sur le mur
        painter.setPen(Qt.PenStyle.NoPen)
        for axe in geo["axes"]:
            ombre = QRectF(
                axe + geo["colonne"] * 0.10, rect.top(), geo["colonne"], rect.height()
            )
            sombre = couleurs["mur_sombre"]
            painter.fillRect(
                ombre.intersected(rect),
                degrade_horizontal(
                    ombre,
                    (0.0, _QColor_avec_alpha(sombre, 150)),
                    (0.6, _QColor_avec_alpha(sombre, 90)),
                    (1.0, _QColor_avec_alpha(sombre, 0)),
                ),
            )

    def _dessiner_porte(self, painter: QPainter, geo: dict, couleurs: dict) -> None:
        """Dessine la porte, son encadrement et la sphère armillaire dorée."""

        h_colonne = geo["y_stylobate"] - geo["y_colonnes"]
        largeur = geo["travee"] * 0.52
        porte = QRectF(
            geo["rect"].center().x() - largeur / 2,
            geo["y_stylobate"] - h_colonne * 0.80,
            largeur,
            h_colonne * 0.80,
        )
        e = largeur * 0.075

        # Encadrement à deux ressauts et linteau
        for debord, teinte in ((2.0, "ombre"), (1.1, "marbre")):
            cadre = porte.adjusted(-e * debord, -e * debord, e * debord, 0)
            painter.setPen(QPen(couleurs["joint"], 0.7))
            painter.setBrush(
                degrade_horizontal(
                    cadre, (0.0, couleurs["clair"]), (1.0, couleurs[teinte])
                )
            )
            painter.drawRect(cadre)

        linteau = QRectF(
            porte.left() - e * 3.0, porte.top() - e * 3.5, largeur + e * 6, e * 1.6
        )
        painter.setBrush(
            degrade_vertical(
                linteau, (0.0, couleurs["lumiere"]), (1.0, couleurs["ombre"])
            )
        )
        painter.drawRect(linteau)

        # Intérieur, éclairé par les lampes du sanctuaire
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#1D1413"))
        painter.drawRect(porte)

        painter.save()
        painter.setClipRect(porte)

        centre = QPointF(porte.center().x(), porte.top() + porte.height() * 0.47)
        rayon = largeur * 0.30
        dessiner_tache(
            painter,
            centre,
            largeur * 0.85,
            porte.height() * 0.62,
            QColor(236, 152, 58, 190),
        )

        # Sol fuyant du sanctuaire et piédestal
        y_seuil = porte.bottom() - porte.height() * 0.13
        painter.setBrush(QColor(74, 44, 30, 210))
        painter.drawPolygon(
            polygone(
                (porte.left() + largeur * 0.16, y_seuil),
                (porte.right() - largeur * 0.16, y_seuil),
                (porte.right(), porte.bottom()),
                (porte.left(), porte.bottom()),
            )
        )

        pied = QRectF(
            centre.x() - rayon * 0.52,
            centre.y() + rayon * 1.32,
            rayon * 1.04,
            porte.bottom() - porte.height() * 0.05 - centre.y() - rayon * 1.32,
        )
        painter.setBrush(
            degrade_horizontal(
                pied, (0.0, "#E7C9A0"), (0.5, "#C79E72"), (1.0, "#6E4A32")
            )
        )
        painter.drawRect(pied)
        for y in (pied.top(), pied.bottom() - rayon * 0.16):
            painter.drawRect(
                QRectF(pied.left() - rayon * 0.12, y, rayon * 1.28, rayon * 0.16)
            )

        self._dessiner_sphere(painter, centre, rayon)
        painter.restore()

    @staticmethod
    def _dessiner_sphere(painter: QPainter, centre: QPointF, rayon: float) -> None:
        """
        Dessine une sphère armillaire dorée.

        Les Grecs représentaient ainsi le monde : la Terre au centre, entourée
        des cercles du ciel.
        """

        def cercle(rx: float, ry: float, epaisseur: float) -> None:
            for largeur, teinte in ((1.9, "#5A3A12"), (1.0, "#F2C766")):
                painter.setPen(QPen(QColor(teinte), max(0.6, epaisseur * largeur)))
                painter.drawEllipse(QPointF(0, 0), rx, ry)

        painter.save()
        painter.translate(centre)

        # Support et axe du monde
        painter.setPen(QPen(QColor("#B07F2E"), rayon * 0.13))
        painter.drawLine(QPointF(0, rayon), QPointF(0, rayon * 1.32))

        painter.rotate(-23.4)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#F2C766"), rayon * 0.05))
        painter.drawLine(QPointF(0, -rayon * 1.18), QPointF(0, rayon * 1.18))

        cercle(rayon * 0.42, rayon, rayon * 0.045)  # méridien
        cercle(rayon, rayon * 0.24, rayon * 0.07)  # équateur
        painter.save()
        painter.rotate(23.4)
        cercle(rayon, rayon * 0.34, rayon * 0.05)  # horizon
        painter.restore()
        cercle(rayon, rayon, rayon * 0.08)

        # La Terre
        terre = QRectF(-rayon * 0.24, -rayon * 0.24, rayon * 0.48, rayon * 0.48)
        painter.setPen(QPen(QColor("#4A2F10"), 0.6))
        painter.setBrush(
            degrade_vertical(
                terre, (0.0, "#A9D3DC"), (0.5, "#4B8AA0"), (1.0, "#1F4358")
            )
        )
        painter.drawEllipse(terre)

        painter.restore()

    def _dessiner_naos(self, painter: QPainter, geo: dict, couleurs: dict) -> None:
        """Dessine le mur, la porte et l'ombre du plafond."""

        # Les murs s'arrêtent à l'aplomb des colonnes extérieures
        demi = geo["colonne"] * 0.62
        rect = QRectF(
            geo["axes"][0] - demi,
            geo["y_colonnes"],
            geo["axes"][-1] - geo["axes"][0] + 2 * demi,
            geo["y_stylobate"] - geo["y_colonnes"],
        )

        ombre = QRectF(rect.left(), rect.top(), rect.width(), rect.height() * 0.20)

        def assombrir(alpha: int) -> None:
            painter.fillRect(
                ombre,
                degrade_vertical(
                    ombre,
                    (0.0, QColor(24, 16, 24, alpha)),
                    (1.0, QColor(24, 16, 24, 0)),
                ),
            )

        # Le plafond ombre surtout le mur, moins l'encadrement en saillie
        self._dessiner_mur(painter, rect, geo, couleurs)
        assombrir(130)
        self._dessiner_porte(painter, geo, couleurs)
        assombrir(60)

    # 1.5 -- Colonnes ----------------------------------------------------------

    @staticmethod
    def _rondeur(rect: QRectF, couleurs: dict):
        """Dégradé d'un volume cylindrique éclairé par la gauche."""

        return degrade_horizontal(
            rect,
            (0.0, couleurs["marbre"]),
            (0.28, couleurs["lumiere"]),
            (0.55, couleurs["marbre"]),
            (0.85, couleurs["ombre"]),
            (1.0, couleurs["fonce"]),
        )

    def _dessiner_colonne(
        self, painter: QPainter, rect: QRectF, couleurs: dict
    ) -> None:
        """Dessine une colonne : base moulurée, fût cannelé et chapiteau."""

        cx, l, h = rect.center().x(), rect.width(), rect.height()
        h_base, h_chapiteau = h * 0.075, h * 0.105
        y_bas, y_haut = rect.bottom() - h_base, rect.top() + h_chapiteau
        contour = QPen(_QColor_avec_alpha(couleurs["joint"], 190), 0.6)

        # -- Base : plinthe carrée, deux tores séparés par une gorge -------------

        y = rect.bottom()
        for largeur, part, arrondi in (
            (1.00, 0.34, 0.0),
            (0.94, 0.28, 0.5),
            (0.78, 0.14, 0.0),
            (0.84, 0.24, 0.5),
        ):
            hauteur = h_base * part
            y -= hauteur
            element = QRectF(cx - l * largeur / 2, y, l * largeur, hauteur)
            painter.setPen(contour)
            painter.setBrush(self._rondeur(element, couleurs))
            painter.drawRoundedRect(element, hauteur * arrondi, hauteur * arrondi)

        # -- Fût, renflé au tiers de sa hauteur ----------------------------------

        def demi_largeur(t: float) -> float:
            # t = 0 en bas, 1 en haut
            return l * (0.355 - 0.060 * t + 0.022 * math.sin(math.pi * t))

        niveaux = [i / 12 for i in range(13)]

        def ligne(position: float) -> list:
            # position : -1 = bord gauche, 1 = bord droit
            return [
                (cx + position * demi_largeur(t), y_bas + (y_haut - y_bas) * t)
                for t in niveaux
            ]

        fut = QRectF(cx - l * 0.36, y_haut, l * 0.72, y_bas - y_haut)
        painter.setPen(contour)
        painter.setBrush(self._rondeur(fut, couleurs))
        painter.drawPolygon(polygone(*ligne(-1), *reversed(ligne(1))))

        # Cannelures, resserrées vers les bords comme sur un cylindre
        n = 7
        for i in range(1, n):
            position = math.sin(math.radians(-80 + 160 * i / n))
            painter.setPen(
                QPen(_QColor_avec_alpha(couleurs["fonce"], 125), max(0.6, l * 0.026))
            )
            painter.drawPolyline(polygone(*ligne(position)))
            painter.setPen(
                QPen(_QColor_avec_alpha(couleurs["lumiere"], 150), max(0.5, l * 0.020))
            )
            painter.drawPolyline(polygone(*ligne(position + 0.055)))

        self._dessiner_chapiteau(
            painter, QRectF(rect.left(), rect.top(), l, h_chapiteau), couleurs
        )

    def _dessiner_chapiteau(
        self, painter: QPainter, rect: QRectF, couleurs: dict
    ) -> None:
        """Dessine un chapiteau à volutes, rehaussé d'or."""

        cx, l, h = rect.center().x(), rect.width(), rect.height()
        contour = QPen(_QColor_avec_alpha(couleurs["joint"], 200), 0.6)

        # Astragale dorée, à la jonction du fût
        collier = QRectF(cx - l * 0.34, rect.bottom() - h * 0.15, l * 0.68, h * 0.15)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(
            degrade_horizontal(
                collier,
                (0.0, couleurs["dore"]),
                (0.35, couleurs["dore_clair"]),
                (1.0, couleurs["dore_sombre"]),
            )
        )
        painter.drawRect(collier)

        # Échine, puis coussin qui relie les volutes
        echine = QRectF(cx - l * 0.36, rect.top() + h * 0.50, l * 0.72, h * 0.36)
        painter.setPen(contour)
        painter.setBrush(self._rondeur(echine, couleurs))
        painter.drawRoundedRect(echine, h * 0.16, h * 0.16)

        coussin = QRectF(cx - l * 0.42, rect.top() + h * 0.24, l * 0.84, h * 0.32)
        painter.setBrush(self._rondeur(coussin, couleurs))
        painter.drawRect(coussin)

        # Volutes
        rayon = min(h * 0.36, l * 0.20)
        for cote in (-1, 1):
            centre = QPointF(cx + cote * l * 0.40, rect.top() + h * 0.24 + rayon)
            painter.setPen(contour)
            painter.setBrush(couleurs["clair"] if cote < 0 else couleurs["marbre"])
            painter.drawEllipse(centre, rayon, rayon)

            spirale = QPainterPath()
            for i in range(25):
                t = i / 24
                angle = -math.pi / 2 + cote * t * 3.4 * math.pi
                r = rayon * (0.92 - 0.74 * t)
                point = centre + QPointF(r * math.cos(angle), r * math.sin(angle))
                if i:
                    spirale.lineTo(point)
                else:
                    spirale.moveTo(point)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(couleurs["fonce"], max(0.5, rayon * 0.13)))
            painter.drawPath(spirale)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(couleurs["dore"])
            painter.drawEllipse(centre, rayon * 0.20, rayon * 0.20)

        # Abaque, sur lequel repose l'architrave
        abaque = QRectF(rect.left() + l * 0.02, rect.top(), l * 0.96, h * 0.25)
        painter.setPen(contour)
        painter.setBrush(self._rondeur(abaque, couleurs))
        painter.drawRect(abaque)

    # 1.6 -- Entablement -------------------------------------------------------

    def _dessiner_entablement(
        self, painter: QPainter, geo: dict, couleurs: dict
    ) -> QRectF:
        """
        Dessine architrave, frise, denticules et corniche.

        Renvoie le rectangle de la corniche, qui porte le fronton.
        """

        axes, travee = geo["axes"], geo["travee"]
        debord = geo["colonne"] * 0.56
        gauche, droite = axes[0] - debord, axes[-1] + debord
        y, h = geo["y_fronton"], geo["y_colonnes"] - geo["y_fronton"]
        contour = QPen(_QColor_avec_alpha(couleurs["joint"], 190), 0.7)

        def bande(haut: float, bas: float, saillie: float = 0.0) -> QRectF:
            return QRectF(
                gauche - saillie,
                y + h * haut,
                droite - gauche + 2 * saillie,
                h * (bas - haut),
            )

        # -- Architrave à trois bandeaux -----------------------------------------

        for i in range(3):
            fascia = bande(0.68 + 0.107 * i, 0.787 + 0.107 * i, (2 - i) * h * 0.02)
            painter.fillRect(
                fascia,
                degrade_vertical(
                    fascia,
                    (0.0, couleurs["lumiere"]),
                    (0.45, couleurs["clair"]),
                    (1.0, couleurs["ombre"]),
                ),
            )
        painter.setPen(contour)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(bande(0.68, 1.0))

        # -- Frise : triglyphes bleus et métopes à rosette -----------------------

        frise = bande(0.31, 0.68)
        painter.setBrush(
            degrade_vertical(
                frise,
                (0.0, couleurs["ombre"]),
                (0.25, couleurs["marbre"]),
                (1.0, couleurs["clair"]),
            )
        )
        painter.drawRect(frise)

        # Un triglyphe par colonne et par milieu de travée
        largeur = min(travee * 0.115, frise.height() * 1.05)
        n = 2 * (self.n_colonnes - 1)

        for i in range(n + 1):
            axe = axes[0] + i * travee / 2
            triglyphe = QRectF(axe - largeur / 2, frise.top(), largeur, frise.height())
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(
                degrade_horizontal(
                    triglyphe,
                    (0.0, melanger(couleurs["bleu"], "#FFFFFF", 0.26)),
                    (1.0, melanger(couleurs["bleu"], "#101828", 0.14)),
                )
            )
            painter.drawRect(triglyphe)

            for part in (1 / 3, 2 / 3):
                x = triglyphe.left() + largeur * part
                painter.setPen(
                    QPen(melanger(couleurs["bleu"], "#0C1220", 0.55), largeur * 0.10)
                )
                painter.drawLine(
                    QPointF(x, triglyphe.top() + frise.height() * 0.16),
                    QPointF(x, triglyphe.bottom()),
                )

            if i < n:
                centre = QPointF(axe + travee / 4, frise.center().y())
                rayon = frise.height() * 0.27
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(couleurs["rouge"])
                painter.drawEllipse(centre, rayon * 1.35, rayon * 1.35)
                painter.setBrush(couleurs["dore_clair"])
                for k in range(8):
                    angle = k * math.pi / 4
                    painter.drawEllipse(
                        centre
                        + QPointF(math.cos(angle), math.sin(angle)) * rayon * 0.68,
                        rayon * 0.34,
                        rayon * 0.34,
                    )
                painter.setBrush(couleurs["dore_sombre"])
                painter.drawEllipse(centre, rayon * 0.32, rayon * 0.32)

        # Filet doré entre l'architrave et la frise
        painter.fillRect(bande(0.665, 0.70, h * 0.03), couleurs["dore"])

        # -- Denticules, régulièrement répartis entre les axes -------------------

        fond = bande(0.20, 0.31, h * 0.05)
        painter.fillRect(fond, couleurs["fonce"])
        n_par_travee = max(8, round(travee / (h * 0.19)))
        pas = travee / n_par_travee
        cx = geo["rect"].center().x()

        for i in range(math.ceil((fond.width() / 2) / pas) + 1):
            for cote in {i + 0.5, -i - 0.5}:
                denticule = QRectF(
                    cx + cote * pas - pas * 0.31, fond.top(), pas * 0.62, fond.height()
                )
                if fond.contains(denticule):
                    painter.fillRect(denticule, couleurs["clair"])

        # -- Corniche ------------------------------------------------------------

        corniche = bande(0.0, 0.20, h * 0.42)
        painter.setPen(contour)
        painter.setBrush(
            degrade_vertical(
                corniche,
                (0.0, couleurs["lumiere"]),
                (0.55, couleurs["clair"]),
                (1.0, couleurs["ombre"]),
            )
        )
        painter.drawRect(corniche)

        return corniche

    # 1.7 -- Fronton -----------------------------------------------------------

    def _dessiner_fronton(
        self, painter: QPainter, geo: dict, corniche: QRectF, couleurs: dict
    ) -> None:
        """Dessine le fronton : tympan peint, soleil doré, rampants, acrotères."""

        cx = corniche.center().x()
        base = corniche.top()
        hauteur = (base - geo["rect"].top()) * 0.87
        demi = corniche.width() / 2
        epaisseur = hauteur * 0.15

        def triangle(retrait: float):
            # Triangle homothétique, à distance constante des rampants
            norme = math.hypot(demi, hauteur)
            haut = hauteur - retrait * norme / demi
            large = demi * haut / hauteur
            return polygone((cx - large, base), (cx, base - haut), (cx + large, base))

        contour = QPen(_QColor_avec_alpha(couleurs["joint"], 200), 0.8)

        # -- Rampants : larmier clair, filet doré, moulure ------------------------

        painter.setPen(contour)
        painter.setBrush(
            degrade_horizontal(
                corniche,
                (0.0, couleurs["lumiere"]),
                (0.5, couleurs["clair"]),
                (1.0, couleurs["marbre"]),
            )
        )
        painter.drawPolygon(triangle(0.0))
        painter.setPen(Qt.PenStyle.NoPen)
        for retrait, teinte in (
            (0.42, couleurs["ombre"]),
            (0.54, couleurs["dore"]),
            (0.70, couleurs["clair"]),
        ):
            painter.setBrush(teinte)
            painter.drawPolygon(triangle(epaisseur * retrait))

        # -- Tympan, en retrait ----------------------------------------------------

        tympan = triangle(epaisseur)
        cadre = tympan.boundingRect()
        painter.setPen(QPen(couleurs["joint"], 0.7))
        painter.setBrush(
            degrade_vertical(
                cadre,
                (0.0, melanger(couleurs["rouge"], "#2A1518", 0.50)),
                (0.45, melanger(couleurs["rouge"], "#2A1518", 0.12)),
                (1.0, melanger(couleurs["rouge"], couleurs["clair"], 0.10)),
            )
        )
        painter.drawPolygon(tympan)

        # -- Soleil et rameaux de laurier -----------------------------------------

        centre = QPointF(cx, cadre.top() + cadre.height() * 0.60)
        rayon = cadre.height() * 0.19

        for cote in (-1, 1):
            dessiner_laurier(
                painter,
                QPointF(cx + cote * rayon * 2.1, base - cadre.height() * 0.24),
                QPointF(cx + cote * cadre.width() * 0.17, base - cadre.height() * 0.30),
                QPointF(cx + cote * cadre.width() * 0.34, base - cadre.height() * 0.15),
                cadre.height() * 0.25,
                couleurs["dore"],
                n_paires=13,
            )

        self._dessiner_soleil(painter, centre, rayon, couleurs)

        # -- Acrotères --------------------------------------------------------------

        taille = hauteur * 0.30
        self._dessiner_palmette(painter, QPointF(cx, base - hauteur), taille, couleurs)
        for cote in (-1, 1):
            self._dessiner_palmette(
                painter,
                QPointF(cx + cote * (demi - taille * 0.42), base - taille * 0.10),
                taille * 0.82,
                couleurs,
            )

    @staticmethod
    def _dessiner_soleil(
        painter: QPainter, centre: QPointF, rayon: float, couleurs: dict
    ) -> None:
        """Dessine le soleil à seize rayons au centre du tympan."""

        painter.save()
        painter.translate(centre)

        for i in range(16):
            longueur = rayon * (1.72 if i % 2 == 0 else 1.38)
            demi = rayon * 0.15
            painter.setPen(Qt.PenStyle.NoPen)
            for sens, teinte in ((-1, "dore_clair"), (1, "dore_sombre")):
                painter.setBrush(couleurs[teinte])
                painter.drawPolygon(
                    polygone(
                        (0, -longueur), (sens * demi, -rayon * 0.9), (0, -rayon * 0.8)
                    )
                )
            painter.rotate(22.5)

        disque = QRectF(-rayon * 0.80, -rayon * 0.80, rayon * 1.6, rayon * 1.6)
        painter.setPen(QPen(couleurs["dore_sombre"], max(0.6, rayon * 0.09)))
        painter.setBrush(
            degrade(
                disque.topLeft(),
                disque.bottomRight(),
                (0.0, couleurs["dore_clair"]),
                (0.55, couleurs["dore"]),
                (1.0, couleurs["dore_sombre"]),
            )
        )
        painter.drawEllipse(disque)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(couleurs["dore_sombre"], max(0.5, rayon * 0.06)))
        painter.drawEllipse(QPointF(0, 0), rayon * 0.50, rayon * 0.50)
        painter.restore()

    @staticmethod
    def _dessiner_palmette(
        painter: QPainter, pied: QPointF, taille: float, couleurs: dict
    ) -> None:
        """Dessine un acrotère en palmette, posé sur le toit."""

        painter.save()
        painter.translate(pied)
        painter.setPen(QPen(couleurs["dore_sombre"], max(0.45, taille * 0.035)))

        for angle, longueur in (
            (-66, 0.62),
            (66, 0.62),
            (-42, 0.80),
            (42, 0.80),
            (-20, 0.94),
            (20, 0.94),
            (0, 1.02),
        ):
            painter.save()
            painter.translate(0, -taille * 0.16)
            painter.rotate(angle)
            petale = QPainterPath(QPointF(0, 0))
            bout = -taille * longueur
            petale.cubicTo(
                -taille * 0.05, bout * 0.45, -taille * 0.17, bout * 0.85, 0, bout
            )
            petale.cubicTo(taille * 0.17, bout * 0.85, taille * 0.05, bout * 0.45, 0, 0)
            painter.setBrush(couleurs["dore_clair" if angle < 0 else "dore"])
            painter.drawPath(petale)
            painter.restore()

        painter.setPen(QPen(_QColor_avec_alpha(couleurs["joint"], 200), 0.6))
        painter.setBrush(couleurs["clair"])
        painter.drawRect(
            QRectF(-taille * 0.36, -taille * 0.20, taille * 0.72, taille * 0.24)
        )
        painter.restore()

    # 1.8 -- Dessin principal --------------------------------------------------

    def dessiner(
        self,
        painter: QPainter,
        rect_scene: QRectF,
        theme,
        fuite: QPointF,
    ) -> None:
        """Dessine l'ensemble du temple, sans les flammes."""

        geo = self._geometrie(rect_scene)
        couleurs = self._palette(theme)
        rect = geo["rect"]

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # Ombre portée, à l'opposé du soleil
        dessiner_tache(
            painter,
            QPointF(rect.center().x() + rect.width() * 0.02, rect.bottom()),
            rect.width() * 0.545,
            rect.height() * 0.050,
            _QColor_avec_alpha(couleurs["mur_sombre"], 135),
            coeur=0.6,
        )

        self._dessiner_degres(painter, geo, couleurs)
        self._dessiner_naos(painter, geo, couleurs)

        for brasero, zone in zip(self.braseros, self._rectangles_braseros(geo)):
            brasero.dessiner(painter, zone, theme, fuite)

        for axe in geo["axes"]:
            self._dessiner_colonne(
                painter,
                QRectF(
                    axe - geo["colonne"] / 2,
                    geo["y_colonnes"],
                    geo["colonne"],
                    geo["y_stylobate"] - geo["y_colonnes"],
                ),
                couleurs,
            )

        corniche = self._dessiner_entablement(painter, geo, couleurs)
        self._dessiner_fronton(painter, geo, corniche, couleurs)

        painter.restore()

    def dessiner_flammes(self, painter: QPainter, rect_scene: QRectF, theme) -> None:
        """Dessine les flammes des deux braseros."""

        geo = self._geometrie(rect_scene)

        for brasero, zone in zip(self.braseros, self._rectangles_braseros(geo)):
            brasero.dessiner_flamme(painter, zone, theme.couleur("nuit"))
