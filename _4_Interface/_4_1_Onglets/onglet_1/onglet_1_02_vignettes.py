################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1/                                          #
# Onglet 1.02 – Vignettes des cartes à publier                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import lru_cache
from zlib import crc32

import numpy as np
from PyQt6.QtCore import QEvent, QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
)
from PyQt6.QtWidgets import QAbstractButton, QSizePolicy

from _0_Utilitaires._0_1_fonctions_utiles_gen import ouvrir_fichier
from _0_Utilitaires._0_20_textes import ajuster_texte, ecrire_lignes
from _0_Utilitaires._0_21_mouvement import Mouvement
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_03_bouton import _tracer_carte
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    couleur_lisible,
    couleurs_pastille,
    dessiner_coche,
    melanger,
)

# Partie du monde montrée par chaque vignette, en degrés : ouest, est, sud et nord.
# Au-delà de 180, l'est continue de l'autre côté du Pacifique.
CADRAGES = {
    "monde": (-169, 191, -56, 80),
    "afrique": (-20, 53, -36, 38),
    "amerique": (-168, -32, -56, 74),
    "asie": (28, 148, -11, 56),
    "europe": (-24, 44, 35, 71),
    "moyen_orient": (25, 64, 12, 42),
    "autres_regions": (96, 184, -48, 7),
}

# Continents publiés avec chaque vignette ; toutes les terres pour les autres
CONTINENTS = {
    "afrique": ("Africa",),
    "amerique": ("North America", "South America"),
    "asie": ("Asia",),
    "europe": ("Europe",),
    "moyen_orient": ("Middle East",),
    "autres_regions": ("Oceania",),
}

# Couleurs des cartes publiées, pour ce qui ne dépend pas des réglages
NON_VISITE = QColor("#DFDFDF")
FRONTIERE = QColor("#F4F5F7")

# Pays trop étendus, ou trop petits pour ces contours simplifiés, que la vignette
# « Cartes des pays » ne montre pas : largeur et aire, en degrés
ETENDUE_MAX = 45
AIRE_MIN = 0.4

# Pays qu'elle montre quand le profil n'en compte pas assez
EXEMPLES = ("Italy", "France", "Australia")


# 1 -- Contours ----------------------------------------------------------------


@lru_cache(maxsize=1)
def charger_contours(direction: str) -> dict[str, list[np.ndarray]]:
    """Charge les contours légers, la première fois qu'une vignette est montrée."""

    return ouvrir_fichier(
        direction_fichier=direction,
        nom_fichier="contours_pays.pkl",
        defaut={},
        afficher_erreur="Contours des pays introuvables.",
    )


def _tracer(contours: list[np.ndarray]) -> QPainterPath:
    """Réunit les contours d'un pays, déjà projetés."""

    trace = QPainterPath()
    for contour in contours:
        trace.addPolygon(QPolygonF([QPointF(x, y) for x, y in contour.tolist()]))
        trace.closeSubpath()
    return trace


def _aire(contour: np.ndarray) -> float:
    """Aire d'un contour, dans l'unité de ses points."""

    x, y = contour.T
    return abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) / 2


def _projeter(contour: np.ndarray, ouest: float, reduction: float) -> np.ndarray:
    """Met à plat un contour, sans la coupure du Pacifique."""

    x = contour[:, 0]
    if x.max() < ouest:
        x = x + 360
    return np.column_stack([x * reduction, -contour[:, 1]])


@lru_cache(maxsize=None)
def tracer_region(direction: str, clef: str, pays: tuple | None) -> tuple:
    """
    Prépare les terres d'une vignette : son cadre, puis le tracé de chaque pays.

    pays : pays à montrer, ou None pour tous.
    """

    ouest, est, sud, nord = CADRAGES[clef]
    reduction = np.cos(np.radians((sud + nord) / 2)) if clef != "monde" else 0.8
    cadre = QRectF(
        ouest * reduction, -nord, (est - ouest) * reduction, float(nord - sud)
    )

    # Une image plus large que son cadre montre un peu de ce qui l'entoure.
    large = cadre.adjusted(-cadre.width(), -15, cadre.width(), 15)

    terres = []
    for nom, contours in charger_contours(direction).items():
        if (pays is not None and nom not in pays) or nom == "Antarctica":
            continue
        projetes = [_projeter(contour, ouest, reduction) for contour in contours]
        trace = _tracer(projetes)
        if trace.boundingRect().intersects(large):
            terres.append((sum(map(_aire, projetes)), nom, trace))

    # Les plus petits pays passent en dernier : certains sont enclavés.
    terres.sort(key=lambda terre: -terre[0])
    return cadre, [(nom, trace) for _, nom, trace in terres]


@lru_cache(maxsize=1)
def tracer_antarctique(direction: str) -> QPainterPath:
    """Trace l'Antarctique vu du pôle Sud, dans un cercle de rayon 1."""

    traces = []
    for contour in charger_contours(direction).get("Antarctica", []):
        angle, rayon = np.radians(contour[:, 0]), (90 + contour[:, 1]) / 32
        traces.append(np.column_stack([rayon * np.sin(angle), -rayon * np.cos(angle)]))
    trace = _tracer(traces)

    # Le contour longe deux fois le même méridien, du bord jusqu'au pôle.
    trace.setFillRule(Qt.FillRule.WindingFill)
    return trace.simplified()


@lru_cache(maxsize=None)
def tracer_pays(direction: str, nom: str) -> QPainterPath | None:
    """Trace un seul pays et ses îles proches, ou rien s'il est trop étendu."""

    contours = charger_contours(direction).get(nom)
    if not contours:
        return None

    principal = max(contours, key=_aire)
    (ouest, sud), (est, nord) = principal.min(axis=0), principal.max(axis=0)
    if est - ouest > ETENDUE_MAX or _aire(principal) < AIRE_MIN:
        return None

    marge = 0.35 * max(est - ouest, nord - sud)
    reduction = np.cos(np.radians((sud + nord) / 2))
    return _tracer(
        [
            np.column_stack([contour[:, 0] * reduction, -contour[:, 1]])
            for contour in contours
            if contour[:, 0].min() > ouest - marge
            and contour[:, 0].max() < est + marge
            and contour[:, 1].min() > sud - marge
            and contour[:, 1].max() < nord + marge
        ]
    )


# 2 -- Images ------------------------------------------------------------------


def remplir_mer(painter: QPainter, zone: QRectF, mer: QColor | None, carreau=5.0):
    """Peint la mer, ou le damier habituel d'un fond transparent."""

    painter.fillRect(zone, mer or QColor("#FFFFFF"))
    if mer is not None:
        return

    for i in range(int(zone.width() / carreau) + 1):
        for j in range(i % 2, int(zone.height() / carreau) + 1, 2):
            case = QRectF(
                zone.left() + i * carreau, zone.top() + j * carreau, carreau, carreau
            )
            painter.fillRect(case.intersected(zone), QColor("#DDE2EC"))


class Coloriage:
    """Couleurs des cartes publiées avec les réglages du moment."""

    def __init__(self, direction: str):
        """direction : dossier des données de l'application."""

        self.direction = direction
        self.regions = {}
        self.mer = QColor("#CDEAF7")
        self.palette = [QColor("#7FA7DE")]
        self.palettes_pays = {}
        self.visites = ()

    def couleur(self, pays: str) -> QColor:
        """Un pays garde sa couleur d'une vignette à l'autre."""

        # Sans aucun voyage, toutes les terres sont coloriées, en exemple.
        if self.visites and pays not in self.visites:
            return NON_VISITE
        return self.couleur_visite(pays)

    def couleur_visite(self, pays: str) -> QColor:
        """Couleur d'un pays visité, prise dans sa palette ou dans celle de la carte."""

        palette = self.palettes_pays.get(pays, self.palette)
        return palette[crc32(pays.encode()) % len(palette)]

    def pays_de(self, clef: str) -> tuple | None:
        """Pays montrés par une vignette, ou None pour tous."""

        if clef not in CONTINENTS:
            return None
        return tuple(
            pays
            for continent in CONTINENTS[clef]
            for pays in self.regions.get(continent, ())
        )


def dessiner_region(painter: QPainter, zone: QRectF, clef: str, coloriage: Coloriage):
    """Dessine la carte d'un continent, ou du monde, au centre de la zone."""

    cadre, terres = tracer_region(coloriage.direction, clef, coloriage.pays_de(clef))
    marge = 0.02 if clef == "monde" else 0.05
    echelle = (1 - 2 * marge) * min(
        zone.width() / cadre.width(), zone.height() / cadre.height()
    )

    remplir_mer(painter, zone, coloriage.mer)
    painter.save()
    painter.translate(zone.center())
    painter.scale(echelle, echelle)
    painter.translate(-cadre.center())
    painter.setPen(QPen(FRONTIERE, (0.35 if clef == "monde" else 0.55) / echelle))
    for pays, trace in terres:
        painter.setBrush(coloriage.couleur(pays))
        painter.drawPath(trace)
    painter.restore()

    if clef == "autres_regions":
        _dessiner_antarctique(painter, zone, coloriage)


def _dessiner_antarctique(painter: QPainter, zone: QRectF, coloriage: Coloriage):
    """Ajoute l'Antarctique dans un médaillon, en bas à gauche."""

    rayon = zone.height() * 0.21
    centre = QPointF(zone.left() + rayon + 5, zone.bottom() - rayon - 5)
    disque = QPainterPath()
    disque.addEllipse(centre, rayon, rayon)

    painter.save()
    painter.setClipPath(disque, Qt.ClipOperation.IntersectClip)
    remplir_mer(painter, disque.boundingRect(), coloriage.mer)
    painter.translate(centre)
    painter.scale(rayon, rayon)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(coloriage.couleur("Antarctica"))
    painter.drawPath(tracer_antarctique(coloriage.direction))
    painter.restore()

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(melanger(coloriage.mer or "#FFFFFF", "#8A93AC", 0.55), 1.0))
    painter.drawPath(disque)


def dessiner_feuilles_pays(painter: QPainter, zone: QRectF, coloriage: Coloriage):
    """Dessine trois cartes de pays en éventail, visités de préférence."""

    traces = {
        nom: tracer_pays(coloriage.direction, nom)
        for nom in (*coloriage.visites, *EXEMPLES)
    }

    # Les grands pays sont plus faciles à reconnaître, et les pays trop allongés
    # rempliraient mal leur feuille.
    def convenir(nom: str) -> tuple:
        cadre = traces[nom].boundingRect()
        proportion = cadre.width() / cadre.height()
        return not 0.6 < proportion < 1.6, -cadre.height()

    choix = [nom for nom in coloriage.visites if traces[nom] is not None]
    choix = sorted(choix, key=convenir)[:3]
    choix += [nom for nom in EXEMPLES if traces[nom] is not None and nom not in choix]

    painter.fillRect(zone, melanger("#FFFFFF", "#7C93C9", 0.32))
    h = min(zone.height() * 0.68, zone.width() * 0.46)
    l = h * 0.80
    for nom, dx, dy, angle in zip(
        choix, (-0.74, 0.74, 0.0), (0.05, 0.05, -0.02), (-10, 10, 0)
    ):
        painter.save()
        painter.translate(zone.center() + QPointF(dx * l, dy * h))
        painter.rotate(angle)
        feuille = QRectF(-l / 2, -h / 2, l, h)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(30, 40, 80, 45))
        painter.drawRoundedRect(feuille.translated(0.8, 1.6), 1.5, 1.5)
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawRoundedRect(feuille, 1.5, 1.5)

        mer = feuille.adjusted(2.4, 2.4, -2.4, -2.4)
        remplir_mer(painter, mer, coloriage.mer, carreau=4.0)
        trace = traces[nom]
        cadre = trace.boundingRect()
        echelle = 0.86 * min(mer.width() / cadre.width(), mer.height() / cadre.height())
        painter.translate(mer.center())
        painter.scale(echelle, echelle)
        painter.translate(-cadre.center())
        painter.setPen(QPen(FRONTIERE, 0.5 / echelle))
        painter.setBrush(coloriage.couleur_visite(nom))
        painter.drawPath(trace)
        painter.restore()


def dessiner_icone_visite(
    painter: QPainter, centre: QPointF, taille: float, visite: bool
):
    """Dessine une petite France : en couleurs si elle est visitée, grise sinon."""

    largeur, ensemble, zones = _tracer_carte("France")
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.translate(centre)
    painter.scale(taille / 104, taille / 104)
    painter.translate(-largeur / 2, -50)
    painter.setPen(QPen(QColor("#7D8AAB" if visite else "#8E96AA"), 9))
    painter.setBrush(QColor("#7D8AAB"))
    painter.drawPath(ensemble)
    painter.setPen(QPen(QColor(255, 255, 255, 190), 2.5))
    for couleur, trace in zones:
        painter.setBrush(couleur if visite else QColor("#CDD2DD"))
        painter.drawPath(trace)
    painter.restore()


# 3 -- Vignette ----------------------------------------------------------------


class VignetteCarte(QAbstractButton):
    """
    Carte à publier ou non, montrée comme elle sera : pays visités, couleurs et mer.

    Elle s'utilise comme une case à cocher. Une carte laissée de côté est pâlie.
    """

    HAUTEUR_NOM = 30
    RAYON = 9
    COTE_CASE = 15
    OPACITES = (0.55, 0.78, 1.0)  # laissée de côté, survolée et choisie

    def __init__(self, clef: str, coloriage: Coloriage, couleurs: dict, parent=None):
        """
        clef : nom d'un des cadrages, ou « pays » pour les cartes des pays.
        coloriage : couleurs des cartes, communes à toutes les vignettes.
        """

        super().__init__(parent)
        self.clef = clef
        self.coloriage = coloriage
        self.couleurs = couleurs
        self._image = None
        self._texte = None
        self._au_clavier = False

        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        self.setMinimumSize(80, 88)

        self._opacite = Mouvement(self, duree=180)
        self.toggled.connect(lambda _: self._eclairer())
        self._eclairer()

    # 3.1 -- Contenu -----------------------------------------------------------

    def setText(self, texte: str):
        """Change le nom de la carte, à ajuster de nouveau."""

        super().setText(texte)
        self.setAccessibleName(texte)
        self._texte = None
        self.update()

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    def renouveler(self):
        """Refera l'image, dont les couleurs ou les pays ont changé."""

        self._image = None
        self.update()

    def resizeEvent(self, event):

        self._image = self._texte = None
        super().resizeEvent(event)

    def _dessiner_image(self) -> QPixmap:
        """Dessine la carte une fois pour toutes, à la finesse de l'écran."""

        ratio = self.devicePixelRatioF()
        zone = QRectF(0, 0, self.width(), self.height() - self.HAUTEUR_NOM)
        image = QPixmap(round(zone.width() * ratio), round(zone.height() * ratio))
        image.setDevicePixelRatio(ratio)

        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self.clef in CADRAGES:
            dessiner_region(painter, zone, self.clef, self.coloriage)
        else:
            dessiner_feuilles_pays(painter, zone, self.coloriage)
        painter.end()
        return image

    # 3.2 -- Souris et clavier -------------------------------------------------

    def _eclairer(self):
        """Rejoint en douceur l'opacité qui correspond à l'état."""

        self._opacite.aller(
            self.OPACITES[2 if self.isChecked() else int(self.underMouse())]
        )

    def event(self, event) -> bool:
        """Suit la souris, une fois que Qt en a tenu compte."""

        resultat = super().event(event)
        if event.type() in (QEvent.Type.Enter, QEvent.Type.Leave):
            self._eclairer()
            self.update()
        return resultat

    def focusInEvent(self, event):
        """Le repère du clavier ne s'affiche pas après un simple clic."""

        self._au_clavier = event.reason() in (
            Qt.FocusReason.TabFocusReason,
            Qt.FocusReason.BacktabFocusReason,
        )
        super().focusInEvent(event)

    # 3.3 -- Dessin ------------------------------------------------------------

    def _dessiner_case(self, painter: QPainter, choisie: bool):
        """Case à cocher, dans le coin de l'image."""

        contour = couleurs_pastille(self.couleurs, "cartes_a_publier")[0]
        case = QRectF(7, 7, self.COTE_CASE, self.COTE_CASE)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(30, 40, 80, 40))
        painter.drawRoundedRect(case.translated(0, 1), 4.5, 4.5)
        painter.setPen(QPen(contour if choisie else self.couleurs["texte_doux"], 1.3))
        painter.setBrush(contour if choisie else self.couleurs["fond"])
        painter.drawRoundedRect(case, 4.5, 4.5)
        if choisie:
            dessiner_coche(painter, case, couleur_lisible(contour))

    def paintEvent(self, event):

        choisie = self.isChecked()
        contour, fond, _ = couleurs_pastille(self.couleurs, "cartes_a_publier")
        zone = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        carte = QPainterPath()
        carte.addRoundedRect(zone, self.RAYON, self.RAYON)
        y_nom = self.height() - self.HAUTEUR_NOM

        if self._image is None:
            self._image = self._dessiner_image()

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # -- Image et bandeau du nom ---------------------------------------------
        painter.save()
        painter.setClipPath(carte)
        painter.fillRect(self.rect(), self.couleurs["fond"])
        painter.setOpacity(self._opacite.valeur)
        painter.drawPixmap(0, 0, self._image)
        painter.setOpacity(1.0)
        bandeau = QRectF(0, y_nom, self.width(), self.HAUTEUR_NOM)
        if choisie:
            painter.fillRect(bandeau, melanger(self.couleurs["fond"], fond, 0.34))
        elif self.underMouse():
            painter.fillRect(bandeau, self.couleurs["fond_doux"])
        else:
            painter.fillRect(bandeau, self.couleurs["fond"])
        painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.drawLine(bandeau.topLeft(), bandeau.topRight())
        painter.restore()

        # -- Nom -----------------------------------------------------------------
        place = bandeau.adjusted(6, 1, -6, -2)
        if self._texte is None:
            self._texte = ajuster_texte(
                self.text(), self.font(), place, graisse=QFont.Weight.DemiBold
            )
        ecrire_lignes(
            painter,
            place,
            *self._texte,
            self.couleurs["texte" if choisie else "texte_doux"],
            Qt.AlignmentFlag.AlignHCenter,
        )

        # -- Contour, case et repère du clavier ----------------------------------
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if choisie:
            painter.setPen(QPen(contour, 2.4))
        elif self.underMouse():
            painter.setPen(QPen(self.couleurs["accent_doux"], 1.6))
        else:
            painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.drawPath(carte)
        self._dessiner_case(painter, choisie)
        if self.hasFocus() and self._au_clavier:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(self.couleurs["texte"], 1.2, Qt.PenStyle.DotLine))
            painter.drawRoundedRect(zone.adjusted(4, 4, -4, -4), 6, 6)
        painter.end()
