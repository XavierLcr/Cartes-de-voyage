################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_4                                #
# Onglet 4.4 – Pays visités le plus grand nombre de fois                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random
from datetime import datetime

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QImage, QPainter, QPen
from PyQt6.QtWidgets import QSizePolicy, QVBoxLayout, QWidget

from _0_Utilitaires._0_02_couleurs import (
    avec_alpha,
    degrade_horizontal,
    degrade_vertical,
    melanger,
)
from _0_Utilitaires._0_19_lieux_de_vie import garder_voyages
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_01_drapeau import Drapeau
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_02_calculs import (
    compter_voyages_par_pays,
    limiter_nombre_pays,
    resoudre_chemin_drapeau,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_03_theme import (
    ThemeLeveeDrapeaux,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_04_ciel import Ciel
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_05_sol import Sol
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_06_montagnes import (
    Montagnes,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_07_temple import (
    TempleGrec,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_08_bloc_marbre import (
    BlocMarbre,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    POLICES,
    dessiner_laurier,
)
from _4_Interface._4_3_Dessins._4_3_0_outils import polygone
from _4_Interface._4_3_Dessins._4_3_3_Ciel_vegetation._4_3_3_1_etoile import Etoiles
from _4_Interface._4_3_Dessins._4_3_3_Ciel_vegetation._4_3_3_2_etoile_filante import (
    EtoileFilante,
)
from _4_Interface._4_3_Dessins._4_3_3_Ciel_vegetation._4_3_3_3_cypres import (
    Cypres,
)
from _4_Interface._4_3_Dessins._4_3_3_Ciel_vegetation._4_3_3_4_olivier._4_3_3_4_olivier import (
    Olivier,
)


# 1 -- Widget graphique --------------------------------------------------------


class LeveeDrapeaux(QWidget):
    """
    Représentation du classement sous forme de drapeaux hissés à une hauteur
    proportionnelle au nombre de voyages.

    L'ensemble de la scène est dessiné dans le paintEvent du widget, à la
    résolution réelle de l'écran. Tout ce qui est immobile est conservé dans
    trois images (ciel, décor, premier plan) ; seuls les étoiles, les nuages,
    les flammes et les drapeaux sont redessinés en continu.
    """

    INTERVALLE_ANIMATION_MS = 30
    RAYON_COINS = 20
    LARGEUR_FONDU = 10
    MARGE = 18

    # Pied du temple et des oliviers, dans la hauteur du sol (0 = horizon)
    PIED_TEMPLE = 0.31
    PIED_OLIVIERS = 0.45

    def __init__(
        self,
        dossier_drapeaux: str,
        fct_traduction,
        palette_repli: list | None = None,
        proportion_sol: float = 0.4,
        parent=None,
    ):

        super().__init__(parent=parent)

        # Données générales
        self.fct_traduction = fct_traduction
        self.dossier_drapeaux = dossier_drapeaux
        self.proportion_sol = proportion_sol

        # Éléments de la scène
        self.theme = ThemeLeveeDrapeaux()
        self.ciel = Ciel()
        self.montagnes = Montagnes(
            proportion_hauteur=0.32, n_couches=3, graine=random.random()
        )
        self.temple = TempleGrec(
            proportion_largeur=0.74,
            proportion_hauteur=0.55,
            proportion_sol=proportion_sol,
            pied=self.PIED_TEMPLE,
            n_colonnes=4,
        )
        self.sol = Sol(
            proportion_hauteur=proportion_sol,
            # La voie dallée prolonge la travée centrale du temple
            largeur_voie=self.temple.largeur_travee,
            pied_temple=self.PIED_TEMPLE,
        )
        self.cypres = Cypres(
            n_par_cote=3,
            x_debut=0.022,
            x_fin=0.128,
            proportion_sol=proportion_sol * 0.955,
            hauteur_min=0.30,
            hauteur_max=0.42,
        )
        self.oliviers = [
            Olivier(mois=datetime.today().month, graine=random.random(), n_feuilles=500)
            for _ in range(2)
        ]
        self._etoiles = Etoiles(n=34, taille_min=0.008, taille_max=0.026)
        self._etoile_filante = EtoileFilante(
            intervalle_min=15,
            intervalle_max=60,
            duree_min=0.85,
            duree_max=1.4,
            graine=None,
        )

        # Pas d'étoile derrière le titre
        for etoile in self._etoiles.etoiles:
            if 0.18 < etoile["x_ratio"] < 0.82 and etoile["y_ratio"] < 0.17:
                etoile["y_ratio"] += 0.15

            # Ni devant la lune
            x_lune, y_lune = Ciel.ASTRE_HAUT
            if (
                abs(etoile["x_ratio"] - x_lune) < 0.055
                and abs(etoile["y_ratio"] - y_lune) < 0.095
            ):
                etoile["x_ratio"] -= 0.11

        self.palette_repli = palette_repli or [
            "#7DC8E8",
            "#E15759",
            "#59A14F",
            "#B07AA1",
            "#EDC948",
            "#76B7B2",
        ]

        # Données du graphique
        self.labels = []
        self.valeurs = []
        self.traductions = []
        self.drapeaux = []
        self.blocs_marbre = []

        # Images conservées d'un dessin à l'autre
        self._images = {}
        self._clef_images = None
        self._version_donnees = 0

        # Animation globale, active seulement quand l'onglet est visible
        self._temps_animation_ms = 0.0

        self._timer_animation = QTimer(self)
        self._timer_animation.setInterval(self.INTERVALLE_ANIMATION_MS)
        self._timer_animation.timeout.connect(self._animer)

        # Pendant un redimensionnement, le décor n'est refait qu'à la fin
        self._timer_taille = QTimer(self)
        self._timer_taille.setSingleShot(True)
        self._timer_taille.setInterval(150)
        self._timer_taille.timeout.connect(self.update)

        # Dimensionnement
        self.setMinimumHeight(300)

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

    # 1.1 -- Données -----------------------------------------------------------

    def set_donnees(
        self,
        labels: list,
        valeurs: list,
        traductions: list,
    ) -> None:
        """Crée les drapeaux correspondant aux données du classement."""

        self.labels = list(labels)
        self.valeurs = list(valeurs)
        self.traductions = list(traductions)

        self.drapeaux.clear()
        self.blocs_marbre.clear()

        valeur_max = max(self.valeurs, default=0)

        for i, (label, valeur) in enumerate(zip(self.labels, self.valeurs)):

            drapeau = Drapeau(
                chemin_image=resoudre_chemin_drapeau(self.dossier_drapeaux, str(label)),
                couleur_repli=self.palette_repli[i % len(self.palette_repli)],
                ratio=valeur / valeur_max if valeur_max > 0 else 0.0,
            )
            drapeau.demarrer_animation(duree_ms=900, delai_ms=i * 200)
            self.drapeaux.append(drapeau)

            unite = self.fct_traduction("voyage" if valeur <= 1 else "voyages")

            self.blocs_marbre.append(
                BlocMarbre(
                    texte=str(self.traductions[i]),
                    sous_texte=f"{int(valeur)} {unite}",
                    # Lauriers pour le pays le plus visité, ou les ex aequo
                    laurier=valeur == valeur_max,
                    graine=100 + i,
                )
            )

        self._temps_animation_ms = 0.0
        self._version_donnees += 1

        # Couleurs du moment : l'application peut rester ouverte longtemps
        self.theme.actualiser()

        self.update()

    # 1.2 -- Animation ---------------------------------------------------------

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.theme.actualiser()
        self._timer_animation.start()

    def hideEvent(self, event) -> None:
        self._timer_animation.stop()
        super().hideEvent(event)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self._images:
            self._timer_taille.start()

    def _animer(self) -> None:
        """Fait avancer simultanément toutes les animations."""

        delta_s = self.INTERVALLE_ANIMATION_MS / 1000

        self._temps_animation_ms += self.INTERVALLE_ANIMATION_MS

        # Le ciel suit l'heure tant que l'onglet reste ouvert
        if self._temps_animation_ms % 60_000 < self.INTERVALLE_ANIMATION_MS:
            self.theme.actualiser()

        for drapeau in self.drapeaux:
            drapeau.animer(temps_ecoule_ms=self._temps_animation_ms, delta_s=delta_s)

        self.temple.animer(delta_s)

        self.update()

    # 1.3 -- Géométrie ---------------------------------------------------------

    def _rect_scene(self) -> QRectF:
        """Rectangle utile du graphique."""

        return QRectF(
            self.MARGE,
            self.MARGE,
            max(0, self.width() - 2 * self.MARGE),
            max(0, self.height() - 2 * self.MARGE),
        )

    def _emplacements(self, rect_scene: QRectF) -> list[tuple[QRectF, QRectF]]:
        """
        Répartit les blocs et les drapeaux, un par case de même largeur.

        Renvoie, pour chaque pays, la face avant du bloc et le rectangle du
        drapeau. Le mât et le pavillon sont centrés ensemble sur le bloc.
        """

        n = len(self.blocs_marbre)

        if n == 0:
            return []

        marge = self.LARGEUR_FONDU + 4
        case = (rect_scene.width() - 2 * marge) / n

        hauteur = max(58.0, min(112.0, rect_scene.height() * 0.170))
        largeur = min(case * 0.88, hauteur * 2.4)
        y_bas = rect_scene.bottom() - rect_scene.height() * 0.040
        y_mat = rect_scene.top() + rect_scene.height() * 0.375

        fuite = self.sol.point_fuite(rect_scene)
        emplacements = []

        for i, bloc in enumerate(self.blocs_marbre):
            rect_bloc = QRectF(
                rect_scene.left() + marge + case * (i + 0.5) - largeur / 2,
                y_bas - hauteur,
                largeur,
                hauteur,
            )

            # Milieu du dessus du bloc, décalé par la perspective
            pied = bloc.point_dessus(rect_bloc, fuite, rect_bloc.center().x())
            largeur_drapeau = min(largeur * 0.84, (pied.y() - y_mat) * 0.62)

            emplacements.append(
                (
                    rect_bloc,
                    QRectF(
                        pied.x() - largeur_drapeau / 2,
                        y_mat,
                        largeur_drapeau,
                        pied.y() - y_mat,
                    ),
                )
            )

        return emplacements

    # 1.4 -- Titre -------------------------------------------------------------

    def _dessiner_titre(self, painter: QPainter, rect_scene: QRectF) -> None:
        """Dessine le titre, souligné de deux rameaux de laurier."""

        titre = self.fct_traduction("titre_graphique_n_voyages")

        if not titre:
            return

        texte = titre.upper()
        couleur = self.theme.couleur("titre_couleur")

        police = QFont()
        police.setFamilies(POLICES)
        police.setWeight(QFont.Weight.Bold)
        police.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 108)

        # Réduction de la police si le titre dépasse de la scène
        for taille in range(
            max(16, min(23, round(rect_scene.height() * 0.040))), 8, -1
        ):
            police.setPixelSize(taille)
            mesures = QFontMetricsF(police)
            if mesures.horizontalAdvance(texte) <= rect_scene.width() * 0.92:
                break

        rect_texte = QRectF(
            rect_scene.left(),
            rect_scene.top() + rect_scene.height() * 0.030,
            rect_scene.width(),
            mesures.height(),
        )

        painter.setFont(police)
        painter.setPen(couleur)
        painter.drawText(rect_texte, Qt.AlignmentFlag.AlignCenter, texte)

        # Ornement doré
        dore = self.theme.couleur("dore")
        centre = QPointF(rect_scene.center().x(), rect_texte.bottom() + taille * 0.55)
        longueur = taille * 2.6

        for cote in (-1, 1):
            dessiner_laurier(
                painter,
                centre + QPointF(cote * taille * 0.45, 0),
                centre + QPointF(cote * longueur * 0.55, taille * 0.30),
                centre + QPointF(cote * longueur, -taille * 0.10),
                taille * 0.50,
                dore,
                n_paires=6,
            )

        r = taille * 0.22
        painter.setPen(QPen(melanger(dore, "#4E3410", 0.5), 0.7))
        painter.setBrush(melanger(dore, "#FFF3C4", 0.4))
        painter.drawPolygon(
            polygone(
                (centre.x() - r, centre.y()),
                (centre.x(), centre.y() - r),
                (centre.x() + r, centre.y()),
                (centre.x(), centre.y() + r),
            )
        )

    # 1.5 -- Images conservées -------------------------------------------------

    def _creer_image(self, ratio: float, dessin=None) -> QImage:
        """Crée une image transparente de la taille du widget et y dessine."""

        image = QImage(
            math.ceil(self.width() * ratio),
            math.ceil(self.height() * ratio),
            QImage.Format.Format_ARGB32_Premultiplied,
        )
        image.fill(Qt.GlobalColor.transparent)

        if dessin is not None:
            image.setDevicePixelRatio(ratio)
            painter = QPainter(image)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            dessin(painter)
            painter.end()
            # Les images sont ensuite superposées pixel à pixel
            image.setDevicePixelRatio(1.0)

        return image

    def _voiler(self, image: QImage) -> None:
        """Accorde la végétation, aux couleurs fixes, à la lumière du moment."""

        voile = avec_alpha(
            self.theme.couleur("voile"), round(255 * self.theme.couleur("force_voile"))
        )
        painter = QPainter(image)
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceAtop)
        painter.fillRect(image.rect(), voile)
        painter.end()

    def _rects_oliviers(self, rect_scene: QRectF) -> list[QRectF]:
        """Place les deux oliviers de part et d'autre de l'escalier du temple."""

        # Entre le bord de la scène et le temple
        libre = rect_scene.width() * (1 - self.temple.proportion_largeur) / 2
        largeur = min(libre * 0.98, rect_scene.height() * 0.235)
        hauteur = largeur / Olivier.PROPORTION
        sol = self.sol.rect_sol(rect_scene)
        y_pied = sol.top() + sol.height() * self.PIED_OLIVIERS
        ecart = rect_scene.width() / 2 - libre * 0.56

        return [
            QRectF(
                rect_scene.center().x() + cote * ecart - largeur / 2,
                y_pied - hauteur,
                largeur,
                hauteur,
            )
            for cote in (-1, 1)
        ]

    def _creer_decor(self, rect_scene: QRectF, ratio: float) -> QImage:
        """Dessine tout ce qui se trouve entre le ciel et les blocs."""

        fuite = self.sol.point_fuite(rect_scene)
        rects_oliviers = self._rects_oliviers(rect_scene)

        def dessiner_cypres(painter: QPainter) -> None:
            painter.setClipRect(rect_scene)
            self.cypres.dessiner(painter=painter, rect_scene=rect_scene)

        def dessiner_oliviers(painter: QPainter) -> None:
            painter.setClipRect(rect_scene)
            for olivier, rect in zip(self.oliviers, rects_oliviers):
                olivier.dessiner(painter=painter, rect=rect)

        cypres = self._creer_image(ratio, dessiner_cypres)
        oliviers = self._creer_image(ratio, dessiner_oliviers)

        for vegetation in (cypres, oliviers):
            self._voiler(vegetation)
            vegetation.setDevicePixelRatio(ratio)

        def dessiner(painter: QPainter) -> None:
            self.montagnes.dessiner(
                painter=painter,
                rect_scene=rect_scene,
                theme=self.theme,
                proportion_sol=self.proportion_sol,
            )
            self.sol.dessiner(painter=painter, rect_scene=rect_scene, theme=self.theme)
            painter.drawImage(QPointF(0, 0), cypres)
            self.temple.dessiner(
                painter=painter, rect_scene=rect_scene, theme=self.theme, fuite=fuite
            )
            for rect in rects_oliviers:
                self.sol.dessiner_margelle(
                    painter=painter,
                    centre=QPointF(
                        rect.center().x(), rect.bottom() - rect.height() * 0.012
                    ),
                    rayon=rect.width() * 0.44,
                    theme=self.theme,
                )
            painter.drawImage(QPointF(0, 0), oliviers)

        return self._creer_image(ratio, dessiner)

    def _dessiner_premier_plan(self, painter: QPainter, rect_scene: QRectF) -> None:
        """Dessine le titre, les blocs de marbre et les mâts."""

        self._dessiner_titre(painter=painter, rect_scene=rect_scene)

        fuite = self.sol.point_fuite(rect_scene)
        emplacements = self._emplacements(rect_scene)

        # Même taille de gravure partout, sans laisser un nom très long réduire
        # tous les autres
        tailles = [
            bloc.taille_nom(rect_bloc)
            for bloc, (rect_bloc, _) in zip(self.blocs_marbre, emplacements)
        ]
        taille_nom = max(min(tailles), 0.70 * max(tailles)) if tailles else None

        for bloc, (rect_bloc, _) in zip(self.blocs_marbre, emplacements):
            bloc.dessiner(
                painter=painter,
                rect=rect_bloc,
                theme=self.theme,
                fuite=fuite,
                taille_nom=taille_nom,
            )

        for drapeau, (_, rect_drapeau) in zip(self.drapeaux, emplacements):
            drapeau.dessiner_mat(painter=painter, rect=rect_drapeau)

    def _dessiner_masque(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine le masque des bords : coins arrondis et fondu progressif."""

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255))
        painter.drawRoundedRect(rect, self.RAYON_COINS, self.RAYON_COINS)

        fondu = min(self.LARGEUR_FONDU, rect.width() / 2, rect.height() / 2)

        if fondu <= 0:
            return

        # Chaque dégradé multiplie l'opacité du masque
        painter.setCompositionMode(
            QPainter.CompositionMode.CompositionMode_DestinationIn
        )

        for createur, part in (
            (degrade_horizontal, fondu / rect.width()),
            (degrade_vertical, fondu / rect.height()),
        ):
            etapes = ((0.0, 0), (0.25, 25), (0.60, 140), (1.0, 255))
            painter.fillRect(
                rect,
                createur(
                    rect,
                    *((part * t, QColor(255, 255, 255, a)) for t, a in etapes),
                    *((1 - part * t, QColor(255, 255, 255, a)) for t, a in etapes),
                ),
            )

    def _actualiser_images(self, rect_scene: QRectF, ratio: float) -> None:
        """Refait les images conservées qui ne sont plus à jour."""

        clef_scene = (self.width(), self.height(), ratio, self.theme.signature())
        clef = (clef_scene, self._version_donnees)

        if clef == self._clef_images:
            return

        # Le décor ne dépend pas des pays affichés
        if self._clef_images is None or self._clef_images[0] != clef_scene:
            self._images = {
                "ciel": self._creer_image(
                    ratio, lambda p: self.ciel.dessiner(p, rect_scene, self.theme)
                ),
                "decor": self._creer_decor(rect_scene, ratio),
                "masque": self._creer_image(
                    ratio, lambda p: self._dessiner_masque(p, rect_scene)
                ),
                "scene": self._creer_image(ratio),
            }

        self._images["premier_plan"] = self._creer_image(
            ratio, lambda p: self._dessiner_premier_plan(p, rect_scene)
        )
        self._clef_images = clef

    # 1.6 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event) -> None:

        rect_scene = self._rect_scene()

        if rect_scene.isEmpty():
            return

        # Fenêtre en cours de redimensionnement : l'image précédente est étirée
        if self._images and self._timer_taille.isActive():
            painter = QPainter(self)
            painter.drawImage(QRectF(self.rect()), self._images["scene"])
            painter.end()
            return

        ratio = self.devicePixelRatioF()
        self._actualiser_images(rect_scene, ratio)

        # La scène est assemblée en pixels de l'écran ; les éléments animés sont
        # dessinés entre les images, dans les unités du widget
        scene = self._images["scene"]
        scene.setDevicePixelRatio(1.0)

        painter = QPainter(scene)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_Source)
        painter.drawImage(0, 0, self._images["ciel"])
        painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceOver)

        # Étoiles (la nuit seulement), étoile filante et nuages
        painter.save()
        painter.scale(ratio, ratio)
        self._etoiles.dessiner_etoiles(
            painter=painter,
            rect=rect_scene,
            side=min(self.width(), self.height()),
            opacite=self.theme.couleur("nuit"),
        )
        self._etoile_filante.dessiner(
            painter=painter,
            rect_scene=rect_scene,
            nuit=self.theme.couleur("nuit"),
        )
        self.ciel.dessiner_nuages(painter, rect_scene, self.theme, ratio)
        painter.restore()

        # Montagnes, sol, végétation et temple, puis ses flammes
        painter.drawImage(0, 0, self._images["decor"])
        painter.save()
        painter.scale(ratio, ratio)
        self.temple.dessiner_flammes(painter, rect_scene, self.theme)
        painter.restore()

        # Titre, blocs et mâts, puis pavillons
        painter.drawImage(0, 0, self._images["premier_plan"])
        painter.save()
        painter.scale(ratio, ratio)
        for drapeau, (_, rect_drapeau) in zip(
            self.drapeaux, self._emplacements(rect_scene)
        ):
            drapeau.dessiner_pavillon(painter, rect_drapeau, ratio)
        painter.restore()

        # Coins arrondis et bords fondus
        painter.setCompositionMode(
            QPainter.CompositionMode.CompositionMode_DestinationIn
        )
        painter.drawImage(0, 0, self._images["masque"])
        painter.end()

        # Dessin final sur le widget
        scene.setDevicePixelRatio(ratio)
        painter = QPainter(self)
        painter.drawImage(QPointF(0, 0), scene)
        painter.end()


# 2 -- Classe principale -------------------------------------------------------


class PaysLesPlusVisites(QWidget):
    """Page des pays visités le plus grand nombre de fois."""

    def __init__(
        self,
        constantes,
        fct_traduction,
        parent=None,
    ):

        super().__init__(parent=parent)

        # Variables globales
        self.langue = "français"
        self.fct_traduction = fct_traduction

        self.voyages = {}

        self.n_pays = 5
        self.n_pays_limite_type = True

        self.pays_trad = constantes.pays_differentes_langues
        self.direction_donnees_drapeaux = constantes.direction_donnees_drapeaux

        self.agreger = True

        # Style par défaut
        self.style = 1
        self.teinte = None
        self.nuances = {}

        # Widget graphique, créé une seule fois
        self.graphique = LeveeDrapeaux(
            dossier_drapeaux=self.direction_donnees_drapeaux,
            fct_traduction=self.fct_traduction,
        )

        # Layout principal
        self.layout = QVBoxLayout(self)

        self.layout.setContentsMargins(
            0,
            0,
            0,
            0,
        )

        self.layout.addWidget(self.graphique)

    # 2.1 -- Paramètres --------------------------------------------------------

    def set_langue(
        self,
        langue: str,
    ) -> None:
        """Change la langue des noms de pays."""
        self.langue = langue
        self.creer_graphique()

    def set_voyages(
        self,
        voyages: dict,
    ) -> None:
        """Change les voyages, sans compter les lieux habités."""

        # Le pays où l'on habite ne compte pas comme une visite.
        self.voyages = garder_voyages(voyages)
        self.creer_graphique()

    def set_style(
        self,
        style,
        teinte,
        nuances,
    ) -> None:
        """Accorde la page au style de l'application."""

        self.style = style
        self.teinte = teinte
        self.nuances = nuances

        # Pour l'instant, le style n'est pas utilisé directement par
        # LeveeDrapeaux. Un simple repaint suffit donc.
        self.graphique.update()

    # 2.2 -- Mise à jour du graphique ------------------------------------------

    def creer_graphique(self) -> None:
        """Calcule le classement, et le donne à la scène."""

        # Si aucun voyage n'est disponible, on vide simplement le graphique.
        if not self.voyages:

            self.graphique.set_donnees(
                labels=[],
                valeurs=[],
                traductions=[],
            )

            return

        # Calcul du classement des pays
        df_temp = compter_voyages_par_pays(
            dictionnaire_voyages=self.voyages,
            traductions=self.pays_trad,
            langue=self.langue,
        ).pipe(
            limiter_nombre_pays,
            n=self.n_pays,
            type=self.n_pays_limite_type,
            agreger=self.agreger,
        )

        # Mise à jour du widget existant
        self.graphique.set_donnees(
            labels=df_temp["pays"].to_list(),
            valeurs=df_temp["N"].to_list(),
            traductions=df_temp["pays_traduction"].to_list(),
        )
