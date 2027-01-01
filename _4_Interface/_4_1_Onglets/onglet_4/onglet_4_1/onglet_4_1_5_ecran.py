################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_1                                #
# Onglet 4.1.5 – Carte marine sous verre et ses pays épinglés                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

import numpy as np
from PyQt6.QtCore import (
    QElapsedTimer,
    QEvent,
    QLineF,
    QPointF,
    QRectF,
    Qt,
    QTimer,
    pyqtSignal,
)
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
)
from PyQt6.QtWidgets import QSizePolicy, QWidget

from _0_Utilitaires._0_02_couleurs import avec_alpha, degrade_vertical
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_1_theme import (
    CONTOUR_LAITON,
    COULEURS,
    ENCRE,
    LISSAGE,
    MER_BORD,
    MER_CENTRE,
    MONTURE,
    PORCELAINE,
    PORCELAINE_OMBRE,
    couleur_littoral,
    couleur_terre,
    laiton_poli,
    laiton_tourne,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_2_geographie import (
    CADRAGES,
    PARALLELES,
    PERIODE,
    POLE,
    ReseauPays,
    creer_hauts_fonds,
    tracer_rose,
    tracer_terres,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_3_camera import (
    ZOOM_MAX,
    Camera,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_4_epingles import (
    dessiner_epingles,
    dessiner_etiquette,
    dessiner_liaison,
    dessiner_liaisons_discretes,
    image_nom,
    placer_noms,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_2_mappemonde import (
    projeter_planisphere,
)

DUREE_POSE = 1700
RAYON_COINS = 9.0

# Zoom à partir duquel les pays sont nommés
ZOOM_NOMS = 1.6

# Place laissée aux épingles des pays situés juste hors de l'écran
MARGE = 40.0

# Débord du calque autour de l'écran : on peut glisser d'autant sans redessiner
DEBORD = 90


def _adoucir(t: float) -> float:
    """Départ et arrivée en douceur, pour t entre 0 et 1."""

    return t * t * t * (t * (6 * t - 15) + 10)


# 1 -- Écran -------------------------------------------------------------------


class EcranMonde(QWidget):
    """Carte marine où chaque pays visité est marqué d'une épingle.

    On le parcourt à la souris (glisser, molette, double-clic), au clavier ou
    avec les trois boutons de laiton. Rien n'est recalculé au repos.
    """

    continent_choisi = pyqtSignal(str)
    pose_avance = pyqtSignal(float)

    def __init__(self, contours: dict, reseau: ReseauPays, parent=None):
        super().__init__(parent)

        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(200, 120)

        # Monde
        self.reseau = reseau
        self._terres = tracer_terres(contours)
        self._hauts_fonds = creer_hauts_fonds(self._terres)
        self._rose = tracer_rose()

        # Pays
        n = len(reseau.pays)
        self._visites = np.zeros(n, dtype=bool)
        self._couleurs = [COULEURS[continent] for continent in reseau.continents]
        rangs = {continent: i for i, continent in enumerate(COULEURS)}
        self._rang_continent = np.array(
            [rangs[continent] for continent in reseau.continents], dtype=int
        )
        self._teintes = {}
        self._noms = list(reseau.pays)
        self._drapeaux, self._vignettes = {}, {}

        # Vue
        self.camera = Camera()
        self._continent, self._continent_survole = "", ""
        self._opacites = np.ones(len(COULEURS))
        self._pays_survole: int | None = None
        self._bouton_survole: int | None = None
        self._souris: QPointF | None = None
        self._deplacee = False

        # Noms affichés
        self._tailles_noms = np.zeros((n, 2))
        self._alpha_noms = np.zeros(n)
        self._places_noms = np.zeros((n, 2))
        self._choix_noms: dict[int, tuple[np.ndarray, np.ndarray]] = {}

        # Animations en cours
        self._vol = None
        self._zoom_vise = None
        self._pose, self._a_poser = 1.0, False
        self._chrono = QElapsedTimer()
        self._minuteur = QTimer(self)
        self._minuteur.setTimerType(Qt.TimerType.PreciseTimer)
        self._minuteur.setInterval(16)
        self._minuteur.timeout.connect(self._animer)

        # Images fixes, refaites quand la taille change
        self._fond, self._verre = QPixmap(), QPixmap()

        # Terres et réseau, avec la vue pour laquelle ils ont été dessinés
        self._calque, self._vue_calque = QPixmap(), None

        self.set_visites(set())

    # 1.1 -- Données -----------------------------------------------------------

    def set_visites(self, pays_visites: set) -> None:
        """Change les pays visités ; ils sont épinglés dès que la carte est visible."""

        visites = np.array(
            [pays in pays_visites for pays in self.reseau.pays], dtype=bool
        )
        nouveaux = not np.array_equal(visites, self._visites)
        self._visites = visites

        for i, continent in enumerate(COULEURS):
            membres = visites[self._rang_continent == i]
            part = float(membres.mean()) if len(membres) else 0.0
            self._teintes[continent] = (
                couleur_terre(continent, part),
                couleur_littoral(continent, part),
            )

        # Les pays visités sont nommés en premier, puis ceux qui ont beaucoup
        # de voisins : les plus petits n'apparaissent qu'en zoomant.
        self._ordre_noms = np.lexsort((-self.reseau.n_voisins, ~visites))
        self._mesurer_noms()

        if nouveaux:
            self._a_poser = bool(visites.any())
            self._pose = 0.0 if self._a_poser else 1.0
            self.pose_avance.emit(self._pose)
            if self.isVisible():
                self._lancer()
        self._vue_calque = None
        self.update()

    def set_noms(self, noms: dict) -> None:
        """Change les noms affichés, donnés par pays."""

        self._noms = [noms.get(pays, pays) for pays in self.reseau.pays]
        self._mesurer_noms()
        self.update()

    def set_drapeaux(self, drapeaux: dict) -> None:
        """Fournit les drapeaux montrés au survol des pays."""

        self._drapeaux = drapeaux
        self._vignettes.clear()

    def _vignette(self, pays: str) -> QPixmap:
        """Petit drapeau à la densité de l'écran, réduit une seule fois."""

        if pays not in self._vignettes:
            ratio = self.devicePixelRatioF()
            drapeau = self._drapeaux.get(pays) or QPixmap()
            if not drapeau.isNull():
                drapeau = drapeau.scaled(
                    round(28 * ratio),
                    round(18 * ratio),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                drapeau.setDevicePixelRatio(ratio)
            self._vignettes[pays] = drapeau

        return self._vignettes[pays]

    def _mesurer_noms(self) -> None:
        """Mesure les noms ; ceux à afficher seront choisis au dessin."""

        ratio = self.devicePixelRatioF()
        self._tailles_noms = np.array(
            [
                (image.width() / ratio, image.height() / ratio)
                for image in (
                    image_nom(nom, bool(visite), ratio)
                    for nom, visite in zip(self._noms, self._visites, strict=True)
                )
            ]
        ).reshape(-1, 2)
        self._choix_noms.clear()

    # 1.2 -- Continents --------------------------------------------------------

    def viser_continent(self, continent: str) -> None:
        """Survole un continent, ou le monde entier si le nom est vide."""

        self._continent = continent
        self._voler(
            self._vue_continent(continent) if continent else self.camera.vue_monde()
        )

    def _vue_continent(self, continent: str) -> tuple[float, float, float]:
        """Vue d'un continent, élargie aux pays visités qui en sont éloignés."""

        ouest, est, sud, nord = CADRAGES[continent]
        coins = projeter_planisphere([ouest, est], [nord, sud])
        milieu = coins[:, 0].mean()

        membres = self._visites & (
            self._rang_continent == list(COULEURS).index(continent)
        )
        x = self.reseau.x[membres]
        x = milieu + (x - milieu + PERIODE / 2) % PERIODE - PERIODE / 2
        y = self.reseau.y[membres]

        bord = 0.03
        xs = np.concatenate([coins[:, 0], x - bord, x + bord])
        ys = np.concatenate([coins[:, 1], y - bord, y + bord])

        return self.camera.vue_zone(
            *(float(v) for v in (xs.min(), xs.max(), ys.min(), ys.max()))
        )

    def souligner_continent(self, continent: str) -> None:
        """Met en valeur un continent sans déplacer la vue."""

        self._continent_survole = continent
        self._lancer()

    def _oublier_continent(self) -> None:
        """Remet tous les continents en valeur."""

        if self._continent:
            self._continent = ""
            self.continent_choisi.emit("")

    # 1.3 -- Animations --------------------------------------------------------

    def _lancer(self) -> None:
        """Lance l'animation, si la carte est visible."""
        if not self._minuteur.isActive() and self.isVisible():
            self._chrono.start()
            self._minuteur.start()

    def _voler(self, vue: tuple[float, float, float]) -> None:
        """Fait voler la caméra jusqu'à une vue."""

        self._zoom_vise = None
        self._survoler(None)
        duree, position = self.camera.preparer_vol(vue)
        self._vol = [0.0, duree, position, vue]
        self._lancer()

    def _animer(self) -> None:
        """Avance toutes les animations d'une image, puis s'arrête au repos."""

        ms = min(50, self._chrono.restart())
        actif = False

        # Vol vers un continent
        if self._vol:
            self._vol[0] += ms
            temps, duree, position, vue = self._vol
            if temps < duree:
                self.camera.placer(*position(_adoucir(temps / duree)))
                actif = True
            else:
                self.camera.placer(*vue)
                self._vol = None

        # Zoom à la molette
        if self._zoom_vise:
            zoom, x, y = self._zoom_vise
            ecart = math.log(zoom / self.camera.zoom)
            if abs(ecart) > 0.004:
                pas = 1 - math.exp(-ms / 55)
                self.camera.zoomer(self.camera.zoom * math.exp(ecart * pas), x, y)
                actif = True
            else:
                self.camera.zoomer(zoom, x, y)
                self._zoom_vise = None

        # Pose des épingles
        if self._a_poser:
            self._pose = min(1.0, self._pose + ms / DUREE_POSE)
            self._a_poser = self._pose < 1
            self.pose_avance.emit(self._pose)
            actif |= self._a_poser

        # Mise en valeur d'un continent
        vise = self._continent_survole or self._continent
        cibles = np.array(
            [1.0 if vise in ("", continent) else 0.25 for continent in COULEURS]
        )
        actif |= self._rapprocher(self._opacites, cibles, ms / 200)

        # Apparition des noms
        actif |= self._rapprocher(self._alpha_noms, self._noms_vises(), ms / 220)

        if not actif:
            self._minuteur.stop()
        self.update()

    @staticmethod
    def _rapprocher(valeurs: np.ndarray, cibles: np.ndarray, pas: float) -> bool:
        """Rapproche des valeurs de leurs cibles ; indique s'il reste du chemin."""

        valeurs += np.clip(cibles - valeurs, -pas, pas)
        return not np.allclose(valeurs, cibles)

    def _noms_vises(self) -> np.ndarray:
        """Noms à montrer au zoom actuel ; aucun pendant un vol."""

        if self._vol or self.camera.zoom < ZOOM_NOMS:
            return np.zeros(len(self._alpha_noms))

        # Un seul choix par palier de zoom : les noms ne clignotent pas
        palier = round(4 * math.log2(self.camera.echelle))
        if palier not in self._choix_noms:
            echelle = 2 ** (palier / 4)
            self._choix_noms[palier] = placer_noms(
                np.column_stack([self.reseau.x, self.reseau.y]) * echelle,
                self._tailles_noms,
                self._ordre_noms,
                self._visites,
                ecart=self._rayon() + 1,
                periode=PERIODE * echelle,
            )

        # Un nom qui disparaît s'efface là où il était
        montres, places = self._choix_noms[palier]
        self._places_noms[montres] = places[montres]
        return montres.astype(float)

    # 1.4 -- Positions à l'écran -----------------------------------------------

    def _rayon(self) -> float:
        """Rayon des épingles, qui grossissent un peu avec le zoom."""

        base = max(2.6, min(3.8, min(self.width(), self.height()) / 125))
        return round(4 * base * self.camera.zoom**0.27) / 4

    def _copies(self, gauche: np.ndarray, droite: np.ndarray, debord: int = 0) -> list:
        """Décalages, en pixels, des copies du monde visibles à l'écran.

        Renvoie des couples (décalage, éléments visibles).
        """

        periode = PERIODE * self.camera.echelle
        return [
            (
                k * periode,
                np.flatnonzero(
                    (droite + k * periode > -MARGE - debord)
                    & (gauche + k * periode < self.width() + MARGE + debord)
                ),
            )
            for k in (-1, 0, 1)
        ]

    def _positions(self) -> tuple[np.ndarray, np.ndarray]:
        """Position en pixels de la copie de chaque pays la plus proche du centre."""

        camera = self.camera
        dx = (self.reseau.x - camera.x + PERIODE / 2) % PERIODE - PERIODE / 2

        return (
            self.width() / 2 + dx * camera.echelle,
            self.height() / 2 + (self.reseau.y - camera.y) * camera.echelle,
        )

    def _trouver_pays(self, souris: QPointF) -> tuple[int, QPointF] | None:
        """Pays le plus proche de la souris, s'il est assez près."""

        if not self.reseau.pays:
            return None

        x, y = self._positions()
        periode = PERIODE * self.camera.echelle
        dx = (x - souris.x() + periode / 2) % periode - periode / 2
        distances = np.hypot(dx, y - souris.y())
        i = int(np.argmin(distances))

        if distances[i] > self._rayon() + 7:
            return None
        return i, QPointF(souris.x() + float(dx[i]), float(y[i]))

    # 1.5 -- Dessin ------------------------------------------------------------

    def resizeEvent(self, event):
        self._fond, self._verre = QPixmap(), QPixmap()
        self._vue_calque = None
        self._choix_noms.clear()
        self.camera.redimensionner(self.width(), self.height())
        # Le monde entier ou le continent choisi restent bien cadrés
        if self._continent and not self._vol:
            self.camera.placer(*self._vue_continent(self._continent))
        elif self.camera.zoom <= 1.0:
            self.camera.placer(self.camera.x, self.camera.vue_monde()[1], 1.0)
        self._lancer()
        super().resizeEvent(event)

    def paintEvent(self, event):
        ratio = self.devicePixelRatioF()
        if self._fond.isNull() or self._fond.devicePixelRatio() != ratio:
            self._preparer_images(ratio)

        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)
        painter.drawPixmap(0, 0, self._fond)

        self._dessiner_calque(painter, ratio)
        self._dessiner_noms(painter, ratio)
        if self._a_poser:
            self._dessiner_reflet(painter)

        painter.drawPixmap(0, 0, self._verre)
        self._dessiner_boutons(painter)
        self._dessiner_survol(painter)

    def _preparer_images(self, ratio: float) -> None:
        """Prépare la mer et la vitre, qui ne bougent pas avec la carte."""

        cadre = QRectF(self.rect())
        taille = self.size() * ratio

        # Mer, plus claire au centre
        self._fond = QPixmap(taille)
        self._fond.setDevicePixelRatio(ratio)
        painter = QPainter(self._fond)
        mer = QRadialGradient(cadre.center(), max(cadre.width(), 1) * 0.62)
        mer.setColorAt(0.0, QColor(MER_CENTRE))
        mer.setColorAt(1.0, QColor(MER_BORD))
        painter.fillRect(cadre, mer)
        painter.end()

        # Vitre : ombre du cadre, reflet et coins arrondis
        self._verre = QPixmap(taille)
        self._verre.setDevicePixelRatio(ratio)
        self._verre.fill(Qt.GlobalColor.transparent)
        painter = QPainter(self._verre)
        painter.setRenderHints(LISSAGE)

        for debut, fin in (
            (cadre.topLeft(), cadre.topLeft() + QPointF(0, 16)),
            (cadre.bottomLeft(), cadre.bottomLeft() - QPointF(0, 8)),
            (cadre.topLeft(), cadre.topLeft() + QPointF(12, 0)),
            (cadre.topRight(), cadre.topRight() - QPointF(12, 0)),
        ):
            ombre = QLinearGradient(debut, fin)
            ombre.setColorAt(0.0, QColor(16, 40, 58, 110))
            ombre.setColorAt(0.4, QColor(16, 40, 58, 32))
            ombre.setColorAt(1.0, QColor(16, 40, 58, 0))
            painter.fillRect(cadre, ombre)

        l, h = cadre.width(), cadre.height()
        reflet = QPainterPath(QPointF(0, 0))
        for x, y in ((l * 0.42, 0), (l * 0.42 - h * 0.62, h), (0, h)):
            reflet.lineTo(x, y)
        reflet.closeSubpath()
        lumiere = QLinearGradient(QPointF(0, 0), QPointF(l * 0.3, h * 0.55))
        lumiere.setColorAt(0.0, QColor(255, 255, 255, 60))
        lumiere.setColorAt(1.0, QColor(255, 255, 255, 12))
        painter.fillPath(reflet, lumiere)

        coins = QPainterPath()
        coins.addRect(cadre.adjusted(-1, -1, 1, 1))
        coins.addRoundedRect(cadre, RAYON_COINS, RAYON_COINS)
        monture = cadre.adjusted(-MONTURE, -MONTURE, MONTURE, MONTURE)
        painter.fillPath(coins, laiton_poli(monture))
        painter.setPen(QPen(QColor(CONTOUR_LAITON), 1.0))
        painter.drawRoundedRect(
            cadre.adjusted(0.5, 0.5, -0.5, -0.5), RAYON_COINS, RAYON_COINS
        )
        painter.end()

    def _dessiner_calque(self, painter: QPainter, ratio: float) -> None:
        """Dessine les terres et le réseau, ou décale le dessin précédent."""

        camera = self.camera
        etat = (camera.echelle, self._pose, ratio, *self._opacites.tolist())

        if self._vue_calque and self._vue_calque[2] == etat:
            x, y, _ = self._vue_calque
            dx = (x - camera.x + PERIODE / 2) % PERIODE - PERIODE / 2
            dx, dy = dx * camera.echelle, (y - camera.y) * camera.echelle
            if max(abs(dx), abs(dy)) <= DEBORD:
                painter.drawPixmap(QPointF(dx - DEBORD, dy - DEBORD), self._calque)
                return

        # Pendant un vol ou un zoom, chaque image est différente : le calque ne
        # servirait à rien.
        if self._minuteur.isActive():
            self._dessiner_terres(painter)
            self._dessiner_reseau(painter, ratio)
            return

        largeur, hauteur = self.width() + 2 * DEBORD, self.height() + 2 * DEBORD
        self._calque = QPixmap(round(largeur * ratio), round(hauteur * ratio))
        self._calque.setDevicePixelRatio(ratio)
        self._calque.fill(Qt.GlobalColor.transparent)
        self._vue_calque = (camera.x, camera.y, etat)

        dessin = QPainter(self._calque)
        dessin.setRenderHints(LISSAGE)
        dessin.translate(DEBORD, DEBORD)
        self._dessiner_terres(dessin, DEBORD)
        self._dessiner_reseau(dessin, ratio, DEBORD)
        dessin.end()
        painter.drawPixmap(-DEBORD, -DEBORD, self._calque)

    def _dessiner_terres(self, painter: QPainter, debord: int = 0) -> None:
        """Dessine le graticule, les hauts-fonds, les terres et leurs côtes.

        debord : largeur à dessiner autour de l'écran.
        """

        camera = self.camera
        echelle = camera.echelle
        demi_vue = (self.width() / 2 + debord) / echelle

        self._dessiner_graticule(painter, debord)

        premiere = math.ceil((camera.x - demi_vue - 1.01) / PERIODE)
        derniere = math.floor((camera.x + demi_vue + 1.01) / PERIODE)

        for k in range(premiere, derniere + 1):
            painter.save()
            painter.translate(self.width() / 2, self.height() / 2)
            painter.scale(echelle, echelle)
            painter.translate(k * PERIODE - camera.x, -camera.y)

            # Les hauts-fonds s'élargissent avec le zoom : ils s'effacent pour ne
            # pas noyer les mers étroites.
            painter.setOpacity(camera.zoom**-0.5)
            painter.drawImage(QRectF(-1, -POLE, PERIODE, 2 * POLE), self._hauts_fonds)

            painter.setOpacity(0.42)
            painter.fillPath(self._rose[0], QColor(ENCRE))
            stylo = QPen(QColor(ENCRE), 0.8)
            stylo.setCosmetic(True)
            painter.setPen(stylo)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(self._rose[1])

            for i, continent in enumerate(COULEURS):
                if continent in self._terres:
                    painter.setOpacity(0.4 + 0.6 * self._opacites[i])
                    painter.fillPath(
                        self._terres[continent][0], self._teintes[continent][0]
                    )

            for i, continent in enumerate(COULEURS):
                if continent in self._terres:
                    stylo = QPen(self._teintes[continent][1], 1.0)
                    stylo.setCosmetic(True)
                    painter.setOpacity(0.25 + 0.6 * self._opacites[i])
                    painter.setPen(stylo)
                    painter.drawPath(self._terres[continent][1])

            painter.restore()

    def _dessiner_graticule(self, painter: QPainter, debord: int) -> None:
        """Dessine les méridiens et les parallèles visibles."""

        camera = self.camera
        pas = 30 if camera.zoom < 2.2 else 15 if camera.zoom < 6 else 5
        meridiens = np.arange(-180, 180, pas) / 180
        gauche, droite = -debord, self.width() + debord
        haut, bas = -debord, self.height() + debord

        x = self.width() / 2 + (meridiens - camera.x) * camera.echelle
        periode = PERIODE * camera.echelle
        x = np.concatenate([x + k * periode for k in (-1, 0, 1)])
        y = self.height() / 2 + (PARALLELES[pas] - camera.y) * camera.echelle

        # Ces traits droits n'ont pas besoin de lissage
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        painter.setPen(QPen(avec_alpha(QColor(ENCRE), 34), 1.0))
        painter.drawLines(
            [QLineF(v, haut, v, bas) for v in x[(x > gauche) & (x < droite)].tolist()]
            + [QLineF(gauche, v, droite, v) for v in y[(y > haut) & (y < bas)].tolist()]
        )
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    def _dessiner_reseau(
        self, painter: QPainter, ratio: float, debord: int = 0
    ) -> None:
        """Dessine les liaisons et les épingles des pays."""

        reseau, echelle = self.reseau, self.camera.echelle
        if not reseau.pays:
            return

        x, y = self._positions()
        rayon = self._rayon()
        opacites = self._opacites[self._rang_continent]

        # Le reflet épingle les pays sur son passage
        poses = self._visites.astype(float)
        if self._pose < 1:
            front = self._front_reflet()
            poses *= np.clip((front - x / self.width()) / 0.05, 0, 1)

        # Liaisons
        a, b = reseau.aretes.T
        segments = np.column_stack([x[a], y[a], x[a] + reseau.ecart_x * echelle, y[b]])
        gauche = segments[:, [0, 2]].min(axis=1)
        droite = segments[:, [0, 2]].max(axis=1)
        colorees = (poses[a] > 0) | (poses[b] > 0)
        opacites_aretes = np.minimum(opacites[a], opacites[b])
        fines = max(0.8, rayon * 0.26)

        for decalage, visibles in self._copies(gauche, droite, debord):
            decales = segments + np.array([decalage, 0, decalage, 0])

            for opacite in np.unique(opacites_aretes[visibles]):
                groupe = visibles[opacites_aretes[visibles] == opacite]
                dessiner_liaisons_discretes(
                    painter, decales[groupe[~colorees[groupe]]], opacite, fines
                )
            for i in visibles[colorees[visibles]]:
                painter.setOpacity(opacites_aretes[i])
                dessiner_liaison(
                    painter,
                    decales[i].tolist(),
                    (self._couleurs[a[i]], self._couleurs[b[i]]),
                    (round(float(poses[a[i]]), 1), round(float(poses[b[i]]), 1)),
                    epaisseur=max(1.1, rayon * 0.38),
                )
            painter.setOpacity(1.0)

        # Épingles et repères
        for decalage, visibles in self._copies(x, x, debord):
            visibles = visibles[
                (y[visibles] > -MARGE - debord)
                & (y[visibles] < self.height() + MARGE + debord)
            ]
            dessiner_epingles(
                painter,
                positions=np.column_stack([x + decalage, y])[visibles].tolist(),
                couleurs=[self._couleurs[i] for i in visibles],
                rayons=np.where(self._visites, rayon, rayon * 0.72)[visibles].tolist(),
                poses=poses[visibles].tolist(),
                opacites=opacites[visibles].tolist(),
                ratio=ratio,
            )

    def _dessiner_noms(self, painter: QPainter, ratio: float) -> None:
        """Dessine les noms des pays, sauf celui que montre l'étiquette."""

        # Les noms des continents en retrait disparaissent tout à fait
        opacites = self._opacites[self._rang_continent]
        alpha_noms = self._alpha_noms * np.clip((opacites - 0.4) / 0.6, 0, 1)
        if self._pays_survole is not None:
            alpha_noms[self._pays_survole] = 0
        if not alpha_noms.any():
            return

        x, y = self._positions()
        x, y = x + self._places_noms[:, 0], y + self._places_noms[:, 1]

        for decalage, visibles in self._copies(x, x + self._tailles_noms[:, 0]):
            for i in visibles[alpha_noms[visibles] > 0]:
                painter.setOpacity(alpha_noms[i])
                painter.drawPixmap(
                    QPointF(x[i] + decalage, y[i]),
                    image_nom(self._noms[i], bool(self._visites[i]), ratio),
                )
        painter.setOpacity(1.0)

    def _front_reflet(self) -> float:
        """Position du reflet, en part de la largeur de l'écran."""

        return -0.1 + 1.25 * self._pose

    def _dessiner_reflet(self, painter: QPainter) -> None:
        """Dessine le reflet qui glisse sur la vitre pendant la pose des épingles."""

        largeur = self.width() * 0.2
        zone = QRectF(
            self._front_reflet() * self.width() - largeur * 0.7,
            0,
            largeur,
            self.height(),
        )
        reflet = QLinearGradient(zone.topLeft(), zone.topRight())
        for position, alpha in ((0.0, 0), (0.4, 45), (0.7, 135), (0.8, 90), (1.0, 0)):
            reflet.setColorAt(position, QColor(255, 255, 255, alpha))
        painter.fillRect(zone, reflet)

    # 1.6 -- Boutons de laiton et survol ---------------------------------------

    def _zones_boutons(self) -> list[QRectF]:
        """Boutons rapprocher, éloigner et monde entier, en haut à droite."""

        cote = 28.0
        return [
            QRectF(self.width() - cote - 10, 10 + i * (cote + 6), cote, cote)
            for i in range(3)
        ]

    def _bouton_actif(self, i: int) -> bool:
        """Un bouton sans effet est grisé."""

        zoom = self.camera.zoom
        return (
            zoom < ZOOM_MAX - 0.1,
            zoom > 1.01,
            zoom > 1.01 or bool(self._continent),
        )[i]

    def _dessiner_boutons(self, painter: QPainter) -> None:
        """Dessine les boutons de laiton : zoom et retour à la vue d'ensemble."""

        for i, zone in enumerate(self._zones_boutons()):
            actif = self._bouton_actif(i)
            survole = actif and self._bouton_survole == i

            # Monture de laiton, puis pastille de porcelaine
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(16, 32, 52, 60))
            painter.drawRoundedRect(zone.translated(0, 1.5), 8, 8)
            painter.setPen(QPen(QColor(CONTOUR_LAITON), 0.8))
            painter.setBrush(laiton_tourne(zone.center()))
            painter.drawRoundedRect(zone, 8, 8)

            pastille = zone.adjusted(2.6, 2.6, -2.6, -2.6)
            painter.setBrush(
                degrade_vertical(
                    pastille,
                    (0.0, "#FFFFFF" if survole else PORCELAINE),
                    (1.0, "#FFE9B8" if survole else PORCELAINE_OMBRE),
                )
            )
            painter.drawRoundedRect(pastille, 5.5, 5.5)

            painter.setPen(
                QPen(
                    avec_alpha(QColor(ENCRE), 245 if actif else 80),
                    1.7,
                    cap=Qt.PenCapStyle.RoundCap,
                )
            )
            painter.setBrush(Qt.BrushStyle.NoBrush)
            c = zone.center()
            if i < 2:
                painter.drawLine(c - QPointF(5.5, 0), c + QPointF(5.5, 0))
            if i == 0:
                painter.drawLine(c - QPointF(0, 5.5), c + QPointF(0, 5.5))
            if i == 2:
                painter.setPen(QPen(painter.pen().color(), 1.3))
                painter.drawEllipse(c, 7.5, 7.5)
                painter.drawEllipse(c, 3.4, 7.5)
                painter.drawLine(c - QPointF(7.5, 0), c + QPointF(7.5, 0))

    def _dessiner_survol(self, painter: QPainter) -> None:
        """Entoure le pays survolé et montre son étiquette."""

        if self._pays_survole is None or self._souris is None:
            return
        trouve = self._trouver_pays(self._souris)
        if trouve is None:
            return

        i, centre = trouve
        rayon = self._rayon() + 4
        couleur = self._couleurs[i]

        # Liaisons du pays, renforcées, sous son épingle et celles de ses voisins
        bouts = [(i, centre)]
        for a, b, ecart in zip(
            *self.reseau.aretes.T.tolist(), self.reseau.ecart_x, strict=True
        ):
            if i in (a, b):
                voisin = b if i == a else a
                dx = ecart if i == a else -ecart
                dy = self.reseau.y[voisin] - self.reseau.y[i]
                bout = centre + QPointF(dx, dy) * self.camera.echelle
                bouts.append((voisin, bout))
                dessiner_liaison(
                    painter,
                    [centre.x(), centre.y(), bout.x(), bout.y()],
                    (couleur, self._couleurs[voisin]),
                    (1.0, float(self._visites[voisin])),
                    epaisseur=max(1.1, self._rayon() * 0.38),
                    renforcee=True,
                )
        self._dessiner_bouts(painter, bouts)

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(couleur), 1.6))
        painter.drawEllipse(centre, rayon, rayon)
        dessiner_etiquette(
            painter,
            centre,
            rayon,
            QRectF(self.rect()),
            self._noms[i],
            couleur,
            self._vignette(self.reseau.pays[i]),
        )

    def _dessiner_bouts(self, painter: QPainter, bouts: list) -> None:
        """Redessine des pays, donnés avec leur position, par-dessus leurs liaisons."""

        rangs = [rang for rang, _ in bouts]
        visites = self._visites[rangs]
        rayon = self._rayon()
        dessiner_epingles(
            painter,
            positions=[(point.x(), point.y()) for _, point in bouts],
            couleurs=[self._couleurs[rang] for rang in rangs],
            rayons=np.where(visites, rayon, rayon * 0.72).tolist(),
            poses=visites.astype(float).tolist(),
            opacites=self._opacites[self._rang_continent[rangs]].tolist(),
            ratio=self.devicePixelRatioF(),
        )

    def _survoler(self, souris: QPointF | None) -> None:
        """Actualise le bouton et le pays survolés."""

        bouton, pays = None, None
        if souris is not None:
            for i, zone in enumerate(self._zones_boutons()):
                if zone.contains(souris):
                    bouton = i
            if bouton is None and not self._vol:
                trouve = self._trouver_pays(souris)
                pays = trouve[0] if trouve else None

        self.setCursor(
            Qt.CursorShape.PointingHandCursor
            if bouton is not None and self._bouton_actif(bouton)
            else Qt.CursorShape.ArrowCursor
        )
        if (bouton, pays) != (self._bouton_survole, self._pays_survole):
            self._bouton_survole, self._pays_survole = bouton, pays
            self.update()

    # 1.7 -- Souris et clavier -------------------------------------------------

    def _zoomer(self, facteur: float, position: QPointF | None = None) -> None:
        """Zoome en douceur vers un point, ou vers le centre."""

        self._vol = None
        position = position or QPointF(self.rect().center())
        depart = self._zoom_vise[0] if self._zoom_vise else self.camera.zoom
        zoom = max(1.0, min(ZOOM_MAX, depart * facteur))
        self._zoom_vise = (zoom, position.x(), position.y())

        if zoom <= 1.0:
            self._oublier_continent()
        self._lancer()

    def _cliquer_bouton(self, i: int) -> None:
        """Zoome, dézoome ou revient à la vue d'ensemble."""
        if i < 2:
            self._zoomer(1.7 if i == 0 else 1 / 1.7)
        else:
            self.reinitialiser_vue()

    def reinitialiser_vue(self) -> None:
        """Revient au monde entier."""

        self._oublier_continent()
        self._voler(self.camera.vue_monde())

    def wheelEvent(self, event):
        crans = event.angleDelta().y() / 120
        if crans:
            self._zoomer(1.25**crans, event.position())
        event.accept()

    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return super().mousePressEvent(event)

        self._survoler(event.position())
        if self._bouton_survole is not None:
            if self._bouton_actif(self._bouton_survole):
                self._cliquer_bouton(self._bouton_survole)
            return

        self._vol = self._zoom_vise = None
        self._souris, self._deplacee = event.position(), True
        self._pays_survole = None
        self.setCursor(Qt.CursorShape.ClosedHandCursor)
        self.update()

    def mouseMoveEvent(self, event):
        position = event.position()

        if self._deplacee:
            ecart = position - self._souris
            self.camera.glisser(ecart.x(), ecart.y())
            self.update()

        self._souris = position
        if not self._deplacee:
            self._survoler(position)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._deplacee:
            self._deplacee = False
            self._survoler(event.position())

    def mouseDoubleClickEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return
        # Deux clics rapides sur un bouton comptent pour deux clics
        if any(zone.contains(event.position()) for zone in self._zones_boutons()):
            self.mousePressEvent(event)
        else:
            self.reinitialiser_vue()

    def leaveEvent(self, event):
        self._souris = None
        self._survoler(None)
        super().leaveEvent(event)

    def keyPressEvent(self, event):
        touche = event.key()
        pas = min(self.width(), self.height()) / 8
        glissements = {
            Qt.Key.Key_Left: (pas, 0),
            Qt.Key.Key_Right: (-pas, 0),
            Qt.Key.Key_Up: (0, pas),
            Qt.Key.Key_Down: (0, -pas),
        }

        if touche in glissements:
            self._vol = self._zoom_vise = None
            self.camera.glisser(*glissements[touche])
            self.update()
        elif touche in (Qt.Key.Key_Plus, Qt.Key.Key_Equal):
            self._zoomer(1.4)
        elif touche == Qt.Key.Key_Minus:
            self._zoomer(1 / 1.4)
        elif touche in (Qt.Key.Key_Home, Qt.Key.Key_Escape):
            self.reinitialiser_vue()
        else:
            super().keyPressEvent(event)

    # 1.8 -- Visibilité --------------------------------------------------------

    def showEvent(self, event):
        super().showEvent(event)
        self._lancer()

    def hideEvent(self, event):
        self._minuteur.stop()
        super().hideEvent(event)

    def changeEvent(self, event):
        # Écran d'une autre densité
        if event.type() == QEvent.Type.DevicePixelRatioChange:
            self._vignettes.clear()
            self._mesurer_noms()
        super().changeEvent(event)
