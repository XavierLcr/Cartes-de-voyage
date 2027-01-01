################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2.5 – Liste des lieux à cocher et étiquettes des lieux choisis        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QEvent, QPointF, QRectF, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPalette, QPen
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QListWidget,
    QListWidgetItem,
    QStyle,
    QStyledItemDelegate,
)

from _0_Utilitaires._0_02_couleurs import contraste
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import (
    couleur_lisible,
    couleurs_pastille,
    dessiner_coche,
    dessiner_croix,
    dessiner_drapeau,
    dessiner_globe,
    ecrire,
    police,
)

# Lieu représenté : (pays, clef de granularité, nom), et contenu à dessiner
ROLE_LIEU = Qt.ItemDataRole.UserRole
ROLE_CONTENU = Qt.ItemDataRole.UserRole + 1

# Contraste minimal d'un texte écrit directement sur le fond de la fenêtre
CONTRASTE_MIN = 3


# 1 -- Base commune ------------------------------------------------------------


class DessinElement(QStyledItemDelegate):
    """Confie à la liste le dessin, la taille et le clic de ses éléments."""

    def paint(self, painter, option, index):
        """Dessine un lieu de la liste et sa case à cocher."""

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.parent().dessiner(
            painter,
            QRectF(option.rect),
            index.data(ROLE_CONTENU),
            coche=index.data(Qt.ItemDataRole.CheckStateRole) == Qt.CheckState.Checked,
            survol=bool(option.state & QStyle.StateFlag.State_MouseOver),
            actif=bool(option.state & QStyle.StateFlag.State_HasFocus),
        )
        painter.restore()

    def sizeHint(self, option, index):
        return self.parent().taille(index.data(ROLE_CONTENU))

    def editorEvent(self, event, model, option, index):
        """Transmet les clics, ainsi que la barre d'espace."""

        if index.data(ROLE_LIEU) is None:
            return False

        if event.type() == QEvent.Type.KeyPress:
            if event.key() != Qt.Key.Key_Space:
                return False
            self.parent().activer(self.parent().itemFromIndex(index), None)
            return True

        if (
            event.type() == QEvent.Type.MouseButtonRelease
            and event.button() == Qt.MouseButton.LeftButton
            and option.rect.contains(event.position().toPoint())
        ):
            self.parent().activer(
                self.parent().itemFromIndex(index),
                event.position() - QRectF(option.rect).topLeft(),
            )
            return True

        return False


class ListeDessinee(QListWidget):
    """Liste dont les éléments se suivent de gauche à droite, puis à la ligne."""

    def __init__(self, couleurs: dict, parent=None):
        super().__init__(parent)

        self.couleurs = couleurs
        self.setFlow(QListWidget.Flow.LeftToRight)
        self.setWrapping(True)
        self.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.verticalScrollBar().setSingleStep(15)
        self.setMouseTracking(True)
        self.setItemDelegate(DessinElement(self))
        self.setStyleSheet(
            "QListWidget { background: transparent; border: none; padding: 0px; }"
        )

    def largeur_utile(self) -> int:
        """Largeur des éléments, en gardant la place de la barre de défilement."""

        # Qt réserve l'épaisseur du style, qui peut dépasser celle de la barre.
        barre = self.verticalScrollBar()
        epaisseur = max(
            barre.sizeHint().width(),
            self.style().pixelMetric(
                QStyle.PixelMetric.PM_ScrollBarExtent, None, barre
            ),
        )

        return self.width() - epaisseur - 4

    def sur_fenetre(self, couleur: QColor) -> QColor:
        """Garde une couleur si elle se lit sur le fond de la fenêtre.

        Avec le thème des cartes, ce fond est tiré au hasard et peut s'en rapprocher.
        """

        palette = self.window().palette()
        if contraste(couleur, palette.color(QPalette.ColorRole.Window)) < CONTRASTE_MIN:
            return palette.color(QPalette.ColorRole.WindowText)
        return couleur

    def ajouter(self, contenu: dict, lieu: tuple | None = None) -> QListWidgetItem:
        """Ajoute un élément, qui ne réagit au clic que s'il porte un lieu."""

        item = QListWidgetItem()
        item.setFlags(
            Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
            if lieu is not None
            else Qt.ItemFlag.NoItemFlags
        )
        item.setData(ROLE_LIEU, lieu)
        item.setData(ROLE_CONTENU, contenu | {"lieu": lieu})
        item.setData(Qt.ItemDataRole.AccessibleTextRole, contenu["texte"])
        self.addItem(item)

        return item

    def taille(self, contenu: dict) -> QSize:
        raise NotImplementedError

    def dessiner(self, painter, zone, contenu, coche, survol, actif):
        raise NotImplementedError

    def activer(self, item, position):
        raise NotImplementedError


# 2 -- Liste des lieux à cocher ------------------------------------------------


class ListeLieux(ListeDessinee):
    """Lieux à cocher, rangés en colonnes sous des titres pleine largeur."""

    # Lieu coché ou décoché : pays, clef de granularité, nom, état
    lieu_change = pyqtSignal(str, str, object, bool)

    LARGEUR_MIN = {"lieu": 165, "ailleurs": 255}
    HAUTEUR = {"lieu": 31, "ailleurs": 45, "region": 32, "bandeau": 46, "note": 34}

    # 2.1 -- Remplissage -------------------------------------------------------

    def ajouter_bandeau(self, texte: str, pays: str | None = None, drapeau=None):
        """Ajoute un grand titre : un pays, ou les autres pays (sans drapeau)."""

        return self.ajouter(
            {
                "type": "bandeau",
                "texte": texte,
                "pays": pays,
                "drapeau": drapeau,
                "premier": self.count() == 0,
            }
        )

    def ajouter_region(self, texte: str):
        """Ajoute le titre d'une région, au-dessus de ses départements."""
        return self.ajouter({"type": "region", "texte": texte})

    def ajouter_note(self, texte: str):
        """Ajoute une remarque en italique."""
        return self.ajouter({"type": "note", "texte": texte})

    def ajouter_lieu(self, lieu: tuple, coche: bool, precision="", drapeau=None):
        """Ajoute un lieu à cocher, sur deux lignes s'il a une précision."""

        item = self.ajouter(
            {
                "type": "ailleurs" if precision else "lieu",
                "texte": str(lieu[2]),
                "precision": precision,
                "drapeau": drapeau,
            },
            lieu=lieu,
        )
        self.cocher(item, coche)
        return item

    @staticmethod
    def cocher(item, coche: bool):
        """Change l'état d'un lieu, sans prévenir du changement."""

        item.setData(
            Qt.ItemDataRole.CheckStateRole,
            Qt.CheckState.Checked if coche else Qt.CheckState.Unchecked,
        )

    # 2.2 -- Interaction -------------------------------------------------------

    def activer(self, item, position):
        """Coche ou décoche un lieu, d'un clic n'importe où sur lui."""

        coche = item.data(Qt.ItemDataRole.CheckStateRole) != Qt.CheckState.Checked
        self.cocher(item, coche)
        self.lieu_change.emit(*item.data(ROLE_LIEU), coche)

    # 2.3 -- Dessin ------------------------------------------------------------

    def taille(self, contenu: dict) -> QSize:
        """Les titres occupent toute la largeur, les lieux une colonne."""

        largeur, genre = self.largeur_utile(), contenu["type"]
        hauteur = self.HAUTEUR[genre] - (10 if contenu.get("premier") else 0)
        if genre in self.LARGEUR_MIN:
            largeur //= max(1, largeur // self.LARGEUR_MIN[genre])

        return QSize(largeur, hauteur)

    def dessiner(self, painter, zone, contenu, coche, survol, actif):
        """Dessine un titre ou un lieu."""

        if contenu["type"] == "bandeau":
            self._dessiner_bandeau(painter, zone, contenu)
        elif contenu["type"] == "region":
            self._dessiner_region(painter, zone, contenu)
        elif contenu["type"] == "note":
            fonte = police(self.font(), 12)
            fonte.setItalic(True)
            ecrire(
                painter,
                zone.adjusted(8, 0, -8, 0),
                contenu["texte"],
                fonte,
                self.sur_fenetre(self.couleurs["texte_doux"]),
            )
        else:
            self._dessiner_lieu(painter, zone, contenu, coche, survol, actif)

    def _dessiner_bandeau(self, painter, zone, contenu):
        """Bandeau plein : bleu pour le pays choisi, violet pour les autres."""

        bandeau = zone.adjusted(2, 4 if contenu["premier"] else 14, -2, -4)
        ailleurs = contenu["drapeau"] is None
        _, fond, texte = couleurs_pastille(
            self.couleurs, contenu["pays"], "secondaire" if ailleurs else "accent"
        )

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(fond)
        painter.drawRoundedRect(bandeau, 8, 8)

        icone = QRectF(bandeau.left() + 8, bandeau.center().y() - 8, 24, 16)
        if ailleurs:
            dessiner_globe(painter, icone.center(), 7.5, texte)
        else:
            dessiner_drapeau(painter, icone, contenu["drapeau"])

        ecrire(
            painter,
            bandeau.adjusted(40, 0, -10, 0),
            contenu["texte"],
            police(self.font(), 13.5, QFont.Weight.Bold),
            texte,
        )

    def _dessiner_region(self, painter, zone, contenu):
        """Nom de la région, prolongé par un filet jusqu'au bord."""

        fonte = police(self.font(), 13, QFont.Weight.Bold)
        ligne = zone.adjusted(6, 7, -8, 0)
        ecrire(
            painter,
            ligne,
            contenu["texte"],
            fonte,
            self.sur_fenetre(self.couleurs["accent"]),
        )

        debut = ligne.left() + QFontMetricsF(fonte).horizontalAdvance(contenu["texte"])
        if debut + 24 < ligne.right():
            painter.setPen(QPen(self.couleurs["bord"], 1.0))
            painter.drawLine(
                QPointF(debut + 10, ligne.center().y() + 1),
                QPointF(ligne.right(), ligne.center().y() + 1),
            )

    def _dessiner_lieu(self, painter, zone, contenu, coche, survol, actif):
        """Pastille d'un lieu : colorée et cochée s'il est choisi."""

        pastille = zone.adjusted(3, 2.5, -3, -2.5)
        accent, fond, couleur_coche = couleurs_pastille(self.couleurs, contenu["lieu"])

        # -- Fond --------------------------------------------------------------
        painter.setPen(
            QPen(accent if survol or coche or actif else self.couleurs["bord"], 1)
        )
        painter.setBrush(
            fond
            if coche
            else self.couleurs["fond_doux"] if survol else self.couleurs["fond"]
        )
        painter.drawRoundedRect(pastille, 8, 8)

        # -- Case --------------------------------------------------------------
        case = QRectF(pastille.left() + 7, pastille.center().y() - 7, 14, 14)
        painter.setPen(
            QPen(
                (
                    accent
                    if coche or self.couleurs["theme"]
                    else self.couleurs["texte_doux"]
                ),
                1.2,
            )
        )
        painter.setBrush(accent if coche else Qt.GlobalColor.transparent)
        painter.drawRoundedRect(case, 4, 4)
        if coche:
            dessiner_coche(painter, case, couleur_lisible(accent))

        # -- Texte -------------------------------------------------------------
        couleur = couleur_coche if coche else self.couleurs["texte"]
        texte = pastille.adjusted(28, 0, -7, 0)
        fonte = police(
            self.font(), 12.5, QFont.Weight.DemiBold if coche else QFont.Weight.Medium
        )

        if not contenu["precision"]:
            ecrire(painter, texte, contenu["texte"], fonte, couleur)
            return

        dessiner_drapeau(
            painter,
            QRectF(texte.left(), pastille.center().y() - 9, 27, 18),
            contenu["drapeau"],
        )
        texte.adjust(34, 3, 0, 0)
        texte.setHeight(18)
        ecrire(painter, texte, contenu["texte"], fonte, couleur)
        ecrire(
            painter,
            texte.translated(0, 16),
            contenu["precision"],
            police(self.font(), 11),
            couleur if coche else self.couleurs["texte_doux"],
        )


# 3 -- Étiquettes des lieux choisis --------------------------------------------


class EtiquettesLieux(ListeDessinee):
    """Étiquettes des lieux cochés, tous pays confondus, que l'on peut retirer."""

    # Lieu à retirer : pays, clef de granularité, nom
    lieu_retire = pyqtSignal(str, str, object)

    HAUTEUR_ETIQUETTE = 32
    LIGNES_MAX = 2
    LARGEUR_CROIX = 22

    def __init__(self, couleurs: dict, parent=None):
        super().__init__(couleurs, parent)
        self.texte_vide = ""
        self.setFixedHeight(self.HAUTEUR_ETIQUETTE + 2)

    def afficher(self, etiquettes: list):
        """Remplace les étiquettes : (lieu, texte, infobulle, drapeau)."""

        position = self.verticalScrollBar().value()
        self.clear()
        for lieu, texte, infobulle, drapeau in etiquettes:
            self.ajouter({"texte": texte, "drapeau": drapeau}, lieu).setToolTip(
                infobulle
            )
        self._ajuster_hauteur()
        self.verticalScrollBar().setValue(position)

    def _ajuster_hauteur(self):
        """Montre une ou deux lignes d'étiquettes ; au-delà, elles défilent."""

        lignes, x = 1, 0
        for i in range(self.count()):
            largeur = self.taille(self.item(i).data(ROLE_CONTENU)).width()
            if x and x + largeur > self.largeur_utile():
                lignes, x = lignes + 1, 0
            x += largeur

        self.setFixedHeight(min(lignes, self.LIGNES_MAX) * self.HAUTEUR_ETIQUETTE + 2)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if event.oldSize().width() != event.size().width():
            self._ajuster_hauteur()

    def activer(self, item, position):
        """Retire le lieu si l'on clique sur la croix de son étiquette."""

        largeur = self.taille(item.data(ROLE_CONTENU)).width()
        if position is None or position.x() > largeur - self.LARGEUR_CROIX - 6:
            self.lieu_retire.emit(*item.data(ROLE_LIEU))

    def _police(self) -> QFont:
        return police(self.font(), 12, QFont.Weight.DemiBold)

    def taille(self, contenu: dict) -> QSize:
        """La largeur d'une étiquette suit son texte."""

        texte = QFontMetricsF(self._police()).horizontalAdvance(contenu["texte"])
        return QSize(
            round(min(texte + 46 + self.LARGEUR_CROIX, max(120, self.largeur_utile()))),
            self.HAUTEUR_ETIQUETTE,
        )

    def dessiner(self, painter, zone, contenu, coche, survol, actif):
        """Dessine une étiquette : drapeau, nom du lieu et croix."""

        etiquette = zone.adjusted(2, 3, -4, -3)
        contour, fond, texte = couleurs_pastille(self.couleurs, contenu["lieu"])

        painter.setPen(QPen(contour, 1) if survol or actif else QPen(Qt.PenStyle.NoPen))
        painter.setBrush(fond)
        painter.drawRoundedRect(
            etiquette, etiquette.height() / 2, etiquette.height() / 2
        )

        dessiner_drapeau(
            painter,
            QRectF(etiquette.left() + 9, etiquette.center().y() - 7, 21, 14),
            contenu["drapeau"],
        )
        ecrire(
            painter,
            etiquette.adjusted(35, 0, -self.LARGEUR_CROIX, 0),
            contenu["texte"],
            self._police(),
            texte,
        )
        dessiner_croix(
            painter,
            QPointF(etiquette.right() - 13, etiquette.center().y()),
            7,
            # Sur une couleur du thème, la croix pourrait disparaître au survol.
            self.couleurs["alerte"] if survol and not self.couleurs["theme"] else texte,
        )

    def paintEvent(self, event):
        """Invite à cocher un lieu tant qu'il n'y a aucune étiquette."""

        super().paintEvent(event)
        if self.count():
            return

        painter = QPainter(self.viewport())
        fonte = police(self.font(), 12)
        fonte.setItalic(True)
        ecrire(
            painter,
            QRectF(self.viewport().rect()).adjusted(6, 0, -6, 0),
            self.texte_vide,
            fonte,
            self.couleurs["texte_doux"],
        )
        painter.end()
