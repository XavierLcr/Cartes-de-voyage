################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1                                           #
# Onglet 1.6 – Animation légère                                                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


if __name__ == "__main__":

    import sys, os

    sys.path.append(os.getcwd())

import math
import random

from functools import lru_cache
from typing import NamedTuple

from PyQt6.QtCore import QElapsedTimer, QPointF, QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QFontMetricsF,
    QImage,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
)
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from _0_Utilitaires._0_15_dates import est_jour_militaire
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_2_avion._4_3_4_2_avion import (
    Avion,
)
from _4_Interface._4_3_Dessins._4_3_6_Paysages import _4_3_6_5_vue_du_ciel as ciel


# 1 -- Constantes --------------------------------------------------------------


# Hauteurs, en pixels : l'en-tête, la vue du ciel puis le pied du billet.
HAUTEUR_WIDGET = 76
HAUTEUR_ENTETE = 18
HAUTEUR_VUE = int(ciel.HAUTEUR)
HAUTEUR_PAPIER = 74.0

# Souche détachable, à droite.
LARGEUR_SOUCHE = 92
RAYON_ENCOCHE = 4.5

COULEUR_PAPIER = "#FCF8EE"
COULEUR_GUILLOCHE = "#F0E8D6"
COULEUR_ENTETE = "#1F6A78"
COULEUR_ACCENT = "#EE7A5E"
COULEUR_TEXTE_ENTETE = "#FFFAEE"
COULEUR_TEXTE_PIED = "#7D6C5A"
COULEUR_ENCRE = "#2F4048"
COULEUR_PERFORATION = "#C9BEA8"

# Vitesses de défilement du sol, en pixels par seconde.
VITESSE_DECOLLAGE = 95.0
VITESSE_CROISIERE = 42.0

# Déroulement du décollage, en secondes.
ATTENTE_PISTE = 1.2
DUREE_ROULAGE = 2.6
DEBUT_MONTEE = 2.0
DUREE_MONTEE = 3.4

# Déroulement de l'atterrissage, une fois les cartes créées : durées en secondes,
# début de la descente et toucher des roues en part de l'approche.
DUREE_APPROCHE = 6.5
DEBUT_DESCENTE = 0.06
TOUCHER = 0.42
DUREE_PASSERELLE = 0.9
PAUSE_FINALE = 0.8

# Après une création rapide, l'avion se pose plus vite pour ne pas faire attendre :
# à ALLURE_MAX sous CREATION_RAPIDE secondes, à l'allure normale dès CREATION_LONGUE.
ALLURE_MAX = 1.6
CREATION_RAPIDE = 20.0
CREATION_LONGUE = 60.0

# Largeur du banc de nuages qui cache le passage du paysage à l'aéroport.
LARGEUR_BANC = 250.0


# 2 -- Images préparées --------------------------------------------------------


def _nouvelle_image(largeur: float, hauteur: float, ratio: float) -> QImage:
    """Image transparente, à la définition réelle de l'écran."""

    image = QImage(
        math.ceil(largeur * ratio),
        math.ceil(hauteur * ratio),
        QImage.Format.Format_ARGB32_Premultiplied,
    )
    image.fill(0)
    return image


def _preparer(largeur: float, hauteur: float, ratio: float, dessiner) -> QImage:
    """Exécute un dessin dans une image, dans le repère de la fenêtre."""

    image = _nouvelle_image(largeur, hauteur, ratio)
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.scale(ratio, ratio)
    dessiner(painter)
    painter.end()
    return image


def _adoucir(image: QImage, facteur: int) -> QImage:
    """Rend une image floue en la réduisant puis en l'agrandissant."""

    doux = Qt.TransformationMode.SmoothTransformation
    proportions = Qt.AspectRatioMode.IgnoreAspectRatio
    petite = image.scaled(
        max(1, image.width() // facteur),
        max(1, image.height() // facteur),
        proportions,
        doux,
    )
    return petite.scaled(image.width(), image.height(), proportions, doux)


def _teinter(image: QImage, couleur: QColor) -> QImage:
    """Silhouette d'une image, remplie d'une seule couleur."""

    silhouette = image.copy()
    painter = QPainter(silhouette)
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(silhouette.rect(), couleur)
    painter.end()
    return silhouette


@lru_cache(maxsize=1)
def _images_sol(ratio: float) -> tuple[QImage, QImage, QImage]:
    """Aéroport de départ, paysage qui se répète, puis aéroport d'arrivée."""

    return tuple(
        _preparer(longueur, HAUTEUR_VUE, ratio, dessiner).convertToFormat(
            QImage.Format.Format_RGB32
        )
        for longueur, dessiner in (
            (ciel.LONGUEUR_DEPART, ciel.dessiner_aeroport_depart),
            (ciel.LONGUEUR, ciel.dessiner_vue_du_ciel),
            (ciel.LONGUEUR_ARRIVEE, ciel.dessiner_aeroport_arrivee),
        )
    )


@lru_cache(maxsize=1)
def _images_nuages(ratio: float) -> list[tuple[QImage, QImage]]:
    """Quelques nuages vus d'en haut, chacun avec son ombre au sol."""

    alea = random.Random(4)
    nuages = []

    for largeur, hauteur in ((74, 26), (52, 19), (96, 30), (40, 15)):

        bouffees = []
        for _ in range(26):
            # Les bouffées sont plus grosses au centre qu'aux extrémités.
            t = alea.uniform(-1, 1)
            ampleur = 1 - 0.72 * t * t
            x = largeur / 2 + t * largeur * 0.36
            y = hauteur / 2 + alea.uniform(-0.26, 0.26) * hauteur * ampleur
            bouffees.append((x, y, hauteur * alea.uniform(0.14, 0.27) * ampleur))

        def dessiner(painter: QPainter) -> None:
            painter.setPen(Qt.PenStyle.NoPen)
            for couleur, decalage, part in (
                ("#C5D3DF", 0.10, 1.0),
                ("#E4ECF2", 0.02, 0.96),
                ("#FFFFFF", -0.10, 0.78),
            ):
                painter.setBrush(QColor(couleur))
                for x, y, r in bouffees:
                    painter.drawEllipse(
                        QPointF(x + r * decalage, y + r * decalage * 1.6),
                        r * part,
                        r * part,
                    )

        image = _preparer(largeur, hauteur, ratio, dessiner)
        ombre = _adoucir(_teinter(image, QColor(24, 44, 54, 62)), 4)
        nuages.append((_adoucir(image, 2), ombre))

    return nuages


@lru_cache(maxsize=1)
def _images_banc(ratio: float) -> tuple[QImage, QImage]:
    """Banc de nuages aussi haut que la vue, opaque en son centre, et son ombre."""

    alea = random.Random(8)
    milieu = LARGEUR_BANC / 2

    bouffees = []
    for _ in range(420):
        # Les bords ondulent, avec des bouffées plus petites qu'au centre.
        sens = alea.choice((-1, 1))
        y = alea.uniform(-5, HAUTEUR_VUE + 5)
        demi = 92 + 11 * math.sin(0.17 * y + 2.1 * sens) + 5 * math.sin(0.45 * y - sens)
        part = alea.random() ** 0.6
        r = alea.uniform(7.0, 12.0) * (1 - 0.45 * part**3)
        bouffees.append((y, milieu + sens * part * demi, r))

    # Les bouffées du bas recouvrent celles du haut, ce qui donne du relief.
    def dessiner(painter: QPainter) -> None:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#EEF3F7"))
        painter.drawRect(QRectF(milieu - 46, 0, 92, HAUTEUR_VUE))
        for y, x, r in sorted(bouffees):
            painter.setBrush(QColor("#D3DEE7"))
            painter.drawEllipse(QPointF(x, y), r, r)
            painter.setBrush(QColor("#FFFFFF"))
            painter.drawEllipse(QPointF(x - 0.10 * r, y - 0.16 * r), r * 0.9, r * 0.86)

    image = _preparer(LARGEUR_BANC, HAUTEUR_VUE, ratio, dessiner)
    ombre = _adoucir(_teinter(image, QColor(24, 44, 54, 62)), 4)
    return _adoucir(image, 2), ombre


# 3 -- Vue du ciel -------------------------------------------------------------


class Approche(NamedTuple):
    """
    Trajectoire de l'atterrissage, calculée une fois pour toutes : l'avion et le
    sol s'immobilisent ensemble, l'avion exactement à son poste.
    """

    sol: float  # parcours du sol au début de l'approche
    distance: float  # distance que le sol doit encore défiler
    vitesse_sol: float
    x: float  # position de l'avion au début, puis à l'arrêt
    x_final: float
    vitesse_x: float

    @property
    def aeroport(self) -> float:
        """Position du bord gauche de l'aéroport d'arrivée, dans le paysage."""
        return self.sol + self.distance + self.x_final - ciel.X_STATIONNEMENT

    def position(self, t: float) -> tuple[float, float]:
        """Parcours du sol et position de l'avion, pour `t` entre 0 et 1."""

        t = max(0.0, min(1.0, t))

        # Le sol part de sa vitesse du moment, accélère, puis freine en douceur.
        elan = self.vitesse_sol * DUREE_APPROCHE / 3
        sol = self.sol + elan * (1 - (1 - t) ** 3)
        sol += (self.distance - elan) * t * t * (6 - 8 * t + 3 * t * t)

        x = self.x + (self.x_final - self.x) * t * t * (3 - 2 * t)
        x += self.vitesse_x * DUREE_APPROCHE * t * (1 - t) ** 2
        return sol, x


class VueDuCiel(QWidget):
    """
    Fenêtre du billet : l'avion décolle pendant la préparation des données, survole
    le paysage, puis atterrit quand toutes les cartes sont créées.

    Le sol défile en continu, et l'avion avance vers la droite à mesure que les
    cartes sont créées. `fini` est émis une fois l'avion à son poste.
    """

    fini = pyqtSignal()

    # Nuages : abscisse, hauteur et modèle, répétés tout au long du vol.
    PERIODE_NUAGES = 860.0
    NUAGES = ((60, 9, 0), (330, 34, 1), (520, 5, 3), (690, 31, 2))

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setFixedHeight(HAUTEUR_VUE)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)

        militaire = est_jour_militaire()
        self.avion = Avion(avion="rafale" if militaire else "ligne", taille=35.0)
        # Écart entre l'axe de l'avion et chacune de ses traînées.
        self._ecart_trainees = 2.0 if militaire else 9.6
        # Un avion de chasse n'a pas de porte où accoler une passerelle.
        self._avec_passerelle = not militaire
        self._ombre_avion = None

        self._progression = 0.0

        self._temps = 0.0
        self._temps_vol = -ATTENTE_PISTE
        self._allure = 1.0  # vitesse à laquelle la scène est jouée
        self._allure_visee = 1.0
        self._parcours = 0.0  # distance défilée par le sol
        self._vitesse_sol = 0.0
        self._x = 30.0  # position de l'avion dans la fenêtre
        self._vitesse_x = 0.0

        # Atterrissage : il est demandé, puis commence une fois en croisière.
        self._fin_demandee = False
        self._approche = None
        self._temps_approche = 0.0
        self._toucher = None  # moment et lieu où les roues touchent la piste
        self._fini = False

        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.setInterval(16)
        self.timer.timeout.connect(self._actualiser)
        self.chronometre = QElapsedTimer()

    # 3.1 -- Commandes ---------------------------------------------------------

    def set_progression(self, progression: float) -> None:
        """Fixe la progression, entre 0 et 1."""

        self._progression = max(0.0, min(1.0, progression))

    def demarrer(self) -> None:
        """Lance l'animation, si elle ne tourne pas déjà."""
        if not self.timer.isActive():
            self.chronometre.start()
            self.timer.start()

    def arreter(self) -> None:

        self.timer.stop()

    def terminer(self) -> None:
        """Demande l'atterrissage, puis émet `fini` quand l'avion est à son poste."""

        if not self._fin_demandee:
            self._fin_demandee = True
            rapidite = CREATION_LONGUE - self._temps
            rapidite /= CREATION_LONGUE - CREATION_RAPIDE
            self._allure_visee += (ALLURE_MAX - 1) * max(0.0, min(1.0, rapidite))
        self.demarrer()

    def montrer_en_route(self, duree: float = 14.0) -> None:
        """Joue d'un coup le début du vol : l'avion est alors en croisière."""

        for _ in range(round(duree * 30)):
            self._avancer(1 / 30)
        self.update()

    # 3.2 -- Déplacements ------------------------------------------------------

    @property
    def altitude(self) -> float:
        """Altitude de l'avion, de 0 (sur la piste) à 1 (en croisière)."""

        def adoucie(t: float) -> float:
            t = max(0.0, min(1.0, t))
            return t * t * (3 - 2 * t)

        montee = adoucie((self._temps_vol - DEBUT_MONTEE) / DUREE_MONTEE)
        t = self._temps_approche / DUREE_APPROCHE
        return montee - adoucie((t - DEBUT_DESCENTE) / (TOUCHER - DEBUT_DESCENTE))

    def _actualiser(self) -> None:
        """Avance l'animation du temps écoulé, puis redessine la vue."""
        self._avancer(min(self.chronometre.restart() / 1000, 0.05))
        self.update()

    def _avancer(self, delta: float) -> None:
        """Fait évoluer la scène de `delta` secondes."""

        # L'allure change en douceur, sans à-coup.
        self._allure += (self._allure_visee - self._allure) * min(1.0, 2.5 * delta)
        delta *= self._allure

        self._temps += delta
        self.avion.animer(delta)

        if self._approche is not None:
            self._poursuivre_approche(delta)
            return

        self._temps_vol += delta
        if self._temps_vol > 0:
            self._poursuivre_vol(delta)
            if self._fin_demandee and self.altitude >= 1:
                self._approche = self._preparer_approche()

    def _poursuivre_vol(self, delta: float) -> None:
        """Décollage, puis croisière au-dessus du paysage."""

        altitude = self.altitude

        # Vu de plus haut, le sol défile plus lentement.
        vitesse = VITESSE_DECOLLAGE * min(1.0, self._temps_vol / DUREE_ROULAGE)
        self._vitesse_sol = vitesse + (VITESSE_CROISIERE - vitesse) * altitude
        self._parcours += self._vitesse_sol * delta

        # L'avion rejoint en douceur la position de la carte en cours.
        debut = min(56.0, self.width() * 0.2)
        cible = debut + (self.width() - 34.0 - debut) * self._progression
        limite = 55.0 * altitude
        self._vitesse_x = max(-limite, min(limite, (cible - self._x) / 2.0))
        self._x += self._vitesse_x * delta

    def _preparer_approche(self) -> Approche:
        """
        Place l'aéroport juste après le bord droit de la fenêtre, derrière le banc
        de nuages : rien n'apparaît donc à vue.
        """

        x_final = self.width() * 0.62
        aeroport = self.width() + LARGEUR_BANC / 2
        return Approche(
            sol=self._parcours,
            distance=aeroport + ciel.X_STATIONNEMENT - x_final,
            vitesse_sol=self._vitesse_sol,
            x=self._x,
            x_final=x_final,
            vitesse_x=self._vitesse_x,
        )

    def _poursuivre_approche(self, delta: float) -> None:
        """Descente, toucher des roues, freinage puis arrivée au poste."""

        self._temps_approche += delta
        self._parcours, self._x = self._approche.position(
            self._temps_approche / DUREE_APPROCHE
        )

        if self._toucher is None and self.altitude <= 0:
            self._toucher = (self._temps, self._parcours + self._x)

        fin = DUREE_APPROCHE + PAUSE_FINALE
        fin += DUREE_PASSERELLE if self._avec_passerelle else 0.0
        if self._temps_approche >= fin and not self._fini:
            self._fini = True
            self.fini.emit()

    # 3.3 -- Dessin ------------------------------------------------------------

    def _dessiner_sol(self, painter: QPainter, ratio: float) -> None:
        """Pose les images du sol pixel pour pixel, pour rester net."""

        depart, paysage, arrivee = _images_sol(ratio)
        largeur = math.ceil(self.width() * ratio)
        x = -round(self._parcours * ratio)

        def poser_paysage(x: int) -> None:
            while x < largeur:
                painter.drawImage(x, 0, paysage)
                x += paysage.width()

        if x + depart.width() > 0:
            painter.drawImage(x, 0, depart)
        x += depart.width()

        # Au premier passage, le paysage commence après l'aéroport.
        poser_paysage(x if x >= 0 else x % paysage.width() - paysage.width())

        if self._approche is not None:
            x = round((self._approche.aeroport - self._parcours) * ratio)
            painter.drawImage(x, 0, arrivee)
            poser_paysage(x + arrivee.width())

    def _dessiner_nuages(self, painter: QPainter, ratio: float) -> None:
        """Nuages entre le sol et l'avion : ils défilent plus vite que le sol."""

        images = _images_nuages(ratio)
        largeur = self.width()
        visibles = []

        # Aucun nuage au-dessus des aéroports.
        debut = ciel.LONGUEUR_DEPART + 40
        fin = self._approche.aeroport if self._approche else math.inf

        premier = int((self._parcours - 200) // self.PERIODE_NUAGES)
        dernier = int((self._parcours + largeur + 200) // self.PERIODE_NUAGES)
        for tour in range(premier, dernier + 1):
            for x, y, modele in self.NUAGES:

                x_monde = tour * self.PERIODE_NUAGES + x
                if not debut <= x_monde < fin:
                    continue

                x_sol = x_monde - self._parcours
                x_nuage = largeur / 2 + (x_sol - largeur / 2) * 1.2
                visibles.append((x_sol, x_nuage, y, *images[modele]))

        for x_sol, _, y, image, ombre in visibles:
            painter.drawImage(
                QPointF(
                    (x_sol + 12) * ratio - ombre.width() / 2,
                    (y + 9) * ratio - ombre.height() / 2,
                ),
                ombre,
            )
        painter.setOpacity(0.90)
        for _, x_nuage, y, image, _ in visibles:
            painter.drawImage(
                QPointF(
                    x_nuage * ratio - image.width() / 2, y * ratio - image.height() / 2
                ),
                image,
            )
        painter.setOpacity(1.0)

    def _dessiner_banc(self, painter: QPainter, ratio: float, dessus: bool) -> None:
        """
        Banc de nuages, au-dessus de la limite entre le paysage et l'aéroport.

        Il est posé sous l'avion, puis une seconde fois `dessus`, de plus en plus
        opaque à mesure que l'avion descend et s'y enfonce.
        """

        image, ombre = _images_banc(ratio)
        x = round((self._approche.aeroport - self._parcours) * ratio)
        x -= image.width() // 2
        if x + image.width() + 20 * ratio < 0:
            return

        if dessus:
            painter.setOpacity(max(0.0, min(0.88, (0.98 - self.altitude) * 2.4)))
        else:
            painter.drawImage(QPointF(x + 12 * ratio, 0), ombre)
        painter.drawImage(x, 0, image)
        painter.setOpacity(1.0)

    def _dessiner_fumee(self, painter: QPainter) -> None:
        """Bouffées de fumée des pneus, là où ils ont touché la piste."""

        if self._toucher is None:
            return

        instant, lieu = self._toucher
        age = (self._temps - instant) / 1.1
        if age >= 1:
            return

        x = lieu - self._parcours - 1.0
        for k, (ecart_x, ecart_y) in enumerate(
            ((0, -3.2), (0, 3.2), (-5, -2), (-4, 2.4))
        ):
            r = 1.2 + (4.6 + k * 0.5) * age**0.6
            volute = QColor(236, 238, 240, round(165 * (1 - age) ** 1.4))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(volute)
            centre = QPointF(x + ecart_x * (0.4 + age), HAUTEUR_VUE / 2 + ecart_y)
            painter.drawEllipse(centre, r * 1.25, r)

    def _dessiner_trainees(self, painter: QPainter, y: float, altitude: float) -> None:
        """Traînées de condensation, qui s'élargissent et s'effacent."""

        if altitude < 0.3:
            return

        fin = self._x - 15.0
        debut = fin - 210.0
        voile = QLinearGradient(debut, 0, fin, 0)
        for position, alpha in ((0.0, 0), (0.55, 70), (0.93, 165), (1.0, 0)):
            opacite = round(alpha * (altitude - 0.3) / 0.7)
            voile.setColorAt(position, QColor(255, 255, 255, opacite))

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(voile))
        for sens in (-1, 1):
            axe = y + sens * self._ecart_trainees
            painter.drawPolygon(
                QPolygonF(
                    [
                        QPointF(fin, axe - 0.5),
                        QPointF(debut, axe - 1.9),
                        QPointF(debut, axe + 1.9),
                        QPointF(fin, axe + 0.5),
                    ]
                )
            )

    def _dessiner_ombre_avion(
        self, painter: QPainter, y: float, echelle: float, altitude: float
    ) -> None:
        """Ombre de l'avion, qui s'éloigne de lui quand il monte."""

        if self._ombre_avion is None:
            cote = self.avion.taille * 1.3
            centre = QPointF(cote / 2, cote / 2)
            image = _preparer(
                cote, cote, 2.0, lambda p: self.avion.dessiner(p, centre, feux=False)
            )
            self._ombre_avion = _adoucir(_teinter(image, QColor(22, 38, 48, 105)), 3)

        demi = self.avion.taille * 1.3 * echelle * (1 - 0.12 * altitude) / 2
        centre = QPointF(self._x + 1.0 + 9.0 * altitude, y + 1.4 + 9.0 * altitude)
        painter.drawImage(
            QRectF(centre.x() - demi, centre.y() - demi, 2 * demi, 2 * demi),
            self._ombre_avion,
        )

    def paintEvent(self, event) -> None:

        ratio = self.devicePixelRatioF()
        altitude = self.altitude

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)

        echelle = 0.87 + 0.13 * altitude
        y = HAUTEUR_VUE / 2 + 0.9 * altitude * math.sin(self._temps * 0.9)

        def pixel_pour_pixel(dessiner, *options) -> None:
            painter.save()
            painter.scale(1 / ratio, 1 / ratio)
            dessiner(painter, ratio, *options)
            painter.restore()

        # Sol, ombre de l'avion puis nuages.
        pixel_pour_pixel(self._dessiner_sol)
        self._dessiner_fumee(painter)
        self._dessiner_ombre_avion(painter, y, echelle, altitude)
        pixel_pour_pixel(self._dessiner_nuages)
        if self._approche is not None:
            pixel_pour_pixel(self._dessiner_banc, False)

        # Avion : la postcombustion du Rafale ne sert qu'au décollage.
        self._dessiner_trainees(painter, y, altitude)
        decollage = self._temps_vol > 0 and self._approche is None
        self.avion.dessiner(
            painter,
            QPointF(self._x, y),
            rotation=0.9 * altitude * math.sin(self._temps * 0.63),
            echelle=echelle,
            postcombustion=1.0 - altitude if decollage else 0.0,
        )

        # Accueil à l'aéroport, puis nuages traversés pendant la descente.
        if self._approche is not None:
            deploiement = 0.0
            if self._avec_passerelle:
                t = (self._temps_approche - DUREE_APPROCHE) / DUREE_PASSERELLE
                t = max(0.0, min(1.0, t))
                deploiement = t * t * (3 - 2 * t)
            painter.save()
            x = round((self._approche.aeroport - self._parcours) * ratio) / ratio
            painter.translate(x, 0)
            ciel.dessiner_accueil(painter, self._temps, deploiement)
            painter.restore()
            pixel_pour_pixel(self._dessiner_banc, True)

        # Le papier est légèrement en relief autour de la fenêtre.
        for hauteur, alpha in ((0, 70), (1, 26)):
            painter.fillRect(
                QRectF(0, hauteur, self.width(), 1), QColor(12, 34, 42, alpha)
            )
        painter.fillRect(
            QRectF(0, HAUTEUR_VUE - 1, self.width(), 1), QColor(12, 34, 42, 45)
        )

        painter.end()


# 4 -- Animation légère --------------------------------------------------------


class AnimationCreationLegere(QWidget):
    """
    Progression présentée comme une carte d'embarquement :

    - en-tête : texte principal ;
    - fenêtre : vol de l'avion ;
    - pied : texte secondaire en italique ;
    - souche : nombre de cartes et code-barres.

    Elle n'existe qu'en une version, quel que soit le style de l'application.

    API publique :
        set_texte_haut(texte)
        set_texte_bas(texte)
        set_maximum(maximum)
        set_valeur(valeur)

    Animation :
        demarrer()
        arreter()
        terminer()

    Signal :
        fini : l'avion a atterri et rejoint son poste
    """

    fini = pyqtSignal()

    def __init__(self, parent=None):

        super().__init__(parent)

        self._texte_haut = "Préparation des destinations"
        self._texte_bas = "Création des cartes en cours…"
        self._maximum = 100
        self._valeur = 0

        self.setFixedHeight(HAUTEUR_WIDGET)
        self.setMinimumWidth(240)

        self.vue = VueDuCiel(self)
        self.vue.fini.connect(self.fini)

    # 4.1 -- API publique : textes ---------------------------------------------

    def set_texte_haut(self, texte):
        """Change le texte du haut."""
        self._texte_haut = str(texte)
        self.update()

    def set_texte_bas(self, texte):
        """Change le texte du bas."""
        self._texte_bas = str(texte)
        self.update()

    # 4.2 -- API publique : progression ----------------------------------------

    def set_maximum(self, maximum):
        """Change le nombre de cartes à créer."""
        self._maximum = max(0, int(maximum))
        self.set_valeur(self._valeur)

    def set_valeur(self, valeur):
        """Change le nombre de cartes créées."""
        self._valeur = max(0, min(int(valeur), self._maximum))
        self.vue.set_progression(self._valeur / max(1, self._maximum))
        self.update()

    # 4.3 -- Contrôle de l'animation -------------------------------------------

    def demarrer(self):

        self.vue.demarrer()

    def arreter(self):

        self.vue.arreter()

    def terminer(self):
        """Toutes les cartes sont créées : l'avion atterrit, puis `fini` est émis."""

        self.vue.terminer()

    def montrer_en_route(self):
        """Place l'avion en croisière, pour un aperçu."""

        self._placer_vue()
        self.vue.montrer_en_route()

    # 4.4 -- Dessin du billet --------------------------------------------------

    def resizeEvent(self, event):

        super().resizeEvent(event)
        self._placer_vue()

    def _placer_vue(self) -> None:
        """Étend la fenêtre du billet jusqu'à la souche."""

        largeur = max(1, self.width() - LARGEUR_SOUCHE)
        self.vue.setGeometry(0, HAUTEUR_ENTETE, largeur, HAUTEUR_VUE)

    def _contour(self) -> QPainterPath:
        """Contour du billet, avec les encoches de la ligne de découpe."""

        papier = QPainterPath()
        papier.addRoundedRect(QRectF(0, 0, self.width(), HAUTEUR_PAPIER), 8, 8)

        encoches = QPainterPath()
        for y in (0.0, HAUTEUR_PAPIER):
            encoches.addEllipse(
                QPointF(self.width() - LARGEUR_SOUCHE, y), RAYON_ENCOCHE, RAYON_ENCOCHE
            )
        return papier.subtracted(encoches)

    def _dessiner_papier(self, painter: QPainter, contour: QPainterPath) -> None:
        """Papier, vaguelettes imprimées et en-tête aux couleurs de l'avion."""

        largeur = self.width()
        x_decoupe = largeur - LARGEUR_SOUCHE

        painter.fillPath(contour.translated(0, 1.4), QColor(60, 52, 40, 46))
        painter.fillPath(contour, QColor(COULEUR_PAPIER))

        painter.save()
        painter.setClipPath(contour)

        painter.setPen(QPen(QColor(COULEUR_GUILLOCHE), 0.8))
        for k in range(16):
            vague = QPolygonF(
                [
                    QPointF(x, 16 + 4.2 * k + 2.4 * math.sin(x / 13 + k * 0.7))
                    for x in range(0, largeur + 6, 6)
                ]
            )
            painter.drawPolyline(vague)

        # En-tête, et filets inclinés qui rappellent la livrée.
        entete = QLinearGradient(0, 0, 0, HAUTEUR_ENTETE)
        entete.setColorAt(0.0, QColor(COULEUR_ENTETE).lighter(112))
        entete.setColorAt(1.0, QColor(COULEUR_ENTETE).darker(112))
        painter.fillRect(QRectF(0, 0, largeur, HAUTEUR_ENTETE), entete)

        painter.setPen(Qt.PenStyle.NoPen)
        for x, l, couleur in (
            (x_decoupe - 34, 8.0, COULEUR_ACCENT),
            (x_decoupe - 23, 2.4, COULEUR_TEXTE_ENTETE),
        ):
            painter.setBrush(QColor(couleur))
            painter.drawPolygon(
                QPolygonF(
                    [
                        QPointF(x + 7, 0),
                        QPointF(x + 7 + l, 0),
                        QPointF(x + l, HAUTEUR_ENTETE),
                        QPointF(x, HAUTEUR_ENTETE),
                    ]
                )
            )

        # Ligne de découpe.
        perforation = QPen(QColor(COULEUR_PERFORATION), 1.2, Qt.PenStyle.CustomDashLine)
        perforation.setDashPattern([2.0, 2.4])
        painter.setPen(perforation)
        painter.drawLine(
            QPointF(x_decoupe + 0.6, HAUTEUR_ENTETE + 3),
            QPointF(x_decoupe + 0.6, HAUTEUR_PAPIER - RAYON_ENCOCHE - 1),
        )
        painter.restore()

    def _dessiner_souche(self, painter: QPainter) -> None:
        """Avancement en grand, silhouette d'avion et code-barres."""

        x = self.width() - LARGEUR_SOUCHE
        zone = QRectF(x + 8, HAUTEUR_ENTETE + 2, LARGEUR_SOUCHE - 16, 28)

        ratio = f"{self._valeur} / {self._maximum}"
        police = QFont(self.font())
        police.setWeight(QFont.Weight.DemiBold)
        taille = 16.0
        police.setPointSizeF(taille)
        while taille > 8 and (
            QFontMetricsF(police).horizontalAdvance(ratio) > zone.width()
        ):
            taille -= 0.5
            police.setPointSizeF(taille)
        painter.setFont(police)
        painter.setPen(QColor(COULEUR_ENCRE))
        painter.drawText(zone, Qt.AlignmentFlag.AlignCenter, ratio)

        # Petit avion imprimé dans l'en-tête, au centre de la souche.
        painter.save()
        painter.translate(x + LARGEUR_SOUCHE / 2, HAUTEUR_ENTETE / 2)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(COULEUR_TEXTE_ENTETE))
        painter.drawRoundedRect(QRectF(-7, -1.1, 14, 2.2), 1.1, 1.1)
        for sens in (-1, 1):
            for aile in (
                [(3.0, 0), (-2.6, 6.4 * sens), (-4.4, 6.4 * sens), (-1.6, 0)],
                [(-4.6, 0), (-7.0, 2.9 * sens), (-8.0, 2.9 * sens), (-6.9, 0)],
            ):
                painter.drawPolygon(QPolygonF([QPointF(*point) for point in aile]))
        painter.restore()

        # Code-barres, toujours identique.
        alea = random.Random(2)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(COULEUR_ENCRE))
        barre = zone.left() + 1
        while barre < zone.right() - 1:
            epaisseur = alea.choice((0.67, 1.34, 1.34, 2.0))
            painter.drawRect(QRectF(barre, 50.0, epaisseur, 16.0))
            barre += epaisseur + alea.choice((1.34, 1.34, 2.0))

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        self._dessiner_papier(painter, self._contour())
        self._dessiner_souche(painter)

        # Textes, coupés par « … » s'ils sont trop longs.
        largeur = self.width() - LARGEUR_SOUCHE
        for texte, zone, couleur, corps, italique in (
            (
                self._texte_haut,
                QRectF(12, 0, largeur - 54, HAUTEUR_ENTETE - 0.5),
                COULEUR_TEXTE_ENTETE,
                9.0,
                False,
            ),
            (
                self._texte_bas,
                QRectF(12, HAUTEUR_ENTETE + HAUTEUR_VUE - 0.7, largeur - 28, 14),
                COULEUR_TEXTE_PIED,
                8.0,
                True,
            ),
        ):
            police = QFont(self.font())
            police.setPointSizeF(corps)
            police.setItalic(italique)
            if not italique:
                police.setWeight(QFont.Weight.DemiBold)
            painter.setFont(police)
            painter.setPen(QColor(couleur))
            painter.drawText(
                zone,
                Qt.AlignmentFlag.AlignVCenter
                | Qt.AlignmentFlag.AlignLeft
                | Qt.TextFlag.TextDontClip,
                QFontMetricsF(police).elidedText(
                    texte, Qt.TextElideMode.ElideRight, zone.width()
                ),
            )

        painter.end()


# 5 -- Test autonome -----------------------------------------------------------


if __name__ == "__main__":

    class FenetreTest(QWidget):
        """
        Vol complet, sans rien avoir à régler : les cartes avancent toutes seules de
        0 à N, l'avion atterrit, puis la démonstration recommence.
        """

        PAYS = ("France", "Italie", "Grèce", "Égypte", "Kenya", "Inde", "Népal")
        PAYS += ("Japon", "Australie", "Pérou", "Canada", "Islande")

        # L'avion a le temps de survoler tout le paysage. Durées en millisecondes.
        DUREE_CARTE = round(1000 * ciel.LONGUEUR / VITESSE_CROISIERE / len(PAYS))
        PAUSE = 2000

        def __init__(self):

            super().__init__()

            self.setWindowTitle("Test – Animation légère")
            self.resize(690, 150)
            self.animation = None

            bouton_debut = QPushButton("Recommencer")
            bouton_debut.clicked.connect(self.recommencer)
            self.bouton_fin = QPushButton("Atterrir maintenant")
            self.bouton_fin.clicked.connect(self.atterrir)

            boutons = QHBoxLayout()
            boutons.addWidget(bouton_debut)
            boutons.addWidget(self.bouton_fin)

            self.disposition = QVBoxLayout(self)
            self.disposition.setContentsMargins(20, 20, 20, 20)
            self.disposition.addLayout(boutons)

            self.minuterie = QTimer(self)
            self.minuterie.timeout.connect(self.carte_suivante)
            self.minuterie_reprise = QTimer(self, singleShot=True, interval=self.PAUSE)
            self.minuterie_reprise.timeout.connect(self.recommencer)

            self.recommencer()

        def recommencer(self):

            if self.animation is not None:
                self.animation.arreter()
                self.animation.deleteLater()

            self.valeur = 0
            self.animation = AnimationCreationLegere()
            self.animation.set_texte_haut("Préparation des données")
            self.animation.set_texte_bas("Création de vos cartes de voyage")
            self.animation.set_maximum(len(self.PAYS))
            self.animation.fini.connect(self.minuterie_reprise.start)
            self.disposition.insertWidget(0, self.animation)
            self.animation.demarrer()

            self.bouton_fin.setEnabled(True)
            self.minuterie_reprise.stop()
            self.minuterie.start(self.PAUSE)

        def carte_suivante(self):

            if self.valeur == len(self.PAYS):
                self.atterrir()
                return

            pays = self.PAYS[self.valeur]
            self.valeur += 1
            self.animation.set_valeur(self.valeur)
            self.animation.set_texte_haut(f"Carte en cours de création : {pays}")
            self.minuterie.start(self.DUREE_CARTE)

        def atterrir(self):

            self.minuterie.stop()
            self.bouton_fin.setEnabled(False)
            self.animation.set_valeur(len(self.PAYS))
            self.animation.set_texte_haut("Toutes les cartes ont été ajoutées")
            self.animation.terminer()

    app = QApplication(sys.argv)
    fenetre = FenetreTest()
    fenetre.show()
    sys.exit(app.exec())
