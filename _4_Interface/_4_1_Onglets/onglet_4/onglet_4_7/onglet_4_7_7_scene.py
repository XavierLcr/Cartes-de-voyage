################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_7                                #
# Onglet 4.7.7 – Scène : le parchemin sur le bureau et ses animations          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


if __name__ == "__main__":

    import sys, os

    sys.path.append(os.getcwd())

import math
import random
from typing import NamedTuple

from PyQt6.QtCore import (
    QEasingCurve,
    QElapsedTimer,
    QPointF,
    QRect,
    QRectF,
    QSize,
    Qt,
    QTimer,
)
from PyQt6.QtGui import QColor, QImage, QPainter
from PyQt6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from _0_Utilitaires._0_02_couleurs import degrade_vertical
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_1_style_parchemin import (
    DEBORD_BAGUETTE,
    LISSAGE,
    bande_papier,
    dessiner_papier,
    dessiner_rouleau,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_3_plume import (
    LigneManuscrite,
    dessiner_plume,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_4_decor import (
    MARGE_CUIR,
    dessiner_aiguille,
    dessiner_boussole,
    dessiner_bureau,
    dessiner_encrier,
    dessiner_loupe,
    dessiner_passeport,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_5_pages import (
    INTERLIGNE,
    MARGE,
    est_vers_la_gauche,
    page_accueil,
    page_message,
    page_portrait,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_6_barre_defilement import (
    BarreLatitudes,
)

IMAGE_MS = 30
RAYON_MIN, RAYON_MAX = 12.0, 20.0  # rouleaux presque vides et bien remplis
HAUTEUR_COMMANDES = 82
HAUTEUR_CHANT = 20

VITESSE_ENCRE = 430.0  # pixels d'encre par seconde, pendant l'attente
DUREE_ECRITURE = 4.5  # durée maximale de l'écriture du portrait, en secondes
LIGNES_FIXES = 4  # lignes écrites avant que le papier n'avance
LIGNES_PAR_ENCRAGE = 4


# 1 -- Outils ------------------------------------------------------------------


class Plume(NamedTuple):
    """État de la plume ; voir dessiner_plume."""

    pointe: QPointF
    angle: float
    hauteur: float
    immersion: float


def _adoucir(t: float) -> float:
    """Départ et arrivée progressifs."""

    return QEasingCurve(QEasingCurve.Type.InOutCubic).valueForProgress(min(1.0, t))


def _ensemble(*animations):
    """Joue plusieurs animations en même temps, jusqu'à la fin de la dernière."""

    animations = list(animations)
    while animations:
        for animation in animations[:]:
            try:
                next(animation)
            except StopIteration:
                animations.remove(animation)
        if animations:
            yield


# 2 -- Scène -------------------------------------------------------------------


class SceneParchemin(QWidget):
    """Bureau d'explorateur sur lequel se déroule et s'écrit le parchemin.

    Le parchemin est une longue bande : les ordonnées des pages et des lignes
    partent du haut de cette bande, `defilement` étant la longueur déjà passée
    dans le rouleau du haut. Rien n'apparaît donc d'un coup : une nouvelle page
    arrive toujours par le rouleau du bas.

    Chaque animation est un générateur qui avance d'une image à chaque `yield`.
    Le minuteur est arrêté lorsqu'aucune animation n'est en cours ou que
    l'onglet est masqué.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumSize(360, 300)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        # Contenu
        self._titre = ""
        self._contenu = ("accueil",)
        self._pages = []  # couples (ordonnée, Page)
        self._lignes = []  # couples (ordonnée, image) des lignes de l'attente
        self._ligne_en_cours = None  # (ordonnée, LigneManuscrite, distance)
        self._ecriture = None  # (lignes écrites, part de la suivante)
        self._sceau = 1.0

        # État
        self._attente = False
        self._pressee = False
        self._ouverture = 0.0
        self._deja_deroule = 0.0  # papier passé avant l'origine de la bande
        self.defilement = 0.0
        self._plume = None  # None : la plume repose dans l'encrier
        self._agitation = 0.0
        self._temps = 0.0
        self._fond = None
        self._clef_fond = None

        # Animations
        self._dt = 0.0
        self._scenario = self._ouvrir()
        self._chrono = QElapsedTimer()
        self._minuteur = QTimer(self)
        self._minuteur.setInterval(IMAGE_MS)
        self._minuteur.timeout.connect(self._animer)
        self._apres_taille = QTimer(self)
        self._apres_taille.setSingleShot(True)
        self._apres_taille.setInterval(150)
        self._apres_taille.timeout.connect(self._appliquer_taille)

        # Barre de défilement
        self.barre = BarreLatitudes(self)
        self.barre.hide()
        self.barre.valueChanged.connect(self._defiler)

        # Tiroir des commandes, au bas du bureau
        self.hauteur_facade = HAUTEUR_COMMANDES
        self.commandes = QHBoxLayout()
        self.commandes.setSpacing(12)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 0, 22, 12)
        layout.addStretch()
        layout.addLayout(self.commandes)

    # 2.1 -- Contenu -----------------------------------------------------------

    def set_titre(self, titre: str) -> None:
        """Change le titre calligraphié, dans la langue de l'application."""

        self._titre = titre
        self._reconstruire()

    def afficher_accueil(self) -> None:
        """Montre la mappemonde sur un parchemin que l'on vient d'ouvrir."""

        self._contenu = ("accueil",)
        self._remettre_a_plat()
        self._ouverture = 0.0
        self._lancer(self._ouvrir())

    def afficher_message(self, message: str, categories: list) -> None:
        """Montre un message et les modèles conseillés ; range les commandes."""

        self.hauteur_facade = HAUTEUR_CHANT
        self._contenu = ("message", message, categories)
        self._reconstruire()

    def commencer_attente(self) -> None:
        """La plume se met à écrire, jusqu'à l'arrivée du portrait."""

        self._attente = True
        self._lancer(self._ecrire_en_attendant())

    def livrer(self, texte: str, erreur: bool = False, categories: list = ()) -> None:
        """
        Déroule le portrait, ou un message d'erreur, et termine l'attente.

        categories : modèles conseillés à montrer sous le message d'erreur.
        """

        self._attente = False
        self._contenu = (
            ("message", texte, categories) if erreur else ("portrait", texte)
        )
        self.setAccessibleDescription(texte)
        self._lancer(self._livrer())

    def annuler_attente(self) -> None:
        """Interrompt l'écriture et revient à l'accueil."""

        self._attente = False
        self.afficher_accueil()

    def _creer_page(self):
        """Compose la page courante aux dimensions actuelles."""

        zone = self._zone_utile()
        taille = zone.width(), zone.height()

        if self._contenu[0] == "accueil":
            return page_accueil(self._titre, *taille)
        if self._contenu[0] == "portrait":
            return page_portrait(self._titre, self._contenu[1], *taille)
        return page_message(self._contenu[1], self._contenu[2], *taille)

    def _remettre_a_plat(self) -> None:
        """Pose directement la page courante, sans animation."""

        self._pages, self._lignes = [(0.0, self._creer_page())], []
        self._ligne_en_cours = self._ecriture = self._plume = None
        self._sceau, self._agitation = 1.0, 0.0
        self.defilement = 0.0
        self._regler_barre()

    def _reconstruire(self) -> None:
        """Recompose la page après un changement de langue ou de taille."""

        if self._attente:
            # L'écriture reprend au début d'une feuille vierge.
            self._pages, self._lignes = [], []
            self._ligne_en_cours, self._plume = None, None
            self.defilement = 0.0
            self._lancer(self._ecrire_en_attendant(papier_neuf=True))
        else:
            position = self.defilement / max(1, self.barre.maximum())
            self._scenario = None
            self._minuteur.stop()
            if self._ouverture < 1:
                self._lancer(self._ouvrir())
            self._remettre_a_plat()
            self.barre.setValue(round(position * self.barre.maximum()))

        self.update()

    # 2.2 -- Géométrie ---------------------------------------------------------

    def _hauteur_plateau(self) -> int:
        return self.height() - self.hauteur_facade

    def _largeur_papier(self) -> int:
        """Largeur paire, pour que le papier soit centré au pixel près."""

        largeur = min(720, max(240, self.width() - 210))

        return largeur - (largeur - self.width()) % 2

    def _axes(self) -> tuple[float, float]:
        """Ordonnées des deux baguettes une fois le parchemin ouvert."""

        return MARGE_CUIR + 21.0, self._hauteur_plateau() - MARGE_CUIR - 21.0

    def _zone_utile(self) -> QRectF:
        """Partie du parchemin visible entre les deux rouleaux."""

        haut, bas = self._axes()
        largeur = self._largeur_papier()

        return QRectF(
            (self.width() - largeur) / 2,
            haut + RAYON_MAX,
            largeur,
            max(40.0, bas - haut - 2 * RAYON_MAX),
        )

    def _objets(self) -> tuple[float, float, float]:
        """Abscisses des objets, à gauche et à droite, et leur échelle."""

        bande = self._zone_utile().left() - DEBORD_BAGUETTE - MARGE_CUIR
        x = MARGE_CUIR + max(20.0, bande / 2)
        echelle = min(bande / 67, self._hauteur_plateau() / 388, 1.7)

        return x, self.width() - x, max(0.35, echelle)

    def _encrier(self) -> Plume:
        """Plume au repos : sa pointe est au centre de l'encrier."""

        _, x, k = self._objets()

        return Plume(QPointF(x, self._axes()[1] - 26 * k), -1.0, 0.8, 1.0)

    # 2.3 -- Moteur d'animation ------------------------------------------------

    def _lancer(self, scenario) -> None:
        """Remplace l'animation en cours."""

        self._scenario = scenario
        self._pressee = False
        if self.isVisible():
            self._chrono.start()
            self._minuteur.start()

    def _animer(self) -> None:
        """Avance l'animation d'une image."""

        # Une image très en retard ne doit pas faire sauter l'animation.
        self._dt = min(0.08, self._chrono.restart() / 1000)
        self._temps += self._dt

        cible = 1.0 if self._attente else 0.0
        self._agitation += (cible - self._agitation) * min(1.0, 1.6 * self._dt)

        try:
            next(self._scenario)
        except StopIteration:
            self._scenario = None
            self._minuteur.stop()

        self.update(QRect(0, 0, self.width(), self._hauteur_plateau()))

    def _glisser(self, attribut: str, fin: float, duree: float):
        """Mène un attribut jusqu'à sa valeur finale."""

        debut, t = getattr(self, attribut), 0.0
        while t < duree and not self._pressee:
            t += self._dt
            setattr(self, attribut, debut + (fin - debut) * _adoucir(t / duree))
            yield
        setattr(self, attribut, fin)

    def _attendre(self, duree: float):
        """Pause."""

        t = 0.0
        while t < duree and not self._pressee:
            t += self._dt
            yield

    def _voler(self, arrivee: Plume, duree: float, retard: float = 0.0, saut=26.0):
        """Déplace la plume dans les airs jusqu'à son nouvel état."""

        yield from self._attendre(retard)
        depart, t = self._plume or self._encrier(), 0.0

        while t < duree:
            t += self._dt
            u = _adoucir(t / duree)
            arc = math.sin(math.pi * min(1.0, t / duree))
            self._plume = Plume(
                depart.pointe
                + (arrivee.pointe - depart.pointe) * u
                - QPointF(0, saut * arc),
                depart.angle + (arrivee.angle - depart.angle) * u,
                max(arc, depart.hauteur + (arrivee.hauteur - depart.hauteur) * u),
                # La pointe sort tout de suite de l'encrier et y rentre en dernier
                max(depart.immersion * (1 - 6 * t / duree), 0.0)
                + max(arrivee.immersion * (6 * min(1.0, t / duree) - 5), 0.0),
            )
            yield

        self._plume = arrivee

    def _sur_la_page(
        self, x: float, y: float, defilement: float | None = None
    ) -> Plume:
        """Plume posée sur la bande, inclinée comme par une main droite."""

        zone = self._zone_utile()
        defilement = self.defilement if defilement is None else defilement
        pointe = QPointF(zone.left() + x, zone.top() + y - defilement)

        return Plume(pointe, 27 + 3 * math.sin(x * 0.045), 0.0, 0.0)

    # 2.4 -- Scénarios ---------------------------------------------------------

    def _ouvrir(self):
        """Le parchemin s'ouvre depuis son milieu."""

        yield from self._attendre(0.15)
        yield from self._glisser("_ouverture", 1.0, 1.1)
        yield from self._montrer_barre()

    def _ecrire_en_attendant(self, papier_neuf: bool = False):
        """La plume couvre le parchemin de lignes, que le papier emporte."""

        hasard = random.Random()
        zone = self._zone_utile()
        vers_la_gauche = est_vers_la_gauche(self._titre)

        # Une feuille vierge monte du rouleau du bas.
        fin = max([y + page.hauteur for y, page in self._pages], default=0.0)
        origine = 0.0 if papier_neuf else max(self.defilement + zone.height(), fin)
        premiere = origine + 34.0
        depart = zone.width() - MARGE if vers_la_gauche else MARGE

        yield from self._masquer_barre()
        yield from _ensemble(
            self._glisser("_ouverture", 1.0, 0.8 * (self._ouverture < 1)),
            self._glisser("defilement", origine, 0 if papier_neuf else 1.4),
            self._voler(self._sur_la_page(depart, premiere, origine), 1.0, retard=0.5),
        )

        numero = 0
        while True:
            y = premiere + numero * INTERLIGNE
            ligne = LigneManuscrite(zone.width() - 2 * MARGE, hasard, vers_la_gauche)
            distance = 0.0
            while distance < ligne.longueur:
                distance = min(ligne.longueur, distance + VITESSE_ENCRE * self._dt)
                self._ligne_en_cours = (y, ligne, distance)
                point = ligne.position(distance)
                self._plume = self._sur_la_page(MARGE + point.x(), y + point.y())
                yield
            self._ligne_en_cours = None
            self._lignes.append((y, self._image_ligne(ligne)))

            # Ce qui a disparu dans le rouleau du haut est oublié.
            self._lignes = [(h, i) for h, i in self._lignes if h > self.defilement - 60]
            self._pages = [
                (h, p) for h, p in self._pages if h + p.hauteur > self.defilement - 60
            ]

            numero += 1
            if numero % LIGNES_PAR_ENCRAGE == 0:
                yield from self._voler(self._encrier(), 0.7)
                yield from self._attendre(0.3)
            avance = origine + max(0, numero - LIGNES_FIXES) * INTERLIGNE
            suivante = self._sur_la_page(depart, premiere + numero * INTERLIGNE, avance)
            yield from _ensemble(
                self._glisser("defilement", avance, 0.55),
                self._voler(suivante, 0.6, saut=12.0),
            )

    def _livrer(self):
        """Le portrait monte du rouleau du bas, puis la plume l'écrit."""

        page, zone = self._creer_page(), self._zone_utile()
        encre = [y for y, _ in self._lignes]
        if self._ligne_en_cours is not None:
            encre.append(self._ligne_en_cours[0])
        origine = max([self.defilement + zone.height()] + [y + 40.0 for y in encre])

        portrait = self._contenu[0] == "portrait"
        self._pages.append((origine, page))
        self._ecriture = (0, 0.0) if portrait else None
        self._sceau = 0.0

        animations = [self._glisser("defilement", origine, 1.5)]
        visibles = [r for r in page.lignes if r[0].bottom() <= zone.height() + 8]
        if portrait and visibles:
            premiere, vers_la_gauche = visibles[0]
            x = premiere.right() if vers_la_gauche else premiere.left()
            animations.append(
                self._voler(
                    self._sur_la_page(x, origine + premiere.bottom() - 10, origine), 1.4
                )
            )
        else:
            animations.append(self._voler(self._encrier(), 1.2))
        yield from _ensemble(*animations)

        # La bande repart de zéro : le papier passé n'est plus utile.
        self._deja_deroule += origine
        self.defilement = 0.0
        self._pages, self._lignes = [(0.0, page)], []
        self._ligne_en_cours = None

        if portrait:
            yield from self._ecrire_portrait(visibles)
        self._ecriture = None

        self._regler_barre()
        yield from _ensemble(
            self._voler(self._encrier(), 0.9),
            self._glisser("_sceau", 1.0, 0.35),
            self._montrer_barre(),
        )
        self._plume = None

        # L'aiguille de la boussole finit de se poser sur le nord.
        while self._agitation > 0.02:
            yield
        self._agitation = 0.0

    def _ecrire_portrait(self, lignes: list):
        """Dévoile les lignes visibles, la plume suivant l'encre fraîche."""

        longueur = sum(rect.width() for rect, _ in lignes)
        vitesse = max(520.0, longueur / DUREE_ECRITURE)

        for numero, (rect, vers_la_gauche) in enumerate(lignes):
            avance = 0.0
            while avance < rect.width() and not self._pressee:
                avance += vitesse * self._dt
                part = min(1.0, avance / rect.width())
                self._ecriture = (numero, part)
                x = rect.width() * part
                self._plume = self._sur_la_page(
                    rect.right() - x if vers_la_gauche else rect.left() + x,
                    rect.bottom() - 10 + 3.5 * math.sin(avance * 0.33),
                )
                yield

    def _image_ligne(self, ligne: LigneManuscrite) -> QImage:
        """Garde en image une ligne terminée, dont la base est à 24 pixels."""

        ratio = self.devicePixelRatioF()
        image = QImage(
            math.ceil((ligne.largeur + 20) * ratio),
            math.ceil(44 * ratio),
            QImage.Format.Format_ARGB32_Premultiplied,
        )
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        painter.setRenderHints(LISSAGE)
        painter.translate(10, 24)
        ligne.dessiner(painter, ligne.longueur)
        painter.end()

        return image

    # 2.5 -- Défilement --------------------------------------------------------

    def _regler_barre(self) -> None:
        """Accorde la barre à la page courante ; la place à côté du papier."""

        zone = self._zone_utile()
        page = self._pages[-1][1] if self._pages else None
        surplus = 0 if page is None else math.ceil(page.hauteur - zone.height())

        self.barre.blockSignals(True)
        self.barre.setRange(0, max(0, surplus))
        self.barre.setPageStep(round(zone.height() * 0.85))
        self.barre.setValue(round(self.defilement))
        self.barre.blockSignals(False)
        self.barre.setGeometry(
            round(zone.right()) + 3,
            round(zone.top()) + 2,
            BarreLatitudes.LARGEUR,
            round(zone.height()) - 4,
        )
        self.barre.set_opacite(float(surplus > 0 and self._scenario is None))

    def _montrer_barre(self):
        """Fait apparaître la barre si la page dépasse."""

        t = 0.0
        while self.barre.maximum() > 0 and t < 0.4:
            t += self._dt
            self.barre.set_opacite(min(1.0, t / 0.4))
            yield

    def _masquer_barre(self):
        """Efface la barre avant que le papier ne se mette à défiler."""

        while self.barre.isVisible():
            self.barre.set_opacite(max(0.0, self.barre.opacite - 5 * self._dt))
            yield

    def _defiler(self, valeur: int) -> None:
        """Déroule le parchemin jusqu'à la position de la barre."""

        self.defilement = float(valeur)
        self.update(QRect(0, 0, self.width(), self._hauteur_plateau()))

    def wheelEvent(self, event):
        """La molette déroule le parchemin."""

        if self.barre.isVisible():
            self.barre.event(event)
        else:
            event.ignore()

    def keyPressEvent(self, event):
        """Les flèches et les touches de page déroulent le parchemin."""

        event.ignore()
        if self.barre.isVisible():
            self.barre.event(event)
        if not event.isAccepted():
            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        """Un clic sur le parchemin affiche tout de suite le portrait entier."""

        if not self._attente and self._ecriture is not None:
            self._pressee = True
        super().mousePressEvent(event)

    # 2.6 -- Évènements Qt -----------------------------------------------------

    def showEvent(self, event):
        super().showEvent(event)
        if self._scenario is not None:
            self._chrono.start()
            self._minuteur.start()

    def hideEvent(self, event):
        self._minuteur.stop()
        super().hideEvent(event)

    def resizeEvent(self, event):
        """Attend la fin d'un redimensionnement pour refaire le décor."""

        super().resizeEvent(event)
        if self._fond is None:
            self._appliquer_taille()
        else:
            self.barre.set_opacite(0.0)
            self._apres_taille.start()

    def _appliquer_taille(self) -> None:
        self._fond = None
        self._reconstruire()

    # 2.7 -- Dessin ------------------------------------------------------------

    def _preparer_fond(self) -> None:
        """Bureau et objets immobiles, gardés en image."""

        ratio = self.devicePixelRatioF()
        clef = (self.size(), self.hauteur_facade, ratio)
        if self._fond is not None and (
            clef == self._clef_fond or self._apres_taille.isActive()
        ):
            return

        self._clef_fond = clef
        self._fond = dessiner_bureau(
            self.width(), self.height(), self.hauteur_facade, ratio
        )

        gauche, droite, k = self._objets()
        haut, bas = self._axes()
        painter = QPainter(self._fond)
        painter.setRenderHints(LISSAGE)
        dessiner_boussole(painter, *self._boussole())
        dessiner_passeport(painter, QPointF(gauche, bas - 50 * k), 66 * k)
        dessiner_loupe(painter, QPointF(droite - 6 * k, haut + 34 * k), 24 * k)
        dessiner_encrier(painter, self._encrier().pointe, 24 * k)
        painter.end()

    def _boussole(self) -> tuple[QPointF, float]:
        """Centre et rayon de la boussole."""

        gauche, _, k = self._objets()

        return QPointF(gauche, self._axes()[0] + 46 * k), 28 * k

    def paintEvent(self, event):

        self._preparer_fond()

        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)

        # Pendant un redimensionnement, l'ancienne image est étirée.
        if self._apres_taille.isActive():
            painter.drawPixmap(self.rect(), self._fond)
            return
        painter.drawPixmap(0, 0, self._fond)

        t = self._temps
        angle = 24 * math.sin(1.7 * t) + 13 * math.sin(4.3 * t + 1)
        dessiner_aiguille(painter, *self._boussole(), 14 + self._agitation * angle)

        self._dessiner_parchemin(painter)

        dessiner_plume(
            painter,
            *(self._plume or self._encrier()),
            taille=self._taille_plume(),
            ratio=self.devicePixelRatioF(),
        )

    def _taille_plume(self) -> float:
        """Taille de la plume, accordée à celle des objets."""

        return min(1.45, 1.08 * self._objets()[2])

    def _dessiner_parchemin(self, painter: QPainter) -> None:
        """Papier, contenu puis rouleaux, selon l'ouverture du parchemin."""

        zone, ratio = self._zone_utile(), self.devicePixelRatioF()
        largeur = round(zone.width())
        bande = bande_papier(largeur, ratio)
        haut, bas = self._axes()
        milieu, o = (haut + bas) / 2, self._ouverture
        y_haut = milieu - 15 + (haut - milieu + 15) * o
        y_bas = milieu + 15 + (bas - milieu - 15) * o
        feuille = QRectF(zone.left(), y_haut, largeur, max(0.0, y_bas - y_haut))

        # Ombre du parchemin sur le cuir
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(18, 6, 20, 20))
        for i in range(7):
            painter.drawRoundedRect(feuille.adjusted(4 - i, 0, i, 0), 4, 4)

        passe = self._deja_deroule + self.defilement
        dessiner_papier(painter, bande, feuille, passe + y_haut - haut)

        # Contenu, dans la partie visible du papier
        painter.save()
        painter.setClipRect(feuille, Qt.ClipOperation.IntersectClip)
        origine = zone.topLeft() - QPointF(0, self.defilement)
        for y, page in self._pages:
            if y < self.defilement + zone.height() + 40:
                derniere = page is self._pages[-1][1]
                n_lignes, part = (None, 0.0)
                if derniere and self._ecriture is not None:
                    n_lignes, part = self._ecriture
                page.dessiner(
                    painter,
                    origine + QPointF(0, y),
                    ratio,
                    n_lignes,
                    part,
                    self._sceau if derniere else 1.0,
                )
        for y, image in self._lignes:
            painter.drawImage(origine + QPointF(MARGE - 10, y - 24), image)
        if self._ligne_en_cours is not None:
            y, ligne, distance = self._ligne_en_cours
            painter.save()
            painter.translate(origine + QPointF(MARGE, y))
            ligne.dessiner(painter, distance)
            painter.restore()
        painter.restore()

        # Le papier s'arrondit à l'approche des rouleaux.
        rayon_haut = RAYON_MAX - (RAYON_MAX - RAYON_MIN) * math.exp(-passe / 1500)
        rayon_bas = RAYON_MIN + RAYON_MAX - rayon_haut
        for y, sens in ((y_haut + rayon_haut, 1), (y_bas - rayon_bas, -1)):
            pli = QRectF(zone.left(), min(y, y + 16 * sens), largeur, 16)
            fonce, clair = QColor(88, 52, 18, 70), QColor(88, 52, 18, 0)
            painter.fillRect(
                pli,
                degrade_vertical(
                    pli,
                    (0.0, fonce if sens > 0 else clair),
                    (1.0, clair if sens > 0 else fonce),
                ),
            )

        for y, rayon, ecart in (
            (y_haut, rayon_haut, 0),
            (y_bas, rayon_bas, bas - haut),
        ):
            dessiner_rouleau(
                painter, bande, zone.left(), y, largeur, rayon, passe + ecart, ratio
            )

    def sizeHint(self) -> QSize:
        return QSize(730, 470)


# 3 -- Démonstration -----------------------------------------------------------


if __name__ == "__main__":

    from PyQt6.QtWidgets import QApplication

    application = QApplication([])

    scene = SceneParchemin()
    scene.setWindowTitle("Onglet 4.7 – accueil, attente puis portrait")
    scene.set_titre("Le voyageur que vous êtes")
    scene.show()

    # Sans Ollama : ouverture, douze secondes d'attente, puis portrait d'exemple
    QTimer.singleShot(3500, scene.commencer_attente)
    QTimer.singleShot(
        15500,
        lambda: scene.livrer(
            "Vous êtes un voyageur curieux et fidèle, qui aime revenir sur ses pas "
            "autant que découvrir de nouveaux horizons. L'Italie et la Grèce "
            "reviennent souvent dans vos carnets, presque toujours au printemps.\n"
            "Vos séjours sont plutôt courts, mais réguliers, et souvent partagés "
            "avec vos proches."
        ),
    )

    application.exec()
