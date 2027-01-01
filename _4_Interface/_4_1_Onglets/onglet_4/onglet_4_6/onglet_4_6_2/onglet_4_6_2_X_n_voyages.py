################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.X – Nombre de voyages                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import time
from collections.abc import Callable
from datetime import date

from PyQt6.QtCore import (
    QEasingCurve,
    QPointF,
    QPropertyAnimation,
    QRectF,
    QSize,
    QSizeF,
    Qt,
    QTimer,
    pyqtProperty,
)
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QSizePolicy, QToolTip, QWidget

from _0_Utilitaires._0_2_fonctions_graphiques import dessiner_image_mobile
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import ombre_onglet_4_6
from _0_Utilitaires._0_15_dates import dans
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_1_theme import (
    CompteurTheme,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_6_ciel import (
    CielMarin,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_1_calculs import (
    departs_proches,
    voyages_par_annee,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_3_cote import (
    Cote,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_4_mer import (
    Mer,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_5_port import (
    Port,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_6_bouees import (
    Chenal,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_7_pancarte import (
    Pancarte,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_8_poissons import (
    Poissons,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_9_bagages import (
    Bagages,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import translucide
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_7_voilier import (
    _dessiner_voilier,
)
from _4_Interface._4_3_Dessins._4_3_8_Fetes._4_3_8_2_feu_d_artifice import FeuDArtifice
from _4_Interface._4_3_Dessins._4_3_8_Fetes._4_3_8_3_pere_noel import VolDuPereNoel


# 1 -- Classe du nombre de voyages ---------------------------------------------


class NombreVoyagesAnnu(QWidget):
    """
    Nombre de voyages effectués, sous la forme d'un port.

    - Un voilier porte le total sur sa grand-voile. Il traverse lentement la
      carte, sort à droite et revient à gauche.
    - Une pancarte de bois flotté, plantée dans l'eau, dit ce que l'on compte.
    - Chaque ponton en bois est une année : sa longueur donne le nombre de
      voyages, rappelé par une pancarte suspendue au bout.
    - Une valise attend sur le quai quand un voyage commence dans moins d'un mois.
    - Deux bouées marquent l'entrée du port, et de temps en temps un poisson
      vient à la surface ou saute hors de l'eau.
    - Au Nouvel An, un feu d'artifice est tiré la nuit derrière les collines. À
      Noël, le père Noël traverse le ciel dans son traîneau.

    Le ciel et ses couleurs sont ceux de la plage voisine : ils suivent l'heure.
    Les mouvements sont lents, pour ne pas distraire de la lecture. La scène est
    donc découpée en couches : ce qui est fixe est gardé en image, et ce qui se
    balance à peine n'est redessiné qu'une image sur deux.
    """

    INTERVALLE_ANIMATION_MS = 40

    # Ce qui se balance à peine est redessiné à tour de rôle, une image sur deux
    TOURS = ("voilier", "pres")

    # Les couleurs suivent l'heure : elles sont recalculées toutes les minutes
    INTERVALLE_COULEURS_S = 60

    # Les pontons s'allongent un peu plus lentement que ne défile un nombre
    FACTEUR_VALEURS = 1.5

    # Traversée du voilier : durée en secondes, et position à l'ouverture de
    # l'onglet, en part de la traversée. Il va moins vite au milieu de la carte
    # que près des bords, où le total est en partie caché.
    TRAVERSEE_S = 52
    DEPART = 0.43
    RALENTI = 0.66

    # Milieu de la coque dans l'image du voilier, en parts de sa longueur
    PIED_VOILIER = QPointF(0.62, 1.08)

    # Route du voilier, en part de la hauteur, et lueur du ciel, en part de la
    # largeur
    Y_VOILIER = 0.505
    X_LUEUR = 0.36

    # Noms de voyages affichés au plus dans l'infobulle d'une année
    N_NOMS_MAX = 20

    def __init__(
        self,
        fonction_traduction,
        parent: QWidget | None = None,
        duree_animation: int = 1000,
        n_annees: int = 6,
        fete: str | None = None,
        ecritures: dict | None = None,
        charger_drapeau: Callable[[str], QPixmap | None] = lambda pays: None,
    ) -> None:
        """
        fete : ce qui se passe dans le ciel ce jour-là, « port » des fêtes.
        ecritures : écriture des dates et des durées dans chaque langue.
        """

        super().__init__(parent)

        self.fonction_traduction = fonction_traduction
        self.duree_animation = duree_animation
        self.n_annees = n_annees
        self.ecritures = ecritures or {}
        self.langue, self.nom_langue = "français", ""

        # Valeurs demandées, de départ et affichées : le total, puis les années
        self._annees = voyages_par_annee({}, n_annees)
        self._cibles = [0] * (n_annees + 1)
        self._departs = [0.0] * (n_annees + 1)
        self._valeurs = [0.0] * (n_annees + 1)
        self._echelle = 0.0
        self._progression = 1.0
        self._route = self.DEPART

        # Éléments de la scène
        self._ciel = CielMarin()
        self._port = Port()
        self._cote = Cote(horizon=Port.HORIZON)
        self._mer = Mer(horizon=Port.HORIZON, quai=Port.QUAI)
        self._chenal = Chenal()
        self._pancarte = Pancarte()
        self._poissons = Poissons()
        self._bagages = Bagages(charger_drapeau)
        self._feu = FeuDArtifice() if fete == "feu d'artifice" else None
        self._pere_noel = VolDuPereNoel() if fete == "père Noël" else None

        # Images des couches : nom -> (clé, image), et numéro de leur version
        self._couches = {}
        self._versions = dict.fromkeys(self.TOURS, 0)
        self._tour = 0

        self.setMouseTracking(True)
        self.setMinimumSize(140, 90)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Animations
        self._timer = QTimer(self)
        self._timer.setInterval(self.INTERVALLE_ANIMATION_MS)
        self._timer.timeout.connect(self._animer)
        self._instant = self._instant_couleurs = time.monotonic()
        self._temps = 0.0

        self._anim = QPropertyAnimation(self, b"progression", self)
        self._anim.setDuration(max(1, round(duree_animation * self.FACTEUR_VALEURS)))
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)

        self.set_langue()
        self.set_style()

    # 1.1 -- Propriété animable ------------------------------------------------

    def _get_progression(self) -> float:
        return self._progression

    def _set_progression(self, progression: float) -> None:
        self._progression = progression

        adoucir = QEasingCurve(QEasingCurve.Type.InOutCubic).valueForProgress
        n = len(self._cibles)
        self._valeurs = []
        for i, (depart, cible) in enumerate(
            zip(self._departs, self._cibles, strict=True)
        ):
            # Le total monte tout du long ; les pontons avancent l'un après l'autre
            retard = 0.40 * (i - 1) / (n - 1) if i else 0.0
            part = adoucir(min(1.0, max(0.0, (progression - retard) / (1 - 0.40))))
            self._valeurs.append(depart + (cible - depart) * part)

        # L'échelle passe de l'ancienne à la nouvelle : au premier affichage, elle
        # est tout de suite la bonne, et aucun ponton ne dépasse sa longueur
        ancienne, nouvelle = max(self._departs[1:]), max(self._cibles[1:])
        self._echelle = max(
            nouvelle + ((ancienne or nouvelle) - nouvelle) * (1 - adoucir(progression)),
            *self._valeurs[1:],
        )

        # Le nombre et les pontons changent : leurs couches suivent aussitôt.
        # L'image, elle, est rafraîchie par l'animation continue
        self._versions["voilier"] += 1
        self._versions["pres"] += 1

    progression = pyqtProperty(float, _get_progression, _set_progression)

    # 1.2 -- Données et réglages -----------------------------------------------

    def set_voyages(self, voyages: dict, a_venir: dict | None = None) -> None:
        """
        Change les voyages : les pontons s'allongent ou se raccourcissent.

        a_venir : voyages pas encore commencés, qui ne sont pas comptés.
        """

        self._bagages.departs = departs_proches(a_venir or {}, date.today())
        self.update()

        self._annees = voyages_par_annee(voyages, self.n_annees)
        cibles = [len(voyages), *(len(noms) for noms in self._annees.values())]
        if cibles == self._cibles:
            return

        self._lancer(departs=list(self._valeurs), cibles=cibles)

    def relancer_animation(self) -> None:
        """Rejoue la pose des planches."""

        self._lancer(departs=[0.0] * len(self._cibles), cibles=self._cibles)

    def _lancer(self, departs: list, cibles: list) -> None:
        """Anime le total et les pontons ; le voilier garde son cap."""

        self._anim.stop()
        self._departs, self._cibles = departs, cibles
        self._anim.start()

    def set_langue(self, langue: str = "français", nom_langue: str = "") -> None:
        """nom_langue : nom de la langue dans cette langue."""

        self.langue, self.nom_langue = langue, nom_langue
        self.texte_etiquette = self.fonction_traduction("4_6_3_voyages_effectues")
        self.update()

    def set_style(self, style: int | None = None, nuances=None, teintes=None) -> None:
        """La scène suit l'heure ; seule l'ombre dépend du thème choisi."""

        self._PALETTE = CompteurTheme()._PALETTE
        if style is not None:
            self.setGraphicsEffect(ombre_onglet_4_6(style=style, parent=self))
        self.update()

    def sizeHint(self) -> QSize:
        return QSize(240, 150)

    # 1.3 -- Animation continue ------------------------------------------------

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._PALETTE = CompteurTheme()._PALETTE
        self._instant = self._instant_couleurs = time.monotonic()
        # À l'ouverture de l'onglet, le total est bien en vue
        self._route = self.DEPART
        self._poissons.reposer()
        if self._pere_noel:
            self._pere_noel.reposer()
        self._timer.start()

    def hideEvent(self, event) -> None:
        self._timer.stop()
        super().hideEvent(event)

    def _animer(self) -> None:
        """Fait avancer la scène du temps réellement écoulé."""

        maintenant = time.monotonic()
        delta_s = min(0.1, maintenant - self._instant)
        self._instant = maintenant
        self._temps += delta_s

        if maintenant - self._instant_couleurs > self.INTERVALLE_COULEURS_S:
            self._instant_couleurs = maintenant
            self._PALETTE = CompteurTheme()._PALETTE

        self._avancer_ciel(delta_s)
        self._port.avancer(delta_s)
        self._cote.avancer(delta_s)
        self._mer.avancer(delta_s)
        self._route += delta_s / self.TRAVERSEE_S
        rect = self._rect_carte()
        self._poissons.avancer(delta_s, rect, Port.cote(rect), self._eau_libre)
        self._tour = (self._tour + 1) % len(self.TOURS)
        self._versions[self.TOURS[self._tour]] += 1
        self.update()

    def _avancer_ciel(self, delta_s: float) -> None:
        """Fait avancer la mouette et, les jours de fête, ce qui partage le ciel."""

        if self._pere_noel:
            self._pere_noel.avancer(delta_s, libre=not self._ciel.mouette_en_vol)
        self._ciel.avancer(
            delta_s, libre=not (self._pere_noel and self._pere_noel.en_vol)
        )
        if self._feu:
            # Les bouquets s'ouvrent à l'écart de l'endroit où sera la voile
            rect = self._rect_carte()
            x, taille, *_ = self._place_voilier(rect, dans_s=1.5)
            x, demi = (x - rect.left()) / rect.width(), 0.42 * taille / rect.width()
            self._feu.avancer(delta_s, cache=(x - demi, x + demi))

    # 1.4 -- Place du voilier et des poissons ----------------------------------

    def _place_voilier(
        self, rect: QRectF, dans_s: float = 0.0
    ) -> tuple[float, float, float, float]:
        """
        Abscisse du voilier, sa longueur, celle de sa boucle et son parcours.

        dans_s : pour savoir où il sera dans quelques secondes.
        """

        taille = min(rect.height() * 0.50, rect.width() * 0.40)

        # Il ne revient à gauche qu'une fois tout à fait sorti à droite
        boucle = rect.width() + taille * 1.25
        tours, part = divmod(self._route + dans_s / self.TRAVERSEE_S, 1.0)
        part += self.RALENTI * math.sin(math.tau * part) / math.tau
        x = rect.left() - taille * 0.68 + boucle * part

        return x, taille, boucle, boucle * (tours + part)

    def _eau_libre(
        self,
        plan: str,
        y: float,
        emprise: tuple[float, float],
        sommet: float,
        duree_s: float,
    ) -> bool:
        """
        Dit si un poisson peut se montrer sans rien heurter.

        plan : "loin" ou "pres", derrière ou devant la route du voilier ;
        y : ordonnée de l'eau où il nage ;
        emprise : abscisses entre lesquelles il reste ;
        sommet : ordonnée la plus haute qu'il atteint ;
        duree_s : temps pendant lequel l'eau doit rester libre.
        """

        rect = self._rect_carte()
        cote = Port.cote(rect)
        debut, fin = emprise
        if debut < rect.left() + cote * 0.03 or fin > rect.right() - cote * 0.03:
            return False

        def touche(gauche: float, droite: float) -> bool:
            return debut < droite and gauche < fin

        # Tout ce que le voilier balaiera d'ici là, de l'écume de poupe au beaupré.
        # S'il passe la fin de sa boucle, il sort à droite et rentre à gauche
        x, taille, *_ = self._place_voilier(rect)
        arrivee = self._place_voilier(rect, duree_s)[0]
        poupe, etrave = x - taille * 0.80, arrivee + taille * 0.72
        if arrivee >= x:
            if touche(poupe, etrave):
                return False
        elif touche(poupe, math.inf) or touche(-math.inf, etrave):
            return False

        cadre = self._pancarte.cadre(rect, cote)
        if touche(cadre.left(), cadre.right()):
            return False
        if plan == "loin":
            return True

        # Près du quai, il y a aussi les bouées et les plus longs pontons
        obstacles = self._chenal.emprises(rect, cote)
        obstacles += [
            (gauche, droite)
            for gauche, droite, haut in self._port.emprises(
                rect, self._cibles[1:], max(self._cibles[1:])
            )
            if haut < y + cote * 0.045
        ]
        return not any(touche(*obstacle) for obstacle in obstacles)

    # 1.5 -- Souris ------------------------------------------------------------

    def mouseMoveEvent(self, event) -> None:
        """Donne les voyages de l'année sous la souris, ou les prochains départs."""

        rect = self._rect_carte()
        quai = rect.top() + rect.height() * Port.QUAI
        if self._bagages.zone(rect, Port.cote(rect), quai).contains(event.position()):
            lignes = [
                f"{self._delai(depart.debut)} : {depart.nom}"
                for depart in self._bagages.departs
            ]
            QToolTip.showText(event.globalPosition().toPoint(), "\n".join(lignes), self)
            return

        i = self._port.ponton_sous(
            self._rect_carte(), event.position(), self._valeurs[1:], self._echelle
        )
        noms = list(self._annees.values())[i] if i is not None else []
        if not noms:
            QToolTip.hideText()
            return

        lignes = [str(list(self._annees)[i])]
        lignes += [f"• {nom}" for nom in noms[: self.N_NOMS_MAX]]
        if len(noms) > self.N_NOMS_MAX:
            lignes.append("…")
        QToolTip.showText(event.globalPosition().toPoint(), "\n".join(lignes), self)

    def _delai(self, debut: date) -> str:
        """Écrit le temps qui reste avant un départ : « Dans 12 jours »."""

        ecriture = self.ecritures.get(self.langue, {})
        return dans(debut, date.today(), ecriture, self.langue, self.nom_langue)

    def leaveEvent(self, event) -> None:
        QToolTip.hideText()
        super().leaveEvent(event)

    # 1.6 -- Rendu -------------------------------------------------------------

    def _rect_carte(self) -> QRectF:
        return QRectF(0, 0, self.width(), self.height()).adjusted(2, 2, -2, -2)

    def _couche(
        self,
        nom: str,
        cle: tuple,
        dessin: Callable,
        ratio: float,
        taille: QSizeF | None = None,
    ) -> QPixmap:
        """
        Image d'une couche, redessinée seulement si sa clé change.

        taille : celle de l'image, quand elle ne couvre pas toute la carte.
        """

        taille = taille or QSizeF(self.size())
        cle = (
            taille.width(),
            taille.height(),
            ratio,
            *cle,
            *(
                valeur.rgba() if isinstance(valeur, QColor) else valeur
                for valeur in self._PALETTE.values()
            ),
        )
        if self._couches.get(nom, (None,))[0] == cle:
            return self._couches[nom][1]

        image = QPixmap(
            math.ceil(taille.width() * ratio), math.ceil(taille.height() * ratio)
        )
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        dessin(painter)
        painter.end()

        self._couches[nom] = (cle, image)
        return image

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        palette = self._PALETTE
        ratio = painter.device().devicePixelRatioF()

        # Carte aux coins arrondis, comme les cartes voisines
        rect = self._rect_carte()
        rayon = min(24, min(self.width(), self.height()) * 0.18)
        carte = QPainterPath()
        carte.addRoundedRect(rect, rayon, rayon)
        painter.setClipPath(carte)

        # Ciel : nuages et mouette restent au-dessus de l'horizon
        lueur = QRectF(0, 0, rect.height() * 0.30, rect.height() * 0.30)
        lueur.moveCenter(rect.topLeft() + QPointF(rect.width() * self.X_LUEUR, 0))
        painter.drawPixmap(
            0,
            0,
            self._couche(
                "ciel",
                (),
                lambda p: self._ciel.dessiner_fond(p, rect, palette, lueur),
                ratio,
            ),
        )
        self._ciel.dessiner(
            painter,
            QRectF(rect.left(), rect.top(), rect.width(), rect.height() * 0.62),
            palette,
        )

        lumiere, nuit = Lumiere(palette), palette["nuit"]
        # Le feu d'artifice attend que le ciel soit assez sombre
        obscurite = min(1.0, max(0.0, (nuit - 0.25) / 0.45))
        if self._feu and obscurite:
            self._feu.dessiner(painter, rect, Port.HORIZON, obscurite)
        if self._pere_noel:
            self._pere_noel.dessiner(painter, rect, lumiere.toile, nuit)

        def poser(nom: str, dessin: Callable) -> None:
            cle = (self._versions.get(nom, 0),)
            painter.drawPixmap(
                0, 0, self._couche(nom, cle, lambda p: dessin(p, rect), ratio)
            )

        # Du large vers le quai
        poser("cote", self._dessiner_cote)
        self._cote.dessiner_fumees(painter, rect, palette)
        self._cote.dessiner_faisceaux(painter, rect, palette)
        self._mer.dessiner(
            painter,
            rect,
            palette,
            dessiner_cote=lambda p: self._dessiner_cote(p, rect),
            x_astre=self.X_LUEUR,
            x_phare=(self._cote.lampe_phare(rect).x() - rect.left()) / rect.width(),
        )
        if self._feu and obscurite:
            self._feu.dessiner_reflets(painter, rect, Port.HORIZON, obscurite)
        # Un poisson passe derrière le voilier, ou devant lui
        cote = Port.cote(rect)
        self._poissons.dessiner(painter, rect, cote, palette, self._mer, "loin")
        self._dessiner_voiliers(painter, rect, ratio)
        self._poissons.dessiner(painter, rect, cote, palette, self._mer, "pres")
        poser("pres", self._dessiner_pres)

        # Liseré clair, pour détacher la scène de la page
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 70), 1.6))
        painter.drawPath(carte)

    def _dessiner_cote(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine le rivage, qui ne change qu'avec l'heure."""

        self._cote.dessiner(painter, rect, self._PALETTE)

    def _dessiner_pres(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine ce qui est devant le voilier : bouées, pancarte et port."""

        port, palette = self._port, self._PALETTE
        valeurs, annees = self._valeurs[1:], list(self._annees)
        ratio = painter.device().devicePixelRatioF()

        self._chenal.dessiner(
            painter, rect, port.cote(rect), palette, self._mer, self._temps
        )
        self._dessiner_pancarte(painter, rect, ratio)
        self._mer.dessiner_ressac(
            painter, rect, palette, rect.top() + rect.height() * Port.QUAI
        )

        def dessiner_fixes(p: QPainter) -> None:
            port.dessiner_pontons(p, rect, palette, valeurs, self._echelle)
            port.dessiner_quai(p, rect, palette, annees)

        cle = (*valeurs, self._echelle, *annees)
        painter.drawPixmap(0, 0, self._couche("fixes", cle, dessiner_fixes, ratio))
        port.dessiner_barques(painter, rect, palette, self.n_annees)
        port.dessiner_mouette(painter, rect, palette, self.n_annees)
        port.dessiner_pancartes(painter, rect, palette, valeurs, self._echelle)
        quai = rect.top() + rect.height() * Port.QUAI
        self._bagages.dessiner(
            painter, rect, port.cote(rect), quai, palette, self._temps
        )

    def _dessiner_voiliers(self, painter: QPainter, rect: QRectF, ratio: float) -> None:
        """Dessine le voilier là où sa traversée l'a mené."""

        x, taille, boucle, parcours = self._place_voilier(rect)
        mer, palette = self._mer, self._PALETTE
        self._dessiner_voilier(painter, rect, x, taille, ratio)

        # Son écume reste encore un peu sur l'eau après son passage
        for abscisse in (x, x + boucle):
            poupe = abscisse - taille * 0.47
            if poupe - taille * 1.15 > rect.right():
                continue
            mer.dessiner_sillage(
                painter, rect, palette, self.Y_VOILIER, poupe, taille, parcours
            )
        mer.dessiner_moustache(
            painter,
            rect,
            palette,
            self.Y_VOILIER,
            x - taille * 0.47,
            x + taille * 0.36,
            taille,
        )

    def _dessiner_voilier(
        self, painter: QPainter, rect: QRectF, x: float, taille: float, ratio: float
    ) -> None:
        """Dessine le voilier porté par la houle, et son reflet."""

        mer = self._mer

        # La coque, longue, lisse les petites vagues
        points = [x + taille * d for d in (-0.35, -0.12, 0.12, 0.30)]
        y = sum(mer.surface(rect, self.Y_VOILIER, p) for p in points) / len(points)
        image = self._image_voilier(rect, x, taille, ratio)
        origine = QPointF(x, y + taille * 0.012) - self.PIED_VOILIER * taille

        mer.refleter(
            painter,
            image,
            origine,
            pied=self.PIED_VOILIER.y() * taille,
            hauteur=taille * 0.62,
            force=0.42,
        )
        painter.save()
        painter.setClipPath(
            mer.hors_de_l_eau(
                rect, self.Y_VOILIER, x - taille, x + taille, taille * 0.012
            ),
            Qt.ClipOperation.IntersectClip,
        )
        dessiner_image_mobile(painter, origine, image)
        painter.restore()

    def _image_voilier(
        self, rect: QRectF, x: float, taille: float, ratio: float
    ) -> QPixmap:
        """Image du voilier, avec son roulis et ses voiles du moment."""

        cle = (self._versions["voilier"], round(taille, 1), ratio)
        if self._couches.get("voilier", (None,))[0] == cle:
            return self._couches["voilier"][1]

        # Plus fine que l'écran : posée entre deux pixels, elle reste nette
        finesse = ratio * 1.3
        image = QPixmap(
            math.ceil(taille * 1.36 * finesse), math.ceil(taille * 1.18 * finesse)
        )
        image.setDevicePixelRatio(finesse)
        image.fill(Qt.GlobalColor.transparent)

        lumiere = Lumiere(self._PALETTE)
        roulis = 0.7 * self._mer.pente(rect, self.Y_VOILIER, x, taille * 0.7)
        roulis += 1.5 * math.sin(self._temps * 0.62)
        painter = QPainter(image)
        _dessiner_voilier(
            painter,
            self.PIED_VOILIER * taille,
            taille,
            nombre=str(round(self._valeurs[0])),
            phase=self._temps * 0.6,
            roulis=roulis,
            nuit=self._PALETTE["nuit"],
            eclairer=lumiere,
            eclairer_toile=lumiere.toile,
        )
        painter.end()

        self._couches["voilier"] = (cle, image)
        return image

    def _dessiner_pancarte(self, painter: QPainter, rect: QRectF, ratio: float) -> None:
        """Dessine la pancarte, que l'eau monte et descend le long de ses pieux."""

        mer, pancarte, palette = self._mer, self._pancarte, self._PALETTE
        cote = Port.cote(rect)
        cadre, pied = pancarte.cadre(rect, cote), pancarte.pied(rect)

        image = self._couche(
            "pancarte",
            (self.texte_etiquette, cote),
            lambda p: pancarte.dessiner(
                p,
                pied - cadre.topLeft(),
                pancarte.largeur(rect, cote),
                cote,
                self.texte_etiquette,
                Lumiere(palette),
            ),
            ratio,
            cadre.size(),
        )
        # Posée sur un pixel entier : le texte reste net
        origine = QPointF(
            round(cadre.left() * ratio) / ratio, round(cadre.top() * ratio) / ratio
        )
        mer.refleter(
            painter,
            image,
            origine,
            pied=cote * (pancarte.HAUT + 0.012),
            hauteur=cote * pancarte.POTEAUX,
            force=0.34,
        )
        painter.save()
        painter.setClipPath(
            mer.hors_de_l_eau(
                rect, pancarte.Y, cadre.left(), cadre.right(), cote * 0.012
            ),
            Qt.ClipOperation.IntersectClip,
        )
        painter.drawPixmap(origine, image)
        painter.restore()

        # Écume autour des pieux
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(translucide(palette["ecume"], 190))
        for sens in (-1, 1):
            x = pied.x() + sens * 0.425 * pancarte.largeur(rect, cote)
            y = mer.surface(rect, pancarte.Y, x) + cote * 0.012
            onde = 0.003 * math.sin(self._temps * 1.1 + sens)
            for dx, large in ((-0.013, 0.012), (0.002, 0.017), (0.015, 0.011)):
                painter.drawEllipse(
                    QPointF(x + cote * dx, y), cote * (large + onde), cote * 0.0034
                )
        pancarte.dessiner_lueur(painter, rect, cote, palette["nuit"], self._temps)
