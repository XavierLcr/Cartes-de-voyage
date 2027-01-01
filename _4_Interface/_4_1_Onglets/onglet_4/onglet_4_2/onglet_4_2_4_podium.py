################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2                                #
# Onglet 4.2.4 – Podium et galerie des pays entièrement visités                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from math import cos, radians
from random import Random

from PyQt6.QtCore import (
    Qt,
    QAbstractAnimation,
    QEasingCurve,
    QPointF,
    QRectF,
    QSize,
    QTimer,
    QVariantAnimation,
)
from PyQt6.QtGui import (
    QColor,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
)
from PyQt6.QtWidgets import QApplication, QDialog, QSizePolicy, QVBoxLayout, QWidget

from _0_Utilitaires._0_02_couleurs import degrade
from _0_Utilitaires._0_03_fonctions_pyqt6 import ajuster_fenetre_a_ecran
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_3_dessin_pays import (
    HAUTEUR_TABLEAU,
    LARGEUR_TABLEAU,
    TableauPays,
    dessiner_medaille,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_5_decor import (
    CENTRE_X,
    HAUTEUR,
    IVOIRE_HAUT,
    LARGEUR,
    LISSAGE,
    OR,
    OR_SOMBRE,
    Y_SOL,
    boiserie,
    degrade_or,
    dessiner_cordon,
    dessiner_mur,
    dessiner_oranger,
    dessiner_soleil,
    ecrire,
    SalleHonneur,
)

BASE_Y = 318  # pied des socles, sur le parquet
COLONNE = {2: -1, 1: 0, 3: 1}  # de part et d'autre du premier
HAUTEURS = {1: 138, 2: 114, 3: 92}
MARBRES = {  # (clair, ombré, veines)
    1: (QColor("#FFF6DC"), QColor("#DDB75E"), QColor("#A87B25")),
    2: (QColor("#FDFCFA"), QColor("#BFC3CA"), QColor("#7F8894")),
    3: (QColor("#FBE6DA"), QColor("#C78A72"), QColor("#8F5340")),
}


# 1 -- Podium ------------------------------------------------------------------


class Podium(SalleHonneur):
    """Podium recto-verso des trois pays les plus visités.

    Clic : retourne les trois colonnes, l'une après l'autre. Double-clic :
    agrandit. Les illustrations n'apparaissent qu'au verso.
    """

    DECALAGE_COLONNES = 25.0  # retard de chaque colonne, en degrés

    def __init__(self, titre="", parent=None, agrandie=False):
        super().__init__(titre=titre, parent=parent, agrandie=agrandie)

        self._donnees = []
        self._drapeaux_dict = {}
        self._tableaux = {}

        self._angle = 0.0  # 0° = recto, 180° = verso
        self._angle_cible = 0.0
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(700)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation.valueChanged.connect(self._actualiser_angle)

        # Le clic simple est différé pour le distinguer du double-clic.
        self._timer_clic = QTimer(self)
        self._timer_clic.setSingleShot(True)
        self._timer_clic.setInterval(QApplication.doubleClickInterval())
        self._timer_clic.timeout.connect(self.retourner)

    # 1.1 -- API publique ------------------------------------------------------

    def set_donnees(self, donnees, drapeaux_dict=None):
        """donnees : dictionnaires avec nom_pays et pct_superficie_pays."""

        # Ne conserver que les drapeaux des trois pays affichés.
        self._donnees = list(donnees or [])[:3]
        drapeaux_dict = drapeaux_dict or {}
        noms_pays = {str(pays.get("pays", "")) for pays in self._donnees}
        self._drapeaux_dict = {
            nom: drapeaux_dict[nom] for nom in noms_pays if nom in drapeaux_dict
        }

        self._images.clear()
        self._tableaux = {
            rang: TableauPays(
                pays,
                rang=rang,
                drapeau=self._drapeaux_dict.get(str(pays.get("pays", ""))),
            )
            for rang, pays in enumerate(self._donnees, start=1)
        }
        self.update()

    def retourner(self):
        self._angle_cible = 0.0 if self._angle_cible else 180.0
        self._animer()

    def copier_etat(self, source):
        """Reprend les données et la face d'un autre podium."""
        self.set_donnees(source._donnees, source._drapeaux_dict)
        self._angle = source._angle
        self._angle_cible = source._angle_cible
        if self._angle != self._angle_cible:
            self._animer()
        self.update()

    # 1.2 -- Animation et souris -----------------------------------------------

    def _animer(self):
        """Fait tourner le podium vers l'angle voulu."""
        # Repart de l'angle affiché : aucun saut si l'on reclique en route.
        self._animation.stop()
        self._animation.setStartValue(self._angle)
        self._animation.setEndValue(self._angle_cible)
        self._animation.start()

    def _actualiser_angle(self, valeur):
        self._angle = float(valeur)
        self.update()

    def _angle_colonne(self, rang):
        """Angle d'une colonne : de gauche à droite, elles se suivent."""
        retard = (COLONNE[rang] + 1) * self.DECALAGE_COLONNES
        course = 180.0 - 2 * self.DECALAGE_COLONNES
        return max(0.0, min(180.0, (self._angle - retard) * 180.0 / course))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._timer_clic.start()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            super().mouseDoubleClickEvent(event)
            return
        self._timer_clic.stop()
        if not self.agrandie:
            fenetre = FenetrePodium(self)
            fenetre.exec()
            fenetre.deleteLater()  # évite d'accumuler les fenêtres fermées
        event.accept()

    # 1.3 -- Peinture ----------------------------------------------------------

    def _ecart_colonnes(self):
        """Les colonnes s'écartent un peu lorsque la salle est large."""
        return max(151.0, min(185.0, self._rect_toile().width() * 0.2))

    def _dessiner_decor(self, painter, rect):
        """Faisceaux, tapis rouge et, si la place le permet, murs habillés."""

        # Panneaux moulurés et orangers de part et d'autre du podium
        debut = self._ecart_colonnes() + 92
        largeur = rect.width() / 2 - debut - 16
        if largeur >= 60:
            for s in (-1, 1):
                x = CENTRE_X + s * (debut + largeur / 2)
                panneau = QRectF(x - largeur / 2, 34, largeur, Y_SOL - 62)
                painter.setBrush(QColor(255, 255, 255, 9))
                painter.setPen(QPen(OR, 1.3))
                painter.drawPath(boiserie(panneau, 12))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.setPen(QPen(OR_SOMBRE, 0.7))
                painter.drawPath(boiserie(panneau.adjusted(5, 5, -5, -5), 10))
                dessiner_oranger(painter, x, Y_SOL + 30, min(190, 110 + largeur * 0.4))

        # Tapis rouge déroulé vers le spectateur
        tapis = QPolygonF(
            [
                QPointF(CENTRE_X - 52, Y_SOL),
                QPointF(CENTRE_X + 52, Y_SOL),
                QPointF(CENTRE_X + 82, rect.bottom()),
                QPointF(CENTRE_X - 82, rect.bottom()),
            ]
        )
        painter.setPen(QPen(OR, 2))
        painter.setBrush(
            degrade(
                QPointF(0, Y_SOL),
                QPointF(0, rect.bottom()),
                (0.0, "#5E0F1F"),
                (1.0, "#A3233C"),
            )
        )
        painter.drawPolygon(tapis)

        # Faisceaux de lumière sur chaque marche
        painter.setPen(Qt.PenStyle.NoPen)
        for s in COLONNE.values():
            x = CENTRE_X + s * self._ecart_colonnes()
            sommet = QPointF(CENTRE_X + s * 60, 12)
            painter.setBrush(
                degrade(
                    sommet,
                    QPointF(x, BASE_Y),
                    (0.0, QColor(255, 236, 190, 46)),
                    (1.0, QColor(255, 236, 190, 0)),
                )
            )
            painter.drawPolygon(
                QPolygonF([sommet, QPointF(x + 74, BASE_Y), QPointF(x - 74, BASE_Y)])
            )

    def _dessiner_contenu(self, painter):
        """
        Dessine chaque colonne : son socle, ou le tableau du pays une fois retournée.
        """

        if not self._donnees:
            return

        for rang in (2, 3, 1):
            if rang not in self._tableaux:
                continue

            x = CENTRE_X + COLONNE[rang] * self._ecart_colonnes()
            angle = self._angle_colonne(rang)

            # Chaque colonne tourne autour de son propre axe.
            painter.save()
            painter.translate(x, 0)
            painter.scale(max(0.005, abs(cos(radians(angle)))), 1)
            if angle < 90:
                self._dessiner_socle(painter, rang)
            else:
                haut = 60 if rang == 1 else 76
                image = self._image_tableau(
                    self._tableaux[rang], LARGEUR_TABLEAU, HAUTEUR_TABLEAU, True
                )
                painter.drawPixmap(
                    QRectF(
                        -LARGEUR_TABLEAU / 2, haut, LARGEUR_TABLEAU, HAUTEUR_TABLEAU
                    ),
                    image,
                    QRectF(image.rect()),
                )
            painter.restore()

    # 1.4 -- Socles ------------------------------------------------------------

    def _dessiner_socle(self, painter, rang):
        """Socle de marbre centré sur x = 0, surmonté du nom du pays."""
        tableau = self._tableaux[rang]
        haut = BASE_Y - HAUTEURS[rang]
        clair, ombre, veine = MARBRES[rang]

        # Ombre au sol
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 80))
        painter.drawEllipse(QPointF(3, BASE_Y), 70, 7)

        # Fût de marbre : lumière à gauche, ombre à droite
        fut = QRectF(-54, haut, 108, HAUTEURS[rang])
        painter.setPen(QPen(OR_SOMBRE, 0.8))
        painter.setBrush(
            degrade(
                fut.topLeft(), fut.topRight(), (0.0, clair), (0.45, clair), (1.0, ombre)
            )
        )
        painter.drawRect(fut)
        self._dessiner_veines(painter, fut, veine, rang)

        # Panneau creusé dans le marbre
        creux = fut.adjusted(9, 13, -9, -14)
        painter.setPen(QPen(OR_SOMBRE, 0.8))
        painter.setBrush(QColor(255, 255, 255, 80))
        painter.drawPath(boiserie(creux, 7))

        # Plateau vu légèrement du dessus, corniche et plinthe dorées
        painter.setPen(QPen(OR_SOMBRE, 0.7))
        painter.setBrush(clair)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(-51, haut - 9),
                    QPointF(51, haut - 9),
                    QPointF(61, haut - 2),
                    QPointF(-61, haut - 2),
                ]
            )
        )
        for bande in (
            QRectF(-61, haut - 2, 122, 8),
            QRectF(-57, haut + 6, 114, 3),
            QRectF(-57, BASE_Y - 11, 114, 3),
            QRectF(-61, BASE_Y - 8, 122, 9),
        ):
            painter.setBrush(degrade_or(bande))
            painter.drawRect(bande)

        # Médaille et part visitée, centrées dans le panneau
        rayon, taille = (13.5, 22) if rang == 3 else (17, 26)
        y = creux.center().y() - rayon - taille * 0.55
        dessiner_medaille(painter, QPointF(0, y + rayon), rayon, rang)
        ecrire(
            painter,
            QRectF(-43, y + 2 * rayon, 86, taille * 1.1),
            tableau.pourcentage_label,
            taille,
            "#3A2C14",
        )

        # Nom du pays, avec une ombre pour rester lisible sur la tenture
        nom = QRectF(-70, haut - 68, 140, 54)
        bas = Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom
        for decalage, couleur in ((1.2, QColor(0, 0, 0, 130)), (0, IVOIRE_HAUT)):
            ecrire(
                painter,
                nom.translated(0, decalage),
                tableau.nom,
                24,
                couleur,
                lignes=True,
                alignement=bas,
            )

        if rang == 1:
            dessiner_soleil(painter, QPointF(0, 85), 23)

    @staticmethod
    def _dessiner_veines(painter, rect, couleur, graine):
        """Veines fines du marbre, identiques d'un dessin à l'autre."""
        alea = Random(graine)
        painter.save()
        painter.setClipRect(rect, Qt.ClipOperation.IntersectClip)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for _ in range(7):
            teinte = QColor(couleur)
            teinte.setAlpha(alea.randint(35, 85))
            painter.setPen(QPen(teinte, alea.uniform(0.5, 1.4)))
            y = alea.uniform(rect.top(), rect.bottom())
            pente = alea.uniform(18, 55)
            chemin = QPainterPath(QPointF(rect.left(), y))
            chemin.cubicTo(
                QPointF(rect.left() + 34, y - pente * alea.uniform(-0.3, 0.9)),
                QPointF(rect.left() + 70, y - pente * alea.uniform(0.1, 1.3)),
                QPointF(rect.right(), y - pente),
            )
            painter.drawPath(chemin)
        painter.restore()


# 2 -- Galerie des pays entièrement visités ------------------------------------


class GaleriePaysTermines(SalleHonneur):
    """Galerie animée des pays entièrement visités.

    Affiche au moins trois tableaux, davantage si la salle est large. Lorsque
    des pays restent hors champ, la galerie avance d'un tableau toutes les
    12 secondes. Un clic sur un tableau l'agrandit.
    """

    NB_VISIBLES_MIN = 3
    ESPACEMENT = 8
    HAUT_TABLEAUX = 76

    INTERVALLE_DEFILEMENT = 12_000  # 12 secondes
    DUREE_TRANSITION = 600  # 0,6 seconde

    PAS = LARGEUR_TABLEAU + ESPACEMENT

    def __init__(self, titre="", parent=None):
        super().__init__(titre=titre, parent=parent)

        self._tableaux = []
        self._survol = False

        self._index_depart = 0  # premier pays affiché
        self._decalage = 0.0  # décalage horizontal pendant l'animation

        # Animation du défilement
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(self.DUREE_TRANSITION)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutCubic)
        self._animation.valueChanged.connect(self._actualiser_decalage)
        self._animation.finished.connect(self._terminer_transition)

        # Attente entre deux défilements
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(self.INTERVALLE_DEFILEMENT)
        self._timer.timeout.connect(self._demarrer_transition)

    # 2.1 -- API publique ------------------------------------------------------

    def set_donnees(self, donnees, drapeaux_dict: dict | None = None):
        """Prépare les tableaux des pays à afficher.

        donnees : liste de dictionnaires contenant notamment nom_pays et
        pct_superficie_pays.
        drapeaux_dict : dictionnaire facultatif associant un pays à son drapeau.
        """

        # Arrêt et remise à zéro d'une éventuelle animation précédente
        self._timer.stop()
        self._animation.stop()
        self._index_depart = 0
        self._decalage = 0.0
        self._images.clear()

        # Tableaux créés une seule fois, jamais pendant la peinture
        drapeaux_dict = drapeaux_dict or {}
        self._tableaux = [
            TableauPays(pays, drapeau=drapeaux_dict.get(str(pays.get("pays") or "")))
            for pays in (donnees or [])
        ]

        self._relancer()
        self.update()

    # 2.2 -- Disposition -------------------------------------------------------

    def _nb_visibles(self):
        """Nombre de tableaux que la largeur de la salle permet d'accrocher."""
        place = self._rect_toile().width() - 24 + self.ESPACEMENT
        return max(self.NB_VISIBLES_MIN, int(place // self.PAS))

    def _defilement_actif(self):
        return len(self._tableaux) > self._nb_visibles()

    def _zone_galerie(self):
        """Bande occupée par les tableaux visibles."""
        nb = min(len(self._tableaux), self._nb_visibles())
        largeur = nb * self.PAS - self.ESPACEMENT
        return QRectF(
            CENTRE_X - largeur / 2, self.HAUT_TABLEAUX, largeur, HAUTEUR_TABLEAU
        )

    def _positions_tableaux(self):
        """Renvoie les indices et abscisses actuels des tableaux visibles."""
        n = len(self._tableaux)
        gauche = self._zone_galerie().left()

        if not self._defilement_actif():
            return [(i, gauche + i * self.PAS) for i in range(n)]

        # Galerie défilante : une position supplémentaire, hors champ
        return [
            ((self._index_depart + i) % n, gauche + i * self.PAS + self._decalage)
            for i in range(self._nb_visibles() + 1)
        ]

    # 2.3 -- Animation ---------------------------------------------------------

    def _demarrer_transition(self):
        """Fait glisser les tableaux d'une position vers la gauche."""
        if self._defilement_actif():
            self._animation.stop()
            self._animation.setStartValue(0.0)
            self._animation.setEndValue(-float(self.PAS))
            self._animation.start()

    def _actualiser_decalage(self, valeur):
        self._decalage = float(valeur)
        self.update()

    def _terminer_transition(self):
        """Valide le déplacement et prépare le prochain défilement."""

        # Aucune rupture visuelle : le tableau suivant occupe déjà la place.
        self._index_depart = (self._index_depart + 1) % max(1, len(self._tableaux))
        self._decalage = 0.0
        self.update()
        self._relancer()

    # Pause : survol, onglet caché, fenêtre ouverte

    def _relancer(self):
        """Relance le défilement, si rien ne demande de l'arrêter."""

        if (
            self._defilement_actif()
            and self.isVisible()
            and not self._survol
            and QApplication.activeModalWidget() is None
            and self._animation.state() != QAbstractAnimation.State.Running
        ):
            self._timer.start()

    def enterEvent(self, event):
        self._survol = True
        self._timer.stop()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._survol = False
        self._relancer()
        super().leaveEvent(event)

    def showEvent(self, event):
        super().showEvent(event)
        self._relancer()

    def hideEvent(self, event):
        self._timer.stop()
        super().hideEvent(event)

    def resizeEvent(self, event):
        # Le nombre de tableaux visibles dépend de la largeur.
        super().resizeEvent(event)
        if self._defilement_actif():
            if not self._timer.isActive():
                self._relancer()
        else:
            self._timer.stop()

    # 2.4 -- Peinture ----------------------------------------------------------

    def _dessiner_decor(self, painter, rect):
        dessiner_cordon(painter, rect)

    def _dessiner_contenu(self, painter):
        """Dessine les tableaux de la galerie et leurs lampes."""

        if not self._tableaux:
            return

        painter.save()

        # Découpe utile uniquement pendant le défilement ; elle laisse passer
        # les lampes et les ombres, qui débordent légèrement des tableaux.
        if self._defilement_actif():
            painter.setClipRect(self._zone_galerie().adjusted(-4, -24, 4, 4))

        for index, x in self._positions_tableaux():
            self._dessiner_lampe(painter, x + LARGEUR_TABLEAU / 2)
            image = self._image_tableau(
                self._tableaux[index], LARGEUR_TABLEAU, HAUTEUR_TABLEAU, False
            )
            painter.drawPixmap(
                QRectF(x, self.HAUT_TABLEAUX, LARGEUR_TABLEAU, HAUTEUR_TABLEAU),
                image,
                QRectF(image.rect()),
            )
        painter.restore()

    def _dessiner_lampe(self, painter, x):
        """Applique de laiton qui éclaire le tableau."""
        y = self.HAUT_TABLEAUX

        rayon = 86
        centre = QPointF(x, y + rayon - 24)
        halo = QRadialGradient(centre, rayon)
        halo.setColorAt(0.0, QColor(255, 228, 160, 120))
        halo.setColorAt(0.7, QColor(255, 228, 160, 60))
        halo.setColorAt(1.0, QColor(255, 228, 160, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)
        painter.drawEllipse(centre, rayon, rayon)

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(OR_SOMBRE, 1.8))
        bras = QPainterPath(QPointF(x, y + 2))
        bras.quadTo(x + 7, y - 5, x, y - 9)
        painter.drawPath(bras)
        abat_jour = QRectF(x - 21, y - 13, 42, 6)
        painter.setPen(QPen(OR_SOMBRE, 0.6))
        painter.setBrush(degrade_or(abat_jour))
        painter.drawRoundedRect(abat_jour, 3, 3)
        painter.setPen(QPen(QColor("#FFF7D9"), 1.3))
        painter.drawLine(QPointF(x - 17, y - 6.4), QPointF(x + 17, y - 6.4))

    # 2.5 -- Souris ------------------------------------------------------------

    def mousePressEvent(self, event):
        """Ouvre le tableau situé sous la souris."""
        if event.button() != Qt.MouseButton.LeftButton:
            super().mousePressEvent(event)
            return

        position = self._position_logique(event.position())
        if self._tableaux and self._zone_galerie().contains(position):
            for index, x in self._positions_tableaux():
                if x <= position.x() <= x + LARGEUR_TABLEAU:
                    event.accept()
                    self._ouvrir_tableau(self._tableaux[index])
                    return

        super().mousePressEvent(event)

    def _ouvrir_tableau(self, tableau):
        """Ouvre un tableau en grand, et arrête le défilement pendant ce temps."""
        self._timer.stop()
        fenetre = FenetreTableauPays(tableau=tableau, parent=self)
        fenetre.exec()
        fenetre.deleteLater()
        self._survol = self.underMouse()
        self._relancer()


# 3 -- Fenêtres d'agrandissement -----------------------------------------------


## 3.1 -- Podium ---------------------------------------------------------------


class FenetrePodium(QDialog):
    """Fenêtre affichant le podium en grand format."""

    def __init__(self, podium_source):
        super().__init__(podium_source.window())
        self.setWindowTitle(podium_source.titre)

        self.podium = Podium(titre=podium_source.titre, agrandie=True)
        self.podium.copier_etat(podium_source)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.addWidget(self.podium)

        ajuster_fenetre_a_ecran(
            self, 2.2 * LARGEUR, 2.2 * HAUTEUR, parent=podium_source
        )


## 3.2 -- Tableau d'un pays ----------------------------------------------------


class ApercuTableauPays(QWidget):
    """Affiche un TableauPays agrandi, accroché au mur de la salle."""

    def __init__(self, tableau, parent=None):
        super().__init__(parent)
        self.tableau = tableau
        self.setMinimumSize(180, 255)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

    def sizeHint(self):
        return QSize(432, 612)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(LISSAGE)

        contour = QPainterPath()
        contour.addRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), 9, 9)
        painter.save()
        painter.setClipPath(contour)
        dessiner_mur(painter, QRectF(self.rect()))
        painter.restore()
        painter.setPen(QPen(OR, 2))
        painter.drawPath(contour)

        # Marge proportionnelle, pour que le tableau respire à toute taille
        marge = min(self.width(), self.height()) * 0.05
        self.tableau.dessiner_dans(
            painter,
            QRectF(self.rect()).adjusted(marge, marge, -marge, -marge),
            afficher_rang=False,
        )


class FenetreTableauPays(QDialog):
    """Fenêtre affichant une illustration de pays en grand format."""

    def __init__(self, tableau, parent=None):
        super().__init__(parent.window() if parent else None)
        self.setWindowTitle(tableau.nom)
        self.setSizeGripEnabled(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        self.apercu = ApercuTableauPays(tableau)
        layout.addWidget(self.apercu)

        ajuster_fenetre_a_ecran(self, 500, 700, parent=parent)
