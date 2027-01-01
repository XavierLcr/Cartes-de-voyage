################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2                                #
# Onglet 4.2.3 – Tableau du dessin d'un pays                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import Qt, QRectF, QPointF
from PyQt6.QtGui import QColor, QPainterPath, QPen, QPixmap, QPolygonF, QRadialGradient

from _0_Utilitaires._0_02_couleurs import degrade
from _0_Utilitaires._0_23_journal import journal
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_5_decor import (
    BLEU,
    IVOIRE_BAS,
    IVOIRE_HAUT,
    LISSAGE,
    OR,
    OR_CLAIR,
    OR_SOMBRE,
    boiserie,
    dessiner_illustration,
    dessiner_soleil,
    ecrire,
    graver,
)
from _4_Interface._4_4_Icones_pays._4_4_000_charger_icone_pays import (
    FOND_TOILE,
    charger_icone_pays,
)

# Le tableau est dessiné dans un repère fixe de 144 x 204, puis mis à
# l'échelle pour tenir dans le rectangle demandé, sans jamais se déformer.
LARGEUR_TABLEAU, HAUTEUR_TABLEAU = 144.0, 204.0

CHIFFRES = {1: "I", 2: "II", 3: "III"}
METAUX = {  # Cadre et médaille : (clair, moyen, foncé).
    1: (QColor("#FFF0BE"), QColor("#DDB24E"), QColor("#8C6A24")),
    2: (QColor("#FBFCFD"), QColor("#B4BEC6"), QColor("#66727B")),
    3: (QColor("#FBDCC6"), QColor("#C98560"), QColor("#7E452A")),
}

# Géométrie : cadre carré, puis cartel portant le nom du pays.
RECT_CADRE = QRectF(4, 3, 136, 136)
MOULURE = 11.0
RECT_CARTEL = QRectF(13, 147, 118, 52)
CENTRE_MEDAILLE = QPointF(72, 144)


# 1 -- Médaille ----------------------------------------------------------------


def dessiner_medaille(painter, centre, rayon, rang):
    """Médaille d'or, d'argent ou de bronze gravée du rang en chiffres romains."""
    clair, moyen, fonce = METAUX.get(rang, METAUX[1])

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(0, 0, 0, 60))
    painter.drawEllipse(centre + QPointF(0, rayon * 0.12), rayon, rayon)

    metal = QRadialGradient(centre - QPointF(rayon * 0.35, rayon * 0.4), rayon * 1.6)
    metal.setColorAt(0.0, clair)
    metal.setColorAt(0.6, moyen)
    metal.setColorAt(1.0, fonce)
    painter.setPen(QPen(fonce, rayon * 0.07))
    painter.setBrush(metal)
    painter.drawEllipse(centre, rayon, rayon)
    painter.setPen(QPen(clair, rayon * 0.06))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawEllipse(centre, rayon * 0.8, rayon * 0.8)

    graver(painter, centre, CHIFFRES.get(rang, str(rang)), rayon * 1.05, "#3A2C14")


# 2 -- Classe de dessin --------------------------------------------------------


class TableauPays:
    """Dessine un tableau de pays dans le rectangle fourni.

    Cette classe n'hérite pas de QWidget : elle sert aussi bien au podium
    qu'à la galerie. L'illustration est cherchée dans cet ordre :
        1. fonction d'icône de charger_icone_pays(nom_pays) ;
        2. drapeau PNG fourni ;
        3. initiales du pays.

    Les ressources sont préparées dans __init__, jamais pendant la peinture.
    """

    def __init__(self, pays, rang=None, drapeau=None):
        self.pays = dict(pays or {})
        self.nom = str(self.pays.get("nom_pays") or "Pays inconnu")
        self.rang = rang
        self.pourcentage = self._nombre(self.pays.get("pct_superficie_pays"))
        self.pourcentage_label = str(
            self.pays.get("pct_superficie_pays_label")
            or f"{100 * self.pourcentage:.0f} %"
        )

        # L'icône est indexée par le nom d'origine du pays, et non par son
        # éventuel nom traduit affiché sur le tableau.
        try:
            self.fonction_icone = charger_icone_pays(self.pays.get("pays", ""))
        except Exception:
            journal.exception("Icône de pays impossible à charger")
            self.fonction_icone = None

        drapeau_temp = drapeau or self.pays.get("drapeau", None)
        self.pixmap_drapeau = QPixmap(drapeau_temp) if drapeau_temp else QPixmap()

    # 2.1 -- API de dessin -----------------------------------------------------

    def dessiner_dans(self, painter, rect, afficher_rang=True):
        """Dessine le tableau dans rect ; l'état du painter est préservé."""
        rect = QRectF(rect)
        if rect.width() < 8 or rect.height() < 8:
            return

        rang = self.rang if afficher_rang else None

        painter.save()
        try:
            painter.setRenderHints(LISSAGE)

            # Mise à l'échelle uniforme : aucune déformation du tableau.
            echelle = min(
                rect.width() / LARGEUR_TABLEAU, rect.height() / HAUTEUR_TABLEAU
            )
            painter.translate(rect.center())
            painter.scale(echelle, echelle)
            painter.translate(-LARGEUR_TABLEAU / 2, -HAUTEUR_TABLEAU / 2)

            self._dessiner_cadre(painter, METAUX.get(rang, METAUX[1]))
            self._dessiner_cartel(painter)

            if rang is not None:
                dessiner_medaille(painter, CENTRE_MEDAILLE, 12.5, rang)
            else:
                dessiner_soleil(painter, CENTRE_MEDAILLE, 9)
        finally:
            painter.restore()

    # 2.2 -- Cadre -------------------------------------------------------------

    def _dessiner_cadre(self, painter, metal):
        """Cadre mouluré dont chaque côté reçoit la lumière différemment."""
        clair, moyen, fonce = metal
        rect = RECT_CADRE

        # Ombre portée sur le mur
        painter.setPen(Qt.PenStyle.NoPen)
        for i in range(4):
            painter.setBrush(QColor(0, 0, 0, 26))
            painter.drawRoundedRect(rect.adjusted(-i, 1, i, 2 + i * 1.2), 2 + i, 2 + i)

        dedans = rect.adjusted(MOULURE, MOULURE, -MOULURE, -MOULURE)
        hg, hd, bd, bg = (
            (rect.topLeft(), dedans.topLeft()),
            (rect.topRight(), dedans.topRight()),
            (rect.bottomRight(), dedans.bottomRight()),
            (rect.bottomLeft(), dedans.bottomLeft()),
        )
        for (e1, i1), (e2, i2), exterieur, interieur in (
            (hg, hd, clair, moyen),
            (bg, hg, clair, moyen),
            (hd, bd, moyen, fonce),
            (bd, bg, moyen, fonce),
        ):
            # Le dégradé va du bord extérieur au bord intérieur du côté.
            debut = (e1 + e2) / 2
            fin = (i1 + i2) / 2
            painter.setPen(QPen(fonce, 0.4))
            painter.setBrush(
                degrade(
                    debut,
                    fin,
                    (0.0, moyen),
                    (0.22, exterieur),
                    (0.5, moyen),
                    (0.62, interieur),
                    (0.8, exterieur),
                    (1.0, fonce),
                )
            )
            painter.drawPolygon(QPolygonF([e1, e2, i2, i1]))

        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(fonce, 0.9))
        painter.drawRect(rect)

        # Passe-partout ivoire, puis illustration
        painter.setPen(QPen(fonce, 0.7))
        painter.setBrush(IVOIRE_HAUT)
        painter.drawRect(dedans)
        zone = dedans.adjusted(2, 2, -2, -2)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(FOND_TOILE)
        painter.drawRect(zone)
        self._dessiner_illustration(painter, zone)

        # Ombre du cadre sur le haut de la toile
        ombre = QRectF(dedans.left(), dedans.top(), dedans.width(), 5)
        painter.fillRect(
            ombre,
            degrade(
                ombre.topLeft(),
                ombre.bottomLeft(),
                (0.0, QColor(0, 0, 0, 70)),
                (1.0, QColor(0, 0, 0, 0)),
            ),
        )

        for x, sx in ((rect.left(), 1), (rect.right(), -1)):
            for y, sy in ((rect.top(), 1), (rect.bottom(), -1)):
                painter.save()
                painter.translate(x, y)
                painter.scale(sx, sy)
                self._dessiner_coin(painter, clair, moyen, fonce)
                painter.restore()

    @staticmethod
    def _dessiner_coin(painter, clair, moyen, fonce):
        """Feuilles d'acanthe et cabochon (angle haut gauche)."""
        painter.setPen(QPen(fonce, 0.5))
        painter.setBrush(clair)
        for angle, longueur in ((0, 17), (90, 17), (22, 11), (68, 11), (45, 9)):
            painter.save()
            painter.translate(5.5, 5.5)
            painter.rotate(angle)
            feuille = QPainterPath(QPointF(2, 0))
            feuille.quadTo(longueur * 0.5, -4, longueur, 0)
            feuille.quadTo(longueur * 0.5, 4, 2, 0)
            painter.drawPath(feuille)
            painter.restore()
        painter.setBrush(moyen)
        painter.drawEllipse(QPointF(5.5, 5.5), 3.8, 3.8)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(clair)
        painter.drawEllipse(QPointF(5, 5), 1.7, 1.7)

    # 2.3 -- Illustration ------------------------------------------------------

    def _dessiner_illustration(self, painter, zone):
        """Dessine l'icône, le drapeau ou les initiales dans la zone carrée."""

        # 1. Icône vectorielle du pays
        if self.fonction_icone is not None:
            dessiner_illustration(
                painter,
                zone,
                self.fonction_icone,
                pct_visible=self.pourcentage,
                seed_masquage=self.nom,
            )
            return

        # 2. Drapeau PNG, en entier et sans déformation
        if not self.pixmap_drapeau.isNull():
            pix = self.pixmap_drapeau
            facteur = min(
                (zone.width() - 14) / pix.width(), (zone.height() - 14) / pix.height()
            )
            cible = QRectF(0, 0, pix.width() * facteur, pix.height() * facteur)
            cible.moveCenter(zone.center())
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(60, 45, 20, 45))
            painter.drawRect(cible.translated(1.2, 1.8))
            painter.drawPixmap(cible, pix, QRectF(pix.rect()))
            painter.setPen(QPen(QColor(60, 45, 20, 90), 0.5))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRect(cible)
            return

        # 3. Initiales du pays : dernier recours
        mots = self.nom.replace("-", " ").split()
        initiales = "".join(mot[0] for mot in mots[:2]).upper() or "?"
        ecrire(painter, zone, initiales, zone.height() * 0.56, OR_SOMBRE)

    # 2.4 -- Cartel ------------------------------------------------------------

    def _dessiner_cartel(self, painter):
        """Plaque ivoire portant le nom du pays."""
        rect = RECT_CARTEL
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 60))
        painter.drawPath(boiserie(rect.translated(0.8, 2), 5))

        painter.setPen(QPen(OR, 1.2))
        painter.setBrush(
            degrade(
                rect.topLeft(), rect.bottomLeft(), (0.0, IVOIRE_HAUT), (1.0, IVOIRE_BAS)
            )
        )
        painter.drawPath(boiserie(rect, 5))
        painter.setPen(QPen(OR_CLAIR, 0.6))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(boiserie(rect.adjusted(2.5, 2.5, -2.5, -2.5), 4))

        # Nom centré entre la médaille (ou le soleil) et le bas de la plaque
        nom = QRectF(rect.left() + 7, 157, rect.width() - 14, 38)
        ecrire(painter, nom, self.nom, 20, BLEU, lignes=True)

    # 2.5 -- Utilitaires -------------------------------------------------------

    @staticmethod
    def _nombre(valeur):
        """Convertit une valeur en nombre, 0 si ce n'est pas possible."""
        try:
            return float(valeur or 0)
        except (TypeError, ValueError):
            return 0.0
