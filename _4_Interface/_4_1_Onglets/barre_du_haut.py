################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets                                                    #
# Barre du haut : les billets des pages et l'étiquette du profil               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from typing import Callable

from PyQt6.QtCore import QEvent, QPointF, QRect, QRectF, QSize, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QPainter,
    QPainterPath,
    QPen,
)
from PyQt6.QtWidgets import (
    QAbstractButton,
    QComboBox,
    QHBoxLayout,
    QTabBar,
    QTabWidget,
    QWidget,
)

from _0_Utilitaires._0_18_liste_deroulante import ListeDeroulante
from _0_Utilitaires._0_20_textes import ajuster_texte, ecrire_lignes
from _0_Utilitaires._0_21_mouvement import Mouvement
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import creer_icone
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_03_bouton import (
    LAITON,
    LAITON_CLAIR,
    LAITON_SOMBRE,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    contour_billet,
    couleurs_onglet,
    couleurs_pastille,
    dessiner_billet,
    ecrire,
    melanger,
    police,
    silhouette_avion,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_21_ajout_profil import (
    _dessiner_icone_ajout_profil,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_23_balai import (
    _dessiner_icone_balai,
)

# Pochette où sont rangés les billets. Elle s'aligne sur les panneaux des pages.
RETRAIT = 11  # à gauche et à droite
HAUTEUR_POCHETTE = 43
RAYON_POCHETTE = 11

# Billets : place autour d'eux et longueur dont celui de la page ouverte dépasse
MARGE = 5
HAUTEUR_BILLET = HAUTEUR_POCHETTE - 2 * MARGE
DEPASSEMENT = 4
HAUTEUR_BARRE = HAUTEUR_POCHETTE + DEPASSEMENT


# 1 -- Billets des pages -------------------------------------------------------


class BilletsPages(QTabBar):
    """
    Un billet par page : son icône sur le talon, son titre à droite.

    Celui de la page ouverte glisse hors de la pochette, vers sa page.
    """

    LARGEUR_TALON = 33
    ECART = 5  # entre deux billets
    MARGES_TITRE = (9, 6)  # de chaque côté ; la seconde pour une petite police
    AISANCE = 12  # largeur ajoutée à chaque billet quand il y a de la place
    TAILLE_ICONE = 21

    # Polices essayées, en pixels. Un titre sur deux lignes doit garder un peu
    # d'air : la première police, plus grande, ne le permet pas.
    TAILLES_POLICE = (13, 12, 11, 10, 9)

    DUREE_GLISSE = 220  # en millisecondes
    DUREE_SURVOL = 160

    def __init__(self, parent=None):

        super().__init__(parent)
        self.couleurs = couleurs_onglet(style=1)
        self.place = 10_000  # largeur laissée à tous les billets
        self._glisses = []
        self._survols = []
        self._sous_souris = -1
        self._au_clavier = False
        self._mesures = {}

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setDrawBase(False)
        self.setExpanding(False)
        self.setUsesScrollButtons(False)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.currentChanged.connect(self._glisser)

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    # 1.1 -- Mouvements --------------------------------------------------------

    def tabInserted(self, index: int):
        """Chaque billet a ses propres mouvements."""

        self._glisses.insert(index, Mouvement(self, duree=self.DUREE_GLISSE))
        self._survols.insert(index, Mouvement(self, duree=self.DUREE_SURVOL))
        self._glisser(self.currentIndex())
        super().tabInserted(index)

    def _glisser(self, index: int):
        """Sort le billet de la page ouverte, et range les autres."""

        for i, glisse in enumerate(self._glisses):
            glisse.aller(i == index)

    def _survoler(self, index: int):
        """Retient le billet placé sous la souris."""

        self._sous_souris = index
        for i, survol in enumerate(self._survols):
            survol.aller(i == index)

    def mouseMoveEvent(self, event):
        """Suit la souris d'un billet à l'autre."""

        self._survoler(self.tabAt(event.position().toPoint()))
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        """La souris quitte la barre."""

        self._survoler(-1)
        super().leaveEvent(event)

    def focusInEvent(self, event):
        """Le repère du clavier ne s'affiche pas après un simple clic."""

        self._au_clavier = event.reason() in (
            Qt.FocusReason.TabFocusReason,
            Qt.FocusReason.BacktabFocusReason,
        )
        super().focusInEvent(event)

    # 1.2 -- Largeur des billets -----------------------------------------------

    def set_place(self, place: int):
        """Reçoit la largeur dont disposent les billets."""

        if place != self.place:
            self.place = place
            self.updateGeometry()
            self.setExpanding(False)  # Qt mesure alors à nouveau les billets.

    def _visibles(self) -> list[int]:
        """Numéros des pages qui peuvent être ouvertes."""

        return [i for i in range(self.count()) if self.isTabVisible(i)]

    def _marge_titre(self, taille: int) -> int:
        """Place laissée libre de chaque côté du titre."""

        return self.MARGES_TITRE[taille < 12]

    def _largeur_titre(self, titre: str, fonte: QFont, deux_lignes: bool) -> float:
        """
        Largeur d'un titre, écrit sur une ligne ou réparti au mieux sur deux.

        La mesure se fait en gras : le billet garde ainsi la même largeur quand sa
        page est ouverte.
        """

        mesurer = QFontMetricsF(fonte).horizontalAdvance
        mots = titre.split()
        if not deux_lignes or len(mots) < 2:
            return mesurer(titre)
        return min(
            max(mesurer(" ".join(mots[:i])), mesurer(" ".join(mots[i:])))
            for i in range(1, len(mots))
        )

    def _repartir(self, place: float) -> tuple[int, dict[int, int]]:
        """
        Donne la police commune et la largeur de chaque billet.

        Quand la place manque, les plus longs titres passent d'abord sur deux
        lignes ; la police n'est réduite qu'ensuite.
        """

        visibles = self._visibles()
        largeurs = {}
        for taille in self.TAILLES_POLICE:
            fonte = police(self.font(), taille, QFont.Weight.Bold)
            autour = self.LARGEUR_TALON + 2 * self._marge_titre(taille) + self.ECART
            largeurs = {
                i: int(self._largeur_titre(self.tabText(i), fonte, False)) + autour + 2
                for i in visibles
            }
            if taille < self.TAILLES_POLICE[0]:
                for i in sorted(visibles, key=largeurs.get, reverse=True):
                    if sum(largeurs.values()) <= place:
                        break
                    titre = self._largeur_titre(self.tabText(i), fonte, True)
                    largeurs[i] = int(titre) + autour + 2
            if sum(largeurs.values()) <= place:
                break

        reste = place - sum(largeurs.values())
        if visibles and reste > 0:
            aisance = min(self.AISANCE, int(reste / len(visibles)))
            largeurs = {i: largeur + aisance for i, largeur in largeurs.items()}
        return taille, largeurs

    def mesures(self, place: float | None = None) -> tuple[int, dict[int, int]]:
        """
        Police et largeurs des billets, calculées seulement si un titre a changé.

        place : largeur à respecter, celle du moment par défaut.
        """

        textes = (
            self.font().family(),
            tuple((i, self.tabText(i)) for i in self._visibles()),
        )
        if self._mesures.get("textes") != textes:
            self._mesures = {"textes": textes}
        place = self.place if place is None else place
        if place not in self._mesures:
            self._mesures[place] = self._repartir(place)
        return self._mesures[place]

    def tabSizeHint(self, index: int) -> QSize:
        """Taille d'un billet, avec l'écart qui le sépare du suivant."""

        return QSize(self.mesures()[1].get(index, 0), HAUTEUR_BARRE)

    def minimumTabSizeHint(self, index: int) -> QSize:
        """Les largeurs sont déjà réparties : Qt ne doit plus les réduire."""

        return self.tabSizeHint(index)

    def sizeHint(self) -> QSize:
        """Taille de tous les billets réunis."""

        return QSize(sum(self.mesures()[1].values()), HAUTEUR_BARRE)

    def minimumSizeHint(self) -> QSize:
        """Taille avec la plus petite police, pour la fenêtre la plus étroite."""

        return QSize(sum(self.mesures(place=0)[1].values()), HAUTEUR_BARRE)

    # 1.3 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event):
        """Dessine les billets ; celui de la page ouverte passe devant."""

        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
        )
        for i in sorted(self._visibles(), key=lambda i: self._glisses[i].valeur):
            self._dessiner(painter, i)
        painter.end()

    def _dessiner(self, painter: QPainter, index: int):
        """Dessine un billet, son icône et son titre."""

        glisse = self._glisses[index].valeur
        survol = self._survols[index].valeur
        contour, fond, _ = couleurs_pastille(self.couleurs, f"page {index}")

        place = self.tabRect(index)
        zone = QRectF(
            place.left() + 1, MARGE, place.width() - self.ECART, HAUTEUR_BILLET
        )
        zone.translate(0, glisse * (MARGE + DEPASSEMENT - 2))
        papier = melanger(
            self.couleurs["fond"], self.couleurs["fond_doux"], survol * (1 - glisse)
        )
        dessiner_billet(
            painter,
            zone,
            self.LARGEUR_TALON,
            {
                "papier": melanger(papier, fond, 0.34 * glisse),
                "talon": melanger(self.couleurs["talon_bloc"], fond, 0.75 * glisse),
                "perforation": self.couleurs["fond"],
                "bord": self.couleurs["bord"],
                "bord_survol": self.couleurs["accent_doux"],
            },
            survol=index == self._sous_souris,
        )

        # -- Contour du billet de la page ouverte --------------------------------
        x_talon = zone.left() + self.LARGEUR_TALON
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if glisse > 0:
            encre = QColor(contour)
            encre.setAlphaF(glisse)
            painter.setPen(QPen(encre, 2.0))
            painter.drawPath(contour_billet(zone, x_talon))
        if index == self.currentIndex() and self.hasFocus() and self._au_clavier:
            painter.setPen(QPen(self.couleurs["texte"], 1.2, Qt.PenStyle.DotLine))
            painter.drawRoundedRect(
                zone.adjusted(self.LARGEUR_TALON + 4, 4, -4, -4), 6, 6
            )

        # -- Icône ---------------------------------------------------------------
        cote = self.TAILLE_ICONE * (1 + 0.1 * survol)
        painter.save()
        painter.translate(zone.left() + self.LARGEUR_TALON / 2, zone.center().y())
        painter.scale(cote / 64, cote / 64)
        self.tabIcon(index).paint(painter, QRect(-32, -32, 64, 64))
        painter.restore()

        # -- Titre ---------------------------------------------------------------
        taille = self.mesures()[0]
        marge = self._marge_titre(taille)
        titre = QRectF(
            x_talon + marge,
            zone.top(),
            zone.right() - x_talon - 2 * marge + 1,
            zone.height(),
        )
        fonte, lignes = ajuster_texte(
            self.tabText(index),
            self.font(),
            titre,
            tailles=(taille,),
            graisse=QFont.Weight.Bold,
        )
        if index != self.currentIndex():
            fonte.setWeight(QFont.Weight.Normal)
        ecrire_lignes(
            painter,
            titre,
            fonte,
            lignes,
            self.couleurs["texte"],
            Qt.AlignmentFlag.AlignHCenter,
        )


# 2 -- Étiquette du profil -----------------------------------------------------


class ListeProfils(ListeDeroulante):
    """Nom du profil, écrit sur l'étiquette ; un clic ouvre la liste."""

    LARGEURS = (88, 150)  # la plus petite, puis la plus grande
    PLACE_FLECHE = 26
    MARGE_NOM = 8

    def __init__(self, parent=None):

        super().__init__(parent)
        self.couleurs = couleurs_onglet(style=1)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setFixedHeight(HAUTEUR_BILLET - 6)
        self.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.currentIndexChanged.connect(self.updateGeometry)
        self._survol = Mouvement(self, duree=160)

    def sizeHint(self) -> QSize:
        """
        Largeur du plus long nom, dans les limites de l'étiquette.

        L'invitation à choisir un profil ne compte que si elle est affichée : il y a
        alors plus de place, sans le billet des statistiques.
        """

        mesure = QFontMetricsF(self._fonte())
        noms = [self.itemText(i) for i in range(self.count())]
        if self.currentIndex() < 0:
            noms.append(self.placeholderText())
        largeur = max(map(mesure.horizontalAdvance, noms), default=0)
        minimum, maximum = self.LARGEURS
        largeur += self.MARGE_NOM + self.PLACE_FLECHE
        return QSize(round(min(maximum, max(minimum, largeur))), HAUTEUR_BILLET - 6)

    def minimumSizeHint(self) -> QSize:
        """La largeur ne dépend que des noms."""

        return self.sizeHint()

    def _fonte(self) -> QFont:
        """Police du nom."""

        return police(self.font(), 13, QFont.Weight.Bold)

    def enterEvent(self, event):
        """Le nom s'éclaire quand la souris arrive."""

        self._survol.aller(1)
        super().enterEvent(event)

    def leaveEvent(self, event):
        """Le nom redevient sobre quand la souris repart."""

        self._survol.aller(0)
        super().leaveEvent(event)

    def paintEvent(self, event):
        """Écrit le nom sur le papier de l'étiquette, puis la flèche."""

        zone = QRectF(self.rect())
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        eclairer(painter, zone, self.couleurs["accent"], self._survol.valeur)
        if self.hasFocus():
            painter.setPen(QPen(self.couleurs["accent_doux"], 1))
            painter.drawRoundedRect(zone.adjusted(0.5, 0.5, -0.5, -0.5), 6, 6)
        ecrire(
            painter,
            zone.adjusted(self.MARGE_NOM, 0, -self.PLACE_FLECHE + 2, 0),
            self.currentText() or self.placeholderText(),
            self._fonte(),
            self.couleurs["texte" if self.currentText() else "texte_doux"],
        )
        painter.end()
        self.dessiner_fleche(self.couleurs["texte"])


class BoutonEtiquette(QAbstractButton):
    """Petit bouton de l'étiquette : une icône, qui s'éclaire au survol."""

    TAILLE = 27
    TAILLE_ICONE = 21

    def __init__(self, dessin: Callable, nom_couleur: str, parent=None):
        """
        dessin : fonction qui dessine l'icône.
        nom_couleur : couleur de l'interface qui éclaire le bouton.
        """

        super().__init__(parent)
        self.nom_couleur = nom_couleur
        self.couleurs = couleurs_onglet(style=1)
        self.setIcon(creer_icone(dessin, taille_px=64))
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setFixedSize(self.TAILLE, self.TAILLE)
        self._survol = Mouvement(self, duree=160)

    def enterEvent(self, event):
        """L'icône s'éclaire quand la souris arrive."""

        self._survol.aller(1)
        super().enterEvent(event)

    def leaveEvent(self, event):
        """L'icône redevient sobre quand la souris repart."""

        self._survol.aller(0)
        super().leaveEvent(event)

    def paintEvent(self, event):
        """Dessine l'icône, un peu réduite pendant le clic."""

        zone = QRectF(self.rect())
        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
        )
        couleur = self.couleurs[self.nom_couleur]
        eclairer(painter, zone, couleur, self._survol.valeur)
        if self.hasFocus():
            painter.setPen(QPen(couleur, 1))
            painter.drawRoundedRect(zone.adjusted(0.5, 0.5, -0.5, -0.5), 6, 6)

        cote = self.TAILLE_ICONE * (0.92 if self.isDown() else 1)
        painter.translate(zone.center())
        painter.scale(cote / 64, cote / 64)
        self.icon().paint(painter, QRect(-32, -32, 64, 64))
        painter.end()


def eclairer(painter: QPainter, zone: QRectF, couleur: QColor, force: float):
    """Colore légèrement une zone survolée par la souris."""

    lueur = QColor(couleur)
    lueur.setAlphaF(0.17 * force)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(lueur)
    painter.drawRoundedRect(zone, 7, 7)
    painter.setBrush(Qt.BrushStyle.NoBrush)


class EtiquetteProfil(QWidget):
    """
    Étiquette de bagage au nom du profil, accrochée à la pochette.

    Ses deux boutons ajoutent un profil et remettent l'interface à zéro.
    """

    CORDON = 17  # place du cordon, à gauche de l'étiquette
    POINTE = 11  # coins coupés autour de l'œillet
    OEILLET = 13  # distance de l'œillet au bord gauche

    def __init__(self, parent=None):

        super().__init__(parent)
        self.couleurs = couleurs_onglet(style=1)
        self.liste = ListeProfils()
        self.bouton_ajout = BoutonEtiquette(_dessiner_icone_ajout_profil, "accent")
        self.bouton_reinitialisation = BoutonEtiquette(_dessiner_icone_balai, "alerte")

        self.ligne = QHBoxLayout(self)
        self.ligne.setSpacing(1)
        self.ligne.addWidget(self.liste)
        self.ligne.addSpacing(8)
        self.ligne.addWidget(self.bouton_ajout)
        self.ligne.addWidget(self.bouton_reinitialisation)
        self.ligne.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.setFixedHeight(HAUTEUR_BARRE)
        self._caler()

        # La pochette se voit derrière l'étiquette et ses boutons.
        for element in (
            self,
            self.liste,
            self.bouton_ajout,
            self.bouton_reinitialisation,
        ):
            element.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def sizeHint(self) -> QSize:
        """L'étiquette prend toute la hauteur de la barre."""

        return QSize(super().sizeHint().width(), HAUTEUR_BARRE)

    def _caler(self):
        """Aligne les boutons sur les billets, où que Qt ait placé l'étiquette."""

        haut = MARGE - self.y()
        self.ligne.setContentsMargins(
            self.CORDON + self.OEILLET + 8, haut + 3, RETRAIT + MARGE + 4, 0
        )

    def moveEvent(self, event):
        """La hauteur à laquelle Qt pose l'étiquette dépend du style de Windows."""

        self._caler()
        super().moveEvent(event)

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        for element in (self.liste, self.bouton_ajout, self.bouton_reinitialisation):
            element.couleurs = couleurs
        self.liste.updateGeometry()  # Le profil a pu changer sans signal.
        self.update()

    def _contour(self, zone: QRectF, x_pli: float) -> QPainterPath:
        """Étiquette aux coins coupés à gauche, avec deux encoches à la perforation."""

        forme = QPainterPath(QPointF(zone.left() + self.POINTE, zone.top()))
        forme.lineTo(zone.right() - 9, zone.top())
        forme.quadTo(zone.topRight(), QPointF(zone.right(), zone.top() + 9))
        forme.lineTo(zone.right(), zone.bottom() - 9)
        forme.quadTo(zone.bottomRight(), QPointF(zone.right() - 9, zone.bottom()))
        forme.lineTo(zone.left() + self.POINTE, zone.bottom())
        forme.lineTo(zone.left(), zone.bottom() - self.POINTE)
        forme.lineTo(zone.left(), zone.top() + self.POINTE)
        forme.closeSubpath()

        trous = QPainterPath()
        for y in (zone.top(), zone.bottom()):
            trous.addEllipse(QPointF(x_pli, y), 4.5, 4.5)
        return forme.subtracted(trous)

    def paintEvent(self, event):
        """Dessine l'étiquette, sa perforation, son œillet et son cordon."""

        zone = QRectF(
            self.CORDON,
            MARGE - self.y(),
            self.width() - self.CORDON - MARGE - RETRAIT,
            HAUTEUR_BILLET,
        )
        x_pli = self.liste.geometry().right() + 5.5
        contour = self._contour(zone, x_pli)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        for decalage, alpha in ((2.2, 12), (1.2, 20)):
            painter.fillPath(contour.translated(0, decalage), QColor(30, 35, 70, alpha))
        painter.fillPath(contour, self.couleurs["fond"])

        # -- Renfort de l'œillet et partie des boutons ---------------------------
        parties = QPainterPath()
        parties.addRect(QRectF(zone.left(), 0, self.OEILLET * 2 - 3, self.height()))
        parties.addRect(QRectF(x_pli, 0, zone.right() - x_pli, self.height()))
        painter.fillPath(contour.intersected(parties), self.couleurs["talon_bloc"])
        painter.setPen(
            QPen(
                self.couleurs["fond"],
                1.4,
                Qt.PenStyle.DotLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
        painter.drawLine(
            QPointF(x_pli, zone.top() + 8), QPointF(x_pli, zone.bottom() - 7)
        )
        painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(contour)

        # -- Œillet de laiton ----------------------------------------------------
        centre = QPointF(zone.left() + self.OEILLET - 1.5, zone.center().y())
        painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.6))
        painter.setBrush(QColor(LAITON))
        painter.drawEllipse(centre, 5.2, 5.2)
        painter.setPen(QPen(QColor(LAITON_CLAIR), 1.0))
        painter.setBrush(self.couleurs["panneau"])
        painter.drawEllipse(centre, 2.7, 2.7)

        # -- Cordon, du bord de la pochette à l'œillet ---------------------------
        cordon = QPainterPath(centre)
        cordon.cubicTo(
            centre + QPointF(-9, 6),
            QPointF(3, centre.y() + 8),
            QPointF(4, 1 - self.y()),
        )
        for couleur, epaisseur in ((LAITON_SOMBRE, 2.2), (LAITON_CLAIR, 1.0)):
            painter.setPen(
                QPen(
                    QColor(couleur),
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.RoundCap,
                )
            )
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(cordon)
        painter.end()


# 3 -- Pages et leur barre -----------------------------------------------------


class PagesApplication(QTabWidget):
    """Pages de l'application, ouvertes par les billets rangés dans la pochette."""

    PLACE_ROUTE = 90  # largeur libre à partir de laquelle l'avion est dessiné

    def __init__(self, parent=None):

        super().__init__(parent)
        self.couleurs = couleurs_onglet(style=1)
        self.billets = BilletsPages()
        self.etiquette = EtiquetteProfil()
        self.setTabBar(self.billets)
        self.setUsesScrollButtons(False)

        self.setCornerWidget(self.etiquette, Qt.Corner.TopRightCorner)

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.billets.set_couleurs(couleurs)
        self.etiquette.set_couleurs(couleurs)
        self.update()

    def _accorder(self):
        """Donne aux billets la place laissée par l'étiquette."""

        self.billets.set_place(
            self.width() - RETRAIT - MARGE - self.etiquette.sizeHint().width()
        )

    def resizeEvent(self, event):
        """La place des billets dépend de la largeur de la fenêtre."""

        self._accorder()
        super().resizeEvent(event)

    def event(self, event) -> bool:
        """Un nom de profil plus long laisse moins de place aux billets."""

        if event.type() == QEvent.Type.LayoutRequest:
            self._accorder()
        return super().event(event)

    def paintEvent(self, event):
        """Dessine la pochette derrière les billets et l'étiquette."""

        zone = QRectF(RETRAIT, 1, self.width() - 2 * RETRAIT, HAUTEUR_POCHETTE - 2)
        pochette = QPainterPath()
        pochette.addRoundedRect(
            zone.adjusted(0.5, 0.5, -0.5, -0.5), RAYON_POCHETTE, RAYON_POCHETTE
        )

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillPath(pochette.translated(0, 1.8), QColor(30, 35, 70, 22))
        painter.fillPath(pochette, self.couleurs["panneau"])
        painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.drawPath(pochette)

        gauche = self.billets.geometry().right() + 14
        droite = self.etiquette.geometry().left() - 8
        if droite - gauche >= self.PLACE_ROUTE:
            self._dessiner_route(painter, gauche, droite, zone.center().y())
        painter.end()

    def _dessiner_route(
        self, painter: QPainter, gauche: float, droite: float, y: float
    ):
        """Dans la place libre, un avion suit sa route en pointillés."""

        encre = melanger(self.couleurs["accent"], self.couleurs["panneau"], 0.45)
        trait = QPen(encre, 1.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        trait.setDashPattern([2.4, 3.4])
        painter.setPen(trait)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        creux = min(9.0, (droite - gauche) * 0.05)
        route = QPainterPath(QPointF(gauche, y + creux / 2))
        milieu = (gauche + droite) / 2
        route.cubicTo(
            QPointF(milieu, y + creux * 1.6),
            QPointF(milieu, y - creux * 1.6),
            QPointF(droite, y - creux / 2),
        )
        painter.drawPath(route)

        position = route.pointAtPercent(0.62)
        painter.save()
        painter.translate(position)
        painter.rotate(-route.angleAtPercent(0.62))
        painter.setPen(QPen(self.couleurs["panneau"], 5))
        painter.setBrush(encre)
        painter.drawPolygon(silhouette_avion(8.5))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawPolygon(silhouette_avion(8.5))
        painter.restore()
