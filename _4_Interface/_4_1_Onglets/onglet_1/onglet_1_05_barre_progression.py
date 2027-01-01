################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1                                           #
# Onglet 1.5 – Barre de progression classique                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random
import sys

from functools import lru_cache

from PyQt6.QtCore import (
    QElapsedTimer,
    QLineF,
    QPointF,
    QRectF,
    Qt,
    QTimer,
    pyqtSignal,
)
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
)
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


# 1 -- Couleurs ----------------------------------------------------------------


PALETTES = {
    "clair": {
        "fond": "#F8F8FB",
        "bord": "#DCE2EA",
        "texte_haut": "#34465A",
        "texte_bas": "#738498",
        "ratio": "#2F5A72",
        "fond_ratio": "#DCE8F1",
        "contour_piste": "#A9BAC9",
        # Partie de la carte qui reste à colorier.
        "mer_vide": "#E4EAF0",
        "terre_vide": "#F6F8FA",
        "trait_vide": "#BAC7D3",
        # Partie coloriée.
        "mer": ("#8FCDE0", "#6DB6D2"),
        "rivage": "#BFE6EE",
        "terres": ("#F3DFA9", "#C6DDA0", "#F1C5A2", "#D3C6E6", "#F0D3D0"),
        "trait": "#7F8E86",
        # Itinéraire et épingle.
        "route": "#D9523F",
        "route_vide": "#9FB0BF",
        "epingle": "#E2604F",
    },
    "sombre": {
        "fond": "#10141C",
        "bord": "#263143",
        "texte_haut": "#E6EDF5",
        "texte_bas": "#8296AA",
        "ratio": "#D7F3F5",
        "fond_ratio": "#1C3545",
        "contour_piste": "#40566F",
        "mer_vide": "#1B2536",
        "terre_vide": "#263449",
        "trait_vide": "#42566F",
        "mer": ("#15586F", "#0F4459"),
        "rivage": "#2A8296",
        "terres": ("#2FA79B", "#4FB6C9", "#7E9BD6", "#46B97F", "#D9A95B"),
        "trait": "#0C2B38",
        "route": "#FFD9A0",
        "route_vide": "#5B7088",
        "epingle": "#FF7D66",
    },
}


# 2 -- Carte à colorier --------------------------------------------------------


def _y_itineraire(x: float, hauteur: float) -> float:
    """Hauteur de l'itinéraire dans la bande, pour l'abscisse `x`."""

    return hauteur * (0.68 + 0.13 * math.sin(x / 31.0) + 0.05 * math.sin(x / 11.5))


def _itineraire(x1: float, x2: float, hauteur: float) -> QPainterPath:
    """Chemin sinueux entre deux abscisses."""

    chemin = QPainterPath(QPointF(x1, _y_itineraire(x1, hauteur)))
    x = x1 + 3.0
    while x < x2:
        chemin.lineTo(x, _y_itineraire(x, hauteur))
        x += 3.0
    chemin.lineTo(x2, _y_itineraire(x2, hauteur))
    return chemin


def _terre(alea: random.Random, x: float, y: float, rx: float, ry: float):
    """Contour d'une terre : un ovale découpé en caps et en baies."""

    ondes = [
        (k, alea.uniform(0.0, 0.42 / k**0.8), alea.uniform(0, 2 * math.pi))
        for k in (2, 3, 4, 6, 9)
    ]
    chemin = QPainterPath()
    n = 64
    for i in range(n):
        angle = 2 * math.pi * i / n
        r = 1.0 + sum(a * math.sin(k * angle + phase) for k, a, phase in ondes)
        point = QPointF(x + rx * r * math.cos(angle), y + ry * r * math.sin(angle))
        chemin.lineTo(point) if i else chemin.moveTo(point)
    chemin.closeSubpath()
    return chemin


def _terres(largeur: float, hauteur: float) -> list[tuple[QPainterPath, int]]:
    """Continents et îles de la bande, avec le numéro de leur couleur."""

    alea = random.Random(21)
    terres = []
    x, i = -14.0, 0
    while x < largeur + 40:
        # Les grandes terres touchent tantôt le haut, tantôt le bas.
        rx = alea.uniform(26, 44)
        y = hauteur * (alea.uniform(-0.05, 0.25) if i % 2 else alea.uniform(0.7, 1.0))
        terres.append(
            (_terre(alea, x, y, rx, hauteur * alea.uniform(0.42, 0.6)), i % 5)
        )
        # Une petite île dans le détroit voisin.
        terres.append(
            (
                _terre(
                    alea,
                    x + alea.uniform(-6, 22),
                    hauteur - y + alea.uniform(-3, 3),
                    alea.uniform(4, 9),
                    alea.uniform(2, 3.6),
                ),
                (i + 2) % 5,
            )
        )
        x += rx + alea.uniform(16, 32)
        i += 1
    return terres


@lru_cache(maxsize=4)
def _image_carte(
    largeur: int, hauteur: int, ratio: float, theme: str, coloree: bool
) -> QImage:
    """Bande de carte marine, au trait ou coloriée, prête à être affichée."""

    palette = PALETTES[theme]
    image = QImage(
        math.ceil(largeur * ratio),
        math.ceil(hauteur * ratio),
        QImage.Format.Format_ARGB32_Premultiplied,
    )
    image.setDevicePixelRatio(ratio)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    if coloree:
        mer = QLinearGradient(0, 0, 0, hauteur)
        mer.setColorAt(0.0, QColor(palette["mer"][0]))
        mer.setColorAt(1.0, QColor(palette["mer"][1]))
        painter.fillRect(QRectF(0, 0, largeur, hauteur), mer)
        trait = QColor(palette["trait"])
    else:
        painter.fillRect(QRectF(0, 0, largeur, hauteur), QColor(palette["mer_vide"]))
        trait = QColor(palette["trait_vide"])

    # Quadrillage des méridiens et des parallèles.
    grille = QColor(255, 255, 255, 70) if coloree else QColor(trait)
    if not coloree:
        grille.setAlpha(80)
    painter.setPen(QPen(grille, 0.7))
    painter.drawLines([QLineF(x, 0, x, hauteur) for x in range(20, largeur, 40)])
    painter.drawLines([QLineF(0, y, largeur, y) for y in (hauteur / 3, hauteur / 1.5)])

    terres = _terres(largeur, hauteur)

    # Hauts-fonds le long des côtes.
    if coloree:
        painter.setBrush(Qt.BrushStyle.NoBrush)
        rivage = QColor(palette["rivage"])
        for epaisseur, alpha in ((6.0, 90), (3.2, 170)):
            rivage.setAlpha(alpha)
            painter.setPen(
                QPen(
                    rivage,
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    join=Qt.PenJoinStyle.RoundJoin,
                )
            )
            for contour, _ in terres:
                painter.drawPath(contour)

    painter.setPen(QPen(trait, 0.8))
    for contour, i in terres:
        couleur = palette["terres"][i] if coloree else palette["terre_vide"]
        painter.setBrush(QColor(couleur))
        painter.drawPath(contour)

    # Frontières en pointillés à l'intérieur des grandes terres.
    frontiere = QPen(trait, 0.7, Qt.PenStyle.CustomDashLine)
    frontiere.setDashPattern([2.4, 1.8])
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for contour, _ in terres[::2]:
        zone = contour.boundingRect()
        painter.save()
        painter.setClipPath(contour)
        painter.setPen(frontiere)
        for part in (0.36, 0.68):
            x = zone.left() + zone.width() * part
            ligne = QPainterPath(QPointF(x - 3, zone.top()))
            ligne.cubicTo(
                QPointF(x + 6, zone.top() + zone.height() * 0.35),
                QPointF(x - 7, zone.top() + zone.height() * 0.65),
                QPointF(x + 4, zone.bottom()),
            )
            painter.drawPath(ligne)
        painter.restore()

    # Itinéraire prévu, ou déjà parcouru.
    route = QPen(
        QColor(palette["route" if coloree else "route_vide"]),
        1.7 if coloree else 1.2,
        Qt.PenStyle.CustomDashLine,
    )
    route.setDashPattern([2.6, 1.8])
    painter.setPen(route)
    painter.drawPath(_itineraire(0, largeur, hauteur))

    painter.end()
    return image


# 3 -- Classe de la barre de progression ---------------------------------------


class BarreProgressionVoyage(QWidget):
    """
    Barre de progression compacte, dessinée intégralement avec QPainter.

    La piste est une carte au trait qui se colorie le long d'un itinéraire, et une
    épingle marque l'avancement.

    Quatre méthodes publiques permettent de modifier :
        - le texte supérieur ;
        - le texte inférieur ;
        - la valeur maximale ;
        - la valeur actuelle.

    Le thème est choisi à l'instanciation : "clair" ou "sombre". `demarrer` et
    `arreter` commandent le reflet qui parcourt la partie coloriée. `terminer`
    laisse la barre pleine un instant, puis émet `fini`.
    """

    fini = pyqtSignal()

    # Durée d'affichage de la barre pleine, en millisecondes.
    DELAI_FIN = 800

    HAUTEUR = 76

    # Position verticale des éléments.
    MARGE_X = 14
    Y_BARRE = 28
    HAUTEUR_BARRE = 26
    RAYON_BARRE = 8

    # Au-delà de ce nombre, les étapes seraient trop serrées pour être montrées.
    ECART_MIN_ETAPES = 13.0

    # Durée d'un passage du reflet, pause comprise, en secondes.
    PERIODE_REFLET = 3.2

    def __init__(
        self,
        texte_haut="",
        texte_bas="",
        maximum=100,
        valeur=0,
        theme="clair",
        parent=None,
    ):
        super().__init__(parent)
        if theme not in PALETTES:
            raise ValueError("Le thème doit être 'clair' ou 'sombre'.")
        if maximum < 0:
            raise ValueError("Le maximum doit être positif ou nul.")

        self._texte_haut = str(texte_haut)
        self._texte_bas = str(texte_bas)
        self._maximum = int(maximum)
        self._valeur = max(0, min(int(valeur), self._maximum))
        self._theme = theme

        # La partie coloriée rejoint la valeur en douceur.
        self._affichee = self._cible()
        self._en_marche = False
        self._temps = 0.0

        self._minuterie = QTimer(self)
        self._minuterie.setInterval(16)
        self._minuterie.timeout.connect(self._actualiser)
        self._chronometre = QElapsedTimer()

        self.setFixedHeight(self.HAUTEUR)
        self.setMinimumWidth(180)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

    # 3.1 -- API publique : textes ---------------------------------------------

    def set_texte_haut(self, texte):
        """Modifie le texte affiché au-dessus de la barre."""
        texte = str(texte)
        if texte != self._texte_haut:
            self._texte_haut = texte
            self.update()

    def set_texte_bas(self, texte):
        """Modifie le texte affiché sous la barre."""
        texte = str(texte)
        if texte != self._texte_bas:
            self._texte_bas = texte
            self.update()

    # 3.2 -- API publique : progression ----------------------------------------

    def set_maximum(self, maximum):
        """Modifie la valeur maximale et ajuste la valeur actuelle si nécessaire."""
        maximum = int(maximum)
        if maximum < 0:
            raise ValueError("Le maximum doit être positif ou nul.")

        if maximum != self._maximum:
            self._maximum = maximum
            self._valeur = min(self._valeur, self._maximum)
            self._rejoindre_valeur()

    def set_valeur(self, valeur):
        """Modifie la valeur actuelle, automatiquement bornée entre 0 et le maximum."""
        valeur = max(0, min(int(valeur), self._maximum))

        if valeur != self._valeur:
            self._valeur = valeur
            self._rejoindre_valeur()

    # 3.3 -- API publique : thème et animation ---------------------------------

    def set_style(self, style):
        """Change le thème : "clair" ou "sombre"."""
        if style in PALETTES and style != self._theme:
            self._theme = style
            self.update()

    def demarrer(self):
        """Lance le reflet qui montre que la création est en cours."""
        self._en_marche = True
        self._lancer_minuterie()

    def arreter(self):
        """Fige la barre sur sa valeur."""
        self._en_marche = False
        self._minuterie.stop()
        self._affichee = self._cible()
        self.update()

    def terminer(self):
        """Toutes les cartes sont créées : émet `fini` après un court délai."""
        self.set_valeur(self._maximum)
        delai = QTimer(self, singleShot=True, interval=self.DELAI_FIN)
        delai.timeout.connect(self.fini)
        delai.start()

    # 3.4 -- Animation ---------------------------------------------------------

    def _cible(self) -> float:
        """Part de la carte à colorier, entre 0 et 1."""
        return self._valeur / self._maximum if self._maximum else 0.0

    def _rejoindre_valeur(self):
        """Fait glisser l'épingle vers la nouvelle valeur."""
        # Hors de l'écran, inutile d'animer : la barre s'ouvrira à la bonne place.
        if self.isVisible():
            self._lancer_minuterie()
        else:
            self._affichee = self._cible()
        self.update()

    def _lancer_minuterie(self):
        """Lance l'animation, si elle ne tourne pas déjà."""
        if not self._minuterie.isActive():
            self._chronometre.start()
            self._minuterie.start()

    def _actualiser(self):
        self._avancer(min(self._chronometre.restart() / 1000, 0.05))

    def _avancer(self, delta):
        """Fait évoluer la barre de `delta` secondes."""

        self._temps += delta
        ecart = self._cible() - self._affichee
        if abs(ecart) < 0.0005:
            self._affichee = self._cible()
            if not self._en_marche:
                self._minuterie.stop()
        else:
            self._affichee += ecart * (1 - math.exp(-delta / 0.22))

        # Les textes ne changent pas : seule la bande de carte est redessinée.
        self.update(0, self.Y_BARRE - 4, self.width(), self.HAUTEUR_BARRE + 6)

    # 3.5 -- Dessin de la carte ------------------------------------------------

    def _dessiner_etapes(self, peintre, largeur, hauteur, x_actuel, palette):
        """Un point par carte à créer, plein quand la carte est atteinte."""

        if not 1 < self._maximum <= largeur / self.ECART_MIN_ETAPES:
            return

        for i in range(1, self._maximum):
            x = largeur * i / self._maximum
            centre = QPointF(x, _y_itineraire(x, hauteur))
            if x <= x_actuel + 0.5:
                peintre.setPen(QPen(QColor(palette["route"]), 1.2))
                peintre.setBrush(QColor("#FFFFFF"))
                rayon = 2.3
            else:
                peintre.setPen(QPen(QColor(palette["route_vide"]), 1.0))
                peintre.setBrush(QColor(palette["terre_vide"]))
                rayon = 2.0
            peintre.drawEllipse(centre, rayon, rayon)

    @staticmethod
    def _dessiner_epingle(peintre, x, y, couleur):
        """Épingle de carte, dont la pointe est en (x, y)."""

        peintre.setPen(Qt.PenStyle.NoPen)
        peintre.setBrush(QColor(20, 34, 46, 70))
        peintre.drawEllipse(QPointF(x + 1.0, y + 0.4), 3.6, 1.4)

        r = 6.2
        centre = QPointF(x, y - 12.4)
        contour = QPainterPath(QPointF(x, y))
        contour.cubicTo(x - 1.2, y - 4.4, x - r, y - 7.4, x - r, centre.y())
        contour.arcTo(QRectF(x - r, centre.y() - r, 2 * r, 2 * r), 180, -180)
        contour.cubicTo(x + r, y - 7.4, x + 1.2, y - 4.4, x, y)

        teinte = QColor(couleur)
        volume = QLinearGradient(x - r, 0, x + r, 0)
        volume.setColorAt(0.0, teinte.lighter(116))
        volume.setColorAt(0.55, teinte)
        volume.setColorAt(1.0, teinte.darker(122))
        peintre.setBrush(QBrush(volume))
        peintre.setPen(QPen(teinte.darker(140), 0.8))
        peintre.drawPath(contour)

        peintre.setPen(Qt.PenStyle.NoPen)
        peintre.setBrush(QColor("#FFFFFF"))
        peintre.drawEllipse(centre, 2.5, 2.5)

    def _reflet(self, x_actuel):
        """Reflet oblique qui traverse la partie coloriée, puis marque une pause."""

        phase = (self._temps % self.PERIODE_REFLET) / self.PERIODE_REFLET / 0.62
        if not self._en_marche or phase > 1:
            return Qt.BrushStyle.NoBrush

        # Il commence et finit hors de la partie coloriée.
        x = -40 + (x_actuel + 80) * phase
        reflet = QLinearGradient(x - 30, 0, x + 30, 12)
        reflet.setColorAt(0.0, QColor(255, 255, 255, 0))
        reflet.setColorAt(0.5, QColor(255, 255, 255, 88))
        reflet.setColorAt(1.0, QColor(255, 255, 255, 0))
        return QBrush(reflet)

    def _dessiner_piste(self, peintre, largeur, palette):
        """Carte au trait, partie coloriée, étapes et épingle."""

        hauteur = self.HAUTEUR_BARRE
        ratio = self.devicePixelRatioF()
        x_actuel = largeur * self._affichee

        contour = QPainterPath()
        contour.addRoundedRect(
            QRectF(0, 0, largeur, hauteur), self.RAYON_BARRE, self.RAYON_BARRE
        )

        peintre.save()
        peintre.translate(self.MARGE_X, self.Y_BARRE)

        def poser_carte(coloree: bool) -> None:
            # L'image sert de motif au pinceau : les coins restent ainsi lissés.
            image = _image_carte(largeur, hauteur, ratio, self._theme, coloree)
            peintre.setPen(Qt.PenStyle.NoPen)
            peintre.setBrush(QBrush(image))
            peintre.drawPath(contour)

        poser_carte(coloree=False)

        if x_actuel > 0:
            peintre.save()
            peintre.setClipRect(QRectF(0, 0, x_actuel, hauteur))
            poser_carte(coloree=True)
            peintre.setBrush(self._reflet(x_actuel))
            peintre.drawPath(contour)
            peintre.restore()

        self._dessiner_etapes(peintre, largeur, hauteur, x_actuel, palette)

        # Bord de la piste, légèrement en creux.
        creux = QLinearGradient(0, 0, 0, hauteur)
        creux.setColorAt(0.0, QColor(16, 32, 46, 46))
        creux.setColorAt(0.16, QColor(16, 32, 46, 0))
        peintre.setBrush(QBrush(creux))
        peintre.setPen(QPen(QColor(palette["contour_piste"]), 1.0))
        peintre.drawPath(contour)

        # À 0 % et à 100 %, l'épingle reste entièrement dans la piste.
        x = max(9.0, min(largeur - 9.0, x_actuel))
        self._dessiner_epingle(
            peintre, x, _y_itineraire(x, hauteur), palette["epingle"]
        )
        peintre.restore()

    # 3.6 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event):

        palette = PALETTES[self._theme]
        largeur = self.width()
        largeur_utile = max(1, largeur - 2 * self.MARGE_X)

        peintre = QPainter(self)
        peintre.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        # Fond général
        peintre.setPen(QPen(QColor(palette["bord"]), 1.0))
        peintre.setBrush(QColor(palette["fond"]))
        peintre.drawRoundedRect(QRectF(0.5, 0.5, largeur - 1, self.HAUTEUR - 1), 12, 12)

        # Avancement, dans une petite capsule
        ratio = f"{self._valeur} / {self._maximum}"
        police_ratio = QFont(self.font())
        police_ratio.setPointSizeF(max(8.0, self.font().pointSizeF() - 0.5))
        police_ratio.setWeight(QFont.Weight.DemiBold)
        largeur_ratio = QFontMetricsF(police_ratio).horizontalAdvance(ratio) + 18
        zone_ratio = QRectF(
            largeur - self.MARGE_X - largeur_ratio, 5.5, largeur_ratio, 18
        )

        peintre.setPen(Qt.PenStyle.NoPen)
        peintre.setBrush(QColor(palette["fond_ratio"]))
        peintre.drawRoundedRect(zone_ratio, 7, 7)
        peintre.setFont(police_ratio)
        peintre.setPen(QColor(palette["ratio"]))
        peintre.drawText(zone_ratio, Qt.AlignmentFlag.AlignCenter, ratio)

        # Textes, coupés par « … » s'ils sont trop longs
        police_haut = QFont(self.font())
        police_haut.setWeight(QFont.Weight.DemiBold)
        police_bas = QFont(self.font())
        police_bas.setPointSizeF(max(8.0, self.font().pointSizeF() - 1))

        for texte, police, couleur, zone in (
            (
                self._texte_haut,
                police_haut,
                "texte_haut",
                QRectF(self.MARGE_X, 6, largeur_utile - largeur_ratio - 10, 17),
            ),
            (
                self._texte_bas,
                police_bas,
                "texte_bas",
                QRectF(self.MARGE_X, 57, largeur_utile, 15),
            ),
        ):
            peintre.setFont(police)
            peintre.setPen(QColor(palette[couleur]))
            peintre.drawText(
                zone,
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                QFontMetricsF(police).elidedText(
                    texte, Qt.TextElideMode.ElideRight, max(0.0, zone.width())
                ),
            )

        self._dessiner_piste(peintre, largeur_utile, palette)

        peintre.end()


# 4 -- Démonstration -----------------------------------------------------------


if __name__ == "__main__":
    app = QApplication(sys.argv)

    fenetre = QWidget()
    fenetre.setWindowTitle("Test – Barre de progression")
    fenetre.resize(690, 260)

    layout = QVBoxLayout(fenetre)
    layout.setContentsMargins(18, 18, 18, 18)
    layout.setSpacing(12)

    barres = [
        BarreProgressionVoyage(
            texte_haut="Carte en cours de création : France",
            texte_bas="Création de vos cartes de voyage",
            maximum=8,
            valeur=3,
            theme=theme,
        )
        for theme in ("clair", "sombre")
    ]

    ligne = QHBoxLayout()
    spin_valeur = QSpinBox(maximum=10000, value=3, prefix="Valeur : ")
    spin_maximum = QSpinBox(maximum=10000, value=8, prefix="Maximum : ")
    bouton_demarrer = QPushButton("Démarrer")
    bouton_arreter = QPushButton("Arrêter")

    for barre in barres:
        layout.addWidget(barre)
        spin_valeur.valueChanged.connect(barre.set_valeur)
        spin_maximum.valueChanged.connect(barre.set_maximum)
        bouton_demarrer.clicked.connect(barre.demarrer)
        bouton_arreter.clicked.connect(barre.arreter)

    for element in (spin_valeur, spin_maximum, bouton_demarrer, bouton_arreter):
        ligne.addWidget(element)
    layout.addLayout(ligne)

    fenetre.show()
    sys.exit(app.exec())
