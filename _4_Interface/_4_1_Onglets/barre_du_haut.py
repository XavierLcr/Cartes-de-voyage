################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets                                                    #
# Barre du haut : les plaques des pages, la clef et l'étiquette du profil      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from math import cos, exp, pi, sin
from typing import Callable

from PyQt6.QtCore import QEvent, QPointF, QRect, QRectF, QSize, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QFontMetricsF,
    QLinearGradient,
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

from _0_Utilitaires._0_15_dates import poids_moments
from _0_Utilitaires._0_18_liste_deroulante import ListeDeroulante
from _0_Utilitaires._0_20_textes import ajuster_texte, ecrire_lignes
from _0_Utilitaires._0_21_mouvement import Mouvement
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import creer_icone
from _4_Interface._4_1_Onglets.barre_du_haut_dessin import (
    NUIT,
    contour_plaque,
    couleur_mur,
    couleurs_plaque,
    dessiner_clef,
    dessiner_crochet,
    dessiner_plaque,
    dessiner_vis,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_03_bouton import (
    LAITON,
    LAITON_CLAIR,
    LAITON_SOMBRE,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    couleurs_onglet,
    ecrire,
    melanger,
    police,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_21_ajout_profil import (
    _dessiner_icone_ajout_profil,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_23_balai import (
    _dessiner_icone_balai,
)
from _4_Interface._4_3_Dessins._4_3_8_Fetes._4_3_8_1_objets_pendus import (
    OBJETS,
    dessiner_objet_pendu,
)

# Mur où sont vissées les plaques. Il s'aligne sur les panneaux des pages.
RETRAIT = 11  # à gauche et à droite
HAUTEUR_MUR = 43
RAYON_MUR = 9

MARGE = 5  # entre le bord du mur et l'étiquette ou la première plaque
HAUTEUR_ETIQUETTE = HAUTEUR_MUR - 2 * MARGE
HAUTEUR_PLAQUE = 31
HAUTEUR_BARRE = HAUTEUR_MUR + 4  # avec un peu d'air avant la page


# 1 -- Plaques des pages -------------------------------------------------------


class PlaquesPages(QTabBar):
    """
    Une plaque gravée par page, comme sur les portes des chambres d'hôtel.

    Celles des pages fermées sont en métal clair, celle de la page ouverte en
    laiton.
    """

    ECART = 7  # entre deux plaques
    AISANCE = 12  # largeur ajoutée à chaque plaque quand il y a de la place
    TAILLE_ICONE = 19

    # Distance au bord de la plaque : centre des vis, centre de l'icône, début du
    # titre et fin du titre. La seconde série est pour une petite police.
    REPERES = ((9, 24.5, 36, 14), (8, 22, 33, 11))

    # Polices essayées, en pixels. Un titre sur deux lignes doit garder un peu
    # d'air : la première police, plus grande, ne le permet pas.
    TAILLES_POLICE = (13, 12, 11, 10, 9)

    DUREE_OUVERTURE = 260  # en millisecondes
    DUREE_SURVOL = 160

    def __init__(self, parent=None):

        super().__init__(parent)
        self.couleurs = couleurs_onglet(style=1)
        self.place = 10_000  # largeur laissée à toutes les plaques
        self._ouvertures = []
        self._survols = []
        self._au_clavier = False
        self._mesures = {}

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setDrawBase(False)
        self.setExpanding(False)
        self.setUsesScrollButtons(False)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.currentChanged.connect(self._ouvrir)

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    # 1.1 -- Mouvements --------------------------------------------------------

    def tabInserted(self, index: int):
        """Chaque plaque a ses propres mouvements."""

        self._ouvertures.insert(index, Mouvement(self, duree=self.DUREE_OUVERTURE))
        self._survols.insert(index, Mouvement(self, duree=self.DUREE_SURVOL))
        self._ouvrir(self.currentIndex())
        super().tabInserted(index)

    def _ouvrir(self, index: int):
        """Change en laiton la plaque de la page ouverte, et éteint les autres."""

        for i, ouverture in enumerate(self._ouvertures):
            ouverture.aller(i == index)

    def _survoler(self, index: int):
        """Éclaire la plaque placée sous la souris."""

        for i, survol in enumerate(self._survols):
            survol.aller(i == index)

    def mouseMoveEvent(self, event):
        """Suit la souris d'une plaque à l'autre."""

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

    # 1.2 -- Largeur des plaques -----------------------------------------------

    def set_place(self, place: int):
        """Reçoit la largeur dont disposent les plaques."""

        if place != self.place:
            self.place = place
            self.updateGeometry()
            self.setExpanding(False)  # Qt mesure alors à nouveau les plaques.

    def _visibles(self) -> list[int]:
        """Numéros des pages qui peuvent être ouvertes."""

        return [i for i in range(self.count()) if self.isTabVisible(i)]

    def _reperes(self, taille: int) -> tuple:
        """Place de chaque élément sur la plaque, selon la police du titre."""

        return self.REPERES[taille < 12]

    def _largeur_titre(self, titre: str, fonte: QFont, deux_lignes: bool) -> float:
        """
        Largeur d'un titre, écrit sur une ligne ou réparti au mieux sur deux.

        La mesure se fait en gras : la plaque garde ainsi la même largeur quand
        sa page est ouverte.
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
        Donne la police commune et la largeur de chaque plaque.

        Quand la place manque, les plus longs titres passent d'abord sur deux
        lignes ; la police n'est réduite qu'ensuite.
        """

        visibles = self._visibles()
        largeurs = {}
        for taille in self.TAILLES_POLICE:
            fonte = police(self.font(), taille, QFont.Weight.Bold)
            autour = sum(self._reperes(taille)[2:]) + self.ECART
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
        Police et largeurs des plaques, calculées seulement si un titre a changé.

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
        """Taille d'une plaque, avec l'écart qui la sépare de la suivante."""

        return QSize(self.mesures()[1].get(index, 0), HAUTEUR_BARRE)

    def minimumTabSizeHint(self, index: int) -> QSize:
        """Les largeurs sont déjà réparties : Qt ne doit plus les réduire."""

        return self.tabSizeHint(index)

    def sizeHint(self) -> QSize:
        """Taille de toutes les plaques réunies."""

        return QSize(sum(self.mesures()[1].values()), HAUTEUR_BARRE)

    def minimumSizeHint(self) -> QSize:
        """Taille avec la plus petite police, pour la fenêtre la plus étroite."""

        return QSize(sum(self.mesures(place=0)[1].values()), HAUTEUR_BARRE)

    # 1.3 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event):
        """Dessine toutes les plaques."""

        painter = QPainter(self)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
        )
        for i in self._visibles():
            self._dessiner(painter, i)
        painter.end()

    def _dessiner(self, painter: QPainter, index: int):
        """Dessine une plaque, son icône et son titre gravé."""

        survol = self._survols[index].valeur
        ouverture = self._ouvertures[index].valeur
        teintes = couleurs_plaque(
            self.couleurs, f"page {index}", ouverture, survol * (1 - ouverture)
        )
        place = self.tabRect(index)
        zone = QRectF(
            place.left() + 1,
            (HAUTEUR_MUR - HAUTEUR_PLAQUE) / 2,
            place.width() - self.ECART,
            HAUTEUR_PLAQUE,
        )
        dessiner_plaque(painter, zone, teintes, graine=index)
        if index == self.currentIndex() and self.hasFocus() and self._au_clavier:
            painter.setPen(QPen(teintes["gravure"], 1.3, Qt.PenStyle.DotLine))
            painter.drawPath(contour_plaque(zone.adjusted(3, 2.7, -3, -2.7)))

        taille = self.mesures()[0]
        x_vis, x_icone, debut, fin = self._reperes(taille)
        milieu = zone.center().y()
        for x in (zone.left() + x_vis, zone.right() - x_vis):
            dessiner_vis(painter, QPointF(x, milieu), 1.65)

        # -- Icône ---------------------------------------------------------------
        cote = self.TAILLE_ICONE * (1 + 0.1 * survol)
        painter.save()
        painter.translate(zone.left() + x_icone, milieu)
        painter.scale(cote / 64, cote / 64)
        self.tabIcon(index).paint(painter, QRect(-32, -32, 64, 64))
        painter.restore()

        # -- Titre ---------------------------------------------------------------
        titre = zone.adjusted(debut, 0, -fin + 1, 0)
        fonte, lignes = ajuster_texte(
            self.tabText(index),
            self.font(),
            titre,
            tailles=(taille,),
            graisse=QFont.Weight.Bold,
        )
        if index != self.currentIndex():
            fonte.setWeight(QFont.Weight.DemiBold)
        for decalage, couleur in ((1, "lisere"), (0, "gravure")):
            ecrire_lignes(
                painter,
                titre.translated(0, decalage),
                fonte,
                lignes,
                teintes[couleur],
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
        self.setFixedHeight(HAUTEUR_ETIQUETTE - 6)
        self.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.currentIndexChanged.connect(self.updateGeometry)
        self._survol = Mouvement(self, duree=160)

    def sizeHint(self) -> QSize:
        """
        Largeur du plus long nom, dans les limites de l'étiquette.

        L'invitation à choisir un profil ne compte que si elle est affichée : il y a
        alors plus de place, sans la plaque des statistiques.
        """

        mesure = QFontMetricsF(self._fonte())
        noms = [self.itemText(i) for i in range(self.count())]
        if self.currentIndex() < 0:
            noms.append(self.placeholderText())
        largeur = max(map(mesure.horizontalAdvance, noms), default=0)
        minimum, maximum = self.LARGEURS
        largeur += self.MARGE_NOM + self.PLACE_FLECHE
        return QSize(round(min(maximum, max(minimum, largeur))), HAUTEUR_ETIQUETTE - 6)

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
    Étiquette de bagage au nom du profil, accrochée au mur des plaques.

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

        # Le mur se voit derrière l'étiquette et ses boutons.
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
        """Aligne les boutons sur les plaques, où que Qt ait placé l'étiquette."""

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
            HAUTEUR_ETIQUETTE,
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
        painter.setBrush(couleur_mur(self.couleurs))
        painter.drawEllipse(centre, 2.7, 2.7)

        # -- Cordon, du haut du mur à l'œillet -----------------------------------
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


# 3 -- Clef --------------------------------------------------------------------


class Balancement(Mouvement):
    """
    Inclinaison d'un objet pendu, qui oscille de moins en moins.

    amplitude : en degrés, négative pour partir vers la gauche.
    periode : durée d'un aller et retour, en millisecondes.
    """

    AMORTI = 480

    def __init__(self, widget: QWidget, amplitude: float = 15, periode: int = 620):

        super().__init__(widget, duree=2400)
        self.amplitude = amplitude
        self.periode = periode
        self._angle_depart = 0.0

    @property
    def angle(self) -> float:
        """Inclinaison du moment, en degrés."""

        if not self.isActive():
            return 0.0
        phase = 2 * pi * self.temps / self.periode
        elan = self._angle_depart * cos(phase) + self.amplitude * sin(phase)
        return elan * exp(-self.temps / self.AMORTI)

    def pousser(self):
        """Donne un élan à l'objet, même s'il se balance encore."""

        limite = abs(self.amplitude)
        self._angle_depart = max(-limite, min(limite, self.angle))
        self.valeur = self.cible = 0.0
        self.aller(1)


class ClefPendue(QWidget):
    """
    Clef pendue dans la place libre, entre deux crochets vides.

    Les jours de fête, un petit objet occupe le crochet de gauche. La clef et lui se
    balancent un instant quand la page change, ou quand la souris les touche.
    """

    ESPACEMENT = 44  # entre deux crochets
    LARGEUR_CLEF = 40  # place minimale, sans les crochets vides
    LARGEUR_CROCHETS = 116  # place minimale, avec eux
    LARGEUR_FETE = 84  # place minimale pour la clef et l'objet de fête
    HAUTEUR_CROCHETS = 7
    PRISE = 13  # distance à laquelle la souris touche un objet

    def __init__(self, parent=None, objet: str | None = None):
        """objet : objet de fête du jour, parmi ``OBJETS``."""

        super().__init__(parent)
        self.objet = objet if objet in OBJETS else None
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self.balancement = Balancement(self)

        # L'objet est moins vif que la clef, et part de l'autre côté.
        self.balancement_fete = Balancement(self, amplitude=-11, periode=780)
        self._touche = None

    def pousser(self):
        """Donne un élan à la clef et à l'objet de fête."""

        self.balancement.pousser()
        if self.objet:
            self.balancement_fete.pousser()

    def _crochets(self) -> tuple[float, float | None, list[float]]:
        """Abscisses de la clef, de l'objet de fête, puis des crochets vides."""

        milieu, ecart = self.width() / 2 - 2, self.ESPACEMENT
        if self.width() >= self.LARGEUR_CROCHETS:
            if self.objet:
                return milieu, milieu - ecart, [milieu + ecart]
            return milieu, None, [milieu - ecart, milieu + ecart]
        if self.objet and self.width() >= self.LARGEUR_FETE:
            return milieu + ecart / 2, milieu - ecart / 2, []
        return milieu, None, []

    def mouseMoveEvent(self, event):
        """L'objet effleuré par la souris se balance."""

        x_clef, x_objet, _ = self._crochets()
        touche = None
        for x, balancement in (
            (x_clef, self.balancement),
            (x_objet, self.balancement_fete),
        ):
            # Le creux du crochet est un peu à droite de sa vis.
            if x is not None and abs(event.position().x() - x - 3) < self.PRISE:
                touche = balancement
        if touche is not None and touche is not self._touche:
            touche.pousser()
        self._touche = touche

    def leaveEvent(self, event):
        """La souris est repartie."""

        self._touche = None
        super().leaveEvent(event)

    def paintEvent(self, event):
        """Dessine les crochets, la clef et l'objet de fête."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        x_clef, x_objet, vides = self._crochets()
        vis = QPointF(x_clef, self.HAUTEUR_CROCHETS)
        dessiner_crochet(painter, vis)
        dessiner_clef(painter, vis, self.balancement.angle)
        for x in vides:
            dessiner_crochet(painter, QPointF(x, self.HAUTEUR_CROCHETS))
        if x_objet is not None:
            vis = QPointF(x_objet, self.HAUTEUR_CROCHETS)
            dessiner_crochet(painter, vis)
            dessiner_objet_pendu(
                painter,
                self.objet,
                attache=vis + QPointF(3, 5),
                angle=self.balancement_fete.angle,
                nuit=poids_moments()["nuit"],
            )
        painter.end()


# 4 -- Pages et leur barre -----------------------------------------------------


class PagesApplication(QTabWidget):
    """Pages de l'application, ouvertes par les plaques vissées au mur."""

    def __init__(self, parent=None, objet_fete: str | None = None):
        """objet_fete : objet pendu à côté de la clef, les jours de fête."""

        super().__init__(parent)
        self.couleurs = couleurs_onglet(style=1)
        self.plaques = PlaquesPages()
        self.etiquette = EtiquetteProfil()
        self.setTabBar(self.plaques)
        self.setUsesScrollButtons(False)
        self.setCornerWidget(self.etiquette, Qt.Corner.TopRightCorner)

        self.clef = ClefPendue(self, objet=objet_fete)
        self.currentChanged.connect(self.clef.pousser)
        self.plaques.installEventFilter(self)
        self.etiquette.installEventFilter(self)

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.plaques.set_couleurs(couleurs)
        self.etiquette.set_couleurs(couleurs)
        self.update()

    def _accorder(self):
        """Donne aux plaques la place laissée par l'étiquette."""

        self.plaques.set_place(
            self.width() - RETRAIT - MARGE - self.etiquette.sizeHint().width()
        )

    def _placer_clef(self):
        """Met la clef au milieu de la place libre, s'il en reste assez."""

        gauche = self.plaques.geometry().right() + 1
        largeur = self.etiquette.x() - gauche
        self.clef.setGeometry(gauche, 0, max(0, largeur), HAUTEUR_MUR)
        self.clef.setVisible(largeur >= self.clef.LARGEUR_CLEF)

    def eventFilter(self, objet, event) -> bool:
        """La place de la clef change avec les plaques et l'étiquette."""

        if event.type() in (QEvent.Type.Move, QEvent.Type.Resize):
            self._placer_clef()
        return super().eventFilter(objet, event)

    def resizeEvent(self, event):
        """La place des plaques dépend de la largeur de la fenêtre."""

        self._accorder()
        super().resizeEvent(event)

    def event(self, event) -> bool:
        """Un nom de profil plus long laisse moins de place aux plaques."""

        if event.type() == QEvent.Type.LayoutRequest:
            self._accorder()
        return super().event(event)

    def paintEvent(self, event):
        """Dessine le mur derrière les plaques, la clef et l'étiquette."""

        zone = QRectF(RETRAIT, 1, self.width() - 2 * RETRAIT, HAUTEUR_MUR - 2)
        mur = QPainterPath()
        mur.addRoundedRect(zone.adjusted(0.5, 0.5, -0.5, -0.5), RAYON_MUR, RAYON_MUR)

        couleur = couleur_mur(self.couleurs)
        sombre = self.couleurs["sombre"]
        relief = QLinearGradient(zone.topLeft(), zone.bottomLeft())
        relief.setColorAt(0, melanger(couleur, "#FFFFFF", 0.08 if sombre else 0.35))
        relief.setColorAt(0.12, couleur)
        relief.setColorAt(0.88, couleur)
        relief.setColorAt(1, melanger(couleur, NUIT, 0.28 if sombre else 0.1))

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        for decalage, alpha in ((1.0, 22), (2.2, 14)):
            painter.fillPath(mur.translated(0, decalage), QColor(20, 26, 60, alpha))
        painter.fillPath(mur, relief)
        painter.setPen(QPen(melanger(couleur, NUIT, 0.45 if sombre else 0.26), 1))
        painter.drawPath(mur)
        painter.end()
