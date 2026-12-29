################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_4                                #
# Onglet 4.4.1 – Classe graphique – Drapeau animé                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QPen

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade_horizontal,
    degrade_vertical,
    polygone,
)


# 1 -- Classe de création d'un drapeau -----------------------------------------


class Drapeau:
    """
    Représente un drapeau complet : mât de bronze, drisse et pavillon animé.

    La classe ne possède pas sa propre surface graphique. Le mât, fixe, et le
    pavillon, animé, se dessinent séparément dans le QPainter du widget hôte :
    le premier peut ainsi être conservé avec le reste du décor.
    """

    # Réglages de l'ondulation
    AMPLITUDE = 0.060  # en part de la hauteur du pavillon
    N_ONDES = 1.45
    VITESSE = 5.0  # en radians par seconde

    # Hauteur maximale du pavillon, en part de la largeur disponible
    HAUTEUR_MAX = 0.64

    # Les fichiers font 2 560 pixels de large, soit 17 Mo une fois ouverts :
    # l'image est réduite dès le chargement
    LARGEUR_IMAGE_MAX = 800

    def __init__(
        self,
        chemin_image: str | None,
        couleur_repli: str,
        ratio: float,
    ) -> None:

        # Hauteur du hissage : 1 en haut du mât
        self.ratio = max(0.0, min(1.0, ratio))

        # Image du pavillon, ou simple étoffe de couleur
        self.image = QImage(chemin_image) if chemin_image else QImage()

        if self.image.isNull():
            self.image = QImage(30, 20, QImage.Format.Format_ARGB32_Premultiplied)
            self.image.fill(QColor(couleur_repli))

        self._proportion = self.image.width() / self.image.height()

        if self.image.width() > self.LARGEUR_IMAGE_MAX:
            self.image = self.image.scaledToWidth(
                self.LARGEUR_IMAGE_MAX, Qt.TransformationMode.SmoothTransformation
            )

        # Pixels du pavillon à la taille affichée
        self._taille_tissu = None
        self._tissu = None
        self._tampon = None

        # État de l'animation
        self._progression_hissage = 0.0
        self._phase = 0.0
        self._delai_ms = 0
        self._duree_ms = 900

    # 1.1 -- Gestion de l'animation --------------------------------------------

    def demarrer_animation(self, delai_ms: int = 0, duree_ms: int = 900) -> None:
        """Réinitialise les paramètres de l'animation de hissage."""

        self._progression_hissage = 0.0
        self._phase = 0.0

        self._delai_ms = max(0, int(delai_ms))
        self._duree_ms = max(1, int(duree_ms))

    def animer(self, temps_ecoule_ms: float, delta_s: float) -> None:
        """
        Met à jour l'état du drapeau.

        `temps_ecoule_ms` correspond au temps écoulé depuis le lancement
        global des animations.
        """

        if temps_ecoule_ms < self._delai_ms:
            return

        # Hissage, de plus en plus lent en approchant du but
        progression = min(1.0, (temps_ecoule_ms - self._delai_ms) / self._duree_ms)
        self._progression_hissage = 1.0 - (1.0 - progression) ** 3

        # Ondulation du tissu
        self._phase += self.VITESSE * delta_s

    # 1.2 -- Mât ---------------------------------------------------------------

    @staticmethod
    def _largeur_mat(rect: QRectF) -> float:
        """Épaisseur du mât à sa base."""

        return max(3.2, min(rect.width() * 0.046, rect.height() * 0.030))

    def dessiner_mat(self, painter: QPainter, rect: QRectF) -> None:
        """
        Dessine le mât, sa douille, son pommeau et sa drisse.

        rect : le mât occupe le bord gauche, du pied au sommet du pommeau, et
        le pavillon se déploie jusqu'au bord droit.
        """

        x, y_bas = rect.left(), rect.bottom()
        largeur = self._largeur_mat(rect)
        rayon = largeur * 0.95
        y_haut = rect.top() + rayon * 3.0

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # Ombre du pied sur le marbre
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(30, 25, 30, 70))
        painter.drawEllipse(
            QPointF(x + largeur * 0.8, y_bas), largeur * 2.6, largeur * 0.75
        )

        def bronze(demi_largeur: float):
            return degrade_horizontal(
                QRectF(x - demi_largeur, 0, 2 * demi_largeur, 1),
                (0.0, "#5E3F1C"),
                (0.28, "#C99A54"),
                (0.42, "#F7DFA8"),
                (0.62, "#A9783A"),
                (1.0, "#4A2F15"),
            )

        contour = QPen(QColor(52, 32, 14, 190), 0.6)

        # Mât légèrement effilé
        painter.setPen(contour)
        painter.setBrush(bronze(largeur / 2))
        painter.drawPolygon(
            polygone(
                (x - largeur * 0.36, y_haut),
                (x + largeur * 0.36, y_haut),
                (x + largeur * 0.50, y_bas),
                (x - largeur * 0.50, y_bas),
            )
        )

        # Douille à trois anneaux
        for demi, y, hauteur in (
            (1.75, 0.55, 0.95),
            (1.25, -0.35, 0.90),
            (0.90, -2.10, 1.80),
        ):
            painter.setBrush(bronze(largeur * demi))
            painter.drawRoundedRect(
                QRectF(
                    x - largeur * demi,
                    y_bas + largeur * (y - 0.45),
                    2 * largeur * demi,
                    largeur * hauteur,
                ),
                largeur * 0.28,
                largeur * 0.28,
            )

        # Drisse, tendue entre la poulie et le taquet
        x_drisse = x + largeur * 0.95
        painter.setPen(QPen(QColor(92, 74, 54, 170), 0.8))
        painter.drawLine(
            QPointF(x + largeur * 0.4, y_haut + largeur * 0.5),
            QPointF(x_drisse, y_haut + largeur * 1.6),
        )
        painter.drawLine(
            QPointF(x_drisse, y_haut + largeur * 1.6),
            QPointF(x_drisse, y_bas - largeur * 5.0),
        )
        painter.drawLine(
            QPointF(x_drisse, y_bas - largeur * 5.0),
            QPointF(x + largeur * 0.4, y_bas - largeur * 4.0),
        )

        # Pommeau doré, sur sa collerette
        painter.setPen(contour)
        painter.setBrush(bronze(largeur * 0.8))
        painter.drawRoundedRect(
            QRectF(x - largeur * 0.8, y_haut - rayon * 0.3, largeur * 1.6, rayon * 0.6),
            rayon * 0.2,
            rayon * 0.2,
        )
        boule = QRectF(x - rayon * 1.25, y_haut - rayon * 2.7, rayon * 2.5, rayon * 2.5)
        painter.setBrush(
            degrade_vertical(
                boule, (0.0, "#FCE9A9"), (0.42, "#DDAE48"), (1.0, "#8A5E1C")
            )
        )
        painter.drawEllipse(boule)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 252, 230, 210))
        painter.drawEllipse(
            boule.center() - QPointF(rayon * 0.42, rayon * 0.45),
            rayon * 0.34,
            rayon * 0.26,
        )

        painter.restore()

    # 1.3 -- Pavillon ----------------------------------------------------------

    def _preparer_tissu(self, largeur: int, hauteur: int, marge: int) -> None:
        """
        Met le pavillon à la taille affichée, sous forme de tableau de pixels.

        Les lignes vides ajoutées en haut et en bas laissent la place à
        l'ondulation et adoucissent les bords.
        """

        image = self.image.scaled(
            largeur,
            hauteur,
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        ).convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)

        # À quatre octets par pixel, les lignes d'une QImage se suivent sans vide
        pixels = np.frombuffer(
            image.constBits().asstring(image.sizeInBytes()), dtype=np.uint8
        ).reshape(hauteur, largeur, 4)

        # Le double de la marge : l'onde peut puiser une amplitude plus loin
        tissu = np.zeros((hauteur + 4 * marge, largeur, 4), dtype=np.uint8)
        tissu[2 * marge : 2 * marge + hauteur] = pixels

        # Ourlet : un liseré sombre détache les drapeaux clairs du décor
        for bord in (
            tissu[2 * marge],
            tissu[2 * marge + hauteur - 1],
            tissu[2 * marge : 2 * marge + hauteur, -1],
        ):
            bord[:, :3] = bord[:, :3] * 0.72

        t = np.arange(largeur, dtype=np.float32) / largeur

        self._taille_tissu = (largeur, hauteur)
        self._tissu = tissu.reshape(-1, 4).view(np.uint32).ravel()
        self._t = t
        self._amplitude = self.AMPLITUDE * hauteur * t**0.75

        # Pour chaque pixel affiché, rang du pixel d'étoffe quand rien ne bouge
        self._rangs = np.arange(
            marge * largeur, (hauteur + 3 * marge) * largeur, dtype=np.intp
        ).reshape(-1, largeur)

        # Plis en biais, comme sur une étoffe tenue par un seul côté
        biais = 0.75 * np.arange(hauteur + 2 * marge, dtype=np.float32) / hauteur
        self._cos_biais, self._sin_biais = np.cos(biais), np.sin(biais)

    def _onduler(self) -> QImage:
        """
        Déforme le pavillon selon l'onde du moment et ombre ses plis.

        Le calcul est fait en nombres entiers (256 vaut 1), bien plus rapides :
        il est répété pour chaque drapeau à chaque image.
        """

        largeur = self._taille_tissu[0]
        angle = 2 * math.pi * self.N_ONDES * self._t - self._phase
        decalage = self._amplitude * np.sin(angle)

        # Chaque colonne glisse d'un nombre décimal de pixels : mélange des deux
        # pixels voisins
        entier = np.floor(decalage).astype(np.intp)
        reste = ((decalage - entier) * 256).astype(np.uint16)[None, :, None]
        rangs = self._rangs - entier * largeur

        def puiser(rangs: np.ndarray) -> np.ndarray:
            pixels = self._tissu.take(rangs)
            return pixels.view(np.uint8).reshape(*rangs.shape, 4).astype(np.uint16)

        pixels = puiser(rangs) * (256 - reste)
        pixels += puiser(rangs - largeur) * reste
        pixels >>= 8

        # Lumière venant de la gauche : un versant du pli clair, l'autre sombre
        force = 0.35 + 0.65 * self._t
        relief = np.outer(self._cos_biais, np.cos(angle) * force)
        relief -= np.outer(self._sin_biais, np.sin(angle) * force)
        eclat = (np.maximum(-relief, 0) * 44).astype(np.uint16)
        ombre = (np.maximum(relief, 0) * 51).astype(np.uint16)

        opacite = pixels[..., 3].copy()
        pixels *= (256 - eclat - ombre)[..., None]
        pixels += (opacite * eclat)[..., None]
        pixels >>= 8
        pixels[..., 3] = opacite

        # Le tableau doit rester en vie tant que l'image l'utilise
        self._tampon = pixels.astype(np.uint8)

        return QImage(
            self._tampon.data,
            largeur,
            self._tampon.shape[0],
            largeur * 4,
            QImage.Format.Format_ARGB32_Premultiplied,
        )

    def dessiner_pavillon(
        self, painter: QPainter, rect: QRectF, ratio: float = 1.0
    ) -> None:
        """
        Dessine le pavillon à sa hauteur du moment.

        rect : même rectangle que pour le mât.
        ratio : nombre de pixels de l'écran par unité de dessin.
        """

        if self._progression_hissage <= 0.01:
            return

        largeur_mat = self._largeur_mat(rect)
        x = rect.left() + largeur_mat * 0.5
        largeur_libre = rect.right() - x
        hauteur_max = largeur_libre * self.HAUTEUR_MAX

        # Le format officiel de chaque drapeau est respecté
        largeur = min(largeur_libre, hauteur_max * self._proportion)
        hauteur = largeur / self._proportion

        # Les sommets sont alignés entre drapeaux de même valeur
        y_max = rect.top() + largeur_mat * 4.2
        y_min = rect.bottom() - largeur_mat * 3.2 - hauteur_max
        y = y_min + (y_max - y_min) * self.ratio * self._progression_hissage

        # -- Mise à la taille, seulement si elle a changé -----------------------

        l_px, h_px = max(2, round(largeur * ratio)), max(2, round(hauteur * ratio))
        marge = math.ceil(self.AMPLITUDE * h_px) + 2

        if self._taille_tissu != (l_px, h_px):
            self._preparer_tissu(l_px, h_px, marge)

        image = self._onduler()
        image.setDevicePixelRatio(ratio)

        # Position arrondie au pixel de l'écran, pour une image nette
        x = round(x * ratio) / ratio
        y = round(y * ratio) / ratio

        painter.drawImage(QPointF(x, y - marge / ratio), image)

        # Anneaux de bronze qui tiennent le pavillon à la drisse
        painter.setPen(QPen(QColor("#4A2F15"), 0.6))
        painter.setBrush(QColor("#E3BC6C"))
        for y_anneau in (y + hauteur * 0.07, y + hauteur * 0.93):
            painter.drawEllipse(
                QPointF(x + largeur_mat * 0.15, y_anneau),
                largeur_mat * 0.42,
                largeur_mat * 0.34,
            )
