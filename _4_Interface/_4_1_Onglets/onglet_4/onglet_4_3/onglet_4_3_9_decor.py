################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_3                                #
# Onglet 4.3.9 – Décor de quai de gare placé derrière les suggestions          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt, QTime
from PyQt6.QtGui import (
    QColor,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
)

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    RIVET_LAITON,
    ajuster_texte,
    degrade,
    degrade_vertical,
    dessiner_affiche,
    dessiner_ombre,
    dessiner_rivet,
    police_titre,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_4_vieux_train import (
    TrainRegional,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_5_rails import Rails

# Dimensions partagées avec la zone de défilement
RAYON_COINS = 9
HAUTEUR_LAMBREQUIN = 30
LARGEUR_COLONNE = 16
MARGE_COLONNE = 7


# 1 -- Palettes ----------------------------------------------------------------


PALETTES = {
    "jour": {
        "carreau": "#EFE7D5",
        "carreau_joint": "#D6CAB1",
        "carreau_reflet": "#FBF7EC",
        "frise": "#3C6A5E",
        "frise_joint": "#274A41",
        "frise_reflet": "#5F8F81",
        "laiton": "#B98F45",
        "fonte": "#2F5148",
        "fonte_claire": "#5F867A",
        "fonte_foncee": "#182E28",
        "lambrequin": "#335A50",
        "lambrequin_clair": "#EFE4C6",
        "quai": "#B9AC98",
        "quai_fonce": "#94866F",
        "quai_bord": "#F1E9D8",
        "texte": "#3A3127",
        "bois": "#8A6040",
        "bois_fonce": "#5B3C25",
        "cadran": "#FAF6EA",
    },
    "nuit": {
        "carreau": "#2A363C",
        "carreau_joint": "#1D272C",
        "carreau_reflet": "#35444B",
        "frise": "#1D3F39",
        "frise_joint": "#122A26",
        "frise_reflet": "#2B554D",
        "laiton": "#8C6B33",
        "fonte": "#1F3832",
        "fonte_claire": "#3F6157",
        "fonte_foncee": "#0D1C18",
        "lambrequin": "#234139",
        "lambrequin_clair": "#B9AE92",
        "quai": "#565048",
        "quai_fonce": "#3C3731",
        "quai_bord": "#8E8676",
        "texte": "#E4DAC2",
        "bois": "#5F432D",
        "bois_fonce": "#38271A",
        "cadran": "#F6E7BE",
    },
}


# 2 -- Classe du décor ---------------------------------------------------------


class DecorGare:
    """
    Quai de gare ancien, dessiné à la taille de la zone visible.

    Le décor a deux états :
        - derrière des résultats, seuls restent le mur et les colonnes, afin de
          ne pas gêner la lecture ;
        - en attente, le quai apparaît en entier, avec son horloge à l'heure,
          ses affiches de voyage et un train.

    Les éléments immobiles sont conservés dans une image, reconstruite
    seulement lorsque la taille, le thème ou les affiches changent.
    """

    # Proportions de TrainRegional
    HAUTEUR_REFERENCE_TRAIN = 140.0

    def __init__(self):

        self.nuit = False
        self.attente = True

        # Couples (nom du pays, image de l'icône ou None)
        self.affiches: list[tuple[str, QImage | None]] = []

        self.train = TrainRegional()
        self.rails = Rails(espacement_traverses=30.0)
        self.distance_train = 0.0
        self.avance_train = 0.0  # distance parcourue depuis l'image précédente

        self._fond: QPixmap | None = None
        self._clef_fond = None

    # 2.1 -- Paramètres --------------------------------------------------------

    @property
    def palette(self) -> dict:
        """Couleurs correspondant au thème de l'application."""
        return PALETTES["nuit" if self.nuit else "jour"]

    def set_nuit(self, nuit: bool) -> None:
        """Assombrit la gare et allume les fenêtres du train."""
        self.nuit = nuit
        self.train.definir_fenetres_wagon([nuit] * self.train.wagon.nb_fenetres)
        self.train.definir_cabine_allumee(nuit)

    def invalider(self) -> None:
        """Force la reconstruction des éléments immobiles."""
        self._clef_fond = None

    # 2.2 -- Géométrie ---------------------------------------------------------

    @staticmethod
    def _y_rail(rect: QRectF) -> float:
        """Altitude du rail sur lequel roule le train."""
        return rect.bottom() - max(24.0, min(44.0, rect.height() * 0.075))

    def _y_quai(self, rect: QRectF) -> float:
        """Altitude du quai, au pied du mur."""
        return self._y_rail(rect) - max(14.0, min(30.0, rect.height() * 0.05))

    def rect_train(self, rect: QRectF) -> QRectF:
        """Position du train selon la distance parcourue, en boucle."""

        hauteur = max(48.0, min(118.0, rect.height() * 0.2, rect.width() * 0.13))
        largeur = (
            hauteur * self.train.largeur_recommandee() / self.HAUTEUR_REFERENCE_TRAIN
        )

        # Le train sort à droite puis revient par la gauche.
        x_repos = rect.left() + (rect.width() - largeur) * 0.42
        circuit = rect.width() + largeur * 1.15
        x = (x_repos + largeur + self.distance_train) % circuit - largeur

        return QRectF(x, self._y_rail(rect) - hauteur * 0.97, largeur, hauteur)

    def _geometrie_horloge(self, rect: QRectF) -> tuple[QPointF, float]:
        """Centre et rayon de l'horloge suspendue."""
        rayon = max(20.0, min(46.0, rect.height() * 0.085))
        return (
            QPointF(rect.center().x(), rect.top() + HAUTEUR_LAMBREQUIN + rayon * 1.65),
            rayon,
        )

    def _rects_affiches(self, rect: QRectF) -> list[QRectF]:
        """Répartit les affiches de part et d'autre de l'horloge."""

        centre, rayon = self._geometrie_horloge(rect)
        haut = rect.top() + HAUTEUR_LAMBREQUIN + 16
        bas = self.rect_train(rect).top() - 12

        marge = MARGE_COLONNE + LARGEUR_COLONNE + 18
        largeur_cote = centre.x() - rayon * 1.6 - rect.left() - marge

        # Une ou deux affiches par côté selon la largeur disponible
        n_cote = 2 if largeur_cote >= 250 else 1
        espace = 22.0
        cote = min(
            (largeur_cote - espace * (n_cote - 1)) / n_cote, (bas - haut) - 26, 250.0
        )
        if cote < 46:
            return []

        y = haut + (bas - haut - cote - 24) * 0.45
        largeur_groupe = cote * n_cote + espace * (n_cote - 1)
        x_gauche = rect.left() + marge + (largeur_cote - largeur_groupe) / 2
        gauche = [
            QRectF(x_gauche + i * (cote + espace), y, cote, cote) for i in range(n_cote)
        ]

        # Symétrie par rapport à l'horloge
        droite = [
            QRectF(2 * centre.x() - r.right(), y, cote, cote) for r in reversed(gauche)
        ]
        return gauche + droite

    # 2.3 -- Mur et colonnes ---------------------------------------------------

    def _carrelage(self, painter: QPainter, rect: QRectF, prefixe: str) -> None:
        """Pose des carreaux biseautés en quinconce sur ``rect``."""

        largeur, hauteur = 44.0, 21.0
        base = QColor(self.palette[prefixe])
        joint = QPen(QColor(self.palette[f"{prefixe}_joint"]), 1.0)
        reflet = QPen(QColor(self.palette[f"{prefixe}_reflet"]), 1.0)

        # Graine fixe : les nuances ne changent pas au redimensionnement.
        alea = random.Random(43)

        painter.save()
        painter.setClipRect(rect, Qt.ClipOperation.IntersectClip)

        for rangee in range(math.ceil(rect.height() / hauteur)):

            y = rect.top() + rangee * hauteur
            x = rect.left() - (rangee % 2) * largeur / 2

            while x < rect.right():
                carreau = QRectF(x, y, largeur, hauteur)
                painter.setPen(joint)
                painter.setBrush(base.lighter(alea.randint(97, 103)))
                painter.drawRect(carreau)

                # Biseau éclairé par le haut
                painter.setPen(reflet)
                painter.drawLine(
                    carreau.topLeft() + QPointF(3, 2.5),
                    carreau.topRight() + QPointF(-3, 2.5),
                )
                x += largeur

        painter.restore()

    def _mur(self, painter: QPainter, rect: QRectF, y_bas: float) -> None:
        """Dessine le mur de faïence et son soubassement vert."""

        # Hauteur entière de carreaux pour ne pas couper une rangée
        hauteur_frise = 21.0 * max(2, round((y_bas - rect.top()) * 0.17 / 21.0))
        y_frise = y_bas - hauteur_frise

        self._carrelage(
            painter,
            QRectF(rect.left(), rect.top(), rect.width(), y_frise - rect.top()),
            "carreau",
        )
        self._carrelage(
            painter, QRectF(rect.left(), y_frise, rect.width(), hauteur_frise), "frise"
        )

        # Baguette en laiton entre les deux
        painter.fillRect(
            QRectF(rect.left(), y_frise - 2, rect.width(), 4),
            QColor(self.palette["laiton"]),
        )
        painter.fillRect(
            QRectF(rect.left(), y_frise + 2, rect.width(), 2), QColor(0, 0, 0, 45)
        )

        # Le mur s'assombrit légèrement vers le bas et les côtés.
        painter.fillRect(
            rect,
            degrade_vertical(
                rect,
                (0.0, QColor(0, 0, 0, 0)),
                (0.6, QColor(0, 0, 0, 0)),
                (1.0, QColor(0, 0, 0, 38)),
            ),
        )

    def _colonne(
        self, painter: QPainter, centre_x: float, haut: float, bas: float
    ) -> None:
        """Dessine une colonne de fonte avec ses bagues, sa base et son chapiteau."""

        p = self.palette
        demi = LARGEUR_COLONNE / 2

        def fonte(rect: QRectF):
            return degrade(
                rect.topLeft(),
                rect.topRight(),
                (0.0, p["fonte_foncee"]),
                (0.3, p["fonte_claire"]),
                (0.5, p["fonte"]),
                (1.0, p["fonte_foncee"]),
            )

        # Ombre portée sur le mur
        painter.fillRect(
            QRectF(centre_x - demi + 5, haut, LARGEUR_COLONNE, bas - haut),
            QColor(0, 0, 0, 32),
        )

        painter.setPen(QPen(QColor(p["fonte_foncee"]), 0.8))

        # Fût
        fut = QRectF(centre_x - demi * 0.68, haut, LARGEUR_COLONNE * 0.68, bas - haut)
        painter.setBrush(fonte(fut))
        painter.drawRect(fut)

        # Chapiteau, bagues et base : (position, hauteur, demi-largeur)
        for y, hauteur, demi_piece in (
            (haut + HAUTEUR_LAMBREQUIN + 2, 6, demi * 1.25),
            (haut + HAUTEUR_LAMBREQUIN + 8, 5, demi),
            (haut + HAUTEUR_LAMBREQUIN + 22, 3, demi * 0.9),
            (haut + (bas - haut) * 0.62, 4, demi * 0.95),
            (haut + (bas - haut) * 0.62 + 7, 3, demi * 0.85),
            (bas - 20, 8, demi * 0.95),
            (bas - 12, 12, demi * 1.25),
        ):
            piece = QRectF(centre_x - demi_piece, y, demi_piece * 2, hauteur)
            painter.setBrush(fonte(piece))
            painter.drawRoundedRect(piece, 1.5, 1.5)

    # 2.4 -- Quai --------------------------------------------------------------

    def _quai(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine le quai, sa bordure de pierre et la voie."""

        p = self.palette
        y_quai, y_rail = self._y_quai(rect), self._y_rail(rect)

        # La voie d'abord : le quai recouvre le haut du ballast.
        hauteur_voie = (rect.bottom() - y_rail) / 0.82
        voie = QRectF(
            rect.left(), rect.bottom() - hauteur_voie, rect.width(), hauteur_voie
        )
        painter.fillRect(
            QRectF(rect.left(), y_rail, rect.width(), rect.bottom() - y_rail),
            QColor("#7E7D78"),
        )
        self.rails.peindre(painter, voie)
        if self.nuit:
            painter.fillRect(voie, QColor(8, 14, 20, 105))

        # Dalle
        dalle = QRectF(rect.left(), y_quai, rect.width(), y_rail - y_quai)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(
            degrade_vertical(dalle, (0.0, p["quai"]), (1.0, p["quai_fonce"]))
        )
        painter.drawRect(dalle)

        # Joints en légère perspective vers le centre
        painter.setPen(
            QPen(_QColor_avec_alpha(QColor(p["quai_fonce"]).darker(125), 120), 1)
        )
        for i in range(-12, 13):
            x = rect.center().x() + i * rect.width() / 22
            painter.drawLine(
                QPointF(x, dalle.top()), QPointF(x + i * 1.6, dalle.bottom() - 5)
            )

        # Nez de quai
        painter.fillRect(
            QRectF(rect.left(), dalle.bottom() - 6, rect.width(), 4),
            QColor(p["quai_bord"]),
        )
        painter.fillRect(
            QRectF(rect.left(), dalle.bottom() - 2, rect.width(), 4),
            QColor(0, 0, 0, 110),
        )

        # Pied du mur
        painter.fillRect(
            QRectF(rect.left(), dalle.top(), rect.width(), 3), QColor(0, 0, 0, 45)
        )

    def _banc(self, painter: QPainter, centre_x: float, y_sol: float, h: float) -> None:
        """Dessine un banc de quai en bois et en fonte."""

        p = self.palette
        largeur = h * 2.6
        gauche = centre_x - largeur / 2

        # Pieds
        painter.setPen(QPen(QColor(p["fonte_foncee"]), max(1.5, h * 0.07)))
        for x in (gauche + largeur * 0.12, gauche + largeur * 0.88):
            painter.drawLine(QPointF(x, y_sol - h), QPointF(x, y_sol))
            painter.drawLine(QPointF(x, y_sol - h * 0.42), QPointF(x + h * 0.16, y_sol))

        # Lattes du dossier et de l'assise
        painter.setPen(QPen(QColor(p["bois_fonce"]), 0.7))
        painter.setBrush(QColor(p["bois"]))
        for proportion in (1.0, 0.78, 0.46):
            painter.drawRoundedRect(
                QRectF(gauche, y_sol - h * proportion, largeur, h * 0.14), 1.5, 1.5
            )

    # 2.5 -- Affiches et lampes ------------------------------------------------

    def _affiches(self, painter: QPainter, rect: QRectF) -> None:
        """Accroche les affiches de voyage au mur."""

        for cadre, (nom, image) in zip(self._rects_affiches(rect), self.affiches):

            dessiner_ombre(painter, cadre, rayon=3, diffusion=5, decalage=3, alpha=80)
            dessiner_affiche(painter, cadre, image=image)
            if self.nuit:
                painter.fillRect(cadre, QColor(8, 14, 24, 60))

            # Nom du pays sous le cadre
            legende = QRectF(
                cadre.left() - 8, cadre.bottom() + 5, cadre.width() + 16, 18
            )
            texte = ajuster_texte(
                painter,
                texte=nom,
                famille=police_titre(),
                largeur=legende.width(),
                taille_max=11,
                taille_min=7,
            )
            painter.setPen(QColor(self.palette["texte"]))
            painter.drawText(legende, Qt.AlignmentFlag.AlignCenter, texte)

    def _lampes(self, painter: QPainter, rect: QRectF) -> None:
        """Suspend deux lampes au lambrequin, allumées la nuit."""

        p = self.palette
        centre, rayon = self._geometrie_horloge(rect)
        haut = rect.top() + HAUTEUR_LAMBREQUIN - 6

        for sens in (-1, 1):

            x = centre.x() + sens * rayon * 1.75
            y = haut + 20

            if self.nuit:
                halo = QRadialGradient(QPointF(x, y + 9), rect.height() * 0.42)
                halo.setColorAt(0.0, QColor(255, 214, 138, 120))
                halo.setColorAt(0.35, QColor(255, 196, 110, 45))
                halo.setColorAt(1.0, QColor(255, 190, 100, 0))
                painter.fillRect(rect, halo)

            painter.setPen(QPen(QColor(p["fonte_foncee"]), 1.6))
            painter.drawLine(QPointF(x, haut), QPointF(x, y))

            # Globe puis abat-jour
            painter.setPen(QPen(QColor("#B98F45"), 0.6))
            painter.setBrush(QColor("#FFE7AE" if self.nuit else "#F7F1E0"))
            painter.drawEllipse(QPointF(x, y + 7), 5, 5)

            abat_jour = QPainterPath(QPointF(x - 3, y - 2))
            abat_jour.lineTo(x + 3, y - 2)
            abat_jour.lineTo(x + 13, y + 7)
            abat_jour.lineTo(x - 13, y + 7)
            abat_jour.closeSubpath()
            painter.setPen(QPen(QColor(p["fonte_foncee"]), 0.8))
            painter.setBrush(QColor(p["fonte"]))
            painter.drawPath(abat_jour)

    # 2.6 -- Horloge -----------------------------------------------------------

    def _horloge(self, painter: QPainter, rect: QRectF, heure: QTime) -> None:
        """Dessine l'horloge suspendue, réglée sur l'heure donnée."""

        p = self.palette
        centre, rayon = self._geometrie_horloge(rect)

        painter.save()

        # Potence
        painter.setPen(QPen(QColor(p["fonte_foncee"]), max(2.0, rayon * 0.1)))
        painter.drawLine(
            QPointF(centre.x(), rect.top() + HAUTEUR_LAMBREQUIN - 6),
            QPointF(centre.x(), centre.y() - rayon),
        )

        # Boîtier
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 45))
        painter.drawEllipse(centre + QPointF(3, 5), rayon * 1.12, rayon * 1.12)
        painter.setPen(QPen(QColor(p["fonte_foncee"]), 1))
        painter.setBrush(QColor(p["fonte"]))
        painter.drawEllipse(centre, rayon * 1.12, rayon * 1.12)

        # Cadran cerclé de laiton
        painter.setPen(QPen(QColor(p["laiton"]), max(1.2, rayon * 0.06)))
        painter.setBrush(QColor(p["cadran"]))
        painter.drawEllipse(centre, rayon * 0.96, rayon * 0.96)

        painter.translate(centre)

        def trait(angle, debut, fin, epaisseur, couleur="#2B2723"):
            """Trace un trait radial ; l'angle part de midi, sens horaire."""
            stylo = QPen(QColor(couleur), max(0.8, rayon * epaisseur))
            stylo.setCapStyle(Qt.PenCapStyle.FlatCap)
            painter.setPen(stylo)
            painter.save()
            painter.rotate(angle)
            painter.drawLine(QPointF(0, -rayon * debut), QPointF(0, -rayon * fin))
            painter.restore()

        # Graduations, plus fortes tous les quarts d'heure
        for i in range(12):
            quart = i % 3 == 0
            trait(i * 30, 0.66 if quart else 0.74, 0.86, 0.1 if quart else 0.05)

        # Aiguilles
        minutes = heure.hour() * 60 + heure.minute()
        trait(minutes / 2, -0.12, 0.48, 0.11)
        trait(heure.minute() * 6, -0.14, 0.76, 0.07)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#8A3E32"))
        painter.drawEllipse(QPointF(0, 0), rayon * 0.08, rayon * 0.08)

        painter.restore()

    # 2.7 -- Dessin principal --------------------------------------------------

    def _dessiner_fond(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine tous les éléments immobiles."""

        y_mur = self._y_quai(rect) if self.attente else rect.bottom()
        x_colonne = MARGE_COLONNE + LARGEUR_COLONNE / 2

        self._mur(painter, rect, y_mur)

        if self.attente:
            self._affiches(painter, rect)
            self._quai(painter, rect)
            hauteur_banc = max(20.0, min(44.0, rect.height() * 0.075))
            for proportion in (0.17, 0.83):
                self._banc(
                    painter,
                    rect.left() + rect.width() * proportion,
                    y_mur + 5,
                    hauteur_banc,
                )
            self._lampes(painter, rect)

        for x in (rect.left() + x_colonne, rect.right() - x_colonne):
            self._colonne(painter, x, rect.top(), y_mur + (6 if self.attente else 0))

    def peindre(self, painter: QPainter, rect: QRectF, echelle: float) -> None:
        """Dessine le décor dans ``rect``, à la densité ``echelle`` de l'écran."""

        if rect.width() < 1 or rect.height() < 1:
            return

        # Éléments immobiles
        clef = (rect.width(), rect.height(), echelle, self.nuit, self.attente)

        if self._clef_fond != clef:
            self._fond = QPixmap(
                math.ceil(rect.width() * echelle), math.ceil(rect.height() * echelle)
            )
            self._fond.setDevicePixelRatio(echelle)
            self._fond.fill(Qt.GlobalColor.transparent)

            rendu = QPainter(self._fond)
            rendu.setRenderHints(
                QPainter.RenderHint.Antialiasing
                | QPainter.RenderHint.SmoothPixmapTransform
            )
            cadre = QPainterPath()
            cadre.addRoundedRect(
                QRectF(0, 0, rect.width(), rect.height()), RAYON_COINS, RAYON_COINS
            )
            rendu.setClipPath(cadre)
            self._dessiner_fond(rendu, QRectF(0, 0, rect.width(), rect.height()))
            rendu.end()

            self._clef_fond = clef

        painter.drawPixmap(rect.topLeft(), self._fond)

        # Éléments mobiles
        if self.attente:
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setClipRect(rect)
            self._horloge(painter, rect, QTime.currentTime())

            train = self.rect_train(rect)
            circonference = 2 * math.pi * train.height() * 0.11
            self.train.peindre(
                painter,
                train,
                phase_roues=self.distance_train / circonference,
                tours_par_image=self.avance_train / circonference,
            )
            painter.restore()


# 3 -- Lambrequin --------------------------------------------------------------


def dessiner_lambrequin(painter: QPainter, largeur: float, nuit: bool) -> None:
    """Dessine la frise de bois découpée qui borde les marquises de gare."""

    p = PALETTES["nuit" if nuit else "jour"]
    bandeau = 11.0
    pointe = HAUTEUR_LAMBREQUIN - 4

    # Planches de largeur entière, réparties sur toute la longueur
    n = max(1, round(largeur / 18))
    pas = largeur / n

    frise = QPainterPath(QPointF(0, 0))
    frise.lineTo(largeur, 0)
    frise.lineTo(largeur, pointe - 8)
    for i in reversed(range(n)):
        frise.quadTo(
            QPointF((i + 0.95) * pas, pointe - 1), QPointF((i + 0.5) * pas, pointe)
        )
        frise.quadTo(
            QPointF((i + 0.05) * pas, pointe - 1), QPointF(i * pas, pointe - 8)
        )
    frise.closeSubpath()

    # Trous percés dans les planches
    for i in range(n):
        frise.addEllipse(QPointF((i + 0.5) * pas, pointe - 7), 2.1, 2.1)

    # Ombre portée sur ce qui défile dessous
    painter.setPen(Qt.PenStyle.NoPen)
    for decalage, alpha in ((4.0, 26), (2.5, 34), (1.2, 40)):
        painter.setBrush(QColor(0, 0, 0, alpha))
        painter.drawPath(frise.translated(0, decalage))

    # Bois peint
    zone = QRectF(0, 0, largeur, pointe)
    base = QColor(p["lambrequin"])
    painter.setBrush(
        degrade_vertical(zone, (0.0, base.lighter(112)), (1.0, base.darker(112)))
    )
    painter.setPen(QPen(base.darker(165), 0.9))
    painter.drawPath(frise)

    # Rainures entre les planches
    painter.setPen(QPen(_QColor_avec_alpha(base.darker(190), 150), 0.9))
    for i in range(1, n):
        painter.drawLine(QPointF(i * pas, bandeau), QPointF(i * pas, pointe - 9))

    # Bandeau supérieur et filet crème
    haut = QRectF(0, 0, largeur, bandeau)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(
        degrade_vertical(haut, (0.0, base.lighter(135)), (1.0, base.darker(125)))
    )
    painter.drawRect(haut)
    painter.fillRect(
        QRectF(0, bandeau - 2.2, largeur, 1.4), QColor(p["lambrequin_clair"])
    )

    # Vis de fixation
    n_vis = max(2, round(largeur / 150))
    for i in range(n_vis):
        dessiner_rivet(
            painter,
            QPointF(largeur * (i + 0.5) / n_vis, 4.6),
            1.9,
            RIVET_LAITON,
        )
