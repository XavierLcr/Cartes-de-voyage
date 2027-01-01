################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2.9 – Arbre d'affichage des voyages, sous forme de billets            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from datetime import datetime
from zlib import crc32

from PyQt6.QtCore import QEvent, QPointF, QRectF, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QFontMetricsF, QPainter, QPen
from PyQt6.QtWidgets import QToolTip

from _0_Utilitaires._0_02_couleurs import melanger
from _0_Utilitaires._0_07_voyages import (
    est_a_venir,
    lire_commentaire,
    lire_note,
    trier_noms,
)
from _0_Utilitaires._0_19_lieux_de_vie import est_lieu_de_vie
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_08_arbre_cartes import (
    ROLE_IDENTIFIANT,
    SEPARATEUR,
    ArbreCartes,
    lieux_par_pays,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import (
    contour_billet,
    couleurs_billet,
    dessiner_billet,
    dessiner_cachet,
    dessiner_chevron,
    dessiner_drapeau,
    dessiner_place_cachet,
    ecrire,
    pencher_talon,
    police,
    teinter_a_venir,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_07_souvenir import (
    dessiner_etoiles,
    largeur_etoiles,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_35_crayon import (
    _dessiner_icone_crayon,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_36_maison import silhouette_maison


# 1 -- Fonctions utiles --------------------------------------------------------


def formater_dates(voyage: dict, aujourdhui: str) -> str:
    """
    Écrit les dates d'un voyage au format jour/mois/année.

    aujourdhui : texte qui remplace la date de fin d'un voyage en cours.
    """

    dates = [
        datetime.strptime(str(voyage[clef]), "%Y-%m-%d").strftime("%d/%m/%Y")
        for clef in ("date_debut", "date_fin")
        if voyage.get(clef)
    ]
    if voyage.get("date_debut") and not voyage.get("date_fin"):
        commence = str(voyage["date_debut"]) <= datetime.now().strftime("%Y-%m-%d")
        dates.append(aujourdhui if commence else "…")

    return "  →  ".join(dict.fromkeys(dates))


# 2 -- Arbre des voyages -------------------------------------------------------


class ArbreVoyages(ArbreCartes):
    """Affiche chaque voyage comme un billet, que l'on déplie pour ses lieux.

    Le talon d'un voyage effectué est à moitié détaché, et son cachet est posé. Un
    voyage à venir a un billet intact, un peu teinté, qui attend son cachet.

    L'identifiant de chaque voyage est stocké dans ``ROLE_IDENTIFIANT`` afin de
    permettre son édition par un double-clic, ou par le crayon de son billet.
    """

    # Émis avec l'identifiant du voyage lors d'un double-clic
    voyage_double_clique = pyqtSignal(str)

    # Émis avec l'identifiant du voyage lors d'un clic sur son crayon
    crayon_clique = pyqtSignal(str)

    # Émis lors d'un clic sur le billet vierge, affiché sans aucun voyage
    ajout_clique = pyqtSignal()

    HAUTEUR_CARTE = 60
    LARGEUR_TALON = 56
    LARGEUR_OUTILS = 30
    TAILLE_CRAYON = 15
    TAILLE_MAISON = 18
    TAILLE_ETOILE = 11.5

    # Drapeaux affichés au plus sur le talon
    DRAPEAUX_MAX = 3

    def __init__(self, constantes, fonction_traduire, parent=None):
        super().__init__(constantes, fonction_traduire, parent)

        self.crayon_survole = False

    # 2.1 -- Remplissage -------------------------------------------------------

    def peupler(self, voyages: dict, ordre_clefs: list):
        """Reconstruit l'arbre à partir de `voyages`, dans l'ordre donné."""

        self.remplir(
            [
                (clef, *self._preparer_voyage(clef, voyages.get(clef) or {}))
                for clef in ordre_clefs
            ]
        )

    def _preparer_voyage(self, clef: str, voyage: dict):
        """Prépare le contenu du billet d'un voyage, et ses détails."""

        lieux = sorted(
            lieux_par_pays(voyage), key=lambda x: trier_noms(self.nom_pays(x[0]))
        )
        pays = list(dict.fromkeys(x[0] for x in lieux))
        tous_les_lieux = [lieu for _, _, liste in lieux for lieu in liste]
        nom = voyage.get("nom") or clef
        a_venir = est_a_venir(voyage)

        # Sous le nom : les dates, sinon les lieux
        contenu = {
            "voyage": clef,
            "titre": nom,
            "sous_titre": formater_dates(
                voyage, self.fonction_traduire("dates_aujourdhui")
            )
            or SEPARATEUR.join(tous_les_lieux)
            or SEPARATEUR.join(self.nom_pays(x) for x in pays),
            "pays": pays,
            "continent": self.continent(pays[0] if pays else None),
            # Chaque cachet a sa propre inclinaison, toujours la même
            "angle": crc32(str(clef).encode()) % 41 - 20,
            "lieu_de_vie": est_lieu_de_vie(voyage),
            "a_venir": a_venir,
            "delai": self.delai(voyage) if a_venir else "",
            "note": lire_note(voyage),
        }

        details = [
            {
                "titre": self.nom_pays(pays_i),
                "pays": pays_i,
                "precision": self.nom_granularite(granularite) if liste else "",
                "texte": SEPARATEUR.join(sorted(liste, key=trier_noms)),
            }
            for pays_i, granularite, liste in lieux
        ]

        if voyage.get("compagnons"):
            details.insert(
                0,
                {
                    "titre": self.fonction_traduire("voyage_compagnons"),
                    "compagnons": True,
                    "texte": SEPARATEUR.join(
                        sorted(voyage["compagnons"], key=trier_noms)
                    ),
                },
            )

        commentaire = lire_commentaire(voyage)
        if commentaire:
            details.insert(
                0,
                {
                    "titre": self.fonction_traduire("voyage_commentaire"),
                    "commentaire": True,
                    "texte": commentaire,
                },
            )

        return contenu, details

    # 2.2 -- Dessin d'un billet ------------------------------------------------

    def dessiner_carte(self, painter, zone, contenu, survol, ouvert):
        """Dessine le billet d'un voyage."""

        # Un lieu de vie, tout en couleur, sépare les voyages de deux périodes.
        lieu_de_vie = contenu["lieu_de_vie"]
        couleurs = couleurs_billet(
            self.couleurs, contenu["voyage"], contenu["continent"], plein=lieu_de_vie
        )

        # Un voyage à venir se voit à son papier teinté, et à son talon intact.
        a_venir = contenu["a_venir"]
        if a_venir and not lieu_de_vie:
            couleurs = teinter_a_venir(couleurs)

        billet = zone.adjusted(5, 3, -4, -5)
        detache = not (a_venir or lieu_de_vie)
        dessiner_billet(
            painter, billet, self.LARGEUR_TALON, couleurs, survol, detache=detache
        )

        # -- Talon : les drapeaux, en éventail s'il y en a plusieurs -----------
        pays = contenu["pays"][: self.DRAPEAUX_MAX]
        ecart = 7.0
        largeur = 34 - ecart * (len(pays) - 1) * 0.6
        painter.save()
        if detache:
            pencher_talon(painter, billet, self.LARGEUR_TALON)
        for i, pays_i in reversed(list(enumerate(pays))):
            decalage = (i - (len(pays) - 1) / 2) * ecart
            dessiner_drapeau(
                painter,
                QRectF(0, 0, largeur, 24).translated(
                    billet.left() + (self.LARGEUR_TALON - largeur) / 2 + decalage,
                    billet.center().y() - 12 + decalage * 0.8,
                ),
                self.drapeau(pays_i),
            )
        painter.restore()

        # -- Cachet, en partie sous le texte, ou sa place encore vide ----------
        outils = billet.right() - self.LARGEUR_OUTILS
        rayon = 17
        centre = QPointF(outils - rayon - 2, billet.center().y())
        if a_venir:
            dessiner_place_cachet(
                painter, centre, rayon, couleurs["cachet"], maison=lieu_de_vie
            )
        else:
            dessiner_cachet(
                painter,
                centre,
                rayon,
                contenu["angle"],
                couleurs["cachet"],
                maison=lieu_de_vie,
                alpha=190 if lieu_de_vie else 125,
            )

        # -- Nom, puis dates ou lieux ------------------------------------------
        texte = QRectF(
            billet.left() + self.LARGEUR_TALON + 11,
            billet.top() + 6,
            outils - 2 * rayon - 24 - billet.left() - self.LARGEUR_TALON - 11,
            21,
        )
        titre = QRectF(texte)
        if lieu_de_vie:
            rayon = self.TAILLE_MAISON / 2
            titre.setLeft(texte.left() + self.TAILLE_MAISON + 6)
            painter.fillPath(
                silhouette_maison(rayon).translated(
                    texte.left() + rayon, texte.center().y() + 1
                ),
                couleurs["texte"],
            )
        ecrire(
            painter,
            titre,
            contenu["titre"],
            police(self.font(), 14.5, QFont.Weight.Bold),
            couleurs["texte"],
        )
        ligne = texte.translated(0, 20)
        if contenu["note"]:
            largeur = largeur_etoiles(self.TAILLE_ETOILE)
            dessiner_etoiles(
                painter,
                QPointF(ligne.right() - largeur, ligne.center().y()),
                self.TAILLE_ETOILE,
                contenu["note"],
                couleurs["etoiles"],
                melanger(couleurs["papier"], couleurs["texte"], 0.16),
            )
            ligne.setRight(ligne.right() - largeur - 10)
        if a_venir:
            grasse = police(self.font(), 11.5, QFont.Weight.Bold)
            ecrire(painter, ligne, contenu["delai"], grasse, couleurs["texte"])
            ligne.setLeft(
                ligne.left()
                + QFontMetricsF(grasse).horizontalAdvance(contenu["delai"])
                + 9
            )
        ecrire(
            painter,
            ligne,
            contenu["sous_titre"],
            police(self.font(), 11.5),
            couleurs["texte_doux"],
        )

        # -- Crayon au survol, et flèche d'ouverture ---------------------------
        x = billet.right() - self.LARGEUR_OUTILS / 2 + 1
        dessiner_chevron(
            painter,
            QPointF(x, billet.bottom() - 14 if survol else billet.center().y()),
            ouvert,
            couleurs["texte_doux"],
        )
        if survol:
            _dessiner_icone_crayon(
                painter,
                QPointF(x, billet.top() + 15),
                self.TAILLE_CRAYON * (1.25 if self.crayon_survole else 1.0),
            )

    # 2.3 -- Billet vierge -----------------------------------------------------

    def _zone_billet_vierge(self) -> QRectF:
        """Donne la place du billet proposé lorsqu'il n'y a aucun voyage."""

        largeur = min(300, self.viewport().width() - 20)
        zone = QRectF(0, 0, largeur, self.HAUTEUR_CARTE)
        zone.moveCenter(
            QPointF(self.viewport().width() / 2, self.viewport().height() * 0.4)
        )
        return zone

    def paintEvent(self, event):
        """Dessine les billets, ou un billet vierge à remplir s'il n'y en a pas."""

        super().paintEvent(event)
        if self.topLevelItemCount():
            return

        painter = QPainter(self.viewport())
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        zone = self._zone_billet_vierge()
        accent = self.couleurs["accent"]

        painter.setBrush(self.couleurs["fond"])
        painter.setPen(QPen(accent, 1.4, Qt.PenStyle.DashLine))
        painter.drawPath(contour_billet(zone, zone.left() + self.LARGEUR_TALON))

        # Signe plus sur le talon
        centre = QPointF(zone.left() + self.LARGEUR_TALON / 2, zone.center().y())
        painter.setPen(
            QPen(accent, 2.6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
        )
        painter.drawLine(centre - QPointF(8, 0), centre + QPointF(8, 0))
        painter.drawLine(centre - QPointF(0, 8), centre + QPointF(0, 8))

        ecrire(
            painter,
            zone.adjusted(self.LARGEUR_TALON + 14, 0, -10, 0),
            self.fonction_traduire("bouton_ajouter_voyage"),
            police(self.font(), 14.5, QFont.Weight.Bold),
            self.couleurs["texte"],
        )
        painter.end()

    # 2.4 -- Souris ------------------------------------------------------------

    def zone_crayon(self, rectangle) -> QRectF:
        """Donne la zone du crayon, en haut à droite du billet."""

        return QRectF(
            self.viewport().width() - self.LARGEUR_OUTILS - 4,
            rectangle.top(),
            self.LARGEUR_OUTILS + 4,
            rectangle.height() * 0.55,
        )

    def survoler(self, position=None):
        """Retient le billet, le crayon ou le billet vierge sous la souris."""

        super().survoler(position)

        if position is not None and not self.topLevelItemCount():
            self.viewport().setCursor(
                Qt.CursorShape.PointingHandCursor
                if self._zone_billet_vierge().contains(position.toPointF())
                else Qt.CursorShape.ArrowCursor
            )

        crayon = self.carte_survolee is not None and self.zone_crayon(
            self.visualItemRect(self.itemAt(position))
        ).contains(position.toPointF())

        if crayon != self.crayon_survole:
            self.crayon_survole = crayon
            self.viewport().update()

    def cliquer(self, item, position):
        """Ouvre la modification depuis le crayon, sinon déplie le billet."""

        if self.crayon_survole:
            # Une fois le clic terminé : l'arbre est reconstruit après l'édition.
            voyage = item.data(0, ROLE_IDENTIFIANT)
            QTimer.singleShot(0, lambda: self.crayon_clique.emit(voyage))
        else:
            super().cliquer(item, position)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)

        if (
            not self.topLevelItemCount()
            and event.button() == Qt.MouseButton.LeftButton
            and self._zone_billet_vierge().contains(event.position())
        ):
            QTimer.singleShot(0, self.ajout_clique.emit)

    def mouseDoubleClickEvent(self, event):
        """Ouvre la modification du billet double-cliqué.

        Qt ignore les doubles-clics pendant l'animation de dépliage, que le premier
        clic vient de lancer : le signal ``itemDoubleClicked`` ne suffit donc pas.
        """

        position = event.position().toPoint()
        self.survoler(position)

        # Le crayon a déjà été traité au premier clic.
        if (
            event.button() != Qt.MouseButton.LeftButton
            or self.carte_survolee is None
            or self.crayon_survole
        ):
            return

        # Le premier clic a déplié ou replié le billet : il reprend son état.
        super().cliquer(self.itemAt(position), position)

        voyage = self.carte_survolee
        QTimer.singleShot(0, lambda: self.voyage_double_clique.emit(voyage))

    def viewportEvent(self, event):
        """Affiche l'infobulle du crayon."""

        if event.type() == QEvent.Type.ToolTip and self.crayon_survole:
            QToolTip.showText(
                event.globalPos(),
                self.fonction_traduire("bouton_modifier_voyage"),
                self.viewport(),
            )
            return True

        return super().viewportEvent(event)
