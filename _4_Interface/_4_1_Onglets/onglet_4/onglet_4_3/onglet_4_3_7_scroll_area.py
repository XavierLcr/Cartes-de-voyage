################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_3                                #
# Onglet 4.3.7 – Zone de défilement en quai de gare                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QElapsedTimer, QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import (
    QFrame,
    QScrollArea,
    QScrollBar,
    QStyle,
    QStyleOptionSlider,
    QVBoxLayout,
    QWidget,
)

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    degrade,
    image_icone_pays,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_9_decor import (
    HAUTEUR_LAMBREQUIN,
    LARGEUR_COLONNE,
    MARGE_COLONNE,
    RAYON_COINS,
    DecorGare,
    dessiner_lambrequin,
)


# 1 -- Barre de défilement -----------------------------------------------------


class BarreDefilementVoie(QScrollBar):
    """Barre de défilement en forme de voie ferrée vue du ciel.

    Le curseur est une rame dont la longueur suit la proportion visible.
    """

    def __init__(self, parent=None):
        super().__init__(Qt.Orientation.Vertical, parent)

        self.setSingleStep(24)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)

        # Le style ne sert qu'à la géométrie ; le dessin est fait ci-dessous.
        self.setStyleSheet("""
            QScrollBar:vertical { background: transparent; width: 18px; margin: 0px; }
            QScrollBar::handle:vertical { background: transparent; min-height: 46px; }
            QScrollBar::add-line:vertical { height: 0px; }
            QScrollBar::sub-line:vertical { height: 0px; }
        """)

    def _rect_curseur(self) -> QRectF:
        """Zone occupée par le curseur selon le style Qt."""
        option = QStyleOptionSlider()
        self.initStyleOption(option)
        return QRectF(
            self.style().subControlRect(
                QStyle.ComplexControl.CC_ScrollBar,
                option,
                QStyle.SubControl.SC_ScrollBarSlider,
                self,
            )
        )

    def paintEvent(self, event):
        """Dessine les traverses, les rails puis la voiture."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        centre_x = self.width() / 2
        haut, bas = 4.0, self.height() - 4.0

        # Traverses
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#8A6A4C"))
        y = haut + 3
        while y < bas - 3:
            painter.drawRoundedRect(QRectF(centre_x - 6.5, y, 13, 3), 0.8, 0.8)
            y += 9

        # Rails
        for x in (centre_x - 3.6, centre_x + 3.6):
            painter.setPen(QPen(QColor("#4E565B"), 1.9))
            painter.drawLine(QPointF(x, haut), QPointF(x, bas))
            painter.setPen(QPen(QColor("#B9C0C2"), 0.6))
            painter.drawLine(QPointF(x - 0.3, haut), QPointF(x - 0.3, bas))

        # Rame découpée en voitures d'environ 55 pixels
        curseur = self._rect_curseur().adjusted(0, 3, 0, -3)
        n = max(1, round(curseur.height() / 55))
        longueur = (curseur.height() - 3 * (n - 1)) / n

        painter.setPen(QPen(QColor("#2A3035"), 2.4))
        painter.drawLine(
            QPointF(centre_x, curseur.top() + 6),
            QPointF(centre_x, curseur.bottom() - 6),
        )

        for i in range(n):
            y = curseur.top() + i * (longueur + 3)
            self._dessiner_voiture(painter, QRectF(centre_x - 6.5, y, 13, longueur))

    def _dessiner_voiture(self, painter: QPainter, voiture: QRectF):
        """Dessine une voiture vue de dessus, plus claire au survol."""

        actif = self.isSliderDown() or self.underMouse()
        caisse = QColor("#96293F" if actif else "#7A2032")

        painter.setPen(QPen(QColor("#3D1019"), 0.9))
        painter.setBrush(
            degrade(
                voiture.topLeft(),
                voiture.topRight(),
                (0.0, caisse.darker(135)),
                (0.35, caisse.lighter(135)),
                (1.0, caisse.darker(130)),
            )
        )
        painter.drawRoundedRect(voiture, 4, 4)

        # Toit crème et ses aérateurs
        toit = voiture.adjusted(3.4, 5, -3.4, -5)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#E6DDCF"))
        painter.drawRoundedRect(toit, 2, 2)

        painter.setBrush(QColor("#8C8375"))
        n = max(2, int(toit.height() // 16))
        for i in range(n):
            y = toit.top() + toit.height() * (i + 0.5) / n
            painter.drawRoundedRect(
                QRectF(voiture.center().x() - 1.6, y - 2, 3.2, 4), 0.8, 0.8
            )


# 2 -- Lambrequin de la marquise -----------------------------------------------


class Lambrequin(QWidget):
    """Frise de marquise posée au premier plan : les tableaux glissent dessous."""

    def __init__(self, decor: DecorGare, parent=None):
        super().__init__(parent)
        self.decor = decor
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setFixedHeight(HAUTEUR_LAMBREQUIN + 2)

    def paintEvent(self, event):
        """Dessine la frise en suivant les coins arrondis du décor."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        contour = QPainterPath()
        contour.addRoundedRect(
            QRectF(0, 0, self.width(), self.height() + 2 * RAYON_COINS),
            RAYON_COINS,
            RAYON_COINS,
        )
        painter.setClipPath(contour)
        dessiner_lambrequin(painter, self.width(), self.decor.nuit)


# 3 -- Zone de défilement ------------------------------------------------------


class ScrollAreaGare(QScrollArea):
    """
    Zone de défilement dont le fond est un quai de gare ancien.

    Le décor reste fixe pendant que les tableaux défilent devant lui. Il est
    animé uniquement en attente de résultats, lorsqu'il est entièrement visible.
    """

    INTERVALLE_ANIMATION_MS = 25
    INTERVALLE_HORLOGE_MS = 5000
    VITESSE_TRAIN = 420.0  # pixels par seconde
    ACCELERATION_TRAIN = 260.0  # pixels par seconde au carré
    COTE_AFFICHE = 250

    def __init__(self, parent=None):
        """Prépare le contenu transparent, le décor et ses animations."""
        super().__init__(parent)

        self.decor = DecorGare()

        self.setObjectName("scrollAreaGare")
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setVerticalScrollBar(BarreDefilementVoie(self))
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        # Sans ces règles, le style général de l'application peindrait un
        # fond uni par-dessus le décor.
        self.setStyleSheet("""
            QScrollArea#scrollAreaGare,
            QScrollArea#scrollAreaGare > QWidget,
            QWidget#contenuRecommandations {
                background: transparent;
                border: none;
            }
        """)

        # Contenu : les tableaux tiennent entre les deux colonnes de fonte.
        contenu = QWidget()
        contenu.setObjectName("contenuRecommandations")
        self.corps = QVBoxLayout(contenu)
        marge = MARGE_COLONNE + LARGEUR_COLONNE + 5
        self.corps.setContentsMargins(marge, HAUTEUR_LAMBREQUIN - 12, marge, 12)
        self.setWidget(contenu)

        self.lambrequin = Lambrequin(self.decor, parent=self)

        # Départ du train pendant le calcul
        self._vitesse_train = 0.0
        self._chronometre = QElapsedTimer()
        self._minuterie_train = QTimer(self)
        self._minuterie_train.setInterval(self.INTERVALLE_ANIMATION_MS)
        self._minuterie_train.timeout.connect(self._avancer_train)

        # Mise à l'heure de l'horloge
        self._minuterie_horloge = QTimer(self)
        self._minuterie_horloge.setInterval(self.INTERVALLE_HORLOGE_MS)
        self._minuterie_horloge.timeout.connect(self._actualiser_horloge)

        # Illustrations des affiches restant à dessiner
        self._affiches_a_dessiner = []
        self._minuterie_affiches = QTimer(self)
        self._minuterie_affiches.setInterval(0)
        self._minuterie_affiches.timeout.connect(self._dessiner_affiche_suivante)

    # 3.1 -- États du décor ----------------------------------------------------

    def set_nuit(self, nuit: bool) -> None:
        """Passe du quai de jour au quai de nuit."""
        self.decor.set_nuit(nuit)
        self.lambrequin.update()
        self.viewport().update()

    def afficher_quai(self, attente: bool) -> None:
        """Montre le quai entier (attente) ou seulement le mur (résultats)."""
        self.decor.attente = attente
        self.arreter_train()
        self.viewport().update()

    def set_affiches(self, affiches: list) -> None:
        """Renseigne les affiches : couples (nom du pays, fonction de dessin).

        Les illustrations sont dessinées une par une ensuite, afin de ne pas
        retarder l'ouverture de l'onglet.
        """
        self.decor.affiches = [(nom, None) for nom, _ in affiches]
        self._affiches_a_dessiner = [
            (i, fonction) for i, (_, fonction) in enumerate(affiches)
        ]
        self.decor.invalider()
        self.viewport().update()
        if self.isVisible():
            self._minuterie_affiches.start()

    def _dessiner_affiche_suivante(self) -> None:
        """Dessine une illustration puis rend la main à l'interface."""

        if not self._affiches_a_dessiner:
            self._minuterie_affiches.stop()
            return

        i, fonction = self._affiches_a_dessiner.pop(0)
        nom, _ = self.decor.affiches[i]
        self.decor.affiches[i] = (
            nom,
            # En sépia : les couleurs restent à découvrir dans l'onglet 4.2.
            image_icone_pays(
                fonction, self.COTE_AFFICHE, self.devicePixelRatioF(), sepia=True
            ),
        )
        self.decor.invalider()
        self.viewport().update()

    # 3.2 -- Train -------------------------------------------------------------

    def demarrer_train(self) -> None:
        """Fait partir le train, le temps du calcul."""
        self._vitesse_train = 0.0
        self._chronometre.start()
        self._minuterie_train.start()

    def arreter_train(self) -> None:
        """Ramène le train à quai."""
        self._minuterie_train.stop()
        self.decor.distance_train = 0.0
        self.decor.avance_train = 0.0

    def _avancer_train(self) -> None:
        """Avance le train selon le temps réellement écoulé."""

        # Un calcul lourd peut retarder la minuterie : on borne le saut.
        duree = min(self._chronometre.restart() / 1000, 0.1)
        self._vitesse_train = min(
            self.VITESSE_TRAIN, self._vitesse_train + self.ACCELERATION_TRAIN * duree
        )
        self.decor.avance_train = self._vitesse_train * duree
        self.decor.distance_train += self.decor.avance_train

        # Seule la bande où roule le train est redessinée.
        rect = QRectF(self.viewport().rect())
        train = self.decor.rect_train(rect)
        rect.setTop(train.top() - 4)
        self.viewport().update(rect.toAlignedRect())

    def _actualiser_horloge(self) -> None:
        """Redessine le décor si l'horloge est visible."""
        if self.decor.attente:
            self.viewport().update()

    # 3.3 -- Évènements Qt -----------------------------------------------------

    def showEvent(self, event):
        """Relance l'horloge et les affiches en attente."""
        super().showEvent(event)
        self._minuterie_horloge.start()
        if self._affiches_a_dessiner:
            self._minuterie_affiches.start()

    def hideEvent(self, event):
        """N'anime rien lorsque l'onglet est masqué."""
        super().hideEvent(event)
        self._minuterie_horloge.stop()
        self._minuterie_affiches.stop()

    def resizeEvent(self, event):
        """Étire le lambrequin sur la largeur visible."""
        super().resizeEvent(event)
        zone = self.viewport().geometry()
        self.lambrequin.setGeometry(
            zone.x(), zone.y(), zone.width(), self.lambrequin.height()
        )
        self.lambrequin.raise_()

    def paintEvent(self, event):
        """Dessine le décor sur la zone visible, derrière les tableaux."""
        painter = QPainter(self.viewport())
        self.decor.peindre(
            painter, QRectF(self.viewport().rect()), self.devicePixelRatioF()
        )
