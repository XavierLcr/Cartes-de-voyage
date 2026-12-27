################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2                                #
# Onglet 4.2.6 – Zone de défilement : damas cramoisi et cordelière dorée       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from math import ceil

from PyQt6.QtCore import Qt, QPointF, QRectF, QSize
from PyQt6.QtGui import QColor, QPainter, QPen, QPixmap, QPolygonF, QRadialGradient
from PyQt6.QtWidgets import (
    QFrame,
    QScrollArea,
    QScrollBar,
    QStyle,
    QStyleOptionSlider,
    QVBoxLayout,
    QWidget,
)

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_5_decor import (
    LISSAGE,
    OR,
    OR_CLAIR,
    OR_SOMBRE,
    degrade,
    dessiner_mur,
    losange,
)

# Damas cramoisi : haut, milieu et bas du mur, puis motif
TENTURE = ("#4A0D1B", "#7C1B30", "#47101C")
MOTIF = QColor(255, 190, 180, 20)
LAITON_SOMBRE = QColor("#6E521A")

EPAISSEUR_CADRE = 6


# 1 -- Barre de défilement -----------------------------------------------------


class BarreCordeliere(QScrollBar):
    """Barre de défilement en cordelière dorée, tendue entre deux boules.

    Le curseur est un coulant de laiton dont la longueur suit la partie visible.
    """

    def __init__(self, parent=None):
        super().__init__(Qt.Orientation.Vertical, parent)
        self.setSingleStep(24)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover)

        # Le style ne sert qu'à la géométrie ; le dessin est fait ci-dessous.
        self.setStyleSheet("""
            QScrollBar:vertical {
                background: transparent; width: 20px; margin: 17px 0px;
            }
            QScrollBar::handle:vertical { background: transparent; min-height: 44px; }
            QScrollBar::add-line:vertical { height: 0px; }
            QScrollBar::sub-line:vertical { height: 0px; }
        """)

    def _rect_curseur(self):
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
        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)
        x = self.width() / 2
        haut, bas = 10.0, self.height() - 10.0

        self._dessiner_cordon(painter, x, haut, bas)
        for y in (haut, bas):
            self._dessiner_boule(painter, QPointF(x, y))
        self._dessiner_curseur(painter, self._rect_curseur())

    @staticmethod
    def _dessiner_cordon(painter, x, haut, bas):
        """Cordon torsadé de fils d'or, éclairé par la gauche."""
        rect = QRectF(x - 2.5, haut, 5, bas - haut)
        painter.fillRect(rect.translated(1.8, 0), QColor(0, 0, 0, 70))
        painter.fillRect(
            rect,
            degrade(
                rect.topLeft(),
                rect.topRight(),
                (0.0, "#A8823A"),
                (0.35, "#E9CB85"),
                (1.0, "#7D5D20"),
            ),
        )
        painter.save()
        painter.setClipRect(rect)
        painter.setPen(QPen(QColor(74, 48, 8, 170), 1.1))
        for i in range(ceil((bas - haut) / 5) + 2):
            y = haut + 5 * i
            painter.drawLine(QPointF(x - 2.5, y), QPointF(x + 2.5, y - 4.5))
        painter.restore()

    @staticmethod
    def _dessiner_boule(painter, centre):
        boule = QRadialGradient(centre - QPointF(1.8, 2), 8)
        boule.setColorAt(0.0, QColor("#FFF6D6"))
        boule.setColorAt(0.5, OR)
        boule.setColorAt(1.0, OR_SOMBRE)
        painter.setPen(QPen(OR_SOMBRE, 0.7))
        painter.setBrush(boule)
        painter.drawEllipse(centre, 5.6, 5.6)

    def _dessiner_curseur(self, painter, rect):
        """Coulant de laiton : fût, deux bagues et un losange au centre."""
        actif = self.isSliderDown() or self.underMouse()
        x, demi = rect.center().x(), 5.5
        fut = QRectF(x - demi, rect.top() + 3, 2 * demi, rect.height() - 6)

        def laiton(zone):
            return degrade(
                zone.topLeft(),
                zone.topRight(),
                (0.0, OR_SOMBRE),
                (0.3, "#FFF8DF" if actif else "#FBECB9"),
                (0.6, "#DDB755" if actif else OR),
                (1.0, OR_SOMBRE),
            )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 55))
        painter.drawRoundedRect(fut.translated(1.6, 1.6), 3, 3)
        painter.setPen(QPen(LAITON_SOMBRE, 0.8))
        painter.setBrush(laiton(fut))
        painter.drawRoundedRect(fut, 3, 3)

        for y in (fut.top() + 4, fut.bottom() - 8):
            bague = QRectF(x - demi - 1.6, y, 2 * demi + 3.2, 4)
            painter.setBrush(laiton(bague))
            painter.drawRoundedRect(bague, 1.6, 1.6)

        painter.setPen(QPen(LAITON_SOMBRE, 0.7))
        painter.setBrush(OR_CLAIR)
        losange(painter, x, fut.center().y(), 3, 5)


# 2 -- Zone de défilement ------------------------------------------------------


class ZonePalais(QWidget):
    """Mur du palais, dans un cadre doré, devant lequel défile un layout.

    Le mur est peint par ce widget et la zone de défilement est transparente :
    il reste donc immobile pendant que le contenu glisse. Ses couleurs ne
    dépendent pas du thème de l'application.
    """

    def __init__(self, layout, parent=None):
        super().__init__(parent)
        self._fond = None

        contenu = QWidget()
        contenu.setObjectName("contenuPalais")
        layout.setContentsMargins(12, 12, 6, 12)
        contenu.setLayout(layout)

        self.scroll = QScrollArea()
        self.scroll.setObjectName("scrollPalais")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setVerticalScrollBar(BarreCordeliere(self.scroll))
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # Sans ces règles, le style général de l'application peindrait un
        # fond uni par-dessus le mur.
        self.scroll.setStyleSheet("""
            QScrollArea#scrollPalais,
            QScrollArea#scrollPalais > QWidget,
            QWidget#contenuPalais {
                background: transparent;
                border: none;
            }
        """)
        self.scroll.setWidget(contenu)

        layout_cadre = QVBoxLayout(self)
        layout_cadre.setContentsMargins(*[EPAISSEUR_CADRE] * 4)
        layout_cadre.addWidget(self.scroll)

    def paintEvent(self, event):
        """Mur et cadre, gardés en image tant que la taille ne change pas."""
        ratio = self.devicePixelRatioF()
        taille = QSize(ceil(self.width() * ratio), ceil(self.height() * ratio))
        if self._fond is None or self._fond.size() != taille:
            self._fond = QPixmap(taille)
            self._fond.setDevicePixelRatio(ratio)
            painter = QPainter(self._fond)
            painter.setRenderHints(LISSAGE)
            rect = QRectF(self.rect())
            dessiner_mur(painter, rect, teintes=TENTURE, motif=MOTIF)
            self._dessiner_cadre(painter, rect)
            painter.end()

        painter = QPainter(self)
        painter.drawPixmap(0, 0, self._fond)

    @staticmethod
    def _dessiner_cadre(painter, rect):
        """Baguette dorée à onglets, éclairée par le haut à gauche."""
        e = EPAISSEUR_CADRE
        dedans = rect.adjusted(e, e, -e, -e)
        coins = [
            (rect.topLeft(), dedans.topLeft()),
            (rect.topRight(), dedans.topRight()),
            (rect.bottomRight(), dedans.bottomRight()),
            (rect.bottomLeft(), dedans.bottomLeft()),
        ]
        for i, clair in enumerate((True, False, False, True)):
            (e1, i1), (e2, i2) = coins[i], coins[(i + 1) % 4]
            painter.setPen(QPen(OR_SOMBRE, 0.5))
            painter.setBrush(
                degrade(
                    (e1 + e2) / 2,
                    (i1 + i2) / 2,
                    (0.0, OR_SOMBRE),
                    (0.35, "#FBECB9" if clair else "#E7C878"),
                    (0.7, OR),
                    (1.0, OR_SOMBRE),
                )
            )
            painter.drawPolygon(QPolygonF([e1, e2, i2, i1]))

        # Ombre du cadre sur le mur
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for i in range(4):
            painter.setPen(QPen(QColor(0, 0, 0, 44 - 10 * i), 1))
            painter.drawRect(dedans.adjusted(i, i, -i, -i))
