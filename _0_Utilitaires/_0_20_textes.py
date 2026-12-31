################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.20 – Textes qui s'ajustent à leur place                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QEvent, QRectF, QSize, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QPainter,
    QTextLayout,
    QTextOption,
)
from PyQt6.QtWidgets import QAbstractButton, QLabel, QSizePolicy, QWidget

# Tailles essayées, en pixels, de la préférée à la plus petite encore lisible
TAILLES = (13, 12, 11, 10)


# 1 -- Mise en lignes ----------------------------------------------------------


def couper_en_lignes(texte: str, fonte: QFont, largeur: float) -> list[str]:
    """Répartit un texte sur le moins de lignes possible, de longueurs proches."""

    def couper(place: float) -> list[str]:
        option = QTextOption()
        option.setWrapMode(QTextOption.WrapMode.WordWrap)
        mise_en_page = QTextLayout(texte, fonte)
        mise_en_page.setTextOption(option)
        mise_en_page.beginLayout()
        lignes = []
        while (ligne := mise_en_page.createLine()).isValid():
            ligne.setLineWidth(place)
            debut = ligne.textStart()
            lignes.append(texte[debut : debut + ligne.textLength()].strip())
        mise_en_page.endLayout()
        return lignes

    # Tant que le nombre de lignes ne change pas, un texte plus étroit est mieux
    # réparti. Aucun mot ne doit être coupé pour autant.
    lignes = couper(largeur)
    if len(lignes) > 1:
        mesure = QFontMetricsF(fonte)
        place = largeur - 3
        while place > 20:
            essai = couper(place)
            if len(essai) > len(lignes) or any(
                mesure.horizontalAdvance(ligne) > place for ligne in essai
            ):
                break
            lignes = essai
            place -= 3
    return lignes


def ajuster_texte(
    texte: str, base: QFont, zone: QRectF, tailles=TAILLES, graisse=QFont.Weight.Normal
) -> tuple[QFont, list[str]]:
    """
    Cherche la plus grande police avec laquelle le texte tient dans la zone.

    À la plus petite taille, les lignes en trop sont coupées par des points de
    suspension. Renvoie la police et les lignes à écrire.
    """

    for taille in tailles:
        fonte = QFont(base)
        fonte.setPixelSize(taille)
        fonte.setWeight(graisse)
        mesure = QFontMetricsF(fonte)
        lignes = couper_en_lignes(texte, fonte, zone.width())

        # Les lignes peuvent se toucher un peu : le haut des lettres est vide.
        nombre = max(1, int((zone.height() + 3) // (mesure.height() * 0.94)))
        if len(lignes) <= nombre and all(
            mesure.horizontalAdvance(ligne) <= zone.width() for ligne in lignes
        ):
            return fonte, lignes

    if len(lignes) > nombre:
        lignes = lignes[: nombre - 1] + [" ".join(lignes[nombre - 1 :])]
    return fonte, [
        mesure.elidedText(ligne, Qt.TextElideMode.ElideRight, zone.width())
        for ligne in lignes
    ]


def ecrire_lignes(
    painter: QPainter,
    zone: QRectF,
    fonte: QFont,
    lignes: list[str],
    couleur: QColor,
    alignement=Qt.AlignmentFlag.AlignLeft,
):
    """Écrit des lignes les unes sous les autres, au milieu de la hauteur."""

    painter.setFont(fonte)
    painter.setPen(couleur)
    pas = QFontMetricsF(fonte).height() * 0.94
    haut = zone.center().y() - pas * len(lignes) / 2
    for i, ligne in enumerate(lignes):
        painter.drawText(
            QRectF(zone.left(), haut + i * pas, zone.width(), pas),
            int(
                alignement
                | Qt.AlignmentFlag.AlignVCenter
                | Qt.TextFlag.TextSingleLine
                | Qt.TextFlag.TextDontClip
            ),
            ligne,
        )


# 2 -- Texte ajusté ------------------------------------------------------------


class TexteAjuste(QLabel):
    """
    Nom d'un réglage : il réduit sa police et passe à la ligne pour tenir.

    Relié à un interrupteur, il le bascule quand on clique dessus.
    """

    def __init__(
        self,
        interrupteur: QAbstractButton | None = None,
        alignement=Qt.AlignmentFlag.AlignLeft,
        parent: QWidget | None = None,
    ):

        super().__init__(parent)
        self.interrupteur = interrupteur
        self.alignement = alignement
        self._ajuste = None
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)

        if interrupteur is not None:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            interrupteur.installEventFilter(self)

    def sizeHint(self) -> QSize:
        """Le texte prend la place qu'on lui laisse."""

        return QSize(60, 18)

    def minimumSizeHint(self) -> QSize:
        return QSize(0, 12)

    def setText(self, texte: str):
        """Change le texte, à ajuster de nouveau."""

        self._ajuste = None
        super().setText(texte)

    def serrer(self, largeur_max: int):
        """Limite la largeur à celle du texte, sans dépasser celle donnée."""

        self.ensurePolished()
        fonte = QFont(self.font())
        fonte.setPixelSize(TAILLES[0])
        largeur = QFontMetricsF(fonte).horizontalAdvance(self.text())
        # Avec une largeur ignorée, Qt répartirait mal la place des voisins.
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        self.setFixedWidth(min(largeur_max, int(largeur) + 3))

    def resizeEvent(self, event):

        self._ajuste = None
        super().resizeEvent(event)

    def eventFilter(self, objet, event) -> bool:
        """Le texte pâlit en même temps que son interrupteur."""

        if event.type() == QEvent.Type.EnabledChange:
            self.update()
        return super().eventFilter(objet, event)

    def mouseReleaseEvent(self, event):
        """Bascule l'interrupteur, si la souris est encore sur le texte."""

        if (
            self.interrupteur is not None
            and event.button() == Qt.MouseButton.LeftButton
            and self.rect().contains(event.position().toPoint())
        ):
            self.interrupteur.click()

    def paintEvent(self, event):

        zone = QRectF(self.rect())
        if self._ajuste is None:
            self._ajuste = ajuster_texte(self.text(), self.font(), zone)

        painter = QPainter(self)
        if not self.isEnabled() or (
            self.interrupteur is not None and not self.interrupteur.isEnabled()
        ):
            painter.setOpacity(0.45)
        ecrire_lignes(
            painter,
            zone,
            *self._ajuste,
            self.palette().color(self.foregroundRole()),
            self.alignement,
        )
        painter.end()
