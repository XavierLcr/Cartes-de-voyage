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

from PyQt6.QtCore import (
    QEasingCurve,
    QPointF,
    QPropertyAnimation,
    QRectF,
    QSize,
    Qt,
    QTimer,
    pyqtProperty,
)
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QSizePolicy, QToolTip, QWidget

from _0_Utilitaires._0_2_fonctions_graphiques import dessiner_image_mobile
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import ombre_onglet_4_6
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_1_theme import (
    CompteurTheme,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_6_ciel import (
    CielMarin,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_1_calculs import (
    voyages_par_annee,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_port import (
    Lumiere,
    Port,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_3_mer import (
    Houle,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_4_bouee import (
    dessiner_bouee_evolution,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_7_voilier import (
    _dessiner_voilier,
)


# 1 -- Classe du nombre de voyages ---------------------------------------------


class NombreVoyagesAnnu(QWidget):
    """
    Nombre de voyages effectués, sous la forme d'un port.

    - Un voilier porte le total sur sa grand-voile. Il traverse lentement la
      carte, sort à droite et revient à gauche.
    - L'évolution par rapport à l'an dernier est peinte sur une bouée.
    - Chaque ponton en bois est une année : sa longueur donne le nombre de
      voyages, rappelé par une pancarte suspendue au bout.

    Le ciel et ses couleurs sont ceux de la plage voisine : ils suivent l'heure.
    Les mouvements sont lents, pour ne pas distraire de la lecture. La scène est
    donc découpée en couches, redessinées à tour de rôle : une vague ne monte que
    d'une fraction de pixel entre deux passages. Seuls le voilier, son sillage et
    le ciel sont replacés à chaque image.
    """

    INTERVALLE_ANIMATION_MS = 30

    # Couches redessinées à tour de rôle, une par image
    COUCHES_LENTES = ("loin", "voilier", "pres")

    # Les couleurs suivent l'heure : elles sont recalculées toutes les minutes
    INTERVALLE_COULEURS_S = 60

    # Les pontons s'allongent un peu plus lentement que ne défile un nombre
    FACTEUR_VALEURS = 1.5

    # Traversée du voilier : durée en secondes, et position à l'ouverture de
    # l'onglet, en part de la traversée. Il va moins vite au milieu de la carte
    # que près des bords, où le total est en partie caché.
    TRAVERSEE_S = 48
    DEPART = 0.36
    RALENTI = 0.50

    # Milieu de la coque dans l'image du voilier, en parts de sa longueur
    PIED_VOILIER = QPointF(0.62, 1.08)

    # Place de la bouée et de la lueur du ciel, en parts de la largeur
    X_BOUEE = 0.165
    X_LUEUR = 0.36

    # Noms de voyages affichés au plus dans l'infobulle d'une année
    N_NOMS_MAX = 20

    def __init__(
        self,
        fonction_traduction,
        parent: QWidget | None = None,
        duree_animation: int = 1000,
        n_annees: int = 6,
    ) -> None:
        super().__init__(parent)

        self.fonction_traduction = fonction_traduction
        self.duree_animation = duree_animation
        self.n_annees = n_annees

        # Valeurs demandées, de départ et affichées : le total, puis les années
        self._annees = voyages_par_annee({}, n_annees)
        self._cibles = [0] * (n_annees + 1)
        self._departs = [0.0] * (n_annees + 1)
        self._valeurs = [0.0] * (n_annees + 1)
        self._echelle = 0.0
        self._progression = 1.0
        self._route = self.DEPART

        # Texte de la bouée avant et après un changement de voyages
        self._textes_bouee = (None, None)

        # Éléments de la scène
        self._ciel = CielMarin()
        self._port = Port()
        self._houle = Houle(horizon=Port.HORIZON)

        # Images des couches : nom -> (clé, image), et numéro de leur version
        self._couches = {}
        self._versions = dict.fromkeys(self.COUCHES_LENTES, 0)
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

    def set_voyages(self, voyages: dict) -> None:
        """Change les voyages : les pontons s'allongent ou se raccourcissent."""

        self._annees = voyages_par_annee(voyages, self.n_annees)
        cibles = [len(voyages), *(len(noms) for noms in self._annees.values())]
        if cibles == self._cibles:
            return

        texte = self._texte_bouee()
        self._lancer(departs=list(self._valeurs), cibles=cibles, texte=texte)

    def relancer_animation(self) -> None:
        """Rejoue la pose des planches et l'arrivée de la bouée."""

        self._lancer(departs=[0.0] * len(self._cibles), cibles=self._cibles, texte=None)

    def _lancer(self, departs: list, cibles: list, texte: tuple | None) -> None:
        """
        Anime le total, les pontons et la bouée ; le voilier garde son cap.

        texte : ce que la bouée porte avant le changement.
        """

        self._anim.stop()
        self._departs, self._cibles = departs, cibles
        self._textes_bouee = (texte, self._evolution())
        self._anim.start()

    def _evolution(self) -> tuple | None:
        """Textes de la bouée, ou None sans voyage récent."""

        actuel, precedent = self._cibles[-1], self._cibles[-2]
        if not (actuel or precedent):
            return None
        return (
            f"{actuel - precedent:+d}".replace("-", "−"),
            f"vs {list(self._annees)[-2]}",
        )

    def _emersion_bouee(self) -> float:
        """
        Part de la bouée sortie de l'eau. Pour changer de texte, elle plonge
        puis remonte.
        """

        avant, apres = self._textes_bouee
        if avant == apres:
            return 1.0
        t = 2 * self._progression - 1
        return t * t * (3 - 2 * abs(t))

    def _texte_bouee(self) -> tuple | None:
        """Texte que la bouée porte en ce moment."""

        avant, apres = self._textes_bouee
        return avant if avant != apres and self._progression < 0.5 else apres

    def set_langue(self) -> None:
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

        self._ciel.avancer(delta_s)
        self._port.avancer(delta_s)
        self._houle.avancer(delta_s)
        self._route += delta_s / self.TRAVERSEE_S
        self._tour = (self._tour + 1) % len(self.COUCHES_LENTES)
        self._versions[self.COUCHES_LENTES[self._tour]] += 1
        self.update()

    # 1.4 -- Souris ------------------------------------------------------------

    def mouseMoveEvent(self, event) -> None:
        """Donne les voyages de l'année dont le ponton est sous la souris."""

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

    def leaveEvent(self, event) -> None:
        QToolTip.hideText()
        super().leaveEvent(event)

    # 1.5 -- Rendu -------------------------------------------------------------

    def _rect_carte(self) -> QRectF:
        return QRectF(0, 0, self.width(), self.height()).adjusted(2, 2, -2, -2)

    def _couche(self, nom: str, cle: tuple, dessin: Callable, ratio: float) -> QPixmap:
        """Image d'une couche, redessinée seulement si sa clé change."""

        cle = (
            self.width(),
            self.height(),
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
            math.ceil(self.width() * ratio), math.ceil(self.height() * ratio)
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

        def poser(nom: str, dessin: Callable) -> None:
            cle = (self._versions[nom],)
            painter.drawPixmap(
                0, 0, self._couche(nom, cle, lambda p: dessin(p, rect), ratio)
            )

        # Du large vers le quai : chaque objet flotte sur sa rangée de vagues
        poser("loin", self._dessiner_loin)
        self._port.dessiner_faisceaux(painter, rect, palette)
        self._dessiner_voiliers(painter, rect, ratio)
        poser("pres", self._dessiner_pres)

        # Liseré clair, pour détacher la scène de la page
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 70), 1.6))
        painter.drawPath(carte)

    def _dessiner_loin(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine la côte, l'eau et ses reflets, derrière le voilier."""

        port, houle, palette = self._port, self._houle, self._PALETTE

        port.dessiner_large(painter, rect, palette)
        houle.dessiner_fond(painter, rect, palette)
        houle.dessiner_reflets(
            painter,
            rect,
            x=rect.left() + rect.width() * self.X_LUEUR,
            largeur=rect.width() * 0.034,
            couleur=palette["halo"],
            alpha=105,
        )
        houle.dessiner_reflets(
            painter,
            rect,
            x=port.lampe_phare(rect).x(),
            largeur=rect.width() * 0.022,
            couleur="#FFE7A6",
            alpha=150 * palette["nuit"],
            fin=0.55,
        )
        houle.dessiner_rangees(painter, rect, palette, 0, houle.RANGEE_VOILIER)

    def _dessiner_pres(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine tout ce qui est devant le voilier : bouée, pontons et quai."""

        port, houle, palette = self._port, self._houle, self._PALETTE
        valeurs, annees = self._valeurs[1:], list(self._annees)

        self._dessiner_bouee(painter, rect)
        houle.dessiner_rangees(
            painter, rect, palette, houle.RANGEE_BOUEE, len(houle.RANGEES)
        )
        houle.dessiner_ressac(
            painter, rect, palette, rect.top() + rect.height() * Port.QUAI
        )
        port.dessiner_pontons(painter, rect, palette, valeurs, self._echelle)
        port.dessiner_barques(painter, rect, palette, self.n_annees)
        port.dessiner_quai(painter, rect, palette, annees)
        port.dessiner_pancartes(painter, rect, palette, valeurs, self._echelle)

    def _dessiner_voiliers(self, painter: QPainter, rect: QRectF, ratio: float) -> None:
        """Dessine le voilier là où sa traversée l'a mené."""

        taille = min(rect.height() * 0.50, rect.width() * 0.40)

        # Son étrave entre à gauche alors que sa poupe finit de sortir à droite :
        # le total ne quitte la carte que quelques secondes
        boucle = rect.width() + taille * 0.25
        tours, part = divmod(self._route, 1.0)
        part += self.RALENTI * math.sin(math.tau * part) / math.tau
        parcours = boucle * (tours + part)
        x = rect.center().x() + boucle * (part - 0.5)

        k, houle, palette = self._houle.RANGEE_VOILIER, self._houle, self._PALETTE
        presents = [
            abscisse
            for abscisse in (x - boucle, x, x + boucle)
            if rect.left() - taille * 0.65 < abscisse < rect.right() + taille * 1.70
        ]
        for abscisse in presents:
            self._dessiner_voilier(painter, rect, abscisse, taille, ratio)

        # La vague qui les porte, puis l'écume qu'ils y laissent
        painter.drawPixmap(
            0,
            0,
            self._couche(
                "vague",
                (self._versions["voilier"],),
                lambda p: houle.dessiner_rangees(p, rect, palette, k, k + 1),
                ratio,
            ),
        )
        for abscisse in presents:
            poupe = abscisse - taille * 0.47
            houle.dessiner_sillage(painter, rect, palette, poupe, taille, parcours)
            houle.dessiner_moustache(
                painter, rect, palette, poupe, abscisse + taille * 0.36, taille
            )

    def _dessiner_voilier(
        self, painter: QPainter, rect: QRectF, x: float, taille: float, ratio: float
    ) -> None:
        """Dessine un voilier porté par la houle."""

        palette, houle = self._PALETTE, self._houle
        lumiere = Lumiere(palette)
        k = houle.RANGEE_VOILIER

        # La coque, longue, lisse les petites vagues
        points = [x + taille * d for d in (-0.35, -0.12, 0.12, 0.30)]
        y = sum(houle.surface(rect, k, p) for p in points) / len(points)
        image = self._image_voilier(rect, x, taille, ratio)
        dessiner_image_mobile(
            painter, QPointF(x, y + taille * 0.012) - self.PIED_VOILIER * taille, image
        )
        houle.immerger(
            painter,
            rect,
            palette,
            k,
            x_min=x - taille * 0.52,
            x_max=x + taille * 0.42,
            profondeur=taille * 0.085,
            ombre=lumiere("#16304F"),
        )

    def _image_voilier(
        self, rect: QRectF, x: float, taille: float, ratio: float
    ) -> QPixmap:
        """Image du voilier, avec son roulis et ses voiles du moment."""

        cle = (self._versions["voilier"], round(taille, 1), ratio, self.texte_etiquette)
        if self._couches.get("voilier", (None,))[0] == cle:
            return self._couches["voilier"][1]

        # Plus fine que l'écran : posée entre deux pixels, elle reste nette
        finesse = ratio * 1.5
        image = QPixmap(
            math.ceil(taille * 1.36 * finesse), math.ceil(taille * 1.18 * finesse)
        )
        image.setDevicePixelRatio(finesse)
        image.fill(Qt.GlobalColor.transparent)

        lumiere = Lumiere(self._PALETTE)
        houle = self._houle
        roulis = 0.7 * houle.pente(rect, houle.RANGEE_VOILIER, x, taille * 0.7)
        roulis += 1.5 * math.sin(self._temps * 0.62)
        painter = QPainter(image)
        _dessiner_voilier(
            painter,
            self.PIED_VOILIER * taille,
            taille,
            nombre=str(round(self._valeurs[0])),
            nom=self.texte_etiquette,
            phase=self._temps * 0.6,
            roulis=roulis,
            nuit=self._PALETTE["nuit"],
            eclairer=lumiere,
            eclairer_toile=lumiere.toile,
        )
        painter.end()

        self._couches["voilier"] = (cle, image)
        return image

    def _dessiner_bouee(self, painter: QPainter, rect: QRectF) -> None:
        """Dessine la bouée de l'évolution, posée sur sa vague."""

        palette, houle = self._PALETTE, self._houle
        k = houle.RANGEE_BOUEE
        lignes = self._texte_bouee()
        emersion = self._emersion_bouee()

        if lignes and emersion > 0:
            lumiere = Lumiere(palette)
            taille = min(rect.height() * 0.235, rect.width() * 0.20)
            x = rect.left() + rect.width() * self.X_BOUEE
            y = houle.surface(rect, k, x)

            # Rien ne se voit sous la surface pendant qu'elle remonte
            painter.save()
            hors_eau = QPainterPath()
            hors_eau.addRect(
                QRectF(
                    rect.left(),
                    rect.top(),
                    rect.width(),
                    y - rect.top() + taille * 0.10,
                )
            )
            painter.setClipPath(hors_eau, Qt.ClipOperation.IntersectClip)
            dessiner_bouee_evolution(
                painter,
                QPointF(x, y + taille * 1.15 * (1 - emersion)),
                taille,
                lignes,
                inclinaison=0.8 * houle.pente(rect, k, x, taille)
                + 2.6 * math.sin(self._temps * 0.70),
                temps=self._temps,
                eclairer=lumiere,
                nuit=palette["nuit"],
            )
            painter.restore()
            houle.immerger(
                painter,
                rect,
                palette,
                k,
                x_min=x - taille * 0.66,
                x_max=x + taille * 0.66,
                profondeur=taille * 0.22,
                ombre=lumiere("#8E3424"),
                presence=emersion,
            )
