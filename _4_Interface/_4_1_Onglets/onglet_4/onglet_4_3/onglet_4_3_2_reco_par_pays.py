################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_3                                #
# Onglet 4.3.2 – Suggestions de nouvelles destinations – Reco par pays         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt, QVariantAnimation
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import QSizePolicy, QWidget

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    ajuster_texte,
    degrade_vertical,
    dessiner_affiche,
    dessiner_ombre,
    dessiner_rivet,
    image_icone_pays,
    police_technique,
    police_titre,
)


# 1 -- Classe de recommandations par pays --------------------------------------


class CarteRecommandationPays(QWidget):
    """
    Petit tableau mécanique de gare regroupant les recommandations d'un pays.

    Une affiche de voyage illustre le pays à gauche. À droite, son nom figure
    dans un bandeau et chaque région apparaît sur un volet mécanique, avec un
    numéro de voie et un statut. Les volets basculent l'un après l'autre
    lorsque le tableau devient visible pour la première fois.
    """

    # Dimensions, en pixels
    MARGE = 5
    EPAISSEUR_CADRE = 4
    ESPACE_INTERIEUR = 5
    HAUTEUR_ENTETE = 36
    HAUTEUR_LIGNE = 30
    ESPACEMENT_LIGNE = 3
    COTE_AFFICHE_MAX = 104

    # Bascule des volets, en millisecondes
    DUREE_BASCULE = 380
    DECALAGE_BASCULE = 130

    N_VOIES = 12
    STATUTS = ("onglet_4_3_decouvrir", "onglet_4_3_explorer")

    def __init__(
        self,
        fonction_traduction,
        pays_nom: str,
        emoji: str,
        regions: list[str],
        parent=None,
        fonction_dessin_icone=None,
        animer: bool = True,
    ):
        """Crée la carte d'un pays et ses dimensions selon son nombre de régions."""
        super().__init__(parent)

        self.pays_nom = pays_nom
        self.emoji = emoji
        self.regions = regions
        self.fonction_traduction = fonction_traduction
        self.fonction_dessin_icone = fonction_dessin_icone

        self.voies, self.statuts = self._attribuer_voies_et_statuts(regions)

        # Partie immobile du tableau (cadre, affiche, bandeau)
        self._fond: QPixmap | None = None
        self._clef_fond = None

        # Hauteur fixe : elle ne dépend que du nombre de régions.
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(
            2 * (self.MARGE + self.EPAISSEUR_CADRE + self.ESPACE_INTERIEUR)
            + self.HAUTEUR_ENTETE
            + max(1, len(regions)) * (self.HAUTEUR_LIGNE + self.ESPACEMENT_LIGNE)
        )

        # Bascule des volets, déclenchée par le premier affichage
        duree = self.DUREE_BASCULE + self.DECALAGE_BASCULE * len(regions)
        self._temps = 0 if animer else duree
        self._animation = QVariantAnimation(self)
        self._animation.setStartValue(0)
        self._animation.setEndValue(duree)
        self._animation.setDuration(duree)
        self._animation.valueChanged.connect(self._avancer_bascule)
        self._a_animer = animer

    @classmethod
    def _attribuer_voies_et_statuts(cls, regions: list[str]):
        """Attribue à chaque région une voie et un statut décoratifs.

        Le tirage dépend uniquement du nom des régions : une même suggestion
        garde sa voie d'un affichage à l'autre. Les voies d'un même tableau
        sont toutes différentes, dans la limite des voies disponibles.
        """
        voies, statuts = [], []
        for region in regions:
            alea = random.Random(region)
            libres = [v for v in range(1, cls.N_VOIES + 1) if v not in voies]
            voies.append(alea.choice(libres or range(1, cls.N_VOIES + 1)))
            statuts.append(alea.choice(cls.STATUTS))
        return voies, statuts

    # --------------------------------------------------------------------------
    # Animation
    # --------------------------------------------------------------------------

    def _avancer_bascule(self, temps: int):
        """Mémorise l'avancement de la bascule et redessine les volets."""
        self._temps = temps
        self.update()

    def _avancement_ligne(self, numero: int) -> float:
        """Avancement entre 0 et 1 de la bascule d'une ligne."""
        ecoule = self._temps - numero * self.DECALAGE_BASCULE
        return max(0.0, min(1.0, ecoule / self.DUREE_BASCULE))

    # --------------------------------------------------------------------------
    # Géométrie
    # --------------------------------------------------------------------------

    def _rect_cadre(self) -> QRectF:
        """Contour extérieur du tableau, sans son ombre."""
        m = self.MARGE
        return QRectF(m, m - 1, self.width() - 2 * m, self.height() - 2 * m)

    def _rects_contenu(self) -> tuple[QRectF, QRectF]:
        """Sépare l'intérieur du cadre entre l'affiche et le tableau."""

        retrait = self.EPAISSEUR_CADRE + self.ESPACE_INTERIEUR
        interieur = self._rect_cadre().adjusted(retrait, retrait, -retrait, -retrait)

        # Colonne de même largeur pour tous les pays : les tableaux empilés
        # restent alignés, quel que soit leur nombre de lignes.
        colonne = max(62.0, min(self.COTE_AFFICHE_MAX, interieur.width() * 0.16))
        cote = min(colonne, interieur.height() - self.ESPACEMENT_LIGNE)

        affiche = QRectF(0, 0, cote, cote)
        affiche.moveCenter(
            QPointF(interieur.left() + colonne / 2, interieur.center().y() - 1)
        )
        tableau = interieur.adjusted(colonne + 8, 0, 0, 0)
        return affiche, tableau

    def _colonnes(self, rect: QRectF) -> dict[str, QRectF]:
        """Découpe une ligne en colonnes, à l'identique pour le bandeau."""

        numero = min(38.0, rect.width() * 0.08)
        voie = min(58.0, rect.width() * 0.12)
        statut = min(118.0, rect.width() * 0.25)

        def colonne(gauche: float, largeur: float) -> QRectF:
            return QRectF(gauche, rect.top(), largeur, rect.height())

        return {
            "numero": colonne(rect.left(), numero),
            "region": colonne(
                rect.left() + numero + 10, rect.width() - numero - voie - statut - 18
            ),
            "voie": colonne(rect.right() - statut - voie, voie),
            "statut": colonne(rect.right() - statut, statut),
        }

    # --------------------------------------------------------------------------
    # Dessin principal
    # --------------------------------------------------------------------------

    def paintEvent(self, event):
        """Dessine la partie immobile, puis les volets des destinations."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        echelle = self.devicePixelRatioF()
        if self._clef_fond != (self.width(), echelle):
            self._fond = self._creer_fond(echelle)
            self._clef_fond = (self.width(), echelle)

        painter.drawPixmap(QPointF(0, 0), self._fond)

        _, tableau = self._rects_contenu()
        y = tableau.top() + self.HAUTEUR_ENTETE + self.ESPACEMENT_LIGNE

        for i in range(len(self.regions)):
            self._dessiner_volet(
                painter,
                QRectF(tableau.left(), y, tableau.width(), self.HAUTEUR_LIGNE),
                numero=i,
                avancement=self._avancement_ligne(i),
            )
            y += self.HAUTEUR_LIGNE + self.ESPACEMENT_LIGNE

        if self._a_animer:
            self._a_animer = False
            self._animation.start()

    def _creer_fond(self, echelle: float) -> QPixmap:
        """Dessine une fois pour toutes le cadre, l'affiche et le bandeau."""

        fond = QPixmap(
            math.ceil(self.width() * echelle), math.ceil(self.height() * echelle)
        )
        fond.setDevicePixelRatio(echelle)
        fond.fill(Qt.GlobalColor.transparent)

        painter = QPainter(fond)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
        )

        # Cadre métallique
        cadre = self._rect_cadre()
        dessiner_ombre(painter, cadre, rayon=5, diffusion=4, decalage=2, alpha=95)

        painter.setPen(QPen(QColor("#1D1E1F"), 0.9))
        painter.setBrush(
            degrade_vertical(
                cadre, (0.0, "#6B6F71"), (0.35, "#3E4243"), (1.0, "#252728")
            )
        )
        painter.drawRoundedRect(cadre, 5, 5)

        # Surface intérieure
        e = self.EPAISSEUR_CADRE
        painter.setPen(QPen(QColor("#0C0D0D"), 0.8))
        painter.setBrush(QColor("#121414"))
        painter.drawRoundedRect(cadre.adjusted(e, e, -e, -e), 3, 3)

        # Affiche du pays
        affiche, tableau = self._rects_contenu()
        image = None
        if self.fonction_dessin_icone is not None:
            image = image_icone_pays(
                self.fonction_dessin_icone, round(affiche.width()), echelle, sepia=True
            )
        dessiner_affiche(painter, affiche, image=image, emoji=self.emoji)

        # Bandeau du pays
        self._dessiner_entete(
            painter,
            QRectF(tableau.left(), tableau.top(), tableau.width(), self.HAUTEUR_ENTETE),
        )

        # Rivets
        for x in (cadre.left() + 5, cadre.right() - 5):
            for y in (cadre.top() + 5, cadre.bottom() - 5):
                dessiner_rivet(painter, QPointF(x, y), 1.9)

        painter.end()
        return fond

    # --------------------------------------------------------------------------
    # Bandeau du pays
    # --------------------------------------------------------------------------

    def _dessiner_entete(self, painter: QPainter, rect: QRectF):
        """Dessine le bandeau du pays et les titres des colonnes."""

        painter.setBrush(degrade_vertical(rect, (0.0, "#34433F"), (1.0, "#1F2B29")))
        painter.setPen(QPen(QColor("#4F5F5A"), 0.7))
        painter.drawRoundedRect(rect, 2, 2)

        # Reflet supérieur et filet en laiton
        painter.setPen(QPen(QColor(255, 255, 255, 22), 0.7))
        painter.drawLine(
            QPointF(rect.left() + 4, rect.top() + 1),
            QPointF(rect.right() - 4, rect.top() + 1),
        )
        painter.setPen(QPen(QColor("#A47D3B"), 1.1))
        painter.drawLine(
            QPointF(rect.left() + 1, rect.bottom() - 0.6),
            QPointF(rect.right() - 1, rect.bottom() - 0.6),
        )

        colonnes = self._colonnes(rect)

        # Pays
        zone_pays = QRectF(rect)
        zone_pays.setLeft(rect.left() + 12)
        zone_pays.setRight(colonnes["voie"].left() - 8)

        texte = ajuster_texte(
            painter,
            texte=self.pays_nom,
            famille=police_titre(),
            largeur=zone_pays.width(),
            taille_max=15,
            taille_min=9,
        )
        painter.setPen(QColor("#F0E8D2"))
        painter.drawText(
            zone_pays, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, texte
        )

        # Titres de colonnes
        for clef in ("voie", "statut"):
            texte = ajuster_texte(
                painter,
                texte=self.fonction_traduction(f"onglet_4_3_{clef}").upper(),
                famille=police_technique(),
                largeur=colonnes[clef].width() - 4,
                taille_max=7,
                taille_min=5,
                espacement=0.08,
            )
            painter.setPen(QColor("#B5B2A4"))
            painter.drawText(colonnes[clef], Qt.AlignmentFlag.AlignCenter, texte)

    # --------------------------------------------------------------------------
    # Volets mécaniques
    # --------------------------------------------------------------------------

    def _dessiner_volet(
        self, painter: QPainter, rect: QRectF, numero: int, avancement: float
    ):
        """Dessine un volet, éventuellement en train de basculer.

        Comme sur un vrai tableau à palettes, la moitié supérieure vierge tombe
        et découvre le haut du texte, puis se rabat en montrant le bas.
        """

        if avancement >= 1:
            self._dessiner_palette(painter, rect)
            self._dessiner_destination(painter, rect, numero)
            self._dessiner_charniere(painter, rect)
            return

        y_centre = rect.center().y()
        haut = QRectF(rect.left(), rect.top(), rect.width(), rect.height() / 2)
        bas = haut.translated(0, haut.height())

        # Palette vierge, puis moitié haute du texte dès le début de la chute
        self._dessiner_palette(painter, rect)
        if avancement > 0:
            painter.save()
            painter.setClipRect(haut)
            self._dessiner_destination(painter, rect, numero)
            painter.restore()

        # Palette en mouvement, écrasée vers la charnière centrale
        chute = avancement < 0.5
        ouverture = abs(math.cos(avancement * math.pi))

        painter.save()
        painter.translate(0, y_centre)
        painter.scale(1, max(0.001, ouverture))
        painter.translate(0, -y_centre)
        painter.setClipRect(haut if chute else bas)

        self._dessiner_palette(painter, rect)
        if not chute:
            self._dessiner_destination(painter, rect, numero)

        # Elle s'assombrit à mesure qu'elle se présente par la tranche.
        painter.fillRect(rect, QColor(0, 0, 0, round(120 * (1 - ouverture))))
        painter.restore()

        self._dessiner_charniere(painter, rect)

    @staticmethod
    def _dessiner_palette(painter: QPainter, rect: QRectF):
        """Dessine le fond noir mat d'un volet."""
        painter.setBrush(
            degrade_vertical(
                rect,
                (0.00, "#272929"),
                (0.48, "#191A1A"),
                (0.52, "#101111"),
                (1.00, "#1D1E1E"),
            )
        )
        painter.setPen(QPen(QColor("#353838"), 0.6))
        painter.drawRoundedRect(rect, 1.5, 1.5)

        # Fente centrale, sous le texte
        y = rect.center().y()
        painter.setPen(QPen(QColor("#050505"), 1.0))
        painter.drawLine(QPointF(rect.left() + 1, y), QPointF(rect.right() - 1, y))

    @staticmethod
    def _dessiner_charniere(painter: QPainter, rect: QRectF):
        """Dessine la coupure du texte entre les deux palettes."""

        y = rect.center().y()

        # Trait fin et translucide, pour ne pas gêner la lecture
        painter.setPen(QPen(QColor(5, 5, 5, 105), 0.8))
        painter.drawLine(QPointF(rect.left() + 1, y), QPointF(rect.right() - 1, y))

    # --------------------------------------------------------------------------
    # Destination
    # --------------------------------------------------------------------------

    def _dessiner_destination(self, painter: QPainter, rect: QRectF, numero: int):
        """Écrit une région avec son numéro, sa voie et son statut."""

        colonnes = self._colonnes(rect)
        centre = Qt.AlignmentFlag.AlignCenter

        # Séparations verticales
        painter.setPen(QPen(QColor(85, 86, 85, 110), 0.6))
        for x in (
            colonnes["numero"].right(),
            colonnes["voie"].left(),
            colonnes["statut"].left(),
        ):
            painter.drawLine(QPointF(x, rect.top() + 4), QPointF(x, rect.bottom() - 4))

        # Numéro
        painter.setFont(QFont(police_technique(), 8, QFont.Weight.DemiBold))
        painter.setPen(QColor("#96937F"))
        painter.drawText(colonnes["numero"], centre, f"{numero + 1:02d}")

        # Région
        texte = ajuster_texte(
            painter,
            texte=self.regions[numero].upper(),
            famille=police_technique(),
            largeur=colonnes["region"].width(),
            taille_max=10,
            taille_min=6,
            espacement=0.05,
        )
        painter.setPen(QColor("#F1EDDF"))
        painter.drawText(
            colonnes["region"],
            Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
            texte,
        )

        # Voie : petite plaque de quai émaillée bleue
        plaque = QRectF(0, 0, 25, 19)
        plaque.moveCenter(colonnes["voie"].center())
        painter.setPen(QPen(QColor("#D9D3BF"), 0.9))
        painter.setBrush(degrade_vertical(plaque, (0.0, "#33607F"), (1.0, "#1F4259")))
        painter.drawRoundedRect(plaque, 2.5, 2.5)
        painter.setFont(QFont(police_technique(), 8, QFont.Weight.Bold))
        painter.setPen(QColor("#F6F1E2"))
        painter.drawText(plaque, centre, str(self.voies[numero]))

        # Statut : voyant suivi de son libellé
        clef = self.statuts[numero]
        couleur = QColor("#E3B04A" if clef == self.STATUTS[0] else "#86BF8E")
        zone = colonnes["statut"].adjusted(9, 0, -7, 0)

        painter.setPen(Qt.PenStyle.NoPen)
        voyant = QPointF(zone.left() + 3, zone.center().y())
        for rayon, alpha in ((5.0, 40), (3.8, 70), (2.4, 255)):
            halo = QColor(couleur)
            halo.setAlpha(alpha)
            painter.setBrush(halo)
            painter.drawEllipse(voyant, rayon, rayon)

        zone.setLeft(zone.left() + 11)
        texte = ajuster_texte(
            painter,
            texte=self.fonction_traduction(clef).upper(),
            famille=police_technique(),
            largeur=zone.width(),
            taille_max=7,
            taille_min=5,
        )
        painter.setPen(couleur)
        painter.drawText(
            zone, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, texte
        )
